"""Start a rough review or render a specific, revision-bound mix."""
import argparse
from pathlib import Path
from PIL import Image

from .build import prepare, read_selection, render


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("prepare", help="save the equal mean and open a fresh mixer")
    new.add_argument("folder", type=Path)
    new.add_argument("sources", nargs=3, type=Path)
    new.add_argument("--mattes", nargs=3, type=Path)
    new.add_argument("--title", default="ラフの調整")
    new.add_argument("--detail", nargs=3, type=float, default=(.5, .5, 2.5))
    new.add_argument("--no-open", action="store_true", help="build without launching a browser")
    export = commands.add_parser("render", help="verify the current roughs and replay chosen settings")
    export.add_argument("page", type=Path)
    export.add_argument("selection", type=Path, help="settings PNG or JSON")
    export.add_argument("output", type=Path)
    export.add_argument("--sources", required=True, nargs=3, type=Path)
    fit = commands.add_parser("fit", help="fit a verified master to a smaller cleanup frame")
    check = commands.add_parser("verify", help="check the guide without changing it")
    for command in (fit, check):
        command.add_argument("page", type=Path)
        if command is fit:
            command.add_argument("master", type=Path)
        else:
            command.add_argument("--master", type=Path, help="full-size guide for --size")
        command.add_argument("output", type=Path, metavar="guide.png")
        command.add_argument("--size", required=command is fit, nargs=2, type=int,
                             metavar=("WIDTH", "HEIGHT"), help="fit without cropping")
        command.add_argument("--sources", required=True, nargs=3, type=Path)
        mode = command.add_mutually_exclusive_group(required=True)
        mode.add_argument("--selection", type=Path, help="settings PNG or JSON")
        mode.add_argument("--mean", action="store_true", help="use the original equal mean")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            masks = None
            if args.mattes:
                masks = []
                for path in args.mattes:
                    with Image.open(path) as mask:
                        masks.append(mask.copy())
            tag = prepare(args.folder, args.sources, title=args.title, detail=args.detail,
                          mattes=masks, launch=not args.no_open)
            print(tag, args.folder / "index.html", args.folder / "mean.png")
        else:
            selection = read_selection(args.selection) if args.selection else None
            preview = args.selection if args.selection and args.selection.suffix.lower() == ".png" else None
            verify = args.command == "verify"
            tag = render(args.page, args.output, selection, sources=args.sources,
                         preview=preview, verify=verify, master=getattr(args, "master", None),
                         size=getattr(args, "size", None))
            print("Verified" if verify else "Rendered", tag, args.output)
    except (ValueError, KeyError, TypeError, RuntimeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
