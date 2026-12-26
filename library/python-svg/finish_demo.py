"""Use variants of the existing lantern as registered test plates. No generation."""

import argparse
import json

from drawing import Layer
from drawing.finish import FinishPanel
from lantern import OUT, demo
from review import difference_bounds, render


def variant(folder, key, pressure, water):
    scene = demo(pressure)
    if water:
        gradient = scene.defs.find("linearGradient[@id='water']")
        for stop, color in zip(gradient, water):
            stop.set("stop-color", color)
    svg = folder / f"{key}.svg"
    png = svg.with_suffix(".png")
    scene.save(svg)
    render(svg).save(png)
    return png


def lantern_panel(master, language="en"):
    def label(en, ja):
        return ja if language == "ja" else en

    panel = FinishPanel(master, label("River at dusk", "夕暮れの川"), language=language)
    panel.part("water", label("Water", "水面"), {"A": None, "B": "water-B"}, initial="B")
    panel.part("wing", label("Wing", "翼"), {"A": None, "C": "wing-C"}, initial="C")
    panel.slider("halo", label("Halo strength", "光の強さ"), unit="%", initial=17,
                 values=range(101), targets={("lamplight", "opacity"): lambda v: v / 100})
    panel.slider("spread", label("Halo width", "光の広がり"), unit="%", initial=100,
                 values=range(50, 151, 5), targets={
                     ("lamplight", "rx"): lambda v: 330 * v / 100,
                     ("lamplight", "ry"): lambda v: 260 * v / 100,
                 })
    for key in "ABC":
        panel.compare(key, "compare-" + key)
    panel.detail(label("Water", "水面"), (110, 208, 420, 146))
    panel.detail(label("Wing", "翼"), (201, 79, 130, 97))
    return panel


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=("en", "ja"), default="en")
    parser.add_argument("--apply", help="Replay copied JSON on the saved mix.svg")
    args = parser.parse_args()
    folder = OUT / "finish"
    if args.apply is not None:
        panel = lantern_panel(folder / "mix.svg", args.language)
        selected = folder / "selected.svg"
        selected.write_text(panel.render(json.loads(args.apply)), encoding="utf-8")
        render(selected).save(selected.with_suffix(".png"))
        print(selected)
        return
    folder.mkdir(parents=True, exist_ok=True)
    plates = {
        "A": variant(folder, "A", "early", None),
        "B": variant(folder, "B", "early", ["#dc8960", "#81455d", "#392e50"]),
        "C": variant(folder, "C", "late", None),
    }
    # Reuse the lantern's vector frame and its original opening clip.
    doc = demo()
    doc.element.find("g[@id='twilight']/ellipse").set("id", "lamplight")
    landscape = doc.element.find(".//g[@id='landscape']")
    del landscape[:]
    doc.defs.remove(doc.defs.find("linearGradient[@id='water']"))
    Layer(doc, doc.element.find("g[@id='twilight']")).as_editor_layer()
    Layer(doc, doc.element.find("g[@id='frame']")).as_editor_layer()
    inside = Layer(doc, landscape).as_editor_layer()
    sources = {key: doc.embed_raster(key, path) for key, path in plates.items()}
    inside.layer("base-A").as_editor_layer().place_raster(sources["A"])
    water = inside.clip(inside.rect(110, 224, 420, 121), "water-B").as_editor_layer()
    water.place_raster(sources["B"])
    bird = inside.clip(inside.rect(224, 103, 80, 44), "wing-C").as_editor_layer()
    bird.place_raster(sources["C"])
    for key, source in sources.items():
        doc.layer("compare-" + key).as_editor_layer(visible=False).place_raster(source)

    def save(name):
        svg = folder / f"{name}.svg"
        notes = doc.save(svg)
        if notes:
            raise ValueError(notes)
        image = render(svg)
        image.save(svg.with_suffix(".png"))
        return image

    water.set_visible(False)
    bird.set_visible(False)
    base = save("base")
    water.set_visible(True)
    bird.set_visible(True)
    mix = save("mix")
    regions = [(110, 224, 420, 121), (224, 103, 80, 44)]
    if difference_bounds(base, mix, ignore=regions):
        raise ValueError("Unexpected change outside the selected regions")
    for box in ((110, 224, 530, 345), (224, 103, 304, 147)):
        if not difference_bounds(base.crop(box), mix.crop(box)):
            raise ValueError("Missing change in the selected region")
    panel = lantern_panel(folder / "mix.svg", args.language)
    panel.save(folder / "choose.html")
    print(folder / "choose.html")


if __name__ == "__main__":
    main()
