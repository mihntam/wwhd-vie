# Spec: Vietnamese fonts and orchestrated translation

Status: ready-for-agent

Terms such as scene, batch, wave and parked line are defined in [GLOSSARY.md](../../GLOSSARY.md).

## Problem Statement

The user wants to play The Wind Waker HD in Vietnamese. The tools can extract the text, check a
translation and build the mod, but nothing is translated, and the game's fonts lack most accented
Vietnamese letters: 102 of 134 in the dialogue font and 123 of 134 in the main menu font.

The text is too large to translate by hand or in one session: 5040 messages, 4284 of them in the four
dialogue archives. The user wants the translation to run by itself, with subagents in parallel. That is
risky without preparation. Vietnamese pronouns depend on speaker and listener, and the pack names only the
speaker. Subagents that decide on their own would each choose different pronouns and terms.

## Solution

Work in three stages.

1. **Fonts.** Add the Vietnamese letters to the game's own fonts. The user approves a preview image, then
   confirms the letters in the game. No batch is translated before that.
2. **Groundwork.** Record the speaker, listener and scene of each message, then let the user approve the
   pronoun and glossary tables once. Build the tools for batches, line breaks and export.
3. **Translation.** Translate a pilot of 3-5 batches from the opening on Outset Island. After the user
   approves its tone, the lead runs the rest in waves, and asks the user only about parked lines.

## User Stories

### Player

1. As a player, I want every accented Vietnamese letter to show in dialogue, so that I can read the text.
2. As a player, I want the same letters in menu texts and item descriptions, so that the whole game is readable.
3. As a player, I want the pause, game over and boat race texts in Vietnamese, so that no screen is left out.
4. As a player, I want new letters to match the game's own style and weight, so that they look original.
5. As a player, I want English letters, digits and button icons to stay as they were, so that nothing regresses.
6. As a player, I want stacked marks to be complete and clear of the line above, so that words are legible.
7. As a player, I want lines to fit the text box, so that no text is cut off.
8. As a player, I want sentences to start new boxes cleanly, so that dialogue keeps its rhythm.
9. As a player, I want natural spoken Vietnamese, so that it does not read like machine translation.
10. As a player, I want each character to address others consistently, so that relationships are clear.
11. As a player, I want items and places to have one name everywhere, so that I can follow hints.
12. As a player, I want colors, pauses, sounds, choices and my name to work as in English, so that scenes play correctly.
13. As a player, I want unfinished lines to appear in English, so that the game stays playable at any stage.

### User as owner and approver

14. As the owner, I want to approve a preview of each font, so that bad letters never reach a build.
15. As the owner, I want a test build that shows all 134 letters, so that I can check them in the game quickly.
16. As the owner, I want to approve pronouns and terms once, before translation, so that I am not asked during every batch.
17. As the owner, I want about 20 main characters listed pair by pair with reasons, so that I can judge the important ones.
18. As the owner, I want minor characters grouped by relationship, so that I do not review 141 speakers one by one.
19. As the owner, I want to approve the pilot's tone and pick sample lines, so that the rest follows my taste.
20. As the owner, I want open questions collected in one list with a suggested answer, so that I can decide fast.
21. As the owner, I want a short report after each wave with about 10 sample lines, so that I can spot problems early.
22. As the owner, I want work to go on while a few lines wait for me, so that my absence does not stop it.
23. As the owner, I want no push to a remote without my consent, so that nothing leaves my machine unasked. (Given
    on 2027-01-01 for the pull requests of tickets and waves.)
24. As the owner, I want no game data in git, so that the repository stays safe to share.
25. As the owner, I want to be asked before a library is installed or a file is downloaded, so that I control dependencies.

### Lead

26. As the lead, I want tasks with declared inputs, outputs, blockers and a definition of done, so that I can run them in parallel.
27. As the lead, I want batches that share no output file, so that translators cannot conflict.
28. As the lead, I want to be the only writer of shared tables, exports and commits, so that decisions stay consistent.
29. As the lead, I want progress kept in files, so that a new session can resume after an interruption.
30. As the lead, I want a clear rule for repeated failures, so that one systematic error does not spoil many batches.
31. As the lead, I want each wave squash-merged as one commit, so that it is easy to revert.

### Translator and reviewer

32. As a translator, I want the whole scene with speaker and listener on each message, so that I can choose the right words.
33. As a translator, I want only the pronoun and glossary rows for my scene, so that my context stays small.
34. As a translator, I want to park a doubtful line with a reason, so that I never have to guess.
35. As a translator, I want dialogue as running text without soft line breaks, so that I can write natural sentences.
36. As a reviewer, I want to check a batch that I did not translate, so that mistakes are seen with fresh eyes.
37. As a reviewer, I want technical checks to run before I read, so that I can focus on meaning and tone.

## Implementation Decisions

### Fonts

- The fonts come before all translation. The stage ends when the user confirms the letters in the game.
- Modify the game's own bitmap fonts. Original Latin glyphs stay unchanged, and no TTF replaces them.
- Compose letters from each font's glyphs and marks. The dialogue font has a separate acute. The two menu
  fonts do not, so take it from a letter such as É. The hook above, the breve and
  the horn come from `²` and `O` in the dialogue font, and from `?`, `(` and the comma in the menu fonts.
- The dialogue font and the main menu font get all missing letters. Use free cells first, then kanji and kana
  cells that no message uses.
- The large menu font appears in 5 layouts with a few short strings. It gets only the letters those strings
  need. Their Vietnamese text is therefore proposed during the font stage and approved with the preview.
- Mark offsets per letter are data that can be tuned by hand, not code.
- Sheet size, sheet count and texture format stay the same. Adding a sheet needs the user's consent.
- Use the Python standard library. If it proves too slow or its drawing too poor, stop and ask before
  installing anything.
- Reading public format documentation on the web is allowed. Do not copy code from unlicensed repositories.

### Groundwork

- The pack's speaker value is the starting point. Scene and listener come from reading the text and from web
  research on the story. Where the web and the pack disagree, the pack wins.
- One agent handles each dialogue archive and writes its own file. The lead merges them into the character table.
- A message that addresses nobody, such as a sign, an item text or a menu, has the listener `-`. The validator
  skips the pronoun check for it. Text for the player has no subject, or uses "bạn".
- Letters with a known writer and reader follow the pronoun table.
- Message ids are unique only within an archive, so working ids have the form `archive:id`. The character table
  keeps its current columns: among the dialogue archives only `07444` repeats, and its second copy is empty.
- Tone: a warm fairy tale, with pronouns that follow age and relationship. "Ta - ngươi" is for gods, Ganon and
  other majestic characters. "Mày - tao" needs separate approval.
- Names of characters, peoples and monsters stay in English, also inside dialogue. So do Wind Waker, Master
  Sword, Triforce and Rupee. Names of other items, charts and songs are translated: Telescope is "kính viễn vọng", in
  lower case inside a sentence and with a capital first letter as a label. Menu buttons and labels, such as Items, Back,
  Select, Save, Options and Sea Chart, stay in English too. Translate the rest: dialogue, letters, signs,
  item descriptions, and the questions and instructions in menus. The texts approved in ticket 04, such as "Tạm dừng"
  and "KẾT THÚC", stay Vietnamese. Titles such as "Hero of Time" are decided one by one.
  Each name and title is still a glossary row that the user approves.

### Workflow tool

- One tool turns the extracted text and the tables into batches, and turns finished batches into the translation files.
- Soft line breaks in dialogue are joined. Only the start of a new text box is marked.
- Export wraps dialogue with the real character widths and starts each box at a multiple of 4 lines. It leaves room
  for the player's name and other filled-in values. An extra box is allowed and produces a warning.
- Choices, signs, letters and menus keep the source's line breaks.
- Parked lines are not exported. They stay English and do not block a build.
- Working files may hold English text, so they stay in the git-ignored workspace.

### Orchestration

- Two levels: the lead, and under it translators and reviewers. The reviewer of a batch is never its translator.
- At most 4 subagents run at once. `haiku` does all translation work, dialogue included.
- A subagent writes only its own batch files and does not run git.
- A batch gets at most two correction rounds. Lines that still fail are parked.
- If the same kind of error appears in 3 or more batches, the lead opens no new batch until the cause is fixed.
- Project rules win over the installed translation skill. Its task files are adapted before use, and its install
  step is not run.

### Rebuilding work/

`work/` is git-ignored. To set it up again:

- Adapt copies of the skill's task files in `work/` before use.
- Build `work/corpus.jsonl` from `data/source/`. Fill speaker, listener and scene from `characters.csv`.
- Set "placeholder" in `work/validate.config.json` to match our control tokens. Test that it catches a
  removed and an altered token before the first batch. This value passed such a test:
  `{"tags": [], "placeholder": "<(?:c:\\d+:\\d+:[0-9a-f]*|e:\\d+:\\d+|u:[0-9a-f]{4})>"}`

### Git

- Nobody commits directly to `dev`. A code task has its own branch and worktree; a wave has one branch.
- A new worktree lacks the git-ignored game input and extracted text, so the lead links them in.
- The lead squash-merges a pull request into `dev` when the tests pass, the validator reports no errors and the
  reviewer agrees. Font previews, the pronoun and glossary tables, and the pilot also need the user's approval.
- Only ticket and wave branches are pushed, for their pull requests. Game data is never pushed.

### Order of work

1. Record these decisions in the project rules, the glossary of terms and the task files.
2. Font reading and writing; in parallel, the short texts of the large menu font.
3. Font composition and preview. **The user approves.**
4. Font build and test mod. **The user tests in the game.**
5. While the user tests: validator changes, workflow tool, and speaker, listener and scene research, in parallel.
6. Pronoun table, glossary and style guide. **The user approves.**
7. Line breaks, once the fonts and the line width are confirmed in the game.
8. Pilot. **The user approves.**
9. Remaining dialogue in waves, mixed with the 678 non-empty layout messages.
10. Consistency pass and final build. **The user tests in the game.**

## Testing Decisions

A good test gives a tool its real inputs and checks the output that the next step reads. It does not check
internal helpers. All tests use synthetic data, so they run without game files.

Four seams, two of them existing:

1. **Validator (existing).** A data folder goes in; translations, errors and warnings come out. New cases: the
   listener `-`, letters missing from the menu fonts, and boxes added by wrapping.
2. **Pack builder (existing).** A pack, translations and fonts go in; a pack comes out and is read back. New case:
   a pack with built fonts.
3. **Font builder (new).** A font and its offsets go in; a font comes out. Every requested letter maps to a glyph with
   a width, original glyphs are unchanged, and a font without changes comes back byte for byte.
4. **Workflow tool (new).** A data folder goes in; batches come out, and finished batches become translation files.
   Scenes are never split, no message is lost or repeated, tokens survive, parked lines are left out, and
   wrapped lines respect the width and the 4-line boxes.

Prior art: the existing tests build small archives and message files in memory and use temporary data folders.

Tests cannot judge appearance, tone or behavior in the game. The user's approvals cover those.

## Out of Scope

- Publishing or sharing the mod. Whether a build may be distributed is still open.
- Hosted issue trackers and CI.
- Voice, textures with drawn text, and any text outside the English 2D pack.
- Other language slots and other versions of the game.
- Replacing the fonts with a new typeface.
- Changing the installed translation skill itself.

## Further Notes

- The fonts and the line width were tested in the game with the font test mod; see `docs/pack-findings.md`. No
  translated text has been tested yet.
- The greatest technical risk was the texture layout of the font sheets, so font reading and writing comes first.
  Ticket 02 decoded it.
- Reusing kanji cells removes those characters from the dialogue font. The name entry screen reads its allowed
  characters from that font, so the test build must also check name entry. The recomp's name
  keyboard takes them from the original pack instead, so a name cannot hold letters such as ư. The user accepted that.
- A message can hold both a character's line and the player's choices. The validator knows one speaker and one
  listener per message, so the 224 messages with choices need care in review.
- The translation takes many sessions. Progress must be readable from files alone.
