"""Use variants of the existing lantern as registered test plates. No generation."""

from drawing import Layer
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


def main():
    folder = OUT / "finish"
    folder.mkdir(parents=True, exist_ok=True)
    plates = {
        "A": variant(folder, "A", "early", None),
        "B": variant(folder, "B", "early", ["#dc8960", "#81455d", "#392e50"]),
        "C": variant(folder, "C", "late", None),
    }
    # Reuse the lantern's vector frame and its original opening clip.
    doc = demo()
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
    print(folder / "mix.svg")


if __name__ == "__main__":
    main()
