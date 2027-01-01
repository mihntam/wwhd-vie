# 15: Wrap dialogue on export

Spec: [spec.md](spec.md)

**What to build:** Exported dialogue fits the text box. Translators never count characters.

**Blocked by:**

- [06 Confirm the fonts in the game](06-font-game-test.md)
- [08 Make batches and export finished ones](08-batches-and-export.md)

**Status:** ready-for-agent

- [ ] Lines are wrapped with the widths of the built font and the limit confirmed in the game
- [ ] Each new box starts at a multiple of 4 lines
- [ ] Room is left for the player's name and other filled-in values
- [ ] An extra text box produces a warning with the message id
- [ ] The validator reports lines that are too wide
- [ ] Choices, signs, letters and menus are not wrapped
