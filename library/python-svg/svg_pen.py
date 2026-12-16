"""Small SVG drawing examples. Importing this file writes nothing."""
from math import ceil, hypot, isfinite
from pathlib import Path
from xml.etree import ElementTree as ET

MAX_SOLID_STRANDS = 1025  # One centre line and up to 512 pairs.


def canvas(width, height, title):
    root = ET.Element("svg", xmlns="http://www.w3.org/2000/svg",
                      viewBox=f"0 0 {width} {height}", width=str(width), height=str(height))
    ET.SubElement(root, "title").text = title
    return root


def group(parent, name, x=0, y=0):
    return ET.SubElement(parent, "g", id=name, transform=f"translate({x} {y})")


def path(parent, d, *, stroke="none", width=1, fill="none"):
    return ET.SubElement(parent, "path", d=d, stroke=stroke, fill=fill,
                         **{"stroke-width": str(width), "stroke-linecap": "round"})


def cubic(parent, points, color, width):
    start, a, b, end = points
    def xy(point):
        return f"{point[0]} {point[1]}"
    return path(parent, f"M{xy(start)} C{xy(a)} {xy(b)} {xy(end)}",
                stroke=color, width=width)


def faux_g_pen(parent, points, color, width=4, spread=(12, 12), dry=False):
    """Shift both controls perpendicular to the chord. Keep both ends fixed."""
    start, a, b, end = points
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = hypot(dx, dy)
    if not all(isfinite(value) for value in (length, width, *spread)):
        raise ValueError("Use finite chord length, width and spread")
    if not length or width <= 0 or min(spread) < 0:
        raise ValueError("Use distinct endpoints, positive width and nonnegative spread")
    nx, ny = -dy / length, dx / length

    def shift(point, distance):
        return point[0] + nx * distance, point[1] + ny * distance

    if dry:
        # Cluster the interior strands while preserving both edges.
        offsets = (-1, -.9, -.7, 0, 1 / 6, 4 / 15, 1)
    else:
        # The controls contribute 3t(1-t), at most 3/4.
        # Leave 15% overlap at the widest possible spacing for antialiasing.
        required = (max(spread) / width) * (.75 / .85)
        # Reject excessive ratios (including overflow to infinity) before ceil.
        if required > MAX_SOLID_STRANDS // 2:
            raise ValueError(f"Solid mark exceeds {MAX_SOLID_STRANDS} strands. "
                             "Increase width or reduce spread.")
        half_steps = ceil(required)
        divisor = max(1, half_steps)
        offsets = (step / divisor for step in range(-half_steps, half_steps + 1))

    for offset in offsets:
        left = shift(a, spread[0] * offset)
        right = shift(b, spread[1] * offset)
        cubic(parent, (start, left, right, end), color, width)


def save(root, filename):
    ET.indent(root)
    ET.ElementTree(root).write(filename, encoding="utf-8", xml_declaration=True)


def demo(output):
    root = canvas(900, 220, "One curve drawn with a uniform stroke, Faux G-Pen and dry brush")
    path(root, "M0 0H900V220H0Z", fill="#fffaf0")
    path(root, "M300 24V196 M600 24V196", stroke="#dfd7c8")
    curve = ((34, 114), (94, 27), (190, 43), (266, 126))
    for i, label in enumerate(("Uniform", "Faux G-Pen", "Kasure")):
        layer = group(root, ("uniform", "pen", "dry")[i], x=300*i)
        ink = "#203c41"
        if i == 0:
            cubic(layer, curve, ink, 2.75)
        else:
            faux_g_pen(layer, curve, ink, width=2.75, spread=(8, 16), dry=i == 2)
        ET.SubElement(layer, "text", x="150", y="186", fill="#93442a",
                      **{"font-family": "Georgia, serif", "font-size": "22",
                         "text-anchor": "middle"}).text = label
    save(root, output)


if __name__ == "__main__":
    output = Path("scratch/python-svg/strokes.svg")
    output.parent.mkdir(parents=True, exist_ok=True)
    demo(output)
