# 03: All 134 letters in the dialogue font

Spec: [spec.md](spec.md)

**What to build:** `CKingMsg` gets its 102 missing letters, composed from its own glyphs and marks. The user
sees them in a preview next to the original letters and approves them.

**Blocked by:**

- [02 Read and write the game fonts](02-font-round-trip.md)

**Status:** ready-for-agent

- [ ] All 134 accented letters map to a glyph with a width
- [ ] Every original Latin glyph, and every character that a message uses, is unchanged
- [ ] Reused kanji or kana cells are checked against all messages and the default texts in the layouts
- [ ] Sheet size, sheet count and format are unchanged, and no glyph is clipped by its cell
- [ ] Mark offsets are data that can be tuned by hand
- [ ] **The user approved the preview image**
