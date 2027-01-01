"""Compose Vietnamese letters from the glyphs of a game font.

A shape is the white part of a glyph, as {(x, y): 0..1} in the pixels of its cell. Shapes are merged first, and
then the gray outline is drawn around the result, so that a letter and its marks look like one glyph.

Each font in fonts/offsets.json has:
  "outline"  width of the gray outline in pixels
  "marks"    {name: how to get the mark}, one of
               {"from": character, "box": [left, top, right, bottom], "size": [width, height]}
                 part of a glyph; the optional box cuts it out (right and bottom excluded), and the optional
                 size scales it
               {"stroke": [[x, y], ...], "width": [start, end]}
                 a curve through the points, with the line width at both ends
  "letters"  {letter: {"base": character, "marks": [[mark, x, y], ...], "advance": n, "squeeze": n, "cut": n}}
               x and y are the left and top of the mark's white part in the cell of the base. The base can be
               a letter from this list. "advance" adds space after the letter, and "squeeze" makes the base
               that many pixels shorter. "cut" removes the base above that row, such as the dot of an i. All three
               are optional.
"""

import math

GRAY = 128


def shape_of(rows):
    """Return the white part of a glyph's pixel rows."""
    return {(x, y): (value - GRAY) / (255 - GRAY)
            for y, row in enumerate(rows) for x, value in enumerate(row) if value > GRAY + 8}


def corner(shape):
    """Return the left and top of the pixels that are at least half white."""
    solid = [at for at, value in shape.items() if value >= 0.5]
    return min(x for x, _ in solid), min(y for _, y in solid)


def moved(shape, dx, dy):
    return {(x + dx, y + dy): value for (x, y), value in shape.items()}


def merged(*shapes):
    out = {}
    for shape in shapes:
        for at, value in shape.items():
            out[at] = max(value, out.get(at, 0))
    return out


def scaled(shape, width, height):
    """Return the shape resampled to the given size, with its top left at 0, 0."""
    left, top = min(x for x, _ in shape), min(y for _, y in shape)
    across = (max(x for x, _ in shape) + 1 - left) / width
    down = (max(y for _, y in shape) + 1 - top) / height

    def covered(start, step):
        """Return the pixels under one new pixel, with their shares of it."""
        return [(i, (min(i + 1, start + step) - max(i, start)) / step)
                for i in range(int(start), math.ceil(start + step - 1e-9))]
    out = {}
    for y in range(height):
        for x in range(width):
            value = sum(shape.get((left + i, top + j), 0) * a * b
                        for j, b in covered(y * down, down) for i, a in covered(x * across, across))
            if value > 0.05:
                out[x, y] = value
    return out


def stroke(points, widths):
    """Return a smooth curve through the points, whose line width goes from widths[0] to widths[1]."""
    padded = [points[0], *points, points[-1]]
    spots = []
    steps = 12 * (len(points) - 1)
    for n in range(steps + 1):
        i, t = min(n // 12, len(points) - 2), n / 12
        t -= i
        a, b, c, d = padded[i:i + 4]
        # Catmull-Rom spline
        x, y = (((2 * q) + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) / 2
                for p, q, r, s in zip(a, b, c, d))
        spots.append((x, y, (widths[0] + (widths[1] - widths[0]) * n / steps) / 2))
    edge = max(widths) / 2 + 1
    out = {}
    for y in range(math.floor(min(p[1] for p in spots) - edge), math.ceil(max(p[1] for p in spots) + edge) + 1):
        for x in range(math.floor(min(p[0] for p in spots) - edge), math.ceil(max(p[0] for p in spots) + edge) + 1):
            value = max(radius + 0.5 - math.dist((x, y), (sx, sy)) for sx, sy, radius in spots)
            if value > 0.05:
                out[x, y] = min(value, 1)
    return out


def outlined(shape, outline):
    """Return {(x, y): gray value} of a shape with its outline."""
    reach = math.ceil(outline)
    around = [(x, y, min(1, outline + 0.5 - math.hypot(x, y)))
              for y in range(-reach, reach + 1) for x in range(-reach, reach + 1)
              if math.hypot(x, y) < outline + 0.5]
    alpha = {}
    for (x, y), value in shape.items():
        for dx, dy, weight in around:
            at = x + dx, y + dy
            if value * weight > alpha.get(at, 0):
                alpha[at] = value * weight
    return {at: round(GRAY * value + (255 - GRAY) * shape.get(at, 0)) for at, value in alpha.items()
            if GRAY * value >= 1}


class Composer:
    """Compose the letters of one font from its entry in fonts/offsets.json."""

    def __init__(self, font, recipe):
        self.font = font
        self.recipe = recipe
        self._marks = {name: self._mark(mark) for name, mark in recipe["marks"].items()}

    def _mark(self, mark):
        if "stroke" in mark:
            shape = stroke(mark["stroke"], mark["width"])
        else:
            shape = self._original(mark["from"])
            if "box" in mark:
                left, top, right, bottom = mark["box"]
                shape = {(x, y): v for (x, y), v in shape.items() if left <= x < right and top <= y < bottom}
            if "size" in mark:
                shape = scaled(shape, *mark["size"])
        left, top = corner(shape)
        return moved(shape, -left, -top)

    def _original(self, character):
        return shape_of(self.font.glyph(self.font.characters[character]))

    def _compose(self, character):
        """Return (shape, left bearing, advance)."""
        letter = self.recipe["letters"].get(character)
        if letter is None:
            left, _, advance = self.font.widths[self.font.characters[character]]
            return self._original(character), left, advance
        shape, left, advance = self._compose(letter["base"])
        shape = {at: value for at, value in shape.items() if at[1] >= letter.get("cut", 0)}
        if letter.get("squeeze"):
            x, y = min(x for x, _ in shape), min(y for _, y in shape)
            width = max(x for x, _ in shape) + 1 - x
            height = max(y for _, y in shape) + 1 - y - letter["squeeze"]
            shape = moved(scaled(shape, width, height), x, y + letter["squeeze"])
        if any(type(at) is not int for _, *place in letter["marks"] for at in place):
            raise ValueError(f"{character}: mark positions must be whole pixels")
        marks = [moved(self._marks[name], x, y) for name, x, y in letter["marks"]]
        return merged(shape, *marks), left, advance + letter.get("advance", 0)

    def glyph(self, character):
        """Return (pixel rows of the cell, (left bearing, glyph width, advance))."""
        shape, left, advance = self._compose(character)
        pixels = outlined(shape, self.recipe["outline"])
        # Ink that is too faint to see may be cut off.
        seen = [at for at, value in pixels.items() if value >= GRAY / 4]
        start, width = min(x for x, _ in seen), max(x for x, _ in seen) + 1
        cell_width, cell_height = self.font.cell_width, self.font.cell_height
        if width - start > cell_width or min(y for _, y in seen) < 0 or max(y for _, y in seen) >= cell_height:
            raise ValueError(f"{character} does not fit its cell: x {start} to {width - 1}, "
                             f"y {min(y for _, y in seen)} to {max(y for _, y in seen)}")
        rows = [bytes(pixels.get((x + start, y), 0) for x in range(cell_width)) for y in range(cell_height)]
        return rows, (left + start, width - start, advance)
