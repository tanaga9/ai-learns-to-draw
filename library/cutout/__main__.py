"""Keep a soft matte, RGBA cutout and two background checks."""
import argparse
import os
import subprocess
from pathlib import Path

from library.compositing import still
from . import extract, save, vision


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("folder", type=Path)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--vision", action="store_true", help="macOS 14+ and swiftc")
    mode.add_argument("--matte", type=Path, help="Registered 8-bit grayscale mask")
    p.add_argument("--ground", nargs=3, type=int, metavar=("R", "G", "B"))
    p.add_argument("--tolerance", type=float, default=0)
    p.add_argument("--min-gap", type=int, help="Also open enclosed ground patches of at least N pixels")
    a = p.parse_args()
    os.umask(0o077)
    try:
        source = still(a.source)
        matte = vision(a.source) if a.vision else still(a.matte)
        result = extract(source, matte, ground=a.ground, tolerance=a.tolerance, min_gap=a.min_gap)
        save(a.folder, result, matte)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
