"""Check that the game's Latin fonts can be rewritten, and render them for a look.

Usage: python3 tools/build_font.py

Reads the three Latin fonts from original/permanent_2d_UsEnglish.pack, checks that each one comes back byte
for byte and that its free cells are blank, and writes dist/preview/<font>.png with A-Z and a-z.

NOT IMPLEMENTED: the Vietnamese letters. What follows is the plan for them. Follow "Font approach" in
CLAUDE.md: new letters are composed from each font's own glyphs and marks.

Inputs:
  original/permanent_2d_UsEnglish.pack  the CKing* fonts (BFFNT with GX2-tiled sheets), read-only
  fonts/offsets.json                    mark offsets per letter, tuned by hand
  data/source/*.json                    to see which kanji and kana no message uses

Outputs:
  a PNG per font with its new letters next to the original a-z and A-Z, for the user's approval
  (all 134 letters for CKingMsg and CKingMain, only the added ones for CKingMainL)
  dist/fonts/<name>_bffnt.szs           after approval: changed font archives for build_mod.py

Checks:
  - all 134 accented Vietnamese letters map to a glyph (CKingMainL: only the letters its texts need)
  - every original Latin glyph, and every character that a message uses, is unchanged
  - sheet size, sheet count and texture format stay as they were
  - no glyph is clipped by its cell, and widths are set for every new glyph
  - decoding and re-encoding an unchanged sheet gives the original bytes
"""

import struct
import sys
import zlib

from bffnt import Font
from extract import ROOT, FormatError, sarc_files, yaz0_decompress

FONTS = ("CKingMsg", "CKingMain", "CKingMainL")
PREVIEW = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"]
MARGIN = 8


def text_image(font, lines):
    """Return (width, height, 8-bit pixels) of the lines, spaced by the font's width table."""
    placed = []
    width = 0
    for row, line in enumerate(lines):
        pen = MARGIN
        for character in line:
            index = font.characters[character]
            left, _, advance = font.widths[index]
            placed.append((pen + left, MARGIN + row * (font.cell_height + MARGIN), index))
            pen += advance
        width = max(width, pen + font.cell_width)
    height = MARGIN + len(lines) * (font.cell_height + MARGIN)
    pixels = bytearray(width * height)
    for left, top, index in placed:
        for y, row in enumerate(font.glyph(index), top):
            for x, value in enumerate(row, left):
                # Outlines of neighbouring letters overlap.
                pixels[y * width + x] = max(pixels[y * width + x], value)
    return width, height, bytes(pixels)


def png(width, height, pixels):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\0" + pixels[y * width:(y + 1) * width] for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def main():
    path = ROOT / "original/permanent_2d_UsEnglish.pack"
    if not path.is_file():
        sys.exit(f"Pack not found: {path}")
    out = ROOT / "dist/preview"
    out.mkdir(parents=True, exist_ok=True)
    failed = False
    try:
        pack = sarc_files(path.read_bytes())
        for name in FONTS:
            data = sarc_files(yaz0_decompress(pack[f"{name}_bffnt.szs"]))[f"{name}.bffnt"]
            font = Font(data)
            same = font.to_bytes() == data
            free = range(len(font.widths), font.cell_count)
            inked = [i for i in free if any(map(any, font.glyph(i)))]
            failed |= not same or bool(inked)
            (out / f"{name}.png").write_bytes(png(*text_image(font, PREVIEW)))
            print(f"{name}: {'same bytes' if same else 'DIFFERS'} after rewriting, "
                  f"{len(free)} free cells, {len(inked)} of them not blank")
    except (FormatError, KeyError, struct.error) as error:
        sys.exit(f"Error: cannot read the fonts of the pack: {error!r}")
    print(f"Previews: {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
