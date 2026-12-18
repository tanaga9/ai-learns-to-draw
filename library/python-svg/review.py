"""Matched SVG review views. Requires Pillow and the rsvg-convert executable."""

from io import BytesIO
from pathlib import Path
from subprocess import run

from PIL import Image, ImageChops


def render(svg, *, scale=1):
    if type(scale) is not int or scale < 1:
        raise ValueError("Use a positive integer scale")
    result = run(
        ["rsvg-convert", "-z", str(scale), str(Path(svg).resolve())],
        capture_output=True,
        check=True,
    )
    with Image.open(BytesIO(result.stdout)) as image:
        return image.convert("RGBA")


def bounds_box(bounds, scale, size):
    x, y, w, h = bounds
    if any(type(n) is not int for n in (x, y, w, h)) or min(x, y) < 0 or min(w, h) <= 0:
        raise ValueError("Use integer x, y, width, height with positive dimensions")
    box = (x * scale, y * scale, (x + w) * scale, (y + h) * scale)
    if box[2] > size[0] or box[3] > size[1]:
        raise ValueError("Bounds extend beyond image")
    return box


def render_crop(svg, bounds, *, scale=1):
    image = render(svg, scale=scale)
    return image.crop(bounds_box(bounds, scale, image.size))


def compare_crops(svgs, bounds, *, scale=1):
    """Compose left to right with identical framing in native pixel coordinates."""
    paths = list(svgs)
    if len(paths) < 2:
        raise ValueError("Supply at least two renders")
    first = render(paths[0], scale=scale)
    size = first.size
    box = bounds_box(bounds, scale, size)
    w, h = box[2] - box[0], box[3] - box[1]
    board = Image.new("RGBA", (w * len(paths), h))
    board.paste(first.crop(box))
    first.close()
    for i, path in enumerate(paths[1:], 1):
        with render(path, scale=scale) as image:
            if image.size != size:
                raise ValueError("Mismatched dimensions")
            board.paste(image.crop(box), (i * w, 0))
    return board


def difference_bounds(before, after, *, ignore=()):
    """Return changed (x,y,width,height) outside ignored rectangles, or None."""
    if before.size != after.size:
        raise ValueError("Mismatched dimensions")
    diff = ImageChops.difference(before.convert("RGBA"), after.convert("RGBA"))
    for rect in ignore:
        diff.paste((0, 0, 0, 0), bounds_box(rect, 1, diff.size))
    box = diff.getbbox(alpha_only=False)
    if box:
        x, y, right, bottom = box
        return x, y, right - x, bottom - y
    return None
