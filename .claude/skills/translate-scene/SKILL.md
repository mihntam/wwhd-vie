---
name: translate-scene
description: Translate one scene of The Wind Waker HD into Vietnamese. Use only when the user asks to translate a scene, a character's lines or a range of message ids.
---

# Translate one scene

The rules in `CLAUDE.md` apply. Work on one batch of 20-40 messages, then stop for the user's review.

## 1. Pick the messages

Message ids are in rough scene order. The dialogue archives hold these ids:

| Archive | First | Last |
| --- | --- | --- |
| `message_msbt` | 00060 | 03235 |
| `message2_msbt` | 03301 | 26510 (most end before 06566) |
| `message3_msbt` | 06566 | 10761 |
| `message4_msbt` | 07444 | 14509 (most start at 10801) |

List a range with its speakers:

```
python3 - message_msbt 03001 03022 <<'PY'
import json, sys
archive, first, last = sys.argv[1:]
for file in json.load(open(f"data/source/{archive}.json"))["files"]:
    for m in file["messages"]:
        if first <= m["id"] <= last:
            print(m["id"], m["speaker"], repr(m["text"]))
PY
```

Tell the user the range and the scene you think it is. Skip messages without text. Leave messages in
katakana (the Hylian text) as they are.

## 2. Settle who talks to whom

For each message, add a row to `data/characters.csv`. Take the speaker from the source's `speaker`. Work
out the listener from the text and the scene, and put the evidence in `notes` without quoting the English
text. Use `high`, `medium` or `low` for `confidence`.

Write `UNCLEAR` when the evidence is missing. Group or system speakers in `docs/pack-findings.md` do not
name a person: find the person, or write `UNCLEAR`.

## 3. Load the context

Load only:

- `data/style-guide.md`
- the rows of `data/pronouns.csv` for this scene's pairs
- the rows of `data/glossary.csv` whose source term appears in the batch
- approved sample lines of these characters, from the style guide
- the end of the previous scene's translation

## 4. Get missing decisions approved

If a pronoun pair or a recurring term has no approved row, add it as `proposed`. Show the user the new rows
and every `UNCLEAR` line, with your suggestion, and **stop until they answer**. Set a row to `approved`
only after the user approved that row.

## 5. Translate

Write to `data/translation/<archive>.json`, keeping the ids that are already there. Leave out messages that
are still `UNCLEAR`.

- Keep every token exactly. A token may move within the sentence when Vietnamese word order needs it.
- A text box holds 4 lines. Blank lines fill a box so that the next sentence starts a new one: keep that
  grouping. Choices stay one per line, in the same order.
- Write NFC text.

## 6. Check and show

1. Run `python3 tools/validate.py` and fix every error. Explain the warnings that remain. Missing letters
   in the font are expected until the fonts are built.
2. Read the batch once more as dialogue: natural, in character, consistent pronouns.
3. Show the user a table of id, speaker, listener, English and Vietnamese in the chat. Never write the
   English text to a file outside `data/source/`.
4. Stop. Commit only when the user asks.
