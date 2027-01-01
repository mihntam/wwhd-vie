---
name: game-localization-vi
description: The translation workflow of this project (The Wind Waker HD into Vietnamese) - run a wave of batches with haiku translators and reviewers, correct reviewed lines, rebuild work/, or do the consistency pass. Use when the user asks to translate or continue a wave ("dịch tiếp", "dịch wave 34", "sửa bản dịch").
---

# Run a translation wave

For the lead. The rules in `CLAUDE.md` win over this file. Translators and reviewers do not load this skill: their prompt
names their task file.

Files in `.claude/skills/game-localization-vi/`:

- `assets/AGENT_TASK.md`: the task of the translator
- `assets/REVIEW_TASK.md`: the task of the reviewer
- `assets/LAYOUT_TASK.md`: extra rules for the layout batches `l...`
- `scripts/`: `validate.js`, `missing.js`, `show.js` and `validate.config.json`, which run as copies in `work/`

## Wave

1. Read the ticket, the end of `work/wave-notes.md` and `python3 tools/batches.py status`. Create the branch
   `wave/NN-name` from `dev`.
2. Start one translator (`haiku`) for all batches of the wave, up to about 300 messages. The prompt holds: the project
   root, the path of `AGENT_TASK.md`, the batch names, the files it may write (`work/E/<batch>.*.jsonl`) and the decisions in
   `work/wave-notes.md` that touch these batches. The agent reads the rest itself.
3. Start one reviewer (`haiku`) for the same batches with `REVIEW_TASK.md`. It writes `work/R/<batch>.json`.
4. On `changes`, send the paths of the review files to the same translator, then ask the same reviewer for round 2, all
   batches together. After two rounds, park the lines that still fail.
5. Run `python3 tools/batches.py export`, `python3 tools/validate.py` and the unit tests. Pass errors to the translator.
6. Add decisions and open questions to `work/wave-notes.md`. Follow the Git section of `CLAUDE.md` for the pull request
   and the merge, then report about 10 sample lines and the open questions.

After an interruption, `(cd work && node missing.js <batch>)` lists the ids without a translation. Ask only for those, in a new
`work/E/<batch>.part<N>.jsonl`.

## Consistency pass (ticket 19)

Work on `data/source/` and `data/translation/`. Compare the translations of identical source messages, and look up each
glossary term and pronoun pair across all archives. Correct a line in `work/E/<batch>.partz_fix.jsonl`, never in
`data/translation/`, because the next export overwrites it. Keep a scripted replacement narrow, with a condition on the
source text. Changed lines need a new review.

## Rebuild work/

`work/` is git-ignored, because it holds English text. To set it up again:

1. Copy `scripts/*` of this skill into `work/`.
2. Run `python3 tools/extract.py` if `data/source/` is missing, then `python3 tools/batches.py make`.
3. Test that `validate.js` catches a removed and an altered token.

The translations and reviews in `work/E/` and `work/R/` cannot be rebuilt. Without them, `export` leaves the finished lines in
`data/translation/` as they are, and `status` shows their batches as not translated: do not translate those again.
