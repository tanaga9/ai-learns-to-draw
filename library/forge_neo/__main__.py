"""Run from the repository root with python -m library.forge_neo."""
import argparse
import json
import os
from pathlib import Path

from .workflow import run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("probe", "prepare", "generate"))
    parser.add_argument("case", nargs="?", type=Path)
    parser.add_argument("--route", type=int, default=0, help="Zero-based private route index")
    parser.add_argument("--base-model", help="Named alternative from the private profile")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        result = run(Path(__file__).resolve().parents[2] / "private", args.action,
                     args.case, args.route, base_model=args.base_model)
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
