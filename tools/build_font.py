"""Add the Vietnamese letters to the game's bitmap fonts. NOT IMPLEMENTED: needs the user's approval.

Inputs:
  original/permanent_2d_UsEnglish.pack  the CKing* fonts (BFFNT with GX2-tiled sheets), read-only
  fonts/                                a font with Vietnamese letters, under a license that allows this use

Outputs:
  changed font archives for build_mod.py, under mod/wind-waker-vi/content/ (ignored by git)

Checks:
  - all 134 accented Vietnamese letters (upper and lower case) map to a glyph in each changed font
  - every character the original text uses still maps to its original glyph
  - sheet size, sheet count and texture format stay as they were, unless the user approved a change
  - no glyph is clipped by its cell, and widths are set for every new glyph
  - decoding and re-encoding an unchanged sheet gives the original bytes
"""

import sys

if __name__ == "__main__":
    sys.exit("build_font.py is not implemented yet")
