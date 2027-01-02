"""Work in one full frame. White opens the edit mask and locks the protection mask."""
import argparse
import json
import os
from pathlib import Path

from . import edit_mask, export_drift, planes, png, save_restored, save_scene, still, verify
from .details import save_details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    mask = sub.add_parser("mask")
    mask.add_argument("area", type=still)
    mask.add_argument("output", type=Path)
    mask.add_argument("--grow", type=int, default=0)
    mask.add_argument("--protect", type=still)
    details = sub.add_parser("details", help="Suggest protection from the unedited guide")
    details.add_argument("guide", type=still)
    details.add_argument("area", type=still)
    details.add_argument("folder", type=Path)
    for name in ("peaks", "texture", "edges"):
        details.add_argument("--" + name, type=int, metavar="THRESHOLD")
    details.add_argument("--radius", type=int, default=1)
    details.add_argument("--strength", type=float, default=1.0)
    details.add_argument("--blur", type=float, default=0.0)
    details.add_argument("--protect", type=still, help="Additional binary hard locks")
    for name in ("restore", "verify"):
        cmd = sub.add_parser(name)
        for field in ("guide", "result", "mask"):
            cmd.add_argument(field, type=still)
        cmd.add_argument("--protection", type=still, help="Grayscale guide weight inside the edit")
        if name == "restore":
            cmd.add_argument("folder", type=Path)
        else:
            cmd.add_argument("export", type=still)
    scene = sub.add_parser("scene")
    for field in ("background", "lead", "addition", "front"):
        scene.add_argument(field, type=still)
    scene.add_argument("folder", type=Path)
    scene.add_argument("--shadow", type=still)
    os.umask(0o077)
    try:
        a = parser.parse_args()
        if a.action == "mask":
            data = png(edit_mask(a.area, grow=a.grow, protect=a.protect))
            with a.output.open("xb") as stream:
                stream.write(data)
        elif a.action == "details":
            print(json.dumps(save_details(a.folder, a.guide, a.area, peaks=a.peaks,
                                          texture=a.texture, edges=a.edges, radius=a.radius,
                                          strength=a.strength, blur=a.blur, protect=a.protect)))
        elif a.action == "scene":
            save_scene(a.folder, planes(a.background, a.lead, a.addition, a.front, a.shadow))
        elif a.action == "restore":
            print(json.dumps(save_restored(a.folder, a.guide, a.result, a.mask,
                                           protection=a.protection)))
        else:
            report = verify(a.guide, a.result, a.mask, a.export, protection=a.protection)
            print(json.dumps(report))
            if export_drift(report):
                parser.exit(1)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
