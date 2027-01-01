# Translation project

The words this project uses for organizing the translation. Names and terms of the game itself are in
`data/glossary.csv`.

## Language

### Units of text

**Scene**:
Messages that belong to one conversation or one place, in reading order.
_Avoid_: Conversation, section

**Batch**:
20-40 messages that one translator handles, made of whole scenes. Only a longer scene may exceed
that or be divided.
_Avoid_: Chunk, part

**Wave**:
About 8 batches that are merged together.
_Avoid_: Round, sprint

**Parked line**:
A message that waits for a decision by the user. Until then the player sees it in English.
_Avoid_: Skipped line, blocked line

### Roles

**Lead**:
The main session, which hands out the work, decides on shared matters and talks to the user.
_Avoid_: Coordinator, orchestrator

**Translator**:
A subagent that writes the Vietnamese text of a batch.
_Avoid_: Editor, worker

**Reviewer**:
A subagent that judges a batch translated by another subagent.
_Avoid_: Checker, validator
