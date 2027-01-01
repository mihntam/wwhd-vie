"""Tests for tools/build_font.py and tools/glyphs.py with a small synthetic font."""

import json
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import bflyt  # noqa: E402
import build_font  # noqa: E402
from bffnt import Font  # noqa: E402
from extract import FormatError  # noqa: E402
from test_bffnt import SHEET_SIZE, make_font  # noqa: E402

BAR = [bytes(14)] * 6 + [bytes(4) + b"\xff" * 4 + bytes(6)] * 6 + [bytes(14)] * 2
DOT = [bytes(14)] * 2 + [bytes(2) + b"\xff" * 2 + bytes(10)] * 2 + [bytes(14)] * 10
RECIPE = {"outline": 1, "marks": {"dot": {"from": "B"}},
          "letters": {"ạ": {"base": "A", "marks": [["dot", 5, 2]], "advance": 3}}}


def font_data(cells=34):
    """A font with the letter A, a dot B, and the kanji 一 and 丁, with this many of its 64 cells in use."""
    font = Font(make_font([bytes(SHEET_SIZE)] * 2))
    font.widths = [(-1, 12, 10)] * cells
    font.characters = {"A": 0, "B": 1, "C": 2, "一": 3, "丁": 4}
    font.draw(0, BAR)
    font.draw(1, DOT)
    font.draw(3, BAR)
    font.draw(4, DOT)
    return font.to_bytes()


def build(data, recipe=RECIPE, used=()):
    font = Font(data)
    letters, replaced = build_font.add_letters(font, recipe, set(used))
    built = font.to_bytes()
    build_font.check_font(data, built, letters, replaced)
    return Font(built), replaced


class BuildFontTest(unittest.TestCase):
    def test_there_are_134_letters(self):
        letters = build_font.vietnamese_letters()
        self.assertEqual((len(letters), len(set(letters))), (134, 134))
        self.assertLessEqual(set("ăậẻễĩộởưựỵđẪỔỮĐ"), set(letters))

    def test_letter_goes_to_a_free_cell(self):
        font, replaced = build(font_data())
        self.assertEqual((font.characters["ạ"], replaced), (34, []))
        rows = font.glyph(34)
        # The outline of the bar is at its left and becomes the left edge of the cell, 3 pixels further left.
        self.assertEqual([x for x, v in enumerate(rows[9]) if v == 255], [1, 2, 3, 4])
        self.assertEqual([x for x, v in enumerate(rows[2]) if v == 255], [2, 3])
        self.assertEqual(rows[9][0], 64)
        self.assertEqual(font.widths[34], (2, 6, 13))

    def test_unused_kanji_make_room(self):
        font, replaced = build(font_data(64))
        self.assertEqual(replaced, ["丁"])
        self.assertEqual(font.characters["ạ"], 4)
        self.assertNotIn("丁", font.characters)
        self.assertIn("一", font.characters)
        self.assertEqual(build(font_data(64), used="丁")[1], ["一"])
        with self.assertRaisesRegex(ValueError, "no cell"):
            build(font_data(64), used="一丁")

    def test_unused_kana_make_room_after_kanji(self):
        font = Font(font_data(64))
        font.characters = {"A": 0, "B": 1, "C": 2, "一": 3, "ア": 4, "あ": 5}
        data = font.to_bytes()
        for used, expected in (("", "一"), ("一", "ア"), ("一ア", "あ")):
            with self.subTest(used=used):
                self.assertEqual(build(data, used=used)[1], [expected])

    def test_other_characters_are_checked(self):
        data = font_data()
        font = Font(data)
        letters, replaced = build_font.add_letters(font, RECIPE, set())
        font.draw(0, DOT)
        with self.assertRaisesRegex(FormatError, "'A' was changed"):
            build_font.check_font(data, font.to_bytes(), letters, replaced)

    def test_clipped_letter_is_refused(self):
        for x, y in ((5, 0), (5, 13), (-12, 2)):
            letters = {"ạ": {"base": "A", "marks": [["dot", x, y]]}}
            with self.subTest(x=x, y=y), self.assertRaisesRegex(ValueError, "does not fit"):
                build(font_data(), {**RECIPE, "letters": letters})

    def test_wrong_width_is_found(self):
        data = font_data()
        font = Font(data)
        letters, replaced = build_font.add_letters(font, RECIPE, set())
        font.widths[font.characters["ạ"]] = (0, 0, 0)
        with self.assertRaisesRegex(FormatError, "wrong width"):
            build_font.check_font(data, font.to_bytes(), letters, replaced)

    def test_fractional_position_is_refused(self):
        letters = {"ạ": {"base": "A", "marks": [["dot", 5.5, 2]]}}
        with self.assertRaisesRegex(ValueError, "whole pixels"):
            build(font_data(), {**RECIPE, "letters": letters})

    def test_recipes_use_known_letters_and_marks(self):
        recipes = json.loads((ROOT / "fonts/offsets.json").read_text(encoding="utf-8"))
        self.assertEqual({name: len(recipe["letters"]) for name, recipe in recipes.items()},
                         {"CKingMsg": 102, "CKingMain": 123, "CKingMainL": 15})
        for recipe in recipes.values():
            self.assertLessEqual(recipe["letters"].keys(), set(build_font.vietnamese_letters()))
            for letter in recipe["letters"].values():
                self.assertLessEqual({mark for mark, _, _ in letter["marks"]}, recipe["marks"].keys())
                self.assertTrue(all(type(at) is int for _, *place in letter["marks"] for at in place))

    def test_squeezed_base_keeps_its_bottom(self):
        letters = {"ạ": {"base": "A", "marks": [], "squeeze": 2}}
        rows = build(font_data(), {**RECIPE, "letters": letters})[0].glyph(34)
        self.assertEqual([y for y, row in enumerate(rows) if 255 in row], [8, 9, 10, 11])

    def test_cut_removes_the_top_of_the_base(self):
        letters = {"ạ": {"base": "A", "marks": [], "cut": 9}}
        rows = build(font_data(), {**RECIPE, "letters": letters})[0].glyph(34)
        self.assertEqual([y for y, row in enumerate(rows) if 255 in row], [9, 10, 11])

    def test_mark_is_turned_to_the_left(self):
        # The left edge of the glyph becomes the bottom of the mark.
        corner = [bytes(4) + b"\xff" * 2 + bytes(8)] * 4 + [bytes(4) + b"\xff" * 6 + bytes(4)] * 2 + [bytes(14)] * 8
        font = Font(font_data())
        font.draw(1, corner)
        recipe = {"outline": 1, "marks": {"turned": {"from": "B", "turn": True}},
                  "letters": {"ạ": {"base": "C", "marks": [["turned", 3, 3]]}}}
        font.draw(2, [bytes(14)] * 12 + [bytes(4) + b"\xff" * 2 + bytes(8)] + [bytes(14)])
        rows = build(font.to_bytes(), recipe)[0].glyph(34)
        self.assertEqual([row.count(255) for row in rows[3:9]], [2, 2, 2, 2, 6, 6])

    def test_layout_text(self):
        text = "日本\0".encode("utf-16-be")
        names = b"CKingMsg.bffnt\0CKingMain.bffnt\0\0"
        fonts = struct.pack(">4sI2H2I", b"fnl1", 20 + len(names), 2, 0, 8, 23) + names
        pane = bytearray(0xA0)
        pane[:8] = struct.pack(">4sI", b"txt1", 0xA0 + len(text))
        struct.pack_into(">H", pane, 0x5A, 1)
        struct.pack_into(">I", pane, 0x64, 0xA0)
        layout = b"FLYT\xfe\xff" + struct.pack(">H12x", 20) + b"lyt1" + struct.pack(">I", 8) + fonts + pane + text
        self.assertEqual(build_font.layout_text(layout, "CKingMain"), "日本\0")
        self.assertEqual(build_font.layout_text(layout, "CKingMsg"), "")

    def test_pane_fonts(self):
        header = b"FLYT\xfe\xff" + struct.pack(">H12x", 20)
        font = struct.pack(">4sI2HI", b"fnl1", 36, 1, 0, 4) + b"CKingMain.bffnt\0" + bytes(4)

        def part(name, shown):
            section = bytearray(0x60)
            section[12:12 + len(name)] = name
            section += bytes(0x28) + shown + b"\0"
            section[:8] = struct.pack(">4sI", b"prt1", len(section))
            struct.pack_into(">I", section, 0x54, 1)
            return header + section
        text = bytearray(0xA0)
        text[:16] = struct.pack(">4sI", b"txt1", 0xA0) + bytes(4) + b"T_00"
        struct.pack_into(">I", text, 0x64, 0xA0)
        layouts = {"Menu": part(b"L_A", b"Row"), "Row": part(b"L_B", b"Button"), "Button": header + font + text}
        self.assertEqual(bflyt.pane_fonts(layouts, "Menu"), {"L_A_L_B-T_00": "CKingMain"})


if __name__ == "__main__":
    unittest.main()
