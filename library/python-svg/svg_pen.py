"""Small SVG drawing examples. Importing this file writes nothing."""
from math import hypot
from pathlib import Path
from xml.etree import ElementTree as ET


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
        return f"{point[0]:.3f} {point[1]:.3f}"
    return path(parent, f"M{xy(start)} C{xy(a)} {xy(b)} {xy(end)}",
                stroke=color, width=width)


def faux_g_pen(parent, points, color, width=4, spread=(12, 12), dry=False):
    """Shift both controls perpendicular to the chord. Keep both ends fixed."""
    start, a, b, end = points
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = hypot(dx, dy)
    if not length or width <= 0 or min(spread) < 0:
        raise ValueError("Use distinct endpoints, positive width and nonnegative spread")
    nx, ny = -dy / length, dx / length

    def shift(point, distance):
        return point[0] + nx * distance, point[1] + ny * distance

    # Both profiles retain the two outer paths and the centre path.
    offsets = (-3, -2.7, -2.1, 0, .5, .8, 3) if dry else range(-3, 4)
    for step in offsets:
        left = shift(a, spread[0] * step / 3)
        right = shift(b, spread[1] * step / 3)
        cubic(parent, (start, left, right, end), color, width)


def save(root, filename):
    ET.indent(root)
    ET.ElementTree(root).write(filename, encoding="utf-8", xml_declaration=True)


def demo(output):
    root = canvas(900, 220, "One curve drawn with a uniform stroke, Faux G-Pen and dry brush")
    path(root, "M0 0H900V220H0Z", fill="#fffaf0")
    path(root, "M300 24V196 M600 24V196", stroke="#dfd7c8")
    curve = ((34, 125), (102, -52), (177, 206), (266, 41))
    for i, label in enumerate(("Uniform", "Faux G-Pen", "Kasure")):
        layer = group(root, ("uniform", "pen", "dry")[i], x=300*i)
        ink = "#203c41"
        if i == 0:
            cubic(layer, curve, ink, 5)
        else:
            faux_g_pen(layer, curve, ink, width=5, spread=(11, 22), dry=i == 2)
        ET.SubElement(layer, "text", x="150", y="186", fill="#93442a",
                      **{"font-family": "Georgia, serif", "font-size": "22",
                         "text-anchor": "middle"}).text = label
    save(root, output)


if __name__ == "__main__":
    output = Path("scratch/python-svg/strokes.svg")
    output.parent.mkdir(parents=True, exist_ok=True)
    demo(output)
