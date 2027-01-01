# Format for speakers, listeners and scenes

The rules for tickets 10-13. Each agent reads one dialogue archive and writes one file,
`data/characters/<archive>.csv`, for example `data/characters/message2_msbt.csv`. All examples below are invented.
Ticket 14 merged the four files into `data/characters.csv`, which the tools read, and removed them; changes go there.

## The file

- CSV, UTF-8, header `message_id,speaker,listener,scene,confidence,notes`.
- One row for every message of the archive, also for empty ones, sorted by `message_id`.
- `message_id` is the plain id with its leading zeros. `07444` is in `message3` and, empty, in `message4`: each
  file has its own row. The lead drops the empty one when merging.

| Column | Value |
| --- | --- |
| `speaker` | a canonical name, or `UNCLEAR` |
| `listener` | a canonical name, a group, `-` or `UNCLEAR` |
| `scene` | a scene name, or `-` for a message that goes into no batch |
| `confidence` | `high`, `medium` or `low` |
| `notes` | tags from the list below, then free text |

## Names

Use the `name` column of `data/speakers.csv`, spelled exactly like that. Only these names may be added:

- **Single characters:** `Link`, `Ankle`, `Knuckle`, `David Jr.`, `Pompie`, `Vera`, `Potova`, `Joanna`, `Ivan`, `Jin`,
  `Jan`, `Jun-Roberto`, `Kashiko` (mother of Baito), `Hoskit's Girlfriend`.
- **Only in a letter:** `Moe`, whose letter Maggie reads aloud in 07832 and 07833. The speaker of a letter read aloud
  is the writer, as in rule "Letters" below.
- **Groups:** `Auction Guests` (everybody at the auction, or an unnamed winner), `Gods` (only as listener), and the group names of `data/speakers.csv`:
  `Pirates`, `Koroks`, `Killer Bees`, `Pompie & Vera`, `Potova & Joanna`, `Salvage Corp.`.
- **Two or three characters without a group name:** join the names with ` & ` in alphabetical order, such as
  `Link & Medli`. For more, write `UNCLEAR` and name them in the reason.

Two characters have two names each, like the pack, because their pronouns may differ. The form in which they are present
decides, for speaker and listener alike:

- `Tetra` as a pirate and as the voice of the stone; `Zelda` from the moment she stands there as the princess (05672).
  When Ganondorf calls her Zelda in 04466-04468, she is still `Tetra`.
- `King of Red Lions` as the boat and as the voice of the stone, also after his secret is out; `King of Hyrule` as a man.

Every other character has one name, also in disguise.

## Speaker

1. Look up the pack value in `data/speakers.csv`. Mind the swapped pair: the value `Sturgeon` is `Orca`, and the value
   `Orca` is `Sturgeon`.
2. Compare the result with the text and the lines around it. A few values are wrong. If the text proves another speaker,
   write that one and add `pack-speaker:VALUE` with the value of the pack. If the text only raises doubt, write
   `UNCLEAR`.
3. A value that stands for several persons: write the person if the text shows who it is, with `high` or `medium`.
   Otherwise write the group name; that is not `UNCLEAR`. The one exception is `Tingle Tower Crew`, because its members
   differ in age. Never use that name:
   - `Tingle`: reads charts, speaks his spell, is at home in the tower.
   - `David Jr.`: turns the tower and tells how he was stranded; calls the others "that guy".
   - `Ankle`: waits for his big brother, or hands out money for statues.
   - `Knuckle`: has come back to the island.
   - Neighboring lines that answer each other may also decide it, with `medium`. Anything else is `UNCLEAR`.
   - Add `pack-speaker:GBAconnection` in every case, also for `UNCLEAR`.
4. System values keep their own name, such as `Sign` or `ItemName`. If such a message is a character's spoken line,
   write the character and add `pack-speaker:VALUE`. The cries of an unnamed auction winner (10225-10230) are spoken by
   `Auction Guests`, listener `-`, tag `aside`.

## Listener

Apply the first rule that fits:

1. Signs, posters, tablets, item texts, menus, maps, system prompts, figurine texts and narration: `-`.
2. Thoughts, text in parentheses, cries and talk to oneself: `-`, with the tag `aside`.
3. A character speaks to somebody: that character or group. Take the person who is meant, not everybody present.
4. One message speaks to several people one after another: the one who gets the most text; if equal, the first. Add
   `also:NAME` for each other one.
5. If the text and its neighbors do not show who is meant: `UNCLEAR`.

**Link and the player.** A character who speaks to the hero or explains a button speaks to `Link`. The same is true for
prices and offers of a seller. Link never speaks, so he is never the speaker. `-` is for texts that the game itself shows
to the player. Talking things in the group `object` of `data/speakers.csv` speak to `Link`; their plain notices have `-`.

**Plays.** When Salvatore plays a role, the speaker stays `Salvatore`. The listener is `Link`, the
character whose role he addresses, or `Salvatore` if he plays both sides. The notes name the role he plays. His pronouns follow that role.

**Letters.** The speaker is the writer, the listener is the reader for whom it was written. Add the tags `letter` and
`pack-speaker:VALUE`, where the value is mostly `Letter`. If a shop sends it, the speaker is the shopkeeper whom
`data/speakers.csv` names; the letter 03325 of the Rock Spire shop ship is from `Beedle`. Advertisements that Link gets have the listener `Link`.

## Confidence

- `high`: the text itself shows speaker and listener, or there is only one possibility.
- `medium`: they follow from the lines around it, from the order of events or from the web. Say from what.
- `low`: only together with `UNCLEAR`, and always with it.

## Notes

Tags are separated by `; ` and come in the order of this table. Free text comes last, without a semicolon. Never
copy game text into the notes.

| Tag | Use |
| --- | --- |
| `choices` | the text contains a token from `<c:1:7:` to `<c:1:10:`: the player's choices. Set it exactly then |
| `letter` | the message is a letter |
| `aside` | see rule 2 for listeners |
| `empty` | the text is empty or only whitespace |
| `hylian:ID` | katakana text; ID is the English message with the same content, 20000 lower |
| `also:NAME` | another listener; repeat the tag for more |
| `pack-speaker:VALUE` | the speaker is not the one that `data/speakers.csv` gives for this value |
| `after:ID` | the message is read directly after message ID, not in id order |
| `split` | only the lead sets it: cut a scene of more than 40 messages before this message |
| `reason:TEXT` | required for `UNCLEAR`; last tag, takes the rest of the cell |

Choices are Link's answers to the speaker of that message. The row still describes the message before the choices.

## Scenes

A scene is one conversation or one place in reading order.

**Name:** `<lowest id>-<place>-<topic>`, such as `02101-windfall-baker`. Only `a-z`, `0-9` and hyphens.

- `<lowest id>` is the lowest message id in the scene, with all five digits.
- `<place>` is one of: `outset`, `forest-haven`, `forbidden-woods`, `dragon-roost`, `windfall`, `forsaken-fortress`,
  `pirate-ship`, `tower-of-gods`, `hyrule`, `earth-temple`, `wind-temple`, `tingle-island`, `greatfish`, `sea`, `gallery`,
  `menu`, `any`. Use `sea` for boats and all other islands, `menu` for system texts, `any` for letters and if
  the place varies.
- `<topic>` is one to three words: the main character, or the event of a cutscene.

**Order:** scenes are ordered by name, which is the order of their lowest ids. Inside a scene, ids ascend, except that a
message with `after:ID` moves directly behind that message. Two messages with the same `after:ID` keep id order. To
move a message to the start, use `after:start`. This order is for reading and may differ from the order of the plot.

**Cutting.** Go through the ids in ascending order and use the first rule that fits:

1. Empty messages and Hylian messages get the scene `-`. The 15 Hylian messages are not translated: the user decided on
   2027-01-01 to keep them, because each has an English twin.
2. Each letter is a scene of its own.
3. The auction is one scene: everything said, thought or shown while it runs, also the prompts of `AuctionEvent`
   and the reactions of the bidders right after a sale.
   Invitations before it and advice about it stay with the character who gives them.
4. System texts: one scene for each pack value, such as `00601-menu-item-explanation`. Cut it after every 40
   messages. This rule is only for messages whose `speaker` column still holds a name of the group `system`. Spoken
   lines with a system value, and everything from the group `object`, follow rules 5 and 6.
5. A cutscene or a fixed dialogue of several characters is one scene, from the first line to the last. Lines of other
   speakers belong to it when they answer each other. A new place or a jump in time starts a new scene.
6. Other lines: all lines of one character, or of a pair or family that talks together, at one place are one scene,
   also when they belong to different times of the story. Shop, game and quest lines of that character stay in it.
   One clear move to another place starts a new scene. If the places alternate, or the text does not show them, the lines
   are one scene with the place `any`. The people of Tingle Tower count as one family. One exception is a scene of its own:
   a conversation between two characters who otherwise stand alone, such as Lenzo and Minenco.

If a scene from rule 3, 5 or 6 has more than 40 messages, cut it where the situation changes: a new quest step, day or
night, before or after an event, another game. Keep each question with its answers. Cut as rarely as possible. If no
such place exists, leave the scene long and write `no cut found` in the notes of its first message. These cuts
are proposals: list them in your report, and the lead confirms them when merging.

A scene may be as small as one message, and its ids may have gaps. Do not merge small scenes to fill a batch.

## Examples

| message_id | speaker | listener | scene | confidence | notes |
| --- | --- | --- | --- | --- | --- |
| 90101 | Gillian | Link | 90101-windfall-gillian | high | choices |
| 90102 | Gonzo | Tetra | 90102-pirate-ship-storm | high | |
| 90103 | Tetra | Pirates | 90102-pirate-ship-storm | medium | also:Link; the order is for the crew |
| 90104 | Aryll | Link | 90102-pirate-ship-storm | high | pack-speaker:Tetra; calls him her brother |
| 90105 | Linda | - | 90105-windfall-linda | high | aside |
| 90106 | Sign | - | 90106-menu-sign | high | |
| 90107 | Aryll | Link | 90107-any-letter-aryll | high | letter; pack-speaker:Letter |
| 90108 | UNCLEAR | Link | 90108-tingle-island-tower | low | pack-speaker:GBAconnection; reason:Tingle or Ankle, no hint in the lines around it |
| 90109 | ItemName | - | - | high | empty |
| 90110 | Jabun | King of Red Lions | - | high | hylian:70110 |

## Check before handing in

- Every message of the archive has exactly one row, and the header is right.
- `choices` is set for exactly the messages with a choice token; `empty` for exactly the empty ones.
- Every name is allowed, and every `UNCLEAR` has `low` and a `reason:`.
- Each scene name starts with the lowest id of its rows.
- No scene has more than 40 messages, apart from those marked `no cut found`.
