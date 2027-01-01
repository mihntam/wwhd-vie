"""Read and write the big-endian BFFNT fonts of the game.

A Font holds its sheets as upright 8-bit images. to_bytes() puts every 4x4 block back in its place
and encodes only those whose pixels were changed, because encoding can lose a little precision. An unchanged
font comes back byte for byte.
docs/pack-findings.md describes the sheet layout.
"""

import struct
from functools import lru_cache

from extract import FormatError

BC4 = 12


def characters(bffnt):
    """Return {character: glyph index}."""
    found = {}
    for magic, pos, size in sections(bffnt):
        if magic != b"CMAP":
            continue
        first, last, method = struct.unpack_from(">3H", bffnt, pos + 8)
        data = pos + 20
        if method == 0:
            offset = struct.unpack_from(">H", bffnt, data)[0]
            pairs = [(code, code - first + offset) for code in range(first, last + 1)]
        elif method == 1:
            pairs = enumerate(struct.unpack_from(f">{last - first + 1}H", bffnt, data), first)
        else:
            count = struct.unpack_from(">H", bffnt, data)[0]
            pairs = struct.iter_unpack(">2H", bffnt[data + 2:data + 2 + 4 * count])
        found.update((chr(code), glyph) for code, glyph in pairs if glyph != 0xFFFF)
    return found


def sections(bffnt):
    """Yield (magic, position, size) of every section."""
    if bffnt[:6] != b"FFNT\xfe\xff":
        raise FormatError("not a big-endian BFFNT font")
    pos = struct.unpack_from(">H", bffnt, 6)[0]
    while pos < len(bffnt):
        if pos + 8 > len(bffnt):
            raise FormatError("truncated font section")
        magic, size = struct.unpack_from(">4sI", bffnt, pos)
        if size < 8 or pos + size > len(bffnt):
            raise FormatError(f"font section {magic} has a bad size")
        yield magic, pos, size
        pos += size


def block_addresses(columns, rows, sheet):
    """Return the byte offset of each 8-byte block of a sheet, row by row.

    This is the Wii U's 2D tiling with 2 pipes and 4 banks. The sheets are the slices of one array texture,
    and each slice uses the next bank.
    """
    addresses = []
    for y in range(rows):
        for x in range(columns):
            pipe = (x >> 3 ^ y >> 3) & 1
            bank = (x >> 3 ^ y >> 5) & 1 | (x >> 4 ^ y >> 4) << 1 & 2
            bank = (bank ^ sheet) & 3
            in_tile = (x & 1 | (y & 1) << 1 | (x & 6) << 1 | (y & 6) << 3) * 8
            macro_tile = (x // 32 + y // 16 * (columns // 32)) * 4096
            offset = in_tile + macro_tile // 8
            addresses.append((offset & ~0xFF) << 3 | bank << 9 | pipe << 8 | offset & 0xFF)
    return addresses


def levels(a, b):
    """Return the 8 values that a BC4 block with the end points a and b can hold."""
    if a > b:
        return [a, b, *(((7 - i) * a + i * b) // 7 for i in range(1, 7))]
    return [a, b, *(((5 - i) * a + i * b) // 5 for i in range(1, 5)), 0, 255]


@lru_cache(maxsize=None)
def decode_block(block):
    """Return the 16 pixels of a BC4 block."""
    values = levels(block[0], block[1])
    indices = int.from_bytes(block[2:], "little")
    return bytes(values[indices >> 3 * i & 7] for i in range(16))


def encode_block(pixels, original):
    """Return a BC4 block for 16 pixels that replaces the original block.

    Pixels that did not change stay exact, because they can belong to another glyph. Changed pixels get the
    nearest value that this allows.
    """
    kept = [p == q for p, q in zip(pixels, decode_block(original))]
    def encode(pairs):
        best = None
        for a, b in pairs:
            values = levels(a, b)
            indices = [min(range(8), key=lambda i: abs(values[i] - p)) for p in pixels]
            errors = [abs(values[i] - p) for i, p in zip(indices, pixels)]
            score = any(e for e, keep in zip(errors, kept) if keep), sum(e * e for e in errors)
            if best is None or score < best[0]:
                best = score, max(errors), bytes([a, b]), indices
        return best

    inner = [p for p in pixels if 0 < p < 255] or [0]
    # The original end points can always reproduce the unchanged pixels.
    pairs = [(max(pixels), min(pixels)), (min(inner), max(inner)), (original[0], original[1])]
    best = encode(pairs)
    if best[1] > 16:
        # Slow, but rare: two glyphs share the block and need different values.
        ends = {*pixels, *levels(original[0], original[1])}
        best = encode(pairs + [(a, b) for a in ends for b in ends])
    _, _, ends, indices = best
    return ends + sum(i << 3 * n for n, i in enumerate(indices)).to_bytes(6, "little")


class Font:
    """characters is {character: glyph index}; widths is a list of (left, glyph width, advance) per glyph.

    Both can be changed. to_bytes() then writes new tables and keeps the sheets where they are.
    """

    def __init__(self, data):
        self._data = data
        try:
            self._read()
        except struct.error:
            raise FormatError("truncated font") from None

    def _read(self):
        data = self._data
        self.characters = characters(data)
        found = {magic: pos for magic, pos, _ in sections(data)}
        if not {b"TGLP", b"CWDH"} <= found.keys():
            raise FormatError("the font has no glyph sheets or widths")
        (self.cell_width, self.cell_height, sheet_count, _, self._sheet_size, self.baseline, texture_format,
         self._columns, self._rows, self.sheet_width, self.sheet_height,
         self._start) = struct.unpack_from(">4BI6HI", data, found[b"TGLP"] + 8)
        if (texture_format != BC4 or self.sheet_width % 128 or self.sheet_height % 64
                or self._sheet_size != self.sheet_width * self.sheet_height // 2):
            raise FormatError("unsupported font sheets")
        if self._start + sheet_count * self._sheet_size > len(data):
            raise FormatError("truncated font sheets")
        if (self._columns * (self.cell_width + 1) > self.sheet_width
                or self._rows * (self.cell_height + 1) > self.sheet_height):
            raise FormatError("the glyph cells do not fit the sheets")
        self.cell_count = sheet_count * self._columns * self._rows

        first, last, following = struct.unpack_from(">2HI", data, found[b"CWDH"] + 8)
        if first or following:
            raise FormatError("unsupported width table")
        self.widths = [struct.unpack_from(">b2B", data, found[b"CWDH"] + 16 + 3 * i) for i in range(last + 1)]
        self._read_tables = dict(self.characters), list(self.widths)
        self._addresses = [block_addresses(self.sheet_width // 4, self.sheet_height // 4, i)
                           for i in range(sheet_count)]
        self.sheets = [self._read_sheet(i) for i in range(sheet_count)]

    def _blocks(self, sheet):
        """Yield (byte offset of the block in the font, offsets of its 4 pixel rows in the image)."""
        width = self.sheet_width
        for i, address in enumerate(self._addresses[sheet]):
            row, column = divmod(i, width // 4)
            # Sheets are stored upside down.
            lowest = (self.sheet_height - 1 - 4 * row) * width + 4 * column
            yield (self._start + sheet * self._sheet_size + address,
                   (lowest, lowest - width, lowest - 2 * width, lowest - 3 * width))

    def _read_sheet(self, sheet):
        image = bytearray(self.sheet_width * self.sheet_height)
        for at, rows in self._blocks(sheet):
            pixels = decode_block(self._data[at:at + 8])
            for i, row in enumerate(rows):
                image[row:row + 4] = pixels[4 * i:4 * i + 4]
        return image

    def to_bytes(self):
        out = bytearray(self._data)
        for sheet, image in enumerate(self.sheets):
            start = self._start + sheet * self._sheet_size
            # Start from an empty sheet, so that a block address that is wrong or missing shows.
            out[start:start + self._sheet_size] = bytes(self._sheet_size)
            for at, rows in self._blocks(sheet):
                original = self._data[at:at + 8]
                pixels = b"".join(image[row:row + 4] for row in rows)
                out[at:at + 8] = original if pixels == decode_block(original) else encode_block(pixels, original)
        return bytes(out) if (self.characters, self.widths) == self._read_tables else self._with_tables(out)

    def _with_tables(self, font):
        """Return the font with its width table and character tables written anew."""
        if len(self.widths) > self.cell_count:
            raise ValueError("more widths than glyph cells")
        if any(not 0 <= glyph < len(self.widths) for glyph in self.characters.values()):
            raise ValueError("a character has no glyph width")
        left = {ord(character): glyph for character, glyph in self.characters.items()}
        if any(code > 0xFFFF for code in left):
            raise ValueError("the font format has no characters above U+FFFF")
        out = bytearray()
        tables = {b"CWDH": [], b"CMAP": []}
        found = list(sections(self._data))
        last_map = max(pos for magic, pos, _ in found if magic == b"CMAP")
        out += font[:found[0][1]]
        for magic, pos, size in found:
            if magic == b"CWDH":
                body = struct.pack(">2HI", 0, len(self.widths) - 1, 0)
                body += b"".join(struct.pack(">b2B", *width) for width in self.widths)
            elif magic == b"CMAP":
                body = self._character_table(pos, size, left, pos == last_map)
            else:
                out += font[pos:pos + size]
                continue
            tables[magic].append(len(out))
            body += bytes(-len(body) % 4)
            out += magic + struct.pack(">I", 8 + len(body)) + body
        # Pointers lead to the content of a section, 8 bytes after its start.
        for at, following in zip(tables[b"CMAP"], tables[b"CMAP"][1:] + [None]):
            struct.pack_into(">I", out, at + 16, following + 8 if following else 0)
        info = next(pos for magic, pos, _ in found if magic == b"FINF")
        struct.pack_into(">2I", out, info + 24, tables[b"CWDH"][0] + 8, tables[b"CMAP"][0] + 8)
        struct.pack_into(">I", out, 12, len(out))
        return bytes(out)

    def _character_table(self, pos, size, left, is_last):
        """Return the body of one character table, and take its characters out of left.

        Tables keep their ranges. The last one lists all characters that the others do not cover.
        """
        first, last, method = struct.unpack_from(">3H", self._data, pos + 8)
        if method == 2 and not is_last or is_last and method != 2:
            raise FormatError("unsupported character tables")
        if is_last:
            pairs = sorted(left.items())
            return (struct.pack(">4HIH", first, last, 2, 0, 0, len(pairs))
                    + b"".join(struct.pack(">2H", *pair) for pair in pairs))
        glyphs = [left.pop(code, 0xFFFF) for code in range(first, last + 1)]
        if glyphs == list(range(glyphs[0], glyphs[0] + len(glyphs))):
            return struct.pack(">4HIH", first, last, 0, 0, 0, glyphs[0])
        return struct.pack(f">4HI{len(glyphs)}H", first, last, 1, 0, 0, *glyphs)

    def _cell(self, index):
        """Return (sheet image, offset of the first pixel of each row of the cell)."""
        if not 0 <= index < self.cell_count:
            raise ValueError(f"no glyph cell {index}")
        sheet, cell = divmod(index, self._columns * self._rows)
        row, column = divmod(cell, self._columns)
        # Each cell follows a 1 pixel gap.
        top, left = row * (self.cell_height + 1) + 1, column * (self.cell_width + 1) + 1
        return self.sheets[sheet], [y * self.sheet_width + left for y in range(top, top + self.cell_height)]

    def glyph(self, index):
        """Return the pixel rows of a glyph cell, from top to bottom."""
        image, rows = self._cell(index)
        return [bytes(image[row:row + self.cell_width]) for row in rows]

    def draw(self, index, pixels):
        """Replace a glyph cell. to_bytes() stores it with a small loss, and the other cells exactly."""
        image, rows = self._cell(index)
        if len(pixels) != self.cell_height or any(len(row) != self.cell_width for row in pixels):
            raise ValueError("the glyph does not have the size of a cell")
        for row, line in zip(rows, pixels):
            image[row:row + self.cell_width] = line
