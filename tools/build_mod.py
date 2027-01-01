"""Build the installable mod.

Usage: python3 tools/build_mod.py

Inputs:
  original/permanent_2d_UsEnglish.pack  read-only
  data/translation/*.json               must pass validate.py
  dist/fonts/*.szs                      optional, from build_font.py
  mod/wind-waker-vi/manifest.json

Outputs:
  mod/wind-waker-vi/content/Common/Pack/permanent_2d_UsEnglish.pack
  dist/wind-waker-vi-<version>.wwhdmod  a ZIP with manifest.json at its root

Messages without a translation stay in English. The built pack is read back before it is written: every
translated message must match, and everything else must equal the original.
"""

import hashlib
import json
import struct
import sys
import zipfile

import validate
from extract import (ROOT, FormatError, build_msbt, msbt_files, parse_msbt, sarc_files,
                     yaz0_decompress)

PACK_NAME = "permanent_2d_UsEnglish.pack"
INNER_PATH = f"content/Common/Pack/{PACK_NAME}"
PACK_SHA256 = "fa48e23be34d6c7141a5ebee951afc4bb722ce1e2ecdf515562d4ba0d2a05a7f"


def yaz0_compress(data, reserved):
    """Wrap data in a Yaz0 stream. reserved is the original header's last 8 bytes (alignment)."""
    # shortcut: stores literals only, so files grow by 1/8; add matching if the game runs out of memory.
    out = bytearray(b"Yaz0" + struct.pack(">I", len(data)) + reserved)
    for i in range(0, len(data), 8):
        out += b"\xff" + data[i:i + 8]
    return bytes(out)


def sarc_replace(archive, changes):
    """Return the archive with some members' data replaced. Names, order and alignment stay."""
    unknown = changes.keys() - sarc_files(archive).keys()
    if unknown:
        raise FormatError(f"not in the archive: {', '.join(sorted(unknown))}")
    if not changes:
        return archive
    sfat = struct.unpack_from(">H", archive, 4)[0]
    data_offset = struct.unpack_from(">I", archive, 12)[0]
    nodes = sfat + struct.unpack_from(">H", archive, sfat + 4)[0]
    starts = []
    for i, name in enumerate(sarc_files(archive)):
        starts.append((struct.unpack_from(">I", archive, nodes + 16 * i + 8)[0], i, name))
    files = sarc_files(archive)
    out = bytearray(archive[:data_offset])
    for start, i, name in sorted(starts):
        # The largest power of two that divides the original position covers the member's alignment.
        position = data_offset + start
        alignment = min(position & -position, 0x2000)
        out += bytes(-len(out) % alignment)
        data = changes.get(name, files[name])
        struct.pack_into(">2I", out, nodes + 16 * i + 8, len(out) - data_offset, len(out) - data_offset + len(data))
        out += data
    struct.pack_into(">I", out, 8, len(out))
    return bytes(out)


def translate_member(member, texts):
    """Return a message archive (Yaz0 with an inner SARC) with some messages replaced."""
    changes = {}
    for name, data in msbt_files(member).items():
        msbt = parse_msbt(data)
        for message in msbt["messages"]:
            message["text"] = texts.get(message["id"], message["text"])
        changes[name] = build_msbt(msbt)
    return yaz0_compress(sarc_replace(yaz0_decompress(member), changes), member[8:16])


def build_pack(pack, translations, fonts):
    """Return the pack with translations {archive: {id: text}} and fonts {member name: bytes}."""
    members = sarc_files(pack)
    changes = dict(fonts)
    for archive, texts in translations.items():
        if texts:
            changes[f"{archive}.szs"] = translate_member(members[f"{archive}.szs"], texts)
    built = sarc_replace(pack, changes)
    verify_pack(members, sarc_files(built), translations, fonts)
    return built


def verify_pack(before, after, translations, fonts):
    if list(before) != list(after):
        raise FormatError("the built pack has other members than the original")
    for name, member in after.items():
        texts = translations.get(name.removesuffix(".szs"))
        if name in fonts or not texts:
            if member != fonts.get(name, before[name]):
                raise FormatError(f"{name}: changed by mistake")
            continue
        expected = {k: parse_msbt(v) for k, v in msbt_files(before[name]).items()}
        for msbt in expected.values():
            for message in msbt["messages"]:
                message["text"] = texts.get(message["id"], message["text"])
        if {k: parse_msbt(v) for k, v in msbt_files(member).items()} != expected:
            raise FormatError(f"{name}: does not read back as written")


def read_pack():
    pack_path = ROOT / "original" / PACK_NAME
    if not pack_path.is_file():
        sys.exit(f"Pack not found: {pack_path}")
    pack = pack_path.read_bytes()
    if hashlib.sha256(pack).hexdigest() != PACK_SHA256:
        sys.exit("The original pack does not have the recorded SHA-256")
    return pack


def built_fonts():
    return {path.name: path.read_bytes() for path in sorted((ROOT / "dist/fonts").glob("*.szs"))}


def write_package(output, manifest, built):
    output.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json", manifest)
        archive.writestr(INNER_PATH, built)


def main():
    pack = read_pack()
    translations, errors, warnings = validate.check(ROOT / "data", *validate.game_fonts())
    if errors:
        sys.exit("\n".join(errors + [f"{len(errors)} errors; nothing was built"]))

    fonts = built_fonts()
    built = build_pack(pack, translations, fonts)

    mod = ROOT / "mod/wind-waker-vi"
    manifest = (mod / "manifest.json").read_bytes()
    version = json.loads(manifest)["version"]
    (mod / INNER_PATH).parent.mkdir(parents=True, exist_ok=True)
    (mod / INNER_PATH).write_bytes(built)
    output = ROOT / f"dist/wind-waker-vi-{version}.wwhdmod"
    write_package(output, manifest, built)
    count = sum(map(len, translations.values()))
    print(f"{output.relative_to(ROOT)}: version {version}, {count} translated messages, {len(fonts)} fonts, "
          f"{len(warnings)} warnings from validate.py")


if __name__ == "__main__":
    main()
