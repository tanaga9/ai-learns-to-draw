"""Build an offline adjustment page or replay a downloaded session on its page."""
import argparse
import json
from pathlib import Path

from drawing.studio import create, replay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="trusted SVG or PNG, or HTML for --apply")
    parser.add_argument("destination", type=Path, help="new HTML, or new SVG for --apply")
    parser.add_argument("--language", choices=("en", "ja"), default="en")
    parser.add_argument("--region", action="append", default=[], metavar="LABEL=MASK[,MASK]")
    parser.add_argument("--layer", action="append", default=[], metavar="LABEL=GROUP[,GROUP]")
    parser.add_argument("--apply", type=Path, help="saved JSON session")
    args = parser.parse_args()
    dest = args.destination
    if dest.exists():
        parser.error("Choose a new output file")
    if args.apply:
        if args.region or args.layer or dest.suffix.lower() != ".svg":
            parser.error("Replay the original page to a new .svg")
        dest.write_text(replay(args.source, json.loads(args.apply.read_text(encoding="utf-8"))), encoding="utf-8")
    else:
        def scopes(items):
            result = {}
            for item in items:
                label, _, ids = item.partition("=")
                if not ids or label in result:
                    parser.error("Expected unique LABEL=ID[,ID]")
                result[label] = ids.split(",")
            return result
        create(args.source, language=args.language, regions=scopes(args.region), layers=scopes(args.layer)).save(dest)


if __name__ == "__main__":
    main()
