"""Add the Vietnamese letters to the game's bitmap fonts. NOT IMPLEMENTED: needs the user's approval.

Follow "Font approach" in CLAUDE.md: new letters are composed from each font's own glyphs and marks.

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

import sys

if __name__ == "__main__":
    sys.exit("build_font.py is not implemented yet")
