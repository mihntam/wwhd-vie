"""Tests for tools/bffnt.py with a small synthetic font."""

import random
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_font  # noqa: E402
from bffnt import Font, characters  # noqa: E402
from extract import FormatError  # noqa: E402

SHEET_SIZE = 128 * 64 // 2
WHITE = bytes([255, 255]) + bytes(6)


def make_font(sheets, texture_format=12):
    """A font of 128x64 sheets with 8x4 cells of 14x14 pixels. It maps A-C to glyphs 0-2 and ế to 33."""
    def section(magic, body):
        body += bytes(-len(body) % 4)
        return magic + struct.pack(">I", 8 + len(body)) + body
    data = b"FFNT\xfe\xff" + struct.pack(">H12x", 20) + section(b"FINF", bytes(24))
    start = len(data) + 32
    data += section(b"TGLP", struct.pack(">4BI6HI", 14, 14, len(sheets), 14, SHEET_SIZE, 11, texture_format,
                                         8, 4, 128, 64, start) + b"".join(sheets))
    widths = struct.pack(">2HI", 0, 33, 0) + b"".join(struct.pack(">b2B", -1, 12, i) for i in range(34))
    data += section(b"CWDH", widths)
    data += section(b"CMAP", struct.pack(">4HI2H", 65, 67, 0, 0, 0, 0, 0))
    data += section(b"CMAP", struct.pack(">4HI5H", 0, 0xFFFF, 2, 0, 0, 2, 0x1EBF, 33, 0x1EC7, 0xFFFF))
    return data


def sheet_with(block, address):
    return bytes(address) + block + bytes(SHEET_SIZE - address - 8)


class FontTest(unittest.TestCase):
    def test_unchanged_font_gives_the_same_bytes(self):
        data = make_font([random.Random(seed).randbytes(SHEET_SIZE) for seed in range(3)])
        self.assertEqual(Font(data).to_bytes(), data)

    def test_sheets_are_untiled_and_upright(self):
        # Worked out by hand from the tile layout, which the real fonts confirm by being readable:
        # (sheet, address of the block, left and top of its 4x4 pixels in the upright image).
        cases = [(0, 0x000, 0, 60), (0, 0x008, 4, 60), (0, 0x010, 0, 56), (0, 0x300, 32, 60),
                 (0, 0x100, 0, 28), (0, 0x800, 0, 44), (1, 0x200, 0, 60), (2, 0x400, 0, 60)]
        for sheet, address, left, top in cases:
            sheets = [bytes(SHEET_SIZE)] * 3
            sheets[sheet] = sheet_with(WHITE, address)
            image = Font(make_font(sheets)).sheets[sheet]
            found = {(i % 128, i // 128) for i, value in enumerate(image) if value}
            with self.subTest(sheet=sheet, address=hex(address)):
                self.assertEqual(found, {(left + x, top + y) for x in range(4) for y in range(4)})

    def test_block_values(self):
        # Pixel indices 0-7 in both halves of the block. Its first row is the lowest one of the image.
        indices = sum(i % 8 << 3 * i for i in range(16)).to_bytes(6, "little")
        for ends, levels in (((70, 0), [70, 0, 60, 50, 40, 30, 20, 10]), ((0, 50), [0, 50, 10, 20, 30, 40, 0, 255])):
            font = Font(make_font([sheet_with(bytes(ends) + indices, 0)]))
            rows = [list(font.sheets[0][128 * y:128 * y + 4]) for y in (63, 62, 61, 60)]
            self.assertEqual(sum(rows, []), levels * 2)

    def test_characters_and_widths(self):
        font = Font(make_font([bytes(SHEET_SIZE)] * 2))
        self.assertEqual(font.characters, {"A": 0, "B": 1, "C": 2, "ế": 33})
        self.assertEqual(font.widths[33], (-1, 12, 33))
        self.assertEqual((len(font.widths), font.cell_count), (34, 64))

    def test_cells_start_at_the_top_left(self):
        # The white block covers x 32-35 and y 28-31. Cells repeat every 15 pixels after a 1 pixel gap, so
        # column 2 starts at x 31, row 1 ends at y 29 and row 2 starts at y 31.
        font = Font(make_font([sheet_with(WHITE, 0x200)]))
        found = {(i, x, y) for i in range(font.cell_count)
                 for y, row in enumerate(font.glyph(i)) for x, value in enumerate(row) if value}
        self.assertEqual(found, {(10, x, y) for x in range(1, 5) for y in (12, 13)}
                         | {(18, x, 0) for x in range(1, 5)})

    def test_character_table_with_gaps(self):
        table = struct.pack(">4sI4HI3H2x", b"CMAP", 28, 97, 99, 1, 0, 0, 5, 0xFFFF, 7)
        self.assertEqual(characters(b"FFNT\xfe\xff" + struct.pack(">H12x", 20) + table), {"a": 5, "c": 7})

    def test_drawing_changes_only_that_glyph(self):
        font = Font(make_font([random.Random(1).randbytes(SHEET_SIZE), bytes(SHEET_SIZE)]))
        before = [font.glyph(i) for i in range(font.cell_count)]
        drawn = [bytes(255 if (x - 7) ** 2 + (y - 7) ** 2 < 25 else 0 for x in range(14)) for y in range(14)]
        for x, y in ((3, 7), (11, 7)):
            drawn[y] = drawn[y][:x] + b"\x80" + drawn[y][x + 1:]
        font.draw(42, drawn)
        again = Font(font.to_bytes())
        self.assertEqual([again.glyph(i) for i in range(32)], before[:32])
        for i in range(32, 64):
            wanted = drawn if i == 42 else [bytes(14)] * 14
            worst = max(abs(a - b) for r, s in zip(again.glyph(i), wanted) for a, b in zip(r, s))
            self.assertLessEqual(worst, 1, i)

    def test_wrong_input_is_refused(self):
        sheet = bytes(SHEET_SIZE)
        for data in (b"", b"FFNT\xff\xfe" + bytes(40), make_font([sheet], texture_format=14), make_font([sheet])[:200]):
            with self.assertRaises(FormatError):
                Font(data)
        font = Font(make_font([sheet]))
        with self.assertRaises(ValueError):
            font.draw(0, [bytes(15)] * 14)

    def test_drawing_keeps_the_neighbours_exact(self):
        # Cells of 14x14 pixels share 4x4 blocks, and random blocks have no easy encoding.
        font = Font(make_font([random.Random(1).randbytes(SHEET_SIZE)]))
        before = [font.glyph(i) for i in range(font.cell_count)]
        font.draw(10, [bytes(range(0, 252, 18))] * 14)
        again = Font(font.to_bytes())
        self.assertEqual([i for i in range(font.cell_count) if again.glyph(i) != before[i]], [10])

    def test_text_uses_bearings_and_advances(self):
        font = Font(make_font([bytes(SHEET_SIZE)]))
        font.characters = {"A": 5, "B": 20}
        font.draw(5, [b"\xff" + bytes(13)] * 14)
        font.draw(20, [b"\x40" + bytes(13)] * 14)
        # Glyph 5 has the left bearing -1 and the advance 5. With a margin of 8 pixels, the letters of "AB"
        # start at x 7 and 12.
        width, height, pixels = build_font.text_image(font, ["AB"])
        self.assertEqual(len(pixels), width * height)
        self.assertEqual({x: v for x, v in enumerate(pixels[8 * width:9 * width]) if v}, {7: 255, 12: 64})


if __name__ == "__main__":
    unittest.main()
