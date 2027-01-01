"""Read which text panes a big-endian BFLYT layout has, and which font each of them uses."""

import struct

from extract import FormatError


def name_at(data, start):
    return data[start:].split(b"\0")[0].decode("ascii")


def read_layout(layout):
    """Return ([(text pane, font, default text)], [(part pane, name of the layout it shows)])."""
    if layout[:6] != b"FLYT\xfe\xff":
        raise FormatError("not a big-endian layout")
    fonts, texts, parts = [], [], []
    pos = struct.unpack_from(">H", layout, 6)[0]
    while pos < len(layout):
        magic, size = struct.unpack_from(">4sI", layout, pos)
        if size < 8:
            raise FormatError("a layout section has a bad size")
        section = layout[pos:pos + size]
        if magic == b"fnl1":
            count = struct.unpack_from(">H", section, 8)[0]
            # Offsets count from the list itself.
            fonts = [name_at(section, 12 + start).removesuffix(".bffnt")
                     for start in struct.unpack_from(f">{count}I", section, 12)]
        elif magic == b"txt1":
            # The text runs from its offset to the end of the section.
            start = struct.unpack_from(">I", section, 0x64)[0]
            texts.append((name_at(section, 12), fonts[struct.unpack_from(">H", section, 0x5A)[0]],
                          section[start:].decode("utf-16-be", errors="replace")))
        elif magic == b"prt1":
            # The name follows the list of properties, 0x28 bytes each.
            count = struct.unpack_from(">I", section, 0x54)[0]
            parts.append((name_at(section, 12), name_at(section, 0x60 + count * 0x28)))
        pos += size
    return texts, parts


def pane_fonts(layouts, name):
    """Return {text pane: font} for a layout and its parts, from {layout name: bytes}.

    Panes in parts are named like the message ids: "L_Map_00_L_Button_00-T_Text_00".
    """
    if name not in layouts:
        return {}
    texts, parts = read_layout(layouts[name])
    result = {pane: font for pane, font, _ in texts}
    for part, shown in parts:
        for pane, font in pane_fonts(layouts, shown).items():
            result[f"{part}{'_' if '-' in pane else '-'}{pane}"] = font
    return result
