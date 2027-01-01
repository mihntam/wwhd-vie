# 05: Build a mod that tests the fonts

Spec: [spec.md](spec.md)

**What to build:** The user can install one mod and check every letter in the game within minutes. A few
messages that are easy to reach early in the game show the test text.

**Blocked by:**

- [04 Vietnamese letters in the two menu fonts](04-menu-fonts.md)

**Status:** ready-for-agent

- [ ] The test messages together contain all 134 letters, including stacked marks in both cases
- [ ] Some lines have known widths around 870 units, and one line is too long, so that the real limit and the
      game's wrapping can be seen
- [ ] The menu fonts can be checked on a screen that is easy to reach
- [ ] The test text is kept apart from the translation files and cannot enter a normal build
- [ ] The pack is read back and everything else equals the original
- [ ] A short Vietnamese checklist says where each text appears and what to photograph, including the name
      entry screen
