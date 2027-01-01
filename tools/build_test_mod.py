"""Build the mod that shows the Vietnamese letters in the game, for ticket 06.

Usage: python3 tools/build_test_mod.py

Inputs:
  original/permanent_2d_UsEnglish.pack  read-only
  fonts/test-text.json                  {archive: {message id: test text}}, not a translation
  dist/fonts/*.szs                      from build_font.py --write
  mod/wind-waker-vi/manifest.json

Output:
  dist/font-test-vi.wwhdmod  a mod of its own, with another id than the translation

docs/font-test.md says where each text appears. The widths printed here are the sums of the font's character
widths, without icons. No other tool reads the test text, so it cannot enter a normal build.
"""

import json
import sys

from bffnt import Font
from build_mod import build_pack, built_fonts, read_pack, write_package
from extract import ROOT, FormatError, msbt_files, parse_msbt, sarc_files, yaz0_decompress
from validate import check_message, plain

# The font that the layout of each archive uses. All others use CKingMsg. For Title_00 that is a guess, because its
# layout is not in the pack; both smaller fonts have its letters.
MAIN_FONTS = {"PlaceName_00_msbt": "CKingMain", "MenuBtns_00_msbt": "CKingMain", "Pause_00_msbt": "CKingMainL",
              "GameOver_00_msbt": "CKingMainL", "BoatRaceStart_00_msbt": "CKingMainL",
              "BoatRaceResult_00_msbt": "CKingMainL", "BoatRaceFailed_00_msbt": "CKingMainL"}


def check_texts(texts, sources, fonts):
    """Return the problems of the test texts. sources is {archive: {id: text}}, fonts {name: Font}."""
    problems = []
    for archive, messages in texts.items():
        font = fonts[MAIN_FONTS.get(archive, "CKingMsg")]
        for message_id, text in messages.items():
            where = f"{archive} {message_id}"
            if message_id not in sources.get(archive, {}):
                problems.append(f"{where}: no such message")
                continue
            check_message(sources[archive][message_id], text, where, problems, [])
            missing = set(plain(text)) - font.characters.keys() - {"\n"}
            if missing:
                problems.append(f"{where}: letters missing from the font: {''.join(sorted(missing))}")
    return problems


def main():
    pack = read_pack()
    members = sarc_files(pack)
    texts = json.loads((ROOT / "fonts/test-text.json").read_text(encoding="utf-8"))
    built = built_fonts()
    names = {"CKingMsg", "CKingMain", "CKingMainL"}
    if built.keys() != {f"{name}_bffnt.szs" for name in names}:
        sys.exit("dist/fonts does not hold the three fonts; run tools/build_font.py --write first")
    fonts = {name: Font(sarc_files(yaz0_decompress(built[f"{name}_bffnt.szs"]))[f"{name}.bffnt"]) for name in names}
    sources = {archive: {message["id"]: message["text"]
                         for data in msbt_files(members[f"{archive}.szs"]).values()
                         for message in parse_msbt(data)["messages"]}
               for archive in texts if f"{archive}.szs" in members}
    problems = check_texts(texts, sources, fonts)
    if problems:
        sys.exit("\n".join(problems + [f"{len(problems)} problems; nothing was built"]))
    try:
        # It reads the pack back: everything but these texts and the fonts must equal the original.
        new = build_pack(pack, texts, built)
    except FormatError as error:
        sys.exit(f"Error: {error}")
    for archive, messages in texts.items():
        font = fonts[MAIN_FONTS.get(archive, "CKingMsg")]
        for message_id, text in messages.items():
            widths = [sum(font.widths[font.characters[c]][2] for c in line) for line in plain(text).split("\n")]
            print(f"{archive} {message_id}: widths {' '.join(map(str, widths))}")
    manifest = json.loads((ROOT / "mod/wind-waker-vi/manifest.json").read_text(encoding="utf-8"))
    manifest |= {"id": "wind-waker-vi-font-test", "name": "The Wind Waker HD - Vietnamese font test",
                 "description": "Shows the Vietnamese letters in a few early messages. Not a translation."}
    output = ROOT / "dist/font-test-vi.wwhdmod"
    write_package(output, json.dumps(manifest, indent=2).encode(), new)
    print(f"{output.relative_to(ROOT)}: {sum(map(len, texts.values()))} test messages, {len(built)} fonts")


if __name__ == "__main__":
    main()
