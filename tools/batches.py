"""Make translation batches from the extracted text, and export the finished ones.

Usage:
  python3 tools/batches.py make     write the corpus and the batches; refuses to change a batch that was started
  python3 tools/batches.py status   show the state of every batch
  python3 tools/batches.py check <batch>...  check translated batches before the review; writes nothing
  python3 tools/batches.py export   write the reviewed batches to data/translation/ and list the parked lines

Inputs:
  data/source/*.json, data/characters.csv, data/pronouns.csv, data/glossary.csv
  work/E/<batch>.*.jsonl  from the translator: {"id": "message_msbt:01506", "vi": "..."}; the file whose name sorts last
                          wins, so corrections go to <batch>.partz_fix.jsonl. A line that cannot be decided is
                          {"id": ..., "vi": "UNCLEAR", "reason": "...", "suggestion": "..."}
  work/R/<batch>.json     from the reviewer: {"verdict": "approved" or "changes", "round": 1, "findings": [...]}
                          A review counts only while it is newer than the translation. If the text, speaker, listener
                          or notes of a batch change, make renames its review to <batch>.outdated.json. Changes to
                          the pronoun and glossary tables do not do that.

Outputs:
  work/corpus.jsonl, work/B/manifest.json, work/B/<batch>.txt  in the format of the game-localization-vi skill
  data/translation/<archive>.json, work/parked.md

Everything in work/ may hold English text and is git-ignored. Batches d... are dialogue, l... are layout texts.

Text in a batch: in dialogue, soft line breaks are joined, and a blank line starts a new text box. A single line break
is one to keep: between choices, after a price, around a filled-in value that has a line of its own, and in the label
lines of a figurine. A line that starts with "~" is an empty line inside a box. Signs, letters and menus keep all
breaks.

export leaves out the lines of layout texts that are the same as their source: the mod shows English without them, and
data/translation/ is public. It removes them from an earlier export, and deletes a file that ends up without lines.

export wraps the paragraphs of dialogue to the width of the window, with the widths of the built CKingMsg font
(build_font.py --write), and starts every paragraph in a new box. All other texts keep their line breaks.
"""

import hashlib
import json
import re
import sys
from collections import defaultdict

from extract import ROOT
from linewrap import CHOICE, LIMITS, SPACER, check_boxes, check_widths, font_widths, with_units, wrap
from validate import (BOX_LINES, DIALOGUE, check_glossary, check_message, check_pronouns, plain, read_csv,
                      used_terms)

SMALLEST, LARGEST = 20, 40
CONTEXT = 5
# The message window and the item window. docs/pack-findings.md has the styles.
FLOWING_STYLES = (293, 298)
PRICE = re.compile(r"  \d+ Rupees$|: MSRP")
LAYOUT_ROW = {"speaker": "-", "listener": "-", "notes": ""}


def is_blank(line):
    """Tell whether a line shows nothing: values, icons and <u:...> characters are something."""
    return not plain(line).strip() and not re.search(r"<(?:c:[23]:|u:)", line)


def flow(text, labels=False):
    """Join the soft line breaks of dialogue. Return None if there is no text to join.

    A blank run that reaches a box boundary starts a new box. The other blank lines become lines with SPACER. Line
    breaks at the end are dropped; check_line puts them back. With labels, the lines of the first box are a name and
    labels such as "Birthplace: ...", and stay apart.
    """
    lines = text.rstrip("\n").split("\n")
    choice = next((i for i, line in enumerate(lines) if CHOICE.search(line)), len(lines))
    paragraphs, blanks = [], []

    def alone(line):
        """Tell whether a line has no words, such as the amount selector."""
        return not plain(line).strip()

    for i, line in enumerate(lines[:choice + 1]):
        if is_blank(line):
            blanks.append((i, line.strip()))
            continue
        boundary = i - i % BOX_LINES
        new = bool(paragraphs and blanks) and (boundary == i or boundary >= blanks[0][0])
        if new:
            # Tokens of the blank lines before the boundary stay at the end of the box.
            paragraphs[-1] += "".join(tokens for at, tokens in blanks if at < boundary)
            blanks = [blank for blank in blanks if blank[0] >= boundary]
        block = "\n".join([SPACER + tokens for _, tokens in blanks] + [line])
        full_box = 0 < i < choice and i % BOX_LINES == 0 and plain(lines[i - 1]).rstrip().endswith(tuple(".!?…\"”~)"))
        if not paragraphs or new or not blanks and (full_box or labels and i == BOX_LINES):
            paragraphs.append(block)
        elif (blanks or i == choice or labels and i < BOX_LINES or alone(line) or alone(lines[i - 1])
              or PRICE.search(plain(lines[i - 1]).rstrip())):
            paragraphs[-1] += f"\n{block}"
        else:
            paragraphs[-1] = f"{paragraphs[-1].rstrip(' ')} {line.lstrip(' ')}"
        blanks = []
    if not paragraphs:
        return None
    # Only tokens are left: they stay at the end.
    paragraphs[-1] += "".join(tokens for _, tokens in blanks)
    return "\n".join(["\n\n".join(paragraphs), *(line if not is_blank(line) else SPACER + line.strip()
                                                  for line in lines[choice + 1:])])


def lay_out(text, widths, limit, move_choices=True):
    """Turn the text of a batch into message text: wrap it, and start every paragraph at a multiple of 4 lines.

    Choices are not wrapped. With move_choices, they stay in one box with as much of the question as fits.
    """
    lines, size = [], 100

    def new_box():
        lines.extend([""] * (-len(lines) % BOX_LINES))

    for paragraph in text.split("\n\n"):
        new_box()
        spoken, choices = split_choices(paragraph)
        wrapped, leading = [], True
        # The line break before the choices ends the spoken part.
        for line in spoken.removesuffix("\n").split("\n") if spoken else []:
            if line.startswith(SPACER):
                # An empty line that wrapping pushed to the top of a box is dropped.
                if leading or line != SPACER or (len(lines) + len(wrapped)) % BOX_LINES:
                    wrapped.append(line.removeprefix(SPACER))
                continue
            parts, size = wrap(line, widths, limit, size)
            wrapped += parts
            leading = False
        choices = [line.removeprefix(SPACER) for line in choices.split("\n")] if choices else []
        cut = len(wrapped)
        if move_choices and choices and (len(lines) + cut) % BOX_LINES + len(choices) > BOX_LINES:
            cut = max(0, cut - max(0, BOX_LINES - len(choices)))
            lines += wrapped[:cut]
            new_box()
            wrapped = wrapped[cut:]
        lines += wrapped + choices
    return "\n".join(lines)


def choices_cross(text):
    """Tell whether the choices of a message go over the end of a box, as a few of the original do."""
    lines = text.rstrip("\n").split("\n")
    choice = next((i for i, line in enumerate(lines) if CHOICE.search(line)), None)
    return choice is not None and choice % BOX_LINES + len(lines) - choice > BOX_LINES


def split_choices(text):
    """Return (the text before the line with the first choice, the lines from there on)."""
    found = CHOICE.search(text)
    start = text.rfind("\n", 0, found.start()) + 1 if found else len(text)
    return text[:start], text[start:]


def reading_order(rows):
    """Sort the rows of a scene by id, and move those with the tag after:ID behind that message."""
    behind, result = defaultdict(list), []
    ids = {row["message_id"] for row in rows}
    for row in sorted(rows, key=lambda row: row["message_id"]):
        tag = re.search(r"(?:^|; )after:(\w+)", row["notes"])
        target = tag.group(1) if tag else None
        if target and target != "start" and target not in ids:
            raise ValueError(f"{row['id']}: after:{target} is not in the same scene")
        behind[target].append(row)

    def place(row):
        result.append(row)
        for follower in behind.pop(row["message_id"], []):
            place(follower)
    for row in behind.pop("start", []) + behind.pop(None, []):
        place(row)
    if len(result) != len(rows):
        raise ValueError(f"scene {rows[0]['scene']}: after: tags form a circle")
    return result


def group(scenes):
    """Join neighboring scenes to batches of 20-40 messages. Only a longer scene exceeds that.

    Where the scenes do not allow it, batches are smaller: the plan with the least shortage wins.
    """
    sizes = [len(scene) for scene in scenes]
    best = [(0, 0)]
    for end in range(1, len(scenes) + 1):
        options, total = [], 0
        for start in range(end - 1, -1, -1):
            total += sizes[start]
            if total > LARGEST and start < end - 1:
                break
            options.append((best[start][0] + max(0, SMALLEST - total) ** 2, start))
        best.append(min(options))
    batches, end = [], len(scenes)
    while end:
        start = best[end][1]
        batches.append(scenes[start:end])
        end = start
    return batches[::-1]


def load(data_dir):
    """Return (corpus in reading order as a list of scenes, ids without text). Raise ValueError on bad tables."""
    errors = []
    characters = {}
    for row in read_csv(data_dir / "characters.csv", errors):
        if row["message_id"] in characters:
            errors.append(f"characters.csv: {row['message_id']} appears twice")
        characters[row["message_id"]] = row
    dialogue, layouts, silent, missing = defaultdict(list), defaultdict(list), [], []
    for path in sorted((data_dir / "source").glob("*.json")):
        archive = path.stem
        spoken = DIALOGUE.fullmatch(archive)
        for file in json.loads(path.read_text(encoding="utf-8"))["files"]:
            for message in file["messages"]:
                entry = {"id": f"{archive}:{message['id']}", "message_id": message["id"], "source": message["text"]}
                if not message["text"].strip():
                    silent.append(entry["id"])
                    continue
                row = characters.get(message["id"]) if spoken else LAYOUT_ROW
                if row is None:
                    missing.append(entry["id"])
                    continue
                if spoken and row["scene"] == "-":
                    if "hylian:" not in row["notes"]:
                        errors.append(f"{entry['id']}: has text but no scene")
                    silent.append(entry["id"])
                    continue
                letter = message.get("speaker") == "Letter" or re.search(r"(?:^|; )letter(?:;|$)", row["notes"])
                labels = message.get("speaker") == "Figurine"
                flowing = flow(message["text"], labels) if spoken and message["style"] in FLOWING_STYLES and not letter else None
                entry |= {"kind": "dlg" if spoken else "text", "en": flowing or message["text"], "vi": "",
                          "flow": flowing is not None, "style": message["style"] if spoken else None, "speaker": row["speaker"], "listener": row["listener"],
                          "scene": row["scene"] if spoken else archive, "notes": row["notes"]}
                (dialogue if spoken else layouts)[archive, entry["scene"]].append(entry)
    if missing:
        errors.append(f"{len(missing)} messages have no row in characters.csv, such as {', '.join(missing[:5])}")
    scenes = []
    try:
        # Scene names start with the lowest id.
        for key in sorted(dialogue, key=lambda key: (key[1], key[0])):
            scenes.append(reading_order(dialogue[key]))
    except ValueError as error:
        errors.append(str(error))
    if errors:
        raise ValueError("\n".join(errors))
    for scene in scenes + list(layouts.values()):
        for order, entry in enumerate(scene):
            entry["order"] = order
    return scenes, list(layouts.values()), silent


def parts(scene):
    """Cut a scene before every message that the lead marked with the tag split."""
    result = [[]]
    for entry in scene:
        if result[-1] and re.search(r"(?:^|; )split(?:;|$)", entry["notes"]):
            result.append([])
        result[-1].append(entry)
    return result


def is_unclear(entry):
    return "UNCLEAR" in (entry["speaker"], entry["listener"])


def reason_of(entry):
    return entry["notes"].partition("reason:")[2].strip() or "speaker or listener is UNCLEAR"


def table(rows, columns):
    return ["| " + " | ".join(columns) + " |", "|" + " --- |" * len(columns)] + [
        "| " + " | ".join(row[column].replace("|", "/") for column in columns) + " |" for row in rows]


def batch_text(name, batch, before, pronouns, glossary):
    """Return what a translator reads: tables, the end of the previous scene, and the messages."""
    entries = [entry for scene in batch for entry in scene]
    pairs = {(entry["speaker"], listener) for entry in entries
             for listener in [entry["listener"], *re.findall(r"(?:^|; )also:([^;]+)", entry["notes"])]}
    approved = [row for row in glossary if row["status"] == "approved"]
    used = {row["source"] for entry in entries for row in used_terms(entry["source"], approved)}
    terms = [row for row in approved if row["source"] in used]
    lines = [f"# {name}", "", "## Pronouns", ""]
    lines += table([row for row in pronouns if row["status"] == "approved" and (row["speaker"], row["listener"]) in pairs],
                   ["speaker", "listener", "self", "address", "forbidden", "scope", "notes"])
    if any(line.startswith(SPACER) for entry in entries for line in entry["en"].split("\n")):
        lines[1:1] = ["", f"A line that starts with {SPACER} is an empty line: keep it where it is."]
    lines += ["", "## Glossary", ""] + table(terms, ["source", "meaning", "vietnamese", "forbidden", "notes"])

    def block(entry):
        return [f"@{entry['id']} | {entry['speaker']} | to {entry['listener']}"] + (
            [f"NOTE: {entry['notes']}"] if entry["notes"] else [])

    def english(entry):
        return entry["en"].replace("\n", "\\n")
    if before:
        lines += ["", f"## End of the previous scene, {before[0]['scene']}: context, do not translate", ""]
        for entry in before[-CONTEXT:]:
            lines += [f"{entry['speaker']} to {entry['listener']}: {english(entry)}"]
    for scene in batch:
        lines += ["", f"## Scene {scene[0]['scene']}", ""]
        for entry in scene:
            if is_unclear(entry):
                lines += [f"PARKED, do not translate: {entry['id']} | {entry['speaker']} | to {entry['listener']}",
                          f"REASON: {reason_of(entry)}", f"EN: {english(entry)}", ""]
            else:
                lines += block(entry) + [f"EN: {english(entry)}", "VI: ", ""]
    return "\n".join(lines).rstrip() + "\n"


def read_manifest(work):
    path = work / "B/manifest.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []


def outputs(work, name):
    return sorted((work / "E").glob(f"{name}.*.jsonl"))


def make(data_dir, work):
    """Write the corpus and the batches. Return the manifest and the ids that go into no batch."""
    dialogue, layouts, silent = load(data_dir)
    errors = []
    pronouns, glossary = (read_csv(data_dir / name, errors) for name in ("pronouns.csv", "glossary.csv"))
    if errors:
        raise ValueError("\n".join(errors))
    manifest, texts = [], {}
    for letter, scenes in (("d", dialogue), ("l", layouts)):
        scenes = [part for scene in scenes for part in parts(scene)]
        before = None
        for number, batch in enumerate(group(scenes), 1):
            name = f"{letter}{number:03}"
            entries = [entry for scene in batch for entry in scene]
            shown = [[entry[key] for key in ("id", "source", "en", "speaker", "listener", "notes")] for entry in entries]
            # validate.js and missing.js of the skill read name and ids.
            manifest.append({"name": name, "type": "dialogue" if letter == "d" else "text", "lines": len(entries),
                             "chars": sum(len(entry["en"]) for entry in entries),
                             "ids": [entry["id"] for entry in entries if not is_unclear(entry)],
                             "parked": [entry["id"] for entry in entries if is_unclear(entry)],
                             "hash": hashlib.sha256(json.dumps(shown).encode()).hexdigest()})
            texts[name] = batch_text(name, batch, before if letter == "d" else None, pronouns, glossary)
            before = batch[-1]
    new = {batch["name"]: batch for batch in manifest}
    outdated = []
    for old in read_manifest(work):
        review, batch = work / f"R/{old['name']}.json", new.get(old["name"])
        if not outputs(work, old["name"]) and not review.exists():
            continue
        # A line may become UNCLEAR or be decided without changing the batch.
        if batch is None or {*batch["ids"], *batch["parked"]} != {*old["ids"], *old["parked"]}:
            raise ValueError(f"{old['name']} was started and would get other messages; nothing was written")
        if batch["hash"] != old["hash"] and review.exists():
            outdated.append(review)
    for review in outdated:
        review.replace(review.with_suffix(".outdated.json"))
    for folder in ("B", "E", "R"):
        (work / folder).mkdir(parents=True, exist_ok=True)
    for path in (work / "B").glob("*.txt"):
        path.unlink()
    for name, text in texts.items():
        (work / f"B/{name}.txt").write_text(text, encoding="utf-8")
    with (work / "corpus.jsonl").open("w", encoding="utf-8") as file:
        for entry in (entry for scene in dialogue + layouts for entry in scene):
            file.write(json.dumps(entry, ensure_ascii=False) + "\n")
    (work / "B/manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return manifest, silent


def read_lines(work, batch):
    """Return ({id: translated line}, errors) of a batch."""
    lines, errors = {}, []
    for path in outputs(work, batch["name"]):
        for number, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not text.strip():
                continue
            try:
                line = json.loads(text)
                if not isinstance(line["id"], str) or not isinstance(line["vi"], str):
                    raise ValueError("id and vi must be texts")
            except (ValueError, KeyError, TypeError) as error:
                errors.append(f"{path.name} line {number}: {error!r}")
                continue
            if line["id"] in batch["ids"]:
                lines[line["id"]] = line
            elif line["id"] not in batch["parked"]:
                errors.append(f"{path.name} line {number}: {line['id']} is not in this batch")
    return lines, errors


def state(work, batch):
    """Return todo, partial, translated, changes or approved."""
    files = outputs(work, batch["name"])
    if not files and batch["ids"]:
        return "todo"
    lines, errors = read_lines(work, batch)
    if errors or len(lines) < len(batch["ids"]):
        return "partial"
    review = work / f"R/{batch['name']}.json"
    if not review.is_file() or any(path.stat().st_mtime_ns > review.stat().st_mtime_ns for path in files):
        return "translated"
    try:
        verdict = json.loads(review.read_text(encoding="utf-8"))["verdict"]
    except (ValueError, KeyError, TypeError) as error:
        raise ValueError(f"{review.name}: {error!r}") from error
    if verdict not in ("approved", "changes"):
        raise ValueError(f"{review.name}: verdict {verdict!r} is not 'approved' or 'changes'")
    return verdict


def check_line(entry, line, widths):
    """Return (text for the game, errors, warnings) of a translated line."""
    errors, warnings = [], []
    text = line["vi"]
    if not text.strip():
        errors.append(f"{entry['id']}: empty")
    if "\\" in text:
        errors.append(f"{entry['id']}: has a backslash; write a line break as \\n in the JSON, not as \\\\n")
    if entry["flow"]:
        (spoken, choices), (spoken_source, choices_source) = split_choices(text), split_choices(entry["en"])
        if choices.count("\n") != choices_source.count("\n") or bool(spoken) != bool(spoken_source):
            errors.append(f"{entry['id']}: the choices do not keep their lines")
        single, single_source = (len(re.findall(r"(?<!\n)\n(?!\n)", part.rstrip("\n"))) for part in (spoken, spoken_source))
        if single != single_source or "\n\n\n" in text:
            errors.append(f"{entry['id']}: dialogue has other single line breaks than the source")
        if text.count("\n\n") < entry["en"].count("\n\n"):
            warnings.append(f"{entry['id']}: fewer text boxes than the source")
        text = lay_out(text, widths, LIMITS[entry["style"]], not choices_cross(entry["source"]))
        source = entry["source"]
        text = text.rstrip("\n") + source[len(source.rstrip("\n")):]
        check_boxes(entry["source"], text, entry["id"], warnings)
    elif text.count("\n") != entry["source"].count("\n"):
        errors.append(f"{entry['id']}: does not keep the line breaks of the source")
    check_message(entry["source"], text, entry["id"], errors, warnings)
    check_widths(text, entry.get("style"), widths, entry["id"], warnings)
    return text, errors, warnings


def exported(data_dir, archive):
    path = data_dir / f"translation/{archive}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def read_sources(data_dir):
    return {f"{path.stem}:{m['id']}": m["text"] for path in (data_dir / "source").glob("*.json")
            for f in json.loads(path.read_text(encoding="utf-8"))["files"] for m in f["messages"]}


def stale_error(batch, corpus, sources):
    stale = [i for i in batch["ids"] + batch["parked"] if sources.get(i) != corpus[i]["source"]]
    return f"{batch['name']}: the source text changed since the batch was made, such as {stale[0]}" if stale else None


def export(data_dir, work, widths):
    """Write the approved batches without errors.

    Return (number of exported lines, parked lines, errors, warnings, number of lines kept as in the source).
    """
    with (work / "corpus.jsonl").open(encoding="utf-8") as file:
        corpus = {entry["id"]: entry for entry in map(json.loads, file)}
    sources = read_sources(data_dir)
    changes, parked, errors, warnings = defaultdict(dict), [], [], []
    widths = with_units(widths, data_dir)
    kept = 0
    for batch in read_manifest(work):
        if stale := stale_error(batch, corpus, sources):
            errors.append(stale)
            continue
        for message in batch["parked"]:
            parked.append((message, reason_of(corpus[message]), ""))
            changes[message.split(":")[0]][message.split(":")[1]] = None
        if state(work, batch) != "approved":
            if any(message.split(":")[1] in exported(data_dir, message.split(":")[0]) for message in batch["ids"]):
                warnings.append(f"{batch['name']}: lines exported earlier stay in data/translation/, but the review no longer counts")
            continue
        lines, found = read_lines(work, batch)
        texts = {}
        for message, line in lines.items():
            archive, message_id = message.split(":")
            if "UNCLEAR" in line["vi"]:
                if not line.get("reason"):
                    found.append(f"{message}: parked without a reason")
                parked.append((message, line.get("reason", ""), line.get("suggestion", "")))
                texts[archive, message_id] = None
                continue
            text, wrong, unusual = check_line(corpus[message], line, widths)
            texts[archive, message_id] = text
            found += wrong
            warnings += unusual
        if found:
            errors += [f"{batch['name']}: {error}" for error in found]
            continue
        for (archive, message_id), text in texts.items():
            entry = corpus[f"{archive}:{message_id}"]
            if entry["kind"] == "text" and text == entry["source"]:
                text = None
                kept += 1
            changes[archive][message_id] = text
    count = 0
    for archive, texts in changes.items():
        path = data_dir / f"translation/{archive}.json"
        merged = {key: text for key, text in (exported(data_dir, archive) | texts).items() if text is not None}
        count += sum(text is not None for text in texts.values())
        if merged:
            path.write_text(json.dumps(dict(sorted(merged.items())), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        else:
            path.unlink(missing_ok=True)
    report = ["# Parked lines", "", "These lines stay English until the user decides.", ""]
    for message, reason, suggestion in parked:
        report += [f"- `{message}`: {reason or 'no reason given'}"] + ([f"  - Suggestion: {suggestion}"] if suggestion else [])
    (work / "parked.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return count, parked, errors, warnings, kept


def check_batches(data_dir, work, widths, names):
    """Run the checks of export and validate.py on batches, whatever their state. Return (errors, warnings).

    Only validate.py checks the letters of layout texts, because each pane has its own font.
    """
    with (work / "corpus.jsonl").open(encoding="utf-8") as file:
        corpus = {entry["id"]: entry for entry in map(json.loads, file)}
    errors, warnings, sources = [], [], read_sources(data_dir)
    pronouns, glossary = (read_csv(data_dir / name, errors) for name in ("pronouns.csv", "glossary.csv"))
    widths = with_units(widths, data_dir)
    manifest = {batch["name"]: batch for batch in read_manifest(work)}
    for name in names:
        if name not in manifest:
            errors.append(f"{name}: no such batch")
            continue
        if stale := stale_error(manifest[name], corpus, sources):
            errors.append(stale)
            continue
        lines, found = read_lines(work, manifest[name])
        errors += found + [f"{message}: not translated" for message in manifest[name]["ids"] if message not in lines]
        for message, line in lines.items():
            entry = corpus[message]
            if "UNCLEAR" in line["vi"]:
                if not line.get("reason"):
                    errors.append(f"{message}: parked without a reason")
                continue
            text, wrong, unusual = check_line(entry, line, widths)
            errors += wrong
            warnings += unusual
            check_glossary(entry["source"], text, glossary, message, errors, warnings)
            if DIALOGUE.fullmatch(message.split(":")[0]):
                check_pronouns(text, entry, pronouns, message, errors)
                missing = set(plain(text)) - widths.keys() - {"\n"}
                if missing:
                    warnings.append(f"{message}: letters missing from the font: {''.join(sorted(missing))}")
    return errors, warnings


def built_widths():
    path = ROOT / "dist/fonts/CKingMsg_bffnt.szs"
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found; run tools/build_font.py --write first")
    return font_widths(path.read_bytes())


def main():
    data_dir, work = ROOT / "data", ROOT / "work"
    command = sys.argv[1] if len(sys.argv) == 2 or sys.argv[1:2] == ["check"] and len(sys.argv) > 2 else None
    try:
        if command == "make":
            manifest, silent = make(data_dir, work)
            sizes = [batch["lines"] for batch in manifest]
            print(f"{len(manifest)} batches with {sum(sizes)} messages, {len(silent)} messages without text to translate; "
                  f"{sum(size < SMALLEST for size in sizes)} batches are smaller than {SMALLEST}, "
                  f"{sum(size > LARGEST for size in sizes)} larger than {LARGEST}")
        elif command == "status":
            states = defaultdict(list)
            for batch in read_manifest(work):
                states[state(work, batch)].append(batch["name"])
            for name in ("todo", "partial", "translated", "changes", "approved"):
                print(f"{name}: {len(states[name])} {' '.join(states[name])}".rstrip())
        elif command == "check" and len(sys.argv) > 2:
            errors, warnings = check_batches(data_dir, work, built_widths(), sys.argv[2:])
            for line in [f"warning: {w}" for w in warnings] + [f"error: {e}" for e in errors]:
                print(line)
            print(f"{len(errors)} errors, {len(warnings)} warnings")
            return 1 if errors else 0
        elif command == "export":
            count, parked, errors, warnings, kept = export(data_dir, work, built_widths())
            for line in [f"warning: {w}" for w in warnings] + [f"error: {e}" for e in errors]:
                print(line)
            print(f"{count} lines exported, {kept} kept as in the source, {len(parked)} parked (work/parked.md), {len(errors)} errors")
            return 1 if errors else 0
        else:
            sys.exit("Usage: python3 tools/batches.py make|status|check <batch>...|export")
    except (ValueError, FileNotFoundError) as error:
        sys.exit(f"error: {error}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
