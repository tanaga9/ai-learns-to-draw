"""Compare identical wave centre lines with two choices of ink."""

from pathlib import Path
from xml.etree import ElementTree as ET

from linework import stroke
from linework.afc import fit_path
from svg_pen import canvas, group, path, save

SEA = "#103e50"
SUN = "#c1522c"
# Guide, individual uniform width, peak width, nib, peak position.
SWELLS = (
    ("M32 157 C127 160 133 49 236 96", 6, 10, 1.6, 0.61),
    ("M236 96 C207 94 180 120 201 145 C227 178 314 103 378 142", 5, 9, 1.5, 0.66),
    ("M54 179 C135 178 134 111 193 99", 2.6, 4.8, 1, 0.42),
    ("M116 185 C149 171 153 138 170 127", 2, 3.6, 0.9, 0.51),
    ("M171 151 C201 220 315 130 366 163", 3.8, 6.5, 1.2, 0.35),
    ("M247 189 Q295 164 331 179", 2.2, 4, 0.9, 0.64),
)


def demo():
    page = canvas(
        820, 258, "Waves with individual uniform widths and selective pressure"
    )
    path(page, "M0 0H820V258H0Z", fill="#fffaf0")
    path(page, "M410 24V234", stroke="#d7cbb2")
    centers = []
    for d, *settings in SWELLS:
        center, reports = fit_path(d)
        if len(reports) != 1 or reports[0]["output"] != "cubic":
            raise ValueError(reports)
        centers.append((center, *settings))

    for i, label in enumerate(("Individual widths", "D  /  Selective pressure")):
        layer = group(page, ("uniform", "mixed")[i], x=i * 410)
        stroke(layer, "M273 73a35 35 0 1 0 70 0a35 35 0 1 0 -70 0Z", color=SUN, width=3)
        stroke(layer, "M252 73H364 M266 83H329 M294 93H352", color=SUN, width=1.5)
        stroke(layer, "M39 118H105 M68 128H88 M234 118H271", color=SEA, width=1.6)
        for x, y, r in [(217, 72, 4), (239, 79, 2), (249, 59, 5), (252, 99, 3)]:
            ring = f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z"
            stroke(layer, ring, color=SEA, width=1.8)
        for center, uniform, peak, nib, at in centers:
            if i:
                stroke(
                    layer,
                    center,
                    color=SEA,
                    width=peak,
                    nib=nib,
                    pressure=((0, 0), (at, 1), (1, 0)),
                )
            else:
                stroke(layer, center, color=SEA, width=uniform)
        ET.SubElement(
            layer,
            "text",
            x="205",
            y="231",
            fill=SEA,
            **{
                "font-family": "Georgia, serif",
                "font-size": "21",
                "text-anchor": "middle",
            },
        ).text = label
    return page


if __name__ == "__main__":
    out = Path("scratch/python-svg/waves.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    save(demo(), out)
