"""Check the translation before a build. NOT IMPLEMENTED.

Inputs:
  data/source/*.json       written by extract.py
  data/translation/*.json  proposed format: one file per archive, {"message id": "Vietnamese text"}
  data/characters.csv, data/pronouns.csv, data/glossary.csv
  the character maps of the built fonts

Outputs:
  a list of errors and warnings with archive and message id; exit code 1 if there is any error

Checks:
  - every message id exists in the source, and no id appears twice
  - each message has exactly the source's control tokens, and every token is well-formed
  - text is Unicode NFC, and every character exists in the font that shows it
  - no line is marked UNCLEAR, and no translation is identical to its English source (warning)
  - pronoun and glossary rows in use are approved, and no forbidden word appears
  - line count and line width fit the message box (limits must be measured first)
  - CSV files have the expected headers
"""

import sys

if __name__ == "__main__":
    sys.exit("validate.py is not implemented yet")
