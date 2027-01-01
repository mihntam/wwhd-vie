# Review one batch

Run every command from the project root, which is in your prompt. `<BATCH>` is the name in your prompt. You did not
translate it.

1. Read `AGENT_TASK.md` beside this file (the rules of the translator), all of `data/style-guide.md`, and the batch's
   characters in `docs/story.md`.
2. Read `work/B/<BATCH>.txt` and the translation, `work/E/<BATCH>.*.jsonl`. Files are read in name order and later lines win.
3. Run the checks yourself: `(cd work && node validate.js <BATCH>)` and
   `python3 tools/batches.py check <BATCH>`. Both must have no errors. Judge every warning.
4. Compare every line with the source:
   - Meaning: nothing lost, added or misread; idioms, jokes and gameplay hints (directions, numbers, items, buttons) right.
   - Pronouns: the approved pair of this speaker and listener, constant within the scene.
   - Common words (the rule is in `AGENT_TASK.md`). Southern origin alone is not a defect: flag a word only when
     many readers would not understand it or it does not fit the voice.
   - Glossary, names in English, spelling rules of the style guide.
   - Natural Vietnamese: what a person of that age and role would say. Flag translated-sounding sentences.
   - Voice: speakers sound different from each other. Color tokens are around the right words.
   - Lines marked UNCLEAR: is the reason true, and is the suggestion useful?
5. Write `work/R/<BATCH>.json`:
   `{"verdict": "approved" or "changes", "round": 1, "findings": [{"id": "...", "severity": "error" or "minor", "kind": "meaning|pronoun|glossary|natural|voice|token|spelling", "problem": "...", "suggestion": "..."}]}`
   `approved` only when no `error` is left and no `minor` is worth a round. Findings are about defects, not taste.
6. Second round: read the corrected lines, check each finding, look for new errors, write the file again with `round` 2.
   Write it after the translator's last change, since an older review does not count.
7. Write no other file. Run no git command that changes anything. Start no subagents. Never run `batches.py make` or `export`.
8. Report in at most 10 lines: verdict, checks run, kinds and numbers of errors, open questions for the lead.

Temporary files: other agents share the scratchpad. Use only your own subfolder of it, named after your first batch and
your role (for example `d012-translate`), and never run a script from outside that subfolder.

## Save calls

Every response with a tool call reads your whole context again, so the number of responses is the main cost. Aim for at most
15 responses for 8 batches. This changes the order of the calls, never the comparison line by line.

- Send independent calls together in one response. The first reads the rules, the style guide and the story.
- Run both checks of all batches in one loop.
- Print source and translation of a batch side by side with one command, about two batches per response.
- Write the review of a batch in the response that reads the next batch.
- Second round: print all corrected lines in full, without cutting them, in one command. Report only checks that you ran in
  this round.
