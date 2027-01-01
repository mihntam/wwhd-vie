# Extra rules for the layout batches (l001-l017, ticket 18)

These rules add to `AGENT_TASK.md` and `REVIEW_TASK.md` beside this file and win where they differ. `docs/story.md` is not needed.
Read `docs/tasks/18-layout-texts.md` too.

Every id of a batch gets a line in `work/E/`. Text that stays as it is gets `vi` equal to the source, character for
character. The warning `same as the source` is then expected.

| Kind of text | What to do |
| --- | --- |
| Buttons, tabs, headings, option names and values, action prompts (Read, Climb, Yes, No, Hold, Options) | keep English |
| Names of characters, peoples and monsters | keep English |
| Names of places | translate by the glossary, with a capital on every word |
| Names of items, charts and songs, also as a label | translate by the glossary, capital first letter |
| Questions, instructions, explanations, error and status messages, any full sentence | translate |
| Instruction lines such as "Tap to Save" or "Press X to go to Mode Select" | translate, but keep the English button name inside: "Chạm để ..." |
| Units in `unitString` | translate; singular and plural get the same text; keep the leading space and the digits. Rupee never has an s |
| Staff roll: names and role headings | keep English; translate only full sentences |
| Numbers, single letters, symbols, Japanese text, placeholder or dummy text | keep as it is |

Approved texts, use them exactly (the tokens of the source stay):

| Message | Vietnamese |
| --- | --- |
| Pause title, `T_Pause_00` | Tạm dừng |
| Game over, `L_GameOver_00-T_Text_00` | KẾT THÚC |
| `BoatRaceStart_00_msbt:T_Go_00` | BẮT ĐẦU! |
| `BoatRaceResult_00_msbt:T_Perfect_00` | Hoàn hảo! |
| `BoatRaceFailed_00_msbt:L_Failed_00-T_Text_00` | Không được Rupee nào... |

- Keep the number of lines of the source and its line breaks. No tool wraps these texts, so a line should be about as
  long as the longest line of the source message. Shorten the wording before you let a line grow.
- "tap" is "chạm", "press" is "nhấn", "hold" is "giữ". Text for the player has no subject, or uses "bạn".
- Same source text, same translation in every batch of your group.
- A button named inside a sentence has the same English name as the button itself.
- If the kind of a text is really unclear, choose by this table and name the id in your report. Park a line only if its
  meaning is unknown.
