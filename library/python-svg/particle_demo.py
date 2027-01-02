"""Compare two independent groups of reflected light on the existing lantern."""
import argparse
from copy import deepcopy
import json
from xml.etree import ElementTree as ET

from drawing.finish import FinishPanel
from lantern import BANKS, OUT, RIPPLES, demo
from review import difference_bounds, render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=("en", "ja"), default="en")
    args = parser.parse_args()

    def label(en, ja):
        return ja if args.language == "ja" else en

    folder = OUT / "particles"
    folder.mkdir(parents=True, exist_ok=True)
    original = folder / "master.svg"
    doc = demo()
    mask = ET.SubElement(doc.defs, "mask", id="river", maskUnits="userSpaceOnUse",
                         x="0", y="0", width="640", height="400")
    ET.SubElement(mask, "path", d="M278 224H413L406 300Q334 301 278 286Z", fill="#ffffff")
    ET.SubElement(mask, "path", d=BANKS, fill="#000000")
    for note in doc.save(original):
        print(note)
    panel = FinishPanel(original, label("Light on water", "水面の光"), language=args.language)
    panel.detail(label("Reflection", "反射"), (258, 200, 180, 126))
    centres = [(x, y) for cx, y, w in RIPPLES for x in range(cx - w, cx + w + 1, 3)]
    studio = panel.studio(particles={
        label("Soft clusters", "密集した光"): dict(mask="river", seed=3, anchors=centres, color="#ffe6a0"),
        label("Scattered points", "広がる光"): dict(mask="river", seed=29, anchors=centres, color="#fff8e3"),
    })
    session = studio.session()
    edits = session["current"]["edits"]
    for index, settings in enumerate([
        dict(strength=60, count=340, radius=1.2, spread=2, blur=1),
        dict(strength=83, count=110, radius=.8, spread=10, blur=.15),
    ], 1):
        edits[str(index)] = dict(settings=settings, disabled=[], shapes=[], invert=False)
        if index == 1:
            session["snapshots"].append(dict(name=label("Soft only", "密集のみ"), state=deepcopy(session["current"])))
    studio.save(folder / "adjust.html", session=session)
    (folder / "settings.json").write_text(json.dumps(session, ensure_ascii=False), encoding="utf-8")
    path = folder / "both.svg"
    path.write_text(studio.render(session), encoding="utf-8")
    before, after = render(original), render(path)
    if not difference_bounds(before, after) or difference_bounds(before, after, ignore=[(278, 224, 135, 77)]):
        raise ValueError("Expected a local change on the water")
    after.save(folder / "both.png")
    print(folder / "adjust.html")


if __name__ == "__main__":
    main()
