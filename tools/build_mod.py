"""Build the installable mod. NOT IMPLEMENTED.

Inputs:
  original/permanent_2d_UsEnglish.pack  read-only
  data/source/*.json, data/translation/*.json
  font archives from build_font.py
  mod/wind-waker-vi/manifest.json

Outputs:
  mod/wind-waker-vi/content/Common/Pack/permanent_2d_UsEnglish.pack
  dist/wind-waker-vi.wwhdmod  a ZIP of the contents of mod/wind-waker-vi/

Checks:
  - validate.py reports no errors
  - the original pack has the recorded SHA-256
  - message labels, attributes, styles and order match the original; only translated text differs
  - the built pack parses again, and every translated message reads back as written
  - manifest.json is at the root of the ZIP, the ZIP holds no unexpected file, and sizes are in the limits
"""

import sys

if __name__ == "__main__":
    sys.exit("build_mod.py is not implemented yet")
