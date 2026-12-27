"""Compare flat colour, form alone and a lit assembly with the same geometry."""
import argparse
from pathlib import Path

from drawing import Drawing
from drawing.finish import FinishPanel
from drawing.shadows import Shadows


STRENGTHS = {"form": 52, "cast": 35, "contact": 80, "ao": 32}


def demo():
    doc = Drawing(960, 280, "Flat colour / Form / Form, cast, contact and occlusion")
    ink = "#20314d"
    for i, name in enumerate(("flat", "volume", "assembled")):
        panel = doc.layer(name, translate=(320 * i, 0))
        floor = panel.rect(0, 0, 320, 280, fill="#ece9e2")
        if i == 2:
            ground = Shadows(panel, floor, "ground", ink=ink)
            ground.shape("cast", "M69 202 L167 142 C202 120 319 151 285 172 "
                         "L174 222 C142 238 42 226 69 202Z", opacity=.6)
            ground.set_strength("cast", STRENGTHS["cast"] / 100)
            ground.soft("contact", 129, 214, 80, 23)
            ground.set_strength("contact", STRENGTHS["contact"] / 100)

        body = panel.path("M66 65 H190 V207 C190 236 66 236 66 207Z", fill="#70beba")
        if i:
            side = Shadows(panel, body, name + "-body", ink=ink)
            side.shape("form", "M139 60 V239 H203 V60Z", opacity=.72)
            side.shape("form", "M163 60 V239 H186 V60Z", opacity=.55)
            side.set_strength("form", STRENGTHS["form"] / 100)
            if i == 2:
                side.shape("cast", "M52 70 H210 V115 Q130 133 52 86Z")
                side.set_strength("cast", STRENGTHS["cast"] / 100)
                side.shape("ao", "M60 72 H200 V85 C197 120 56 120 60 85Z")
                side.set_strength("ao", STRENGTHS["ao"] / 100)

        rim = panel.path("M58 61 H198 V83 C198 116 58 116 58 83Z", fill="#e59058")
        if i:
            band = Shadows(panel, rim, name + "-rim", ink=ink)
            band.shape("form", "M141 60 V116 H205 V60Z", opacity=.65)
            band.set_strength("form", STRENGTHS["form"] / 100)
        panel.ellipse(128, 61, 70, 25, fill="#ffbd80")
        if i:
            panel.path("M0 0V280", stroke="#ffffff", width=4)
    return doc


def controls(path):
    panel = FinishPanel(path, "Flat / Form / Adjustable shadows")
    for kind, label, receivers in (
        ("form", "Form", ["assembled-body", "assembled-rim"]),
        ("cast", "Cast", ["ground", "assembled-body"]),
        ("contact", "Contact", ["ground"]),
        ("ao", "Occlusion", ["assembled-body"]),
    ):
        panel.slider(kind, label, values=range(101), initial=STRENGTHS[kind], unit="%",
                     targets={(name + "-" + kind, "opacity"): lambda value: value / 100
                              for name in receivers})
    return panel


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    html = args.output.with_suffix(".html")
    if args.output.suffix != ".svg" or args.output.exists() or html.exists():
        parser.error("Choose fresh .svg and .html paths")
    for note in demo().save(args.output):
        print(note)
    controls(args.output).save(html)
