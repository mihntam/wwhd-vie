# Packaging and installing the mod

Based on `reference/mod-manager.md` and `reference/language-packs.md`. The font test mod was
installed and run in the game; no build with a translation has been tested yet.

## Package layout

```
wind-waker-vi-<version>.wwhdmod  (ZIP, renamed)
├─ manifest.json
└─ content/Common/Pack/permanent_2d_UsEnglish.pack
```

- The ZIP holds the *contents* of `mod/wind-waker-vi/`, so `manifest.json` is at its root.
- The mod replaces files only. Code, shader or patch files would make the manager refuse it.
- Import limits: 4096 entries, 128 MiB per file, 512 MiB per package, no symlinks.

## Manifest

- `id` is the stable identity of the mod. Keep `wind-waker-vi`, so that new builds count as updates.
- `version` has three parts. Raise it for every build that is installed.
- `game_id: "wwhd"` needs `minimum_manager_version: "1.5.0"`.
- `kind` is `content`, and `content_dir` names the folder with the game-relative files.

## How the game uses the pack

The port merges the pack over the game's own, message by message, by label:

- A message that differs from the original is ours. An unchanged or missing one stays the game's.
- Fonts and layouts that we changed are ours. The others stay the game's.
- A message archive that cannot be read is replaced by the game's, so a broken build can look like
  untranslated text. Check the log line that starts with `[text]`.

A pack with only the changed archives would work too, but `tools/build_mod.py` writes the whole pack, so
the mod does not depend on the merge.

## Build

Run `python3 tools/build_mod.py`. It stops if `tools/validate.py` finds an error.

## Install on the game machine

1. Copy `dist/wind-waker-vi-<version>.wwhdmod` to the game machine.
2. Open the settings (`F1`) > Mods > More > Install from a file or folder, and choose the file.
3. Enable the mod. It is installed disabled unless you accept the review that opens.
4. Choose English in Settings > Language. This is the language that the mod replaces.
5. Restart the game. Content mods and the language choice apply at startup.

## Update or remove

Disable the mod, restart, then install the new build or remove the mod. Active content mods cannot
be changed while the game runs. Another enabled mod that replaces the same file is a conflict.

## Sharing

The upstream guide says that published packages must not contain game files. Our built pack contains
game-derived data, so how to publish it is an open question. Do not publish builds until it is settled.
