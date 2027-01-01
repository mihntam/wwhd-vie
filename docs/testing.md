# Test checklist for the game machine

Record the mod version, game version, result and a screenshot for each failure.

## Install

- [ ] The mod manager accepts `wind-waker-vi-<version>.wwhdmod` and shows the right name and version.
- [ ] The mod is enabled, English is selected, and the game was restarted.
- [ ] The log has a `[text]` line for `permanent_2d_UsEnglish.pack` with the expected number of our
      messages. If the pack has every message, the file is read unmerged and this line may be absent.
- [ ] The log reports no message archive taken from the base pack because it could not be read.

## Fonts

- [ ] All 134 accented Vietnamese letters show in the dialogue font, with no missing-glyph boxes.
- [ ] The same letters show in the menu font: item descriptions, menu texts and the GamePad screen.
- [ ] Stacked marks (ế, ộ, ữ, Ẩ, Ỗ) are not clipped and do not touch the line above.
- [ ] Spacing and baseline match the original Latin letters.
- [ ] English letters, digits, punctuation and button icons still look right.

## Text

- [ ] No clipped or overflowing text in dialogue, choices, item descriptions and menus.
- [ ] Line breaks, page breaks, colors, pauses and the player's name work as in English.
- [ ] No "(This message is missing from the game's text.)" line appears.
- [ ] Untranslated messages still show in English.
- [ ] Pronouns fit the speaker and listener in each tested scene.

## Scenes

- [ ] Title screen, file select and name entry.
- [ ] The opening text and the first scenes on Outset Island.
- [ ] One shop, one choice dialogue, one sign and one letter.
- [ ] Item menu, quest status, options, sea chart, save and game over screens.

## Safety

- [ ] An existing save loads with the mod on, and again with the mod off.
- [ ] After disabling the mod and restarting, the original English text is back.

## Previewing lines

Start the game with `--editor` to open the world editor. Its **Preview in the game** button shows up to
three lines of an actor's dialogue in the game's message box. The upstream guide describes this for a
mod's own actors, not for the game's messages, so it can check glyphs and line width but not our pack's
text by message id. This use is untested.
