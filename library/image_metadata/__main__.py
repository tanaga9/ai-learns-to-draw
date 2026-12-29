"""Inspect original PNG, JPEG or WebP generation records offline."""
import argparse
import json
import os
from pathlib import Path

from . import inspect


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("report", type=Path, help="New private JSON file")
    p.add_argument("--roles", type=Path, help="Groups of exact prompt fragments")
    a = p.parse_args()
    os.umask(0o077)
    try:
        report = inspect(a.source, json.loads(a.roles.read_text()) if a.roles else None)
        with a.report.open("x", encoding="utf-8") as out:
            json.dump(report, out, indent=2, ensure_ascii=False)
        print("Record found" if report["found"] else "No supported record")
    except (ValueError, OSError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
