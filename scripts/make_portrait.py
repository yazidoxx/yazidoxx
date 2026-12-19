#!/usr/bin/env python3
"""Turn a square portrait on a light background into ASCII rows (data/portrait.txt).

    pip install Pillow
    python scripts/make_portrait.py path/to/photo.png
"""
import pathlib
import sys

from PIL import Image, ImageFilter

COLS = 170
ROW_RATIO = 0.5          # character cells are about twice as tall as they are wide
RAMP = " .:-=+*cs#%@"    # sparse (light) to dense (dark)
BACKGROUND = 0.70        # anything lighter than this is left blank

ROOT = pathlib.Path(__file__).resolve().parent.parent


def largest_shape(lines):
    """Blank everything not connected to the biggest shape (background specks)."""
    cells = {(x, y) for y, l in enumerate(lines) for x, c in enumerate(l) if c != " "}
    best = set()
    while cells:
        todo = [cells.pop()]
        shape = set(todo)
        while todo:
            x, y = todo.pop()
            for n in [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]:
                if n in cells:
                    cells.remove(n)
                    shape.add(n)
                    todo.append(n)
        best = max(best, shape, key=len)
    return ["".join(c if (x, y) in best else " " for x, c in enumerate(l)) for y, l in enumerate(lines)]


def main(path):
    photo = Image.open(path).convert("RGBA")
    flat = Image.new("RGBA", photo.size, "white")
    flat.alpha_composite(photo)
    w, h = flat.size
    flat = flat.crop((int(w * 0.2), int(h * 0.21), int(w * 0.8), int(h * 0.94)))
    grey = flat.convert("L").filter(ImageFilter.UnsharpMask(radius=5, percent=140, threshold=2))
    rows = round(COLS * grey.height / grey.width * ROW_RATIO)
    grey = grey.resize((COLS, rows), Image.LANCZOS)

    lines = []
    for y in range(rows):
        line = ""
        for x in range(COLS):
            light = grey.getpixel((x, y)) / 255
            dark = max(0.0, 1 - light / BACKGROUND)
            line += RAMP[min(len(RAMP) - 1, round(min(1, dark * 1.3) ** 1.8 * (len(RAMP) - 1)))]
        lines.append(line)
    lines = largest_shape(lines)
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    out = ROOT / "data" / "portrait.txt"
    out.write_text("\n".join(lines) + "\n")
    print(f"{out}: {len(lines)} rows x {COLS} columns")


if __name__ == "__main__":
    main(sys.argv[1])
