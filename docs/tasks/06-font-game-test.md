# 06: Confirm the fonts in the game

Spec: [spec.md](spec.md)

**What to build:** The user installs the test mod and reports what the game shows. No batch is translated
before this passes.

**Blocked by:**

- [05 Build a mod that tests the fonts](05-font-test-mod.md)

**Status:** done

- [x] All 134 letters show in the dialogue font, and the menu letters on the checked screens
- [x] Stacked marks are not clipped and do not touch the line above
- [x] English letters, digits and button icons look as before
- [x] Name entry still works
- [x] The real line width, and what the game does with a line that is too long, are recorded in the pack
      findings
- [x] Faults reopen ticket 03 or 04, and the mod is tested again

No faults were found. Not seen in the game: the menu buttons "BẢN ĐỒ" and "BÌNH THƯ", the pause title and the boat race
texts. Check those that stay Vietnamese in the play test of the translation.
