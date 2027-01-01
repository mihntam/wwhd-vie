"""Line widths of the message windows, and wrapping of dialogue.

A width is the sum of the CKingMsg character advances, in the units of docs/pack-findings.md. The values that the
game fills in are not in the text, so room is reserved for them.
"""

import json
import re

from bffnt import Font
from extract import ROOT, TOKEN, sarc_files, yaz0_decompress

BOX_LINES = 4
# In the text of a batch, a line that starts with this is an empty line inside a box. The original text has no "~".
SPACER = "~"
CHOICE = re.compile(r"<c:1:(?:7|8|9|10):")
# A choice of the main window has a pane of its own, 410 wide. This is the widest choice of the original.
CHOICE_LIMIT = 505
# The widest line of each message style. Only 298, the main window, was measured in the game. The others are the
# widest line that the original text has in that style, with the reserves below; each fits its pane (width / 0.8).
# 403 has the pane width of 298. No limit is known for the one-line styles of titles, places and name entry.
LIMITS = {298: 862, 293: 805, 294: 805, 295: 805, 299: 812, 220: 877, 221: 877, 292: 838, 302: 808, 403: 862}
# The player's name: 8 characters, each as wide as "W", the widest letter or digit (34). The limit of 8 is not in
# the pack and not verified: the console's keyboard enforces it.
NAME_WIDTH = 8 * 34
# The values <c:2:TYPE:> that the sentences around them show to be names: a bidder, items and a password. The
# widest item name of data/glossary.csv, with a capital first letter, is 461.
NAMED_VALUES = {"3", "4", "9", "12", "21", "26"}
VALUE_WIDTH = 461
# All other values are numbers: 4 digits of 24, enough for the largest wallet.
NUMBER_WIDTH = 4 * 24
# Where the sentence has no unit word of its own, the game probably adds one from unitString to the number. Which unit
# each type gets is read from those sentences; none of this was seen in the game. The widths are those of the widest
# English form. "Time" is the ":" and the space of a time, "Spoil" the widest unit of the things that Beedle buys.
UNITS = {"Rupee": 148, "Blow": 121, "Meter": 111, "Point": 125, "Bomb": 133, "Arrow": 135, "Pendant": 12,
         "Time": 26, "Spoil": 193}
VALUE_UNITS = {kind: unit for unit, kinds in (
    ("Rupee", "2 5 6 7 11 33"), ("Blow", "8"), ("Time", "14 20"), ("Meter", "15 16"), ("Point", "17"),
    ("Pendant", "18 19"), ("Bomb", "22"), ("Arrow", "23"), ("Spoil", "27 28 29 30 31 32")) for kind in kinds.split()}
# <c:2:34:> to <c:2:39:> are the amount selectors. Their widest form in unitString is a template of the forms 02.
SELECTORS = {str(kind) for kind in range(34, 40)}
SELECTOR_WIDTH = 269
# An icon (<c:3:...>): the widest advance in the icon font CKingPic, whose line height is that of CKingMsg.
ICON_WIDTH = 54
# Words of several syllables that stay on one line, one per line of the file.
# shortcut: a list, not a dictionary; add a word when a break inside it shows up.
COMPOUNDS = (ROOT / "data/compounds.txt").read_text(encoding="utf-8").split("\n")
COMPOUND = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(word) for word in sorted(COMPOUNDS, key=len, reverse=True) if word)
                      + r")(?!\w)", re.IGNORECASE)
GLUE = "\x00"


def font_widths(member):
    """Return {character: advance} of the CKingMsg font in a font member (Yaz0 with a SARC) of the pack."""
    font = Font(sarc_files(yaz0_decompress(member))["CKingMsg.bffnt"])
    return {character: font.widths[glyph][2] for character, glyph in font.characters.items()}


def with_units(widths, data_dir):
    """Return widths with the room for the units, which is larger where a translated unit is wider than English.

    The keys of the units are their names, such as "Rupee", and "Selector".
    """
    path = data_dir / "translation/unitString_msbt.json"
    result = widths | UNITS | {"Selector": SELECTOR_WIDTH}
    for message_id, text in (json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}).items():
        _, name, number = message_id.split("_")
        # The forms 02 are the templates of the selectors.
        unit = "Selector" if number == "02" else {"Necklace": "Spoil", "Feather": "Spoil", "Crest": "Spoil",
                                                   "Chuchu": "Spoil"}.get(name, name)
        if unit in result:
            result[unit] = max(result[unit], measure(text, widths)[0])
    return result


def measure(line, widths, size=100):
    """Return (width of a line, text size in percent at its end). size is the text size at its start."""
    total, end = 0, 0

    def add(text):
        # A letter that the font lacks counts like "W"; validate.py reports it.
        return sum(widths.get(character, NAME_WIDTH // 8) for character in text) * size / 100

    for token in TOKEN.finditer(line):
        total += add(line[end:token.start()])
        end = token.end()
        group, kind, params, _, _, unit = token.groups()
        if unit:
            total += add(chr(int(unit, 16)))
        elif (group, kind) == ("0", "2"):
            size = int(params, 16)
        elif group == "2":
            if kind == "0":
                reserve = NAME_WIDTH
            elif kind in NAMED_VALUES:
                reserve = VALUE_WIDTH
            elif kind in SELECTORS:
                reserve = widths.get("Selector", SELECTOR_WIDTH)
            else:
                unit_name = VALUE_UNITS.get(kind)
                reserve = NUMBER_WIDTH + (widths.get(unit_name, UNITS[unit_name]) if unit_name else 0)
            total += reserve * size / 100
        elif group == "3":
            total += ICON_WIDTH * size / 100
    total += add(line[end:])
    return total, size


def wrap(line, widths, limit, size=100):
    """Break a line at spaces so that every part fits. Return (lines, text size at the end).

    Tokens stay with their word. A word that is wider than the limit gets a line of its own.
    """
    lines, current = [], None
    line = COMPOUND.sub(lambda match: match.group().replace(" ", GLUE), line)
    for word in (part.replace(GLUE, " ") for part in line.split(" ")):
        joined = word if current is None else f"{current} {word}"
        # Never break before spaces or tokens alone, and never leave a line without anything to see.
        if (current is not None and measure(word, widths)[0] and measure(current, widths, size)[0]
                and measure(joined, widths, size)[0] > limit):
            lines.append(current.rstrip(" "))
            size = measure(current, widths, size)[1]
            current = word
        else:
            current = joined
    return lines + [current.rstrip(" ")], measure(current, widths, size)[1]


def check_widths(text, style, widths, where, warnings):
    limit, size = LIMITS.get(style), 100
    if not limit:
        return
    for number, line in enumerate(text.split("\n"), 1):
        # The choices end a message.
        if CHOICE.search(line):
            limit = min(limit, CHOICE_LIMIT)
        width, size = measure(line, widths, size)
        if width > limit:
            warnings.append(f"{where}: line {number} is too wide ({width:.0f} of {limit})")


def check_boxes(source, text, where, warnings):
    boxes = source.count("\n") // BOX_LINES + 1
    if text.count("\n") + 1 > boxes * BOX_LINES:
        warnings.append(f"{where}: more lines than the source's {boxes} text box(es)")
