# Translate one batch

Run every command from the project root, which is in your prompt. `<BATCH>` is the name in your prompt.

1. Read all of `data/style-guide.md`, including the approved sample lines. Read the batch's characters in
   `docs/story.md`. Do not load `data/pronouns.csv`, `data/glossary.csv` or other batches: the approved rows that
   you need are at the top of the batch file.
2. Read all of `work/B/<BATCH>.txt`. A block is `@id | speaker | to listener`, an optional `NOTE:`, `EN:`, `VI:`.
   Read a whole scene before you translate it.
3. Translate into natural spoken Vietnamese, the warm tone of a fairy tale. Re-tell the sentence as a Vietnamese
   speaker would say it; do not follow English word order. Keep the personality of the speaker and every gameplay hint.
   - Pronouns: only the pair of this speaker and listener. A pronoun may be dropped where the line stays clear.
     For a group or a side remark, read the NOTE and the `notes` column.
   - A speaker, listener, pair or meaning that stays unknown: `{"id":"...","vi":"UNCLEAR","reason":"...","suggestion":"..."}`.
     Never guess. Reason and suggestion are in Vietnamese.
   - Names follow the glossary: characters, peoples and monsters stay English; places are translated with a capital on every word; items, charts and songs are
     translated, in lower case inside a sentence.
   - In the `<c:1:...>` lines at the end, the player's choices are Link's words: very short, no subject.
   - Use common words that the whole country knows. Words of southern origin are fine when they are common, such as
     "coi như". Avoid only words that readers of other regions would not understand or that do not fit the voice.
4. Format of `vi`, a JSON string in Unicode NFC:
   - Copy every token `<c:...>`, `<e:...>`, `<u:...>` exactly. Color tokens stay around the matching words; pairs keep
     their order. `<c:2:0:>` is the player's name.
   - `\n\n` starts a new text box: keep as many as the source has. Do not add line breaks to fit the width: a tool wraps
     the text and adds a box when it is too long. So be concise.
   - Keep every single `\n` of the source and every line that starts with `~`.
5. Write `work/E/<BATCH>.part1.jsonl`: one `{"id":"...","vi":"..."}` per line, every id of the batch, in order.
6. Check: `(cd work && node validate.js <BATCH>)` (missing 0, parseErr 0, no errors), then
   `python3 tools/batches.py check <BATCH>` (0 errors). Look at each warning: fix it or be able to justify it. Write fixes to
   `work/E/<BATCH>.partz_fix.jsonl`; its lines win. Repeat until clean.
7. Read your Vietnamese once more on its own, without the English, and fix what sounds translated.
8. Write no other file. Run no git command that changes anything. Start no subagents. Never run `batches.py make` or `export`.
9. Report in at most 10 lines: status, checks run, warnings left and why, parked ids, proposed terms, open questions.

After a review with `changes`: read `work/R/<BATCH>.json`, put the corrected lines into
`work/E/<BATCH>.partz_fix.jsonl` (keep the lines already there), run step 6 again and report. If you disagree with a
finding, keep your line and say why.

Temporary files: other agents share the scratchpad. Use only your own subfolder of it, named after your first batch and
your role (for example `d012-translate`), and never run a script from outside that subfolder.

Errors that reviewers found often, check your text for them before you report:
- "we/our" that includes the listener is "chúng ta", never a bare "ta".
- "use it with <button>" is "dùng bằng <button>", "uống bằng <button>"; "world above" is "thế giới bên trên".
- Idioms translated word by word, sentences that change or reverse the meaning, and a detail of the source left out.
- A pause token `<c:1:6:...>` in the middle of a phrase where the Vietnamese sentence has no pause.
- Laughter stays laughter ("Hi hi", "Ha ha"), not crying ("Hu hu").
- A text with the listener `-` (GeneralMessage, signs, items) speaks to the player: no subject, or "bạn", never "cậu".

## Save calls

Every response with a tool call reads your whole context again, so the number of responses is the main cost, not the size
of the files. Aim for at most 20 responses for 8 batches. This changes the order of the calls, never the care for a line.

- Send independent calls together in one response: one response reads this file, the style guide, the story and the
  first batches, all with the Read tool.
- Write a batch and run both of its checks in the same response: first the Write, then one Bash call with both checks. Fix
  its errors in the response that writes the next batch.
- Write the text directly to the jsonl file with the Write tool, never through a script that holds the text.
- Collect fixes: one correction per batch, not one per line. Run the last checks of all batches in one loop.
- Print only what you need: filter lookups in `data/` and `data/translation/` to the lines in question, and look up all terms
  of a batch in one command.
