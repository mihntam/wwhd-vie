# 11: Listeners and scenes of `message2`

Spec: [spec.md](spec.md)

**What to build:** Every message of the dialogue archive `message2` (ids 03301 to 26510) has a speaker, a
listener and a scene, so that its batches can be translated without guessing.

**Blocked by:**

- [09 Story summary, character names and scene names](09-story-research.md)

**Status:** ready-for-agent

- [ ] Every message of the archive has exactly one row, in the format of ticket 09
- [ ] Messages that address nobody have the listener `-`
- [ ] Uncertain cases are `UNCLEAR` with a reason; none are guessed
- [ ] Messages that also hold the player's choices are noted
- [ ] The result is one file of its own; shared tables are not touched
