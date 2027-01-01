"""Add the Vietnamese letters to the game's fonts, and render them for a look.

Usage: python3 tools/build_font.py [--write]

Inputs:
  original/permanent_2d_UsEnglish.pack  the CKing* fonts, messages and layouts, read-only
  fonts/offsets.json                    how to compose each letter, tuned by hand (see tools/glyphs.py)

Outputs:
  dist/preview/<font>.png        A-Z, a-z, the Vietnamese letters and sample text
  dist/fonts/<font>_bffnt.szs    only with --write, for build_mod.py. Use it after the user approved the
                                 preview.

Letters go to free cells first, and then to cells of kanji and kana that no message uses, and no layout that
shows this font. Before anything is
written, the new font is read back: every letter must have its glyph and width, and every other character must
be unchanged. Each original font must also come back byte for byte.

CKingMsg and CKingMain get all 134 letters, and CKingMainL only those that its few texts need.
"""

import argparse
import json
import struct
import sys
import unicodedata
import zlib

from bffnt import Font, sections
from build_mod import sarc_replace, yaz0_compress
from extract import ROOT, TOKEN, FormatError, msbt_files, parse_msbt, sarc_files, yaz0_decompress
from glyphs import Composer

FONTS = ("CKingMsg", "CKingMain", "CKingMainL")
PREVIEW = ["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"]
MARGIN = 8
SAMPLES = ["Ngày xửa ngày xưa, có một vương quốc ẩn giấu",
           "quyền năng của các vị thần. Lễ hội bắt đầu!",
           "Nghỉ ngơi đi, chiếc thuyền đỏ sẽ đưa cậu đi.",
           "Gửi lưu cứu mứt, ngửi mưa, người ơi, bớt",
           "SỨT MƯU CỬU - THANH KIẾM BẬC THẦY - ĐẢO TIỀN ĐỒN"]

# CKingMainL has room for few letters, so it gets only those of its texts: pause, game over and the boat race.
LARGE_SAMPLES = ["Tạm dừng", "KẾT THÚC", "XUẤT PHÁT!", "Hoàn hảo!", "Không thắng được Rupee nào..."]


def vietnamese_letters():
    """Return the 67 accented letters of each case, lower case first."""
    tones = ["", "\u0300", "\u0301", "\u0309", "\u0303", "\u0323"]
    lower = [unicodedata.normalize("NFC", base + tone) for base in "aăâeêioôơuưy" for tone in tones
             if tone or base not in "aeiouy"] + ["đ"]
    return lower + [letter.upper() for letter in lower]


def used_characters(pack, font_name):
    """Return every character in the messages, and in the layouts' default texts in this font."""
    used = set()
    for member in pack.values():
        for name, data in sarc_files(yaz0_decompress(member)).items():
            if name.endswith(".msbt"):
                for message in parse_msbt(data)["messages"]:
                    used.update(TOKEN.sub("", message["text"]))
            elif name.endswith(".bflyt"):
                used.update(layout_text(data, font_name))
    return used


def layout_text(layout, font_name):
    """Return the default texts of a layout that are shown in this font, joined."""
    if layout[:6] != b"FLYT\xfe\xff":
        raise FormatError("not a big-endian layout")
    texts, fonts = [], []
    pos = struct.unpack_from(">H", layout, 6)[0]
    while pos < len(layout):
        magic, size = struct.unpack_from(">4sI", layout, pos)
        if size < 8:
            raise FormatError("a layout section has a bad size")
        if magic == b"fnl1":
            count = struct.unpack_from(">H", layout, pos + 8)[0]
            # Offsets count from the list itself.
            fonts = [layout[pos + 12 + start:pos + size].split(b"\0")[0].decode("ascii").removesuffix(".bffnt")
                     for start in struct.unpack_from(f">{count}I", layout, pos + 12)]
        if magic == b"txt1" and fonts[struct.unpack_from(">H", layout, pos + 0x5A)[0]] == font_name:
            # The text runs from its offset to the end of the section.
            start = struct.unpack_from(">I", layout, pos + 0x64)[0]
            texts.append(layout[pos + start:pos + size].decode("utf-16-be", errors="replace"))
        pos += size
    return "".join(texts)


def add_letters(font, recipe, used):
    """Add the letters of the recipe to the font. Return {letter: (pixel rows, width)} and the replaced characters."""
    composer = Composer(font, recipe)
    # Compose everything first, because drawing may overwrite a cell.
    glyphs = {letter: composer.glyph(letter) for letter in recipe["letters"]}
    present = glyphs.keys() & font.characters.keys()
    if present:
        raise ValueError(f"the font already has {''.join(sorted(present))}")
    # The last ones go first: kanji, katakana, hiragana
    unused = sorted(c for c in font.characters
                    if ("\u4e00" <= c <= "\u9fff" or "\u3041" <= c <= "\u3096" or "\u30a1" <= c <= "\u30fa")
                    and c not in used)
    replaced = []
    for letter, (rows, width) in glyphs.items():
        if len(font.widths) < font.cell_count:
            cell = len(font.widths)
            font.widths.append(width)
        elif unused:
            replaced.append(unused.pop())
            cell = font.characters.pop(replaced[-1])
            font.widths[cell] = width
        else:
            raise ValueError("no cell is left for more letters")
        font.characters[letter] = cell
        font.draw(cell, rows)
    return glyphs, replaced


def check_font(before, after, letters, replaced):
    """Raise FormatError unless the font data differs only by the letters and the replaced characters."""
    old, new = Font(before), Font(after)
    if new.characters.keys() != old.characters.keys() - set(replaced) | letters.keys():
        raise FormatError("the new font has other characters than planned")
    for character, cell in old.characters.items():
        if character not in replaced and (new.characters[character] != cell or new.widths[cell] != old.widths[cell]
                                          or new.glyph(cell) != old.glyph(cell)):
            raise FormatError(f"{character!r} was changed by mistake")
    for letter, (rows, width) in letters.items():
        if new.widths[new.characters[letter]] != width:
            raise FormatError(f"{letter} has the wrong width")
        drawn = new.glyph(new.characters[letter])
        # The texture format loses most where two glyphs share a block: up to 77 in a few edge pixels.
        if max(abs(a - b) for r, q in zip(rows, drawn) for a, b in zip(r, q)) > 80:
            raise FormatError(f"{letter} does not read back as drawn")
    # Sheet size, sheet count, format and position
    sheets = [next(data[pos:pos + 32] for magic, pos, _ in sections(data) if magic == b"TGLP")
              for data in (before, after)]
    if sheets[0] != sheets[1]:
        raise FormatError("the sheets changed their layout")


def text_image(font, lines):
    """Return (width, height, 8-bit pixels) of the lines, spaced by the font's width table."""
    placed = []
    width = 0
    for row, line in enumerate(lines):
        pen = MARGIN
        for character in line:
            index = font.characters[character]
            left, _, advance = font.widths[index]
            placed.append((pen + left, MARGIN + row * (font.cell_height + MARGIN), index))
            pen += advance
        width = max(width, pen + font.cell_width)
    height = MARGIN + len(lines) * (font.cell_height + MARGIN)
    pixels = bytearray(width * height)
    for left, top, index in placed:
        for y, row in enumerate(font.glyph(index), top):
            for x, value in enumerate(row, left):
                # Outlines of neighbouring letters overlap.
                pixels[y * width + x] = max(pixels[y * width + x], value)
    return width, height, bytes(pixels)


def png(width, height, pixels):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\0" + pixels[y * width:(y + 1) * width] for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def main():
    parser = argparse.ArgumentParser(description="Add the Vietnamese letters to the game's fonts.")
    parser.add_argument("--write", action="store_true", help="also write dist/fonts for build_mod.py")
    args = parser.parse_args()
    path = ROOT / "original/permanent_2d_UsEnglish.pack"
    if not path.is_file():
        sys.exit(f"Pack not found: {path}")
    previews, out = ROOT / "dist/preview", ROOT / "dist/fonts"
    previews.mkdir(parents=True, exist_ok=True)
    try:
        recipes = json.loads((ROOT / "fonts/offsets.json").read_text(encoding="utf-8"))
        pack = sarc_files(path.read_bytes())
        built = {}
        for name in FONTS:
            member = pack[f"{name}_bffnt.szs"]
            archive = yaz0_decompress(member)
            data = sarc_files(archive)[f"{name}.bffnt"]
            font = Font(data)
            if font.to_bytes() != data:
                raise FormatError(f"{name} does not come back byte for byte")
            lines = PREVIEW
            if name in recipes:
                letters, replaced = add_letters(font, recipes[name], used_characters(pack, name))
                new = font.to_bytes()
                check_font(data, new, letters, replaced)
                font = Font(new)
                large = name == "CKingMainL"
                samples = LARGE_SAMPLES if large else SAMPLES
                wanted = list(recipes[name]["letters"]) if large else vietnamese_letters()
                missing = [letter for letter in wanted if letter not in font.characters]
                missing += sorted(set("".join(samples)) - font.characters.keys())
                if missing:
                    raise ValueError(f"{name} has no {''.join(missing)}")
                lines = PREVIEW + [" ".join(wanted[i:i + 23]) for i in range(0, len(wanted), 23)] + samples
                built[f"{name}_bffnt.szs"] = yaz0_compress(sarc_replace(archive, {f"{name}.bffnt": new}), member[8:16])
                print(f"{name}: {len(letters)} new letters, {len(replaced)} of them in cells of unused kanji and kana")
            else:
                print(f"{name}: no letters yet")
            (previews / f"{name}.png").write_bytes(png(*text_image(font, lines)))
    except (FormatError, LookupError, ValueError, OSError, RecursionError, ZeroDivisionError,
            struct.error) as error:
        sys.exit(f"Error: cannot build the fonts: {error!r}")
    print(f"Previews: {previews}")
    if args.write:
        out.mkdir(parents=True, exist_ok=True)
        for name, data in built.items():
            (out / name).write_bytes(data)
        print(f"Fonts: {out}")


if __name__ == "__main__":
    main()
