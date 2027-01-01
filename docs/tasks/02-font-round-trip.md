# 02: Read and write the game fonts

Spec: [spec.md](spec.md)

**What to build:** The three Latin fonts (`CKingMsg`, `CKingMain`, `CKingMainL`) can be decoded into images,
and written back without loss. This proves the texture layout before any letter is drawn.

**Blocked by:**

- [01 Record the agreed rules](01-project-rules.md)

**Status:** done

- [x] A preview image per font shows the original a-z and A-Z upright, complete and readable
- [x] Decoding and re-encoding an unchanged font gives the original bytes
- [x] The blank state of the free cells is confirmed from the images
- [x] Tests use a small synthetic font and need no game data
- [x] Standard library only; if that proves too slow, stop and ask the user
- [x] New facts about the format are in the pack findings
