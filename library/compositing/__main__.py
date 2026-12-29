"""Work in one full frame. White opens an edit or brings a part forward."""
import argparse
import json
import os
from pathlib import Path

from . import edit_mask, planes, png, save_restored, save_scene, still, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    mask = sub.add_parser("mask")
    mask.add_argument("area", type=still)
    mask.add_argument("output", type=Path)
    mask.add_argument("--grow", type=int, default=0)
    mask.add_argument("--protect", type=still)
    for name in ("restore", "verify"):
        cmd = sub.add_parser(name)
        for field in ("guide", "result", "mask"):
            cmd.add_argument(field, type=still)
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
        elif a.action == "scene":
            save_scene(a.folder, planes(a.background, a.lead, a.addition, a.front, a.shadow))
        elif a.action == "restore":
            print(json.dumps(save_restored(a.folder, a.guide, a.result, a.mask)))
        else:
            report = verify(a.guide, a.result, a.mask, a.export)
            print(json.dumps(report))
            if report["protected_drift"] or report["editable_drift"]:
                parser.exit(1)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
