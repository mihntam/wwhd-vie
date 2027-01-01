"""Check the translation before a build.

Usage: python3 tools/validate.py

Inputs:
  data/source/*.json       written by extract.py
  data/translation/*.json  one file per archive with the same name: {"message id": "Vietnamese text"}
  data/characters.csv, data/pronouns.csv, data/glossary.csv
  the fonts: dist/fonts/ where built, else the original pack; the layouts of the original pack

Errors stop a build: unknown or repeated ids, changed control tokens, text that is not NFC, UNCLEAR lines,
an unknown speaker or listener, pronoun pairs that are missing or not approved, forbidden words, wrong CSV headers.
The listener "-" means that nobody is addressed: such a message needs no pronoun row.
Warnings need a look: moved tokens, text equal to the source, unapproved or unused glossary terms, more
lines than the source's text boxes hold, dialogue lines that are too wide for their window (see linewrap.py),
letters missing from the font that shows the message.

Not checked: the line width of layout texts.
"""

import csv
import json
import re
import struct
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import bffnt
from bflyt import pane_fonts
from extract import ROOT, TOKEN, FormatError, encode_text, sarc_files, yaz0_decompress
from linewrap import BOX_LINES, check_boxes, check_widths, font_widths, with_units

HEADERS = {
    "characters.csv": "message_id,speaker,listener,scene,confidence,notes",
    "pronouns.csv": "speaker,listener,self,address,forbidden,scope,status,notes",
    "glossary.csv": "source,meaning,vietnamese,forbidden,status,notes",
}
DIALOGUE = re.compile(r"message\d?_msbt")
UNKNOWN = {"", "?", "unclear", "unknown"}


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


def used_terms(source, glossary):
    """Return the glossary rows whose term is in an English message, also in the plural.

    A term with a capital is a name: "Rose" is not "rose". The longest term wins: "Mr. Fairy" does not use "Fairy".
    """
    rest, found = " ".join(plain(source).split()), set()
    for term in sorted({row["source"] for row in glossary} - {""}, key=len, reverse=True):
        pattern = re.sub("man$", "m[ae]n", re.sub("y$", "(?:y|ies)", re.escape(term))) + "(?:e?s)?"
        rest, count = re.subn(rf"(?<!\w){pattern}(?!\w)", "\0", rest, flags=re.IGNORECASE if term == term.lower() else 0)
        if count:
            found.add(term)
    return [row for row in glossary if row["source"] in found]


def words(cell):
    """Split a list cell such as "mày; tao"."""
    return {word.strip() for word in cell.split(";") if word.strip()}


def plain(text):
    return TOKEN.sub("", text)


def game_fonts():
    """Return ({font: its characters}, {archive: {text pane: font}}, widths) from the built fonts and the pack.

    widths is {character: advance} of CKingMsg, or None without that font.
    """
    pack = ROOT / "original/permanent_2d_UsEnglish.pack"
    members = sarc_files(pack.read_bytes()) if pack.is_file() else {}
    fonts = {name: data for name, data in members.items() if name.endswith("_bffnt.szs")}
    fonts.update((path.name, path.read_bytes()) for path in (ROOT / "dist/fonts").glob("*_bffnt.szs"))
    characters = {Path(name).stem: set(bffnt.characters(data)) for member in fonts.values()
                  for name, data in sarc_files(yaz0_decompress(member)).items()}
    layouts = {Path(name).stem: data for member in members if member.endswith(".szs")
               for name, data in sarc_files(yaz0_decompress(members[member])).items() if name.endswith(".bflyt")}
    message_font = fonts.get("CKingMsg_bffnt.szs")
    return (characters, {f"{name}_msbt": pane_fonts(layouts, name) for name in layouts},
            font_widths(message_font) if message_font else None)


def message_fonts(message_id, panes):
    """Return the fonts that may show a layout message.

    Its id is a text pane, or a pane with a suffix. If no pane fits, any font of the layout may show it.
    """
    matches = [pane for pane in panes if message_id == pane or message_id.startswith(f"{pane}_")]
    return {panes[max(matches, key=len)]} if matches else set(panes.values())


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
    if UNKNOWN & {row["speaker"].strip().casefold(), row["listener"].strip().casefold()}:
        errors.append(f"{where}: speaker or listener is UNCLEAR or unknown")
        return
    if row["listener"] == "-":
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
    for row in used_terms(source, glossary):
        if row["status"] != "approved":
            warnings.append(f"{where}: glossary term {row['source']!r} is not approved")
            continue
        flat = plain(text).replace("\n", " ")
        if row["vietnamese"] and not contains(flat, row["vietnamese"]):
            warnings.append(f"{where}: glossary term {row['vietnamese']!r} is not used")
        for word in sorted(words(row["forbidden"])):
            if contains(flat, word):
                errors.append(f"{where}: forbidden word {word!r}")


def check(data_dir, fonts=None, layouts=None, widths=None):
    """Return (translations, errors, warnings). Translations are {archive: {id: text}}.

    fonts, layouts and widths come from game_fonts(). Without fonts, letters are not checked, and without widths,
    line widths are not.
    """
    errors, warnings, translations = [], [], {}
    if widths:
        widths = with_units(widths, data_dir)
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
        sources = {m["id"]: m for file in files for m in file["messages"]}
        dialogue = DIALOGUE.fullmatch(path.stem)
        missing_rows, missing_letters, no_font = 0, defaultdict(set), 0
        for message_id, text in texts.items():
            where = f"{path.stem}:{message_id}"
            if message_id not in sources:
                errors.append(f"{where}: no such message")
                continue
            source = sources[message_id]["text"]
            check_message(source, text, where, errors, warnings)
            check_glossary(source, text, tables["glossary.csv"], where, errors, warnings)
            if fonts:
                used = {"CKingMsg"} if dialogue else message_fonts(message_id, (layouts or {}).get(path.stem, {}))
                # CafeStd, a font of the console, is not in the pack.
                no_font += not used or not used <= fonts.keys()
                for font in used & fonts.keys():
                    missing_letters[font] |= set(plain(text)) - fonts[font] - {"\n"}
            if not dialogue:
                continue
            if message_id in characters:
                check_pronouns(text, characters[message_id], tables["pronouns.csv"], where, errors)
            else:
                missing_rows += 1
            check_boxes(source, text, where, warnings)
            if widths:
                check_widths(text, sources[message_id].get("style"), widths, where, warnings)
        if missing_rows:
            errors.append(f"{path.stem}: {missing_rows} messages have no row in characters.csv")
        for font, letters in sorted(missing_letters.items()):
            if letters:
                warnings.append(f"{path.stem}: letters missing from the font {font}: {''.join(sorted(letters))}")
        if no_font:
            warnings.append(f"{path.stem}: font unknown or not in the pack, letters of {no_font} messages not fully checked")
        translations[path.stem] = texts
    return translations, errors, warnings


def main():
    translations, errors, warnings = check(ROOT / "data", *game_fonts())
    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}")
    print(f"{sum(map(len, translations.values()))} translated messages, {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
