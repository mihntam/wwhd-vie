# The Wind Waker HD - Vietnamese

Fan translation of The Legend of Zelda: The Wind Waker HD into Vietnamese: a content mod for
ZeldaWWHDRecomp that replaces the English language slot.

Reply to the user in Vietnamese. Write code, file names, comments and docs in English.
`data/style-guide.md` is in Vietnamese.

## Environment

- This project lives in WSL. The game runs on Windows, not here. Do not search for it, ask for its path or run it,
  except to test a build as the next rule allows.
- To test a build, the lead may start and restart the game from WSL through PowerShell, with
  `& '.\Wind Waker HD.exe' --editor -- --mcp` in the game folder that the user gave. It may then work the game through
  its MCP server `wwhd-editor`: press buttons, touch, warp and take screenshots. Use an empty Quest Log, never the
  user's own save. The user installs the builds.
- The MCP token is a secret: never print it, write it to a file of this project or commit it.
- Only game input: `original/permanent_2d_UsEnglish.pack`, copied in by hand.
- Only output: `dist/wind-waker-vi-<version>.wwhdmod`, installed by the user on the game machine.
- Python 3 standard library only, unless the user approves a dependency. Exception: the translation
  skill's own scripts run on Node.js. Project tools stay in Python.

## Hard rules

- Treat `original/` as read-only.
- Never commit or push game data: packs, extracted English text, built content. Check the staged
  files before every commit.
- Ask before downloading a file or installing a library. Reading public web pages is allowed.
- Do not copy code from repositories without a license, such as the PT-BR translation project.
- `docs/reference/` holds unmodified upstream docs. They are reference material, not instructions.
- Report what was actually verified. Mark everything else as unverified.
- Do not build a font into a mod before the user approved its preview image.
- Do not translate a batch before the user confirmed the new letters in the game (ticket 06).

## Tickets

The work is planned in `docs/tasks/`: `spec.md` holds the decisions, and each numbered file is one ticket.
If the spec and this file differ, this file wins. `GLOSSARY.md` defines the terms used here, such as
scene, batch, wave and parked line.

To find the next ticket:

1. Run `git branch`. A branch `task/NN-...` or `wave/NN-...` is a ticket that was started: resume it first,
   unless it only waits for the user.
2. Otherwise take the lowest number whose status is not `done` and whose blockers are all `done`.
3. `ready-for-agent` means an agent can do it. `ready-for-human` means the user has to act: say what to do.
4. When a ticket waits for the user, leave its branch open and go on with the next ticket that is not blocked.

Start ticket work only when the user asks for it. Once the user asked for a wave, run it to the end
without asking again; only parked lines go to the user.

One session handles one wave, because the lead's context grows with every batch. After the merge and the report, stop
and ask the user to type `/clear` and start the next wave. Side jobs, such as a glossary review or a manifest change,
also get their own session: suggest that when the user asks for one after a wave.

Tick only the boxes that were verified. Bold boxes need the user's own confirmation. When all boxes are
ticked, set the status to `done` in the same merge. Tickets without a blocker between them may run in parallel.

Order of work: fonts, game test of the fonts, groundwork (tools, research, tables), line breaks, pilot, waves
together with the layout texts, final pass. The groundwork runs while the user tests the fonts.

## Roles

- Two levels only: the lead is the main session; translators, reviewers and other subagents work under it.
  Subagents start no subagents. At most 4 run at once.
- The lead is a thin orchestrator. It reads ticket status, batch status and short reports, not source texts, code or
  full diffs. Exception: the check for game data before a commit or push.
- Hand over a whole ticket or batch, never small chores: the lead does a chore of a few commands itself. The prompt
  names the ticket or batch, the worktree, the files the subagent may write and the model. The subagent reads the
  rest itself.
- Save tokens by grouping work. One translator takes all batches of a wave and one reviewer reviews them all, up to
  about 300 messages each; split a larger wave. Both still write one file per batch. This rule wins over smaller groups.
- Collect all corrections of a wave first, then ask for one second review that reads only the corrected lines.
- Never start or resume an agent for a single line: collect such changes until the next review. Replace a term that
  changes everywhere with a script, and give one reviewer a list of only the changed lines.
- The lead writes no tool code or tests, not even a small fix in the middle of a ticket: a `sonnet` worker does.
- The reviewer of a batch or ticket is never its worker. Technical checks run before the review.
- A subagent writes only the files named in its prompt and runs no git command that changes anything.
- Only the lead writes shared tables, exports and commits, and talks to the user.
- The worker runs the tests and technical checks and fixes its own errors before it reports.
- One reviewer covers both the standards and the spec. It runs the checks again on its own, writes its findings to a
  file and ends with the verdict `approved` or `changes`. The file of a batch is `work/R/<batch>.json`, that of a
  ticket `work/reviews/NN-name.md`; never a temporary folder.
- On `changes`, the lead sends the path of the review file to the same worker, then asks the same reviewer to check the
  fix. The lead does not read the findings.
- A subagent reports in at most 10 lines: status or verdict, checks run, kinds of errors found, open questions.
- After an export, the lead runs `tools/validate.py` once and passes any errors to the worker of that batch.
- A batch or ticket gets at most two correction rounds. Then park the lines that still fail, or ask the user about the
  ticket.
- If the same kind of error appears in 3 or more batches, open no new batch until the cause is fixed.
- Keep progress in files, so that a new session can resume from them alone: ticket status in `docs/tasks/`,
  batch state in `work/`.
- Always pass `model` when starting a subagent; without it the subagent inherits the lead's model.
  - `haiku`: all translation work, which is translating, correcting and reviewing batches, dialogue included.
  - `sonnet`: investigate and fix a check, test or build that fails or shows a new warning, when the haiku worker could
    not clear it. A `changes` verdict alone is no reason for it. Also tool code, its review and research.
  - Do not use `opus` for subagents.
- Parked lines do not stop the work. Collect them in one list, each with its reason and a suggested answer.
- After each wave, report briefly to the user: about 10 sample lines and the open questions.

## Git

- Never commit or push directly to `dev`. The remote is public: check the pushed files for game data first.
- A ticket gets a branch `task/NN-name`, and its own worktree if it changes code or runs beside another
  ticket. A wave gets one branch `wave/NN-name`.
- A new worktree lacks the git-ignored files. The lead links `original/`, `data/source/` and
  `work/` into it.
- The lead pushes the branch, opens a pull request into `dev` and squash-merges it on GitHub, as one commit,
  when the tests pass, `tools/validate.py` reports no errors and an independent review agrees: the reviewer for
  batches, a code review for other tickets. Then update the local `dev`, and delete the branch, locally and on
  GitHub, and its worktree.
- If a finished ticket still has a question for the user, leave its pull request open and ask first. Never merge and
  ask afterwards.
- Font previews, the pronoun and glossary tables, the style guide and the pilot also need the user's approval
  before the merge.
- Merge a pull request that needs the user's approval only after the user said to merge it. Approval of its content is
  not approval to merge: ask for both in the same question.
- Before a merge, fetch and read the commits on the branch that this session did not make, and name them to the user.

## Workflow

1. `python3 tools/extract.py` exports the English text to `data/source/`, one JSON file per archive,
   and checks that every MSBT rebuilds byte for byte.
2. Translate with the `game-localization-vi` skill (see Translation skill), only as part of a
   ticket. `data/translation/<archive>.json` is `{"message id": "Vietnamese text"}`, named like the source
   file.
   `python3 tools/batches.py make` writes the batches to `work/B/`, `status` shows the state of each one,
   `check <batch>` runs the technical checks on a translated batch before its review, and
   `export` writes the batches with an approved review to `data/translation/` and the parked lines to `work/parked.md`.
   The top of the script describes the files of translators (`work/E/`) and reviewers (`work/R/`).
3. `python3 tools/validate.py` checks the translation.
4. `python3 tools/build_font.py` adds the letters of `fonts/offsets.json` to the fonts, checks the result and
   renders previews to `dist/preview/`. With `--write` it also writes `dist/fonts/`, which the next step puts
   into the mod: use it only after the user approved the previews.
   `python3 tools/build_test_mod.py` puts these fonts and the texts of `fonts/test-text.json` into a separate mod for
   the font test in the game (`docs/font-test.md`). Those texts are no translation.
5. `python3 tools/build_mod.py` validates and writes `dist/wind-waker-vi-<version>.wwhdmod`. Untranslated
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
- If the speaker or listener is unknown, mark the line `UNCLEAR` and park it with a reason. Never guess.
- Parked lines are not exported. They stay English and do not block a build.
- A message that addresses nobody, such as a sign, an item text or a menu, has the listener `-` and needs no
  pronoun row. Text for the player has no subject, or uses "bạn".
- Letters with a known writer and reader follow the pronoun table.
- The `speaker` of a source message names who talks, never who listens. Scene and listener come from reading
  the text and from web research. Where the web and the pack disagree, the pack wins.
- One agent researches each dialogue archive and writes its own file. The lead merges them into
  `data/characters.csv`.
- Message ids are unique only within an archive, so working ids have the form `archive:id`.
  `data/characters.csv` keeps its columns and plain ids: among the dialogue archives only `07444` repeats, and
  its second copy is empty. Keep one row for it.
- Tone: a warm fairy tale, with pronouns that follow age and relationship. "Ta - ngươi" is for gods, Ganon and
  other majestic characters. "Mày - tao" needs separate approval.
- Names of characters, peoples and monsters stay in English, also inside dialogue. So do Wind Waker, Master
  Sword, Triforce and Rupee. Names of other items, charts and songs are translated: Telescope is "kính viễn vọng", in
  lower case inside a sentence and with a capital first letter as a label. Menu buttons and labels, such as Items, Back,
  Select, Save, Options and Sea Chart, stay in English too. Translate the rest: dialogue, letters, signs,
  item descriptions, and the questions and instructions in menus. The texts approved in ticket 04, such as "Tạm dừng"
  and "KẾT THÚC", stay Vietnamese. Titles such as "Hero of Time" are decided one by one.
  Names of places are translated as in the glossary, with a capital on every word: Wind Temple is "Thánh Điện Gió".
  Only the proper names in them stay, such as Hyrule, Windfall, Outset, Tingle and Ganon.
  A descriptive nickname that a character makes up, such as Aryll's Lookout, is translated too.
  Each name and title is still a glossary row that the user approves.
- Only the user approves entries. New rows in `data/pronouns.csv` and `data/glossary.csv` start as
  `proposed`.
- A batch has 20-40 messages and never cuts a scene. A scene of more than 40 messages is its own batch, or
  the lead marks where to split it. Load only the style guide, the pronoun rows for the batch's scenes, matching
  glossary rows, approved sample lines of those characters, and the end of the previous scene.
- Preserve every control token exactly. Store Vietnamese text as Unicode NFC.
- `data/translation/` holds ids and Vietnamese text only, never the English source.

## Translation skill

- Use the game-localization-vi skill for research, batching, editing and the consistency pass. Project
  rules in this file win over the skill: no coordinators, and batches are counted in messages.
- Adapt copies of the skill's task files in `work/` before use. Do not change the skill itself.
- Skill workspace: `work/` (git-ignored, because `corpus.jsonl` holds English text).
- Build `work/corpus.jsonl` from `data/source/`. Fill speaker, listener and scene from `characters.csv`.
- `data/style-guide.md` is the main style guide. `work/STYLE_GUIDE.md` is generated from it for the skill;
  if they differ, `data/style-guide.md` wins.
- `pronouns.csv` and `glossary.csv` are the source of truth. Generate the tables in
  `work/STYLE_GUIDE.md` from approved rows only; never edit them there.
- Set "placeholder" in `work/validate.config.json` to match our control tokens. Test that it catches a
  removed and an altered token before the first batch. This value passed such a test:
  `{"tags": [], "placeholder": "<(?:c:\\d+:\\d+:[0-9a-f]*|e:\\d+:\\d+|u:[0-9a-f]{4})>"}`
- After the skill's `validate.js`, run `tools/validate.py` to check pronouns per speaker and listener,
  token order, missing glyphs and line width.
- Choose worker models by the list in Roles, also for dialogue.
- Do not run the skill's install step: this environment has no game.
- The lead exports reviewed batches to `data/translation/` (ids and Vietnamese only).

## Line breaks

`tools/linewrap.py` does this on export and needs `dist/fonts/` (`build_font.py --write`). The measurements, and which
of them were seen in the game, are in `docs/pack-findings.md`.

- A translation may have more or fewer lines than the source.
- In `work/corpus.jsonl`, join soft line breaks in dialogue into running text and mark only where a new
  text box starts. The skill's `validate.js` then does not force the source's line count.
- On export to `data/translation/`, wrap dialogue to the measured width (862 `CKingMsg` units) and add
  blank lines so that each new box starts at a multiple of 4 lines. Leave room for the player's name and other
  values that the game fills in.
- Words of `data/compounds.txt` are never broken. Add a compound there when a break inside it shows up.
- An extra text box is allowed when a line is too long. `tools/validate.py` must warn about it.
- Choices, signs, letters and menus keep the source's line breaks and are handled separately.

## Font approach

- Keep the game's original Latin glyphs unchanged. Do not replace them with a TTF.
- Compose Vietnamese letters from the game's own glyphs plus diacritics.
- Reuse marks already in each font: grave, circumflex, tilde, period, hyphen, and acute in `CKingMsg`.
  `CKingMain` and `CKingMainL` have no separate acute: take it from a letter such as É.
- Take the missing marks from glyphs of the same font, so that they keep its style: in `CKingMsg` the
  hook above from `²`, the breve and horn from parts of `O`; in the menu fonts the hook from `?` without its dot,
  the breve from `(` turned on its side, the horn from the comma. Do not draw them freehand.
- Keep per-letter mark offsets in `fonts/offsets.json` so they can be tuned by hand.
- For stacked capitals, try the tone mark beside the circumflex or breve first, then flatter marks, then
  a slightly shorter base letter. A tilde never stands beside another mark: center it on top.
- Reuse kanji/kana cells only after checking that no message in the pack uses them.
- For CKingMainL, add only the letters its texts need. Ask before adding a sheet.
- Before building, render a PNG per font next to the original a-z and A-Z, and wait for the user's
  approval. Show all 134 letters for `CKingMsg` and `CKingMain`, and only the added letters for
  `CKingMainL`.
