# 15: Wrap dialogue on export

Spec: [spec.md](spec.md)

**What to build:** Exported dialogue fits the text box. Translators never count characters.

**Blocked by:**

- [06 Confirm the fonts in the game](06-font-game-test.md)
- [08 Make batches and export finished ones](08-batches-and-export.md)

**Status:** done

- [x] Lines are wrapped with the widths of the built font and the limit confirmed in the game
- [x] Each new box starts at a multiple of 4 lines
- [x] Room is left for the player's name and other filled-in values
- [x] An extra text box produces a warning with the message id
- [x] The validator reports lines that are too wide
- [x] Choices, signs, letters and menus are not wrapped

Only the limit of 862 units (style 298) was confirmed in the game. The limits of the other styles, the choice lines and
the reserves for filled-in values come from the pack or are estimates: see `docs/pack-findings.md`.
