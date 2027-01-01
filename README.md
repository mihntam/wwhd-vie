# The Wind Waker HD - Vietnamese

Unofficial Vietnamese fan translation of The Legend of Zelda: The Wind Waker HD, as a content mod for
[ZeldaWWHDRecomp](https://github.com/ZeldaWWHDRecomp/ZeldaWWHDRecomp). Translation has not started.

This repository contains no game data. You need your own copy of the game.

## Use

1. Create `original/` and copy `permanent_2d_UsEnglish.pack` from your own game into it.
2. Run `python3 tools/extract.py`. It writes the English text to `data/source/`.
3. Run `python3 tools/build_mod.py`. It checks the translation and writes `dist/wind-waker-vi-<version>.wwhdmod`.
4. Run the tests with `python3 -m unittest discover tests`.

The font tool adds the Vietnamese letters to the dialogue font and the two menu fonts. See `docs/mod-setup.md` for packaging
and installation, and `docs/testing.md` for the test checklist.
`docs/font-test.md` (Vietnamese) describes the mod that only tests the fonts.

Files in `docs/reference/` come from ZeldaWWHDRecomp under MPL-2.0; see `docs/reference/SOURCE.md`.
