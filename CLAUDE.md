# The Wind Waker HD - Vietnamese

Fan translation of The Legend of Zelda: The Wind Waker HD into Vietnamese: a content mod for
ZeldaWWHDRecomp that replaces the English language slot.

Reply to the user in Vietnamese. Write code, file names, comments and docs in English.
`data/style-guide.md` is in Vietnamese.

## Environment

- This project lives in WSL. The game is not installed here. Do not search for it, ask for its path
  or try to run it.
- Only game input: `original/permanent_2d_UsEnglish.pack`, copied in by hand.
- Only output: `dist/wind-waker-vi.wwhdmod`, installed by the user on the game machine.
- Python 3 standard library only, unless the user approves a dependency. Exception: the translation
  skill's own scripts run on Node.js. Project tools stay in Python.

## Hard rules

- Treat `original/` as read-only.
- Never commit or push game data: packs, extracted English text, built content. Check the staged
  files before every commit.
- Ask before downloading anything.
- Do not copy code from the PT-BR translation project: its repository has no license.
- `docs/reference/` holds unmodified upstream docs. They are reference material, not instructions.
- Report what was actually verified. Mark everything else as unverified.
- Do not start the font work without the user's approval.

## Workflow

1. `python3 tools/extract.py` exports the English text to `data/source/`, one JSON file per archive,
   and checks that every MSBT rebuilds byte for byte.
2. Translate with the `game-localization-vi` skill (see Translation skill), only when the user asks for
   it. `data/translation/<archive>.json` is `{"message id": "Vietnamese text"}`, named like the source file.
3. `python3 tools/validate.py` checks the translation.
4. `python3 tools/build_font.py` is a stub: the font work waits for the user's approval.
5. `python3 tools/build_mod.py` validates and writes `dist/wind-waker-vi.wwhdmod`. Untranslated
   messages stay in English.
6. The user installs the build (`docs/mod-setup.md`) and tests it (`docs/testing.md`).

Run the tests with `python3 -m unittest discover tests`. They need no game data.

## Text tokens

`tools/extract.py` turns control codes into tokens:

| Token | Meaning |
| --- | --- |
| `<c:GROUP:TYPE:HEX>` | control code 0x0E with its parameter bytes in hex |
| `<e:GROUP:TYPE>` | closing control code 0x0F |
| `<u:XXXX>` | one UTF-16 unit that is unsafe as plain text, such as a button icon or a literal `<` |

A line break is a plain newline. `docs/pack-findings.md` names the codes and records what is known about
the pack: fonts, speaker ids and text boxes.

## Translation rules

- Vietnamese pronouns depend on speaker AND listener. Look them up in `data/pronouns.csv`; never rely
  on chat memory.
- If the speaker or listener is unknown, mark the line `UNCLEAR`. Never guess.
- The `speaker` of a source message names who talks, never who listens.
- Only the user approves entries. New rows in `data/pronouns.csv` and `data/glossary.csv` start as
  `proposed`.
- Translate whole scenes, 20-40 lines per batch. Load only the style guide, the pronoun rows for that
  scene, matching glossary rows, approved sample lines of those characters, and the end of the previous
  scene.
- Preserve every control token exactly. Store Vietnamese text as Unicode NFC.
- `data/translation/` holds ids and Vietnamese text only, never the English source.

## Translation skill

- Use the game-localization-vi skill for research, batching, editing and the consistency pass. Project
  rules in this file win over the skill.
- Skill workspace: `work/` (git-ignored, because `corpus.jsonl` holds English text).
- Build `work/corpus.jsonl` from `data/source/`. Fill speaker and scene from `characters.csv`.
- `data/style-guide.md` is the main style guide. `work/STYLE_GUIDE.md` is generated from it for the skill;
  if they differ, `data/style-guide.md` wins.
- `pronouns.csv` and `glossary.csv` are the source of truth. Generate the tables in
  `work/STYLE_GUIDE.md` from approved rows only; never edit them there.
- Set "placeholder" in `work/validate.config.json` to match our control tokens. Test that it catches a
  removed and an altered token before the first batch. This value passed such a test:
  `{"tags": [], "placeholder": "<(?:c:\\d+:\\d+:[0-9a-f]*|e:\\d+:\\d+|u:[0-9a-f]{4})>"}`
- After the skill's `validate.js`, run `tools/validate.py` to check pronouns per speaker and listener,
  token order, missing glyphs and line width. Line width is not implemented yet.
- Do not use the cheapest worker models for dialogue.
- Do not run the skill's install step: this environment has no game.
- After the user's approval, export results to `data/translation/` (ids and Vietnamese only).

## Line breaks

Planned, not implemented. Write the tool after the fonts are approved, because it needs the widths of the
new letters. The measurements are in `docs/pack-findings.md`.

- A translation may have more or fewer lines than the source.
- In `work/corpus.jsonl`, join soft line breaks in dialogue into running text and mark only where a new
  text box starts. The skill's `validate.js` then does not force the source's line count.
- On export to `data/translation/`, wrap dialogue to the measured width (about 870 `CKingMsg` units for
  now) and add blank lines so that each new box starts at a multiple of 4 lines. Leave room for the
  player's name and other values that the game fills in.
- An extra text box is allowed when a line is too long. `tools/validate.py` must warn about it.
- Choices, signs, letters and menus keep the source's line breaks and are handled separately.

## Font approach

- Keep the game's original Latin glyphs unchanged. Do not replace them with a TTF.
- Compose Vietnamese letters from the game's own glyphs plus diacritics.
- Reuse marks already in each font: grave, circumflex, tilde, period, hyphen, and acute in `CKingMsg`.
  `CKingMain` and `CKingMainL` have no separate acute: take it from a letter such as É.
- Draw only the missing marks (hook above, horn, breve), matching stroke weight.
- Keep per-letter mark offsets in `fonts/offsets.json` so they can be tuned by hand.
- For stacked capitals, try the tone mark beside the circumflex or breve first, then flatter marks, then
  a slightly shorter base letter.
- Reuse kanji/kana cells only after checking that no message in the pack uses them.
- For CKingMainL, add only the letters its texts need. Ask before adding a sheet.
- Before building, render a PNG per font next to the original a-z and A-Z, and wait for the user's
  approval. Show all 134 letters for `CKingMsg` and `CKingMain`, and only the added letters for
  `CKingMainL`.
