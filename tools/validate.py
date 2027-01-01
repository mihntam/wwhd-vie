"""Check the translation before a build.

Usage: python3 tools/validate.py

Inputs:
  data/source/*.json       written by extract.py
  data/translation/*.json  one file per archive with the same name: {"message id": "Vietnamese text"}
  data/characters.csv, data/pronouns.csv, data/glossary.csv
  the dialogue font: dist/fonts/ if it was built, else the original pack

Errors stop a build: unknown or repeated ids, changed control tokens, text that is not NFC, UNCLEAR lines,
pronoun pairs that are missing or not approved, forbidden words, wrong CSV headers.
Warnings need a look: moved tokens, text equal to the source, unapproved or unused glossary terms, more
lines than the source's text boxes hold, letters missing from the dialogue font.

Not checked: line width, and letters in the menu fonts.
"""

import csv
import json
import re
import struct
import sys
import unicodedata
from collections import Counter
from pathlib import Path

from extract import ROOT, TOKEN, FormatError, encode_text, sarc_files, yaz0_decompress

HEADERS = {
    "characters.csv": "message_id,speaker,listener,scene,confidence,notes",
    "pronouns.csv": "speaker,listener,self,address,forbidden,scope,status,notes",
    "glossary.csv": "source,meaning,vietnamese,forbidden,status,notes",
}
DIALOGUE = re.compile(r"message\d?_msbt")
BOX_LINES = 4


def read_csv(path, errors):
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if ",".join(reader.fieldnames or []) != HEADERS[path.name]:
            errors.append(f"{path.name}: wrong header")
            return []
        rows = list(reader)
    if any(None in row or None in row.values() for row in rows):
        errors.append(f"{path.name}: a row has the wrong number of columns")
        return []
    return rows


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        repeated = [key for key, n in Counter(key for key, _ in pairs).items() if n > 1]
        raise ValueError(f"repeated ids: {', '.join(repeated)}")
    return result


def contains(text, word):
    return re.search(rf"(?<!\w){re.escape(word.casefold())}(?!\w)", text.casefold()) is not None


def words(cell):
    """Split a list cell such as "mày; tao"."""
    return {word.strip() for word in cell.split(";") if word.strip()}


def plain(text):
    return TOKEN.sub("", text)


def font_characters(bffnt):
    """Return the characters that a big-endian BFFNT font maps to a glyph."""
    if bffnt[:6] != b"FFNT\xfe\xff":
        raise FormatError("not a big-endian BFFNT font")
    found = set()
    pos = struct.unpack_from(">H", bffnt, 6)[0]
    while pos < len(bffnt):
        magic, size = struct.unpack_from(">4sI", bffnt, pos)
        if magic == b"CMAP":
            first, last, method = struct.unpack_from(">3H", bffnt, pos + 8)
            data = pos + 20
            if method == 0:
                found.update(range(first, last + 1))
            elif method == 1:
                glyphs = struct.unpack_from(f">{last - first + 1}H", bffnt, data)
                found.update(first + i for i, glyph in enumerate(glyphs) if glyph != 0xFFFF)
            else:
                count = struct.unpack_from(">H", bffnt, data)[0]
                pairs = struct.iter_unpack(">2H", bffnt[data + 2:data + 2 + 4 * count])
                found.update(code for code, glyph in pairs if glyph != 0xFFFF)
        pos += size
    return {chr(code) for code in found}


def dialogue_font_characters():
    """Return the characters of the dialogue font, or None if no font is available."""
    member = "CKingMsg_bffnt.szs"
    built, pack = ROOT / "dist/fonts" / member, ROOT / "original/permanent_2d_UsEnglish.pack"
    if built.is_file():
        data = built.read_bytes()
    elif pack.is_file():
        data = sarc_files(pack.read_bytes())[member]
    else:
        return None
    return font_characters(sarc_files(yaz0_decompress(data))["CKingMsg.bffnt"])


def check_message(source, text, where, errors, warnings):
    if "UNCLEAR" in text:
        errors.append(f"{where}: marked UNCLEAR")
    if not unicodedata.is_normalized("NFC", text):
        errors.append(f"{where}: text is not NFC")
    if any(unicodedata.category(c) in ("Cc", "Co", "Cs") and c != "\n" for c in text):
        errors.append(f"{where}: raw control or icon character")
    try:
        encode_text(text)
    except (FormatError, ValueError, struct.error) as error:
        errors.append(f"{where}: {error}")
        return
    wanted, found = ([m.group() for m in TOKEN.finditer(t)] for t in (source, text))
    if Counter(wanted) != Counter(found):
        missing, extra = Counter(wanted) - Counter(found), Counter(found) - Counter(wanted)
        errors.append(f"{where}: tokens differ, missing {sorted(missing.elements())}, extra {sorted(extra.elements())}")
    elif wanted != found:
        warnings.append(f"{where}: tokens are in a different order")
    if text == source and any(c.isalpha() for c in plain(text)):
        warnings.append(f"{where}: same as the source")


def check_pronouns(text, row, pronouns, where, errors):
    if "UNCLEAR" in (row["speaker"], row["listener"]):
        errors.append(f"{where}: speaker or listener is UNCLEAR")
        return
    pair = f"{row['speaker']} to {row['listener']}"
    rows = [p for p in pronouns if (p["speaker"], p["listener"]) == (row["speaker"], row["listener"])]
    approved = [p for p in rows if p["status"] == "approved"]
    if not approved:
        errors.append(f"{where}: pronouns for {pair} are {'not approved' if rows else 'missing'}")
        return
    # Rows of one pair differ by scope, which is free text: only report words that every scope forbids.
    for word in sorted(set.intersection(*(words(p["forbidden"]) for p in approved))):
        if contains(plain(text), word):
            errors.append(f"{where}: forbidden pronoun {word!r} for {pair}")


def check_glossary(source, text, glossary, where, errors, warnings):
    for row in glossary:
        if not row["source"] or not contains(plain(source).replace("\n", " "), row["source"]):
            continue
        if row["status"] != "approved":
            warnings.append(f"{where}: glossary term {row['source']!r} is not approved")
            continue
        flat = plain(text).replace("\n", " ")
        if row["vietnamese"] and not contains(flat, row["vietnamese"]):
            warnings.append(f"{where}: glossary term {row['vietnamese']!r} is not used")
        for word in sorted(words(row["forbidden"])):
            if contains(flat, word):
                errors.append(f"{where}: forbidden word {word!r}")


def check(data_dir, font=None):
    """Return (translations, errors, warnings). Translations are {archive: {id: text}}."""
    errors, warnings, translations = [], [], {}
    tables = {name: read_csv(data_dir / name, errors) for name in HEADERS}
    characters = {}
    for row in tables["characters.csv"]:
        if row["message_id"] in characters:
            errors.append(f"characters.csv: {row['message_id']} appears twice")
        characters[row["message_id"]] = row
    for name in ("pronouns.csv", "glossary.csv"):
        for row in tables[name]:
            if row["status"] not in ("proposed", "approved"):
                errors.append(f"{name}: status {row['status']!r} is not 'proposed' or 'approved'")

    for path in sorted((data_dir / "translation").glob("*.json")):
        try:
            texts = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        except ValueError as error:
            errors.append(f"{path.name}: {error}")
            continue
        if not isinstance(texts, dict) or not all(isinstance(t, str) for t in texts.values()):
            errors.append(f"{path.name}: must be an object of message ids and texts")
            continue
        source_path = data_dir / "source" / path.name
        if not source_path.is_file():
            errors.append(f"{path.name}: no source file with this name; run extract.py first")
            continue
        files = json.loads(source_path.read_text(encoding="utf-8"))["files"]
        sources = {m["id"]: m["text"] for file in files for m in file["messages"]}
        dialogue = DIALOGUE.fullmatch(path.stem)
        missing_rows, missing_letters = 0, set()
        for message_id, text in texts.items():
            where = f"{path.stem} {message_id}"
            if message_id not in sources:
                errors.append(f"{where}: no such message")
                continue
            source = sources[message_id]
            check_message(source, text, where, errors, warnings)
            check_glossary(source, text, tables["glossary.csv"], where, errors, warnings)
            if not dialogue:
                continue
            if message_id in characters:
                check_pronouns(text, characters[message_id], tables["pronouns.csv"], where, errors)
            else:
                missing_rows += 1
            boxes = source.count("\n") // BOX_LINES + 1
            if text.count("\n") + 1 > boxes * BOX_LINES:
                warnings.append(f"{where}: more lines than the source's {boxes} text box(es)")
            if font is not None:
                missing_letters |= set(plain(text)) - font - {"\n"}
        if missing_rows:
            warnings.append(f"{path.stem}: {missing_rows} messages have no row in characters.csv")
        if missing_letters:
            warnings.append(f"{path.stem}: letters missing from the dialogue font: {''.join(sorted(missing_letters))}")
        translations[path.stem] = texts
    return translations, errors, warnings


def main():
    translations, errors, warnings = check(ROOT / "data", dialogue_font_characters())
    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}")
    print(f"{sum(map(len, translations.values()))} translated messages, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
