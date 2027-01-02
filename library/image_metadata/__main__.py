"""Inspect original PNG, JPEG or WebP generation records offline."""
import argparse
import json
import os
from pathlib import Path

from . import inspect
from .batch import compare_folder


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("report", type=Path, help="New private JSON file")
    p.add_argument("--roles", type=Path, help="Groups of exact prompt fragments")
    p.add_argument("--batch", action="store_true", help="Compare images in a directory, ignoring only Seed")
    p.add_argument("--baseline", help="Reference filename in that directory (default first recorded image)")
    a = p.parse_args()
    if (a.batch and a.roles) or (not a.batch and a.baseline is not None):
        p.error("Use --baseline with --batch, or --roles with a single image")
    os.umask(0o077)
    try:
        if a.batch:
            report = compare_folder(a.source, a.baseline)
        else:
            report = inspect(a.source, json.loads(a.roles.read_text()) if a.roles else None)
        with a.report.open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2, ensure_ascii=False)
        if a.batch:
            print(f"{len(report['groups'])} groups, {len(report['ungrouped'])} ungrouped")
        elif "conflicting_keys" in report:
            print("Conflicting settings in the generation record")
        else:
            print("Record found" if report["found"] else "No supported record")
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
