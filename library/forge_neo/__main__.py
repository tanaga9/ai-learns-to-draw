"""Run from the repository root with python -m library.forge_neo."""
import argparse
import json
import os
from pathlib import Path

from .comparison import compare
from .paired import pairs, protect
from .workflow import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("probe", "prepare", "generate"):
        cmd = commands.add_parser(action)
        cmd.add_argument("--route", type=int, default=0, help="Zero-based private route index")
        cmd.add_argument("--base-model", help="Named alternative from the private profile")
        cmd.add_argument("--mode", choices=("img2img", "txt2img"), default="img2img")
        cmd.add_argument("--exclude-role", action="append", dest="exclude_roles", default=[],
                         help="Omit LoRAs with this explicit profile role and their trigger lines")
        if action != "probe":
            cmd.add_argument("--early", action="store_true",
                             help="Use the approved 00a production route with --mode txt2img")
            cmd.add_argument("case", type=Path)
            cmd.add_argument("--seeds", type=int, nargs="+", help="One child case per explicit seed")
    cmd = commands.add_parser("compare", help="Diff prepared cases locally, optionally render outputs")
    cmd.add_argument("cases", type=Path, nargs="+")
    output = cmd.add_mutually_exclusive_group()
    output.add_argument("--sheet", action="store_true", help="Save comparison.png in the first case")
    output.add_argument("--viewer", metavar="NAME.html", help="Write a local viewer in the project's scratch/")
    output.add_argument("--choices", metavar="JSON", help="Validate copied viewer choices against these cases")
    cmd.add_argument("--ids", nargs="+", help="Viewer candidate labels, in case order (default 01, 02, …)")
    cmd.add_argument("--language", choices=("en", "ja"), default="en")
    cmd.add_argument("--pair", nargs=2, metavar=("A", "B"), help="Initial pair of viewer IDs")
    cmd.add_argument("--detail", action="append", nargs=5, default=[],
                     metavar=("LABEL", "X", "Y", "W", "H"), help="Named viewer crop in native pixels")
    cmd = commands.add_parser("protect", help="Restore a checked inpaint case locally")
    cmd.add_argument("case", type=Path)
    cmd = commands.add_parser("pairs", help="Match two inpaint recipes by verified seed")
    for side in ("left", "right"):
        cmd.add_argument("--" + side, type=Path, nargs="+", required=True)
    output = cmd.add_mutually_exclusive_group(required=True)
    output.add_argument("--viewer", metavar="NAME.html")
    output.add_argument("--choices", metavar="JSON")
    cmd.add_argument("--language", choices=("en", "ja"), default="en")
    cmd.add_argument("--detail", action="append", nargs=5, default=[],
                     metavar=("LABEL", "X", "Y", "W", "H"))
    args = vars(parser.parse_args())
    os.umask(0o077)
    private = Path(__file__).resolve().parents[2] / "private"
    try:
        action = args.pop("action")
        offline = {"compare": compare, "protect": protect, "pairs": pairs}
        if action in offline:
            result = offline[action](private, **args)
        else:
            result = run(private, action, **args)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
