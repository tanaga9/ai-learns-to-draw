"""Check the drawing environment against public fixtures without writing files."""

from importlib.metadata import version
import json
from pathlib import Path
import shutil
import subprocess
import sys

import cv2
from PIL import Image
from pydantic import BaseModel, PositiveInt, TypeAdapter
from scipy.interpolate import PchipInterpolator
from svgpathtools import parse_path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ("library/python-svg/wings.png", "studies/001-reeds/reeds.webp")


class ImageInfo(BaseModel, strict=True, extra="forbid"):
    SourceFile: str
    FileType: str
    ImageWidth: PositiveInt
    ImageHeight: PositiveInt


def command(tool, *args):
    if not shutil.which(tool):
        raise SystemExit(f"Missing {tool} on PATH. See library/README.md#agent-environment.")
    return subprocess.check_output([tool, *args], cwd=ROOT, text=True, timeout=30)


def main():
    length = parse_path("M0 0 L3 4").length()
    if PchipInterpolator([0, length], [0, 1])(2.5) != 0.5:
        raise SystemExit("Unexpected linework interpolation result.")
    data = command(
        "exiftool", "-q", "-j", "-n", "-FileType", "-ImageWidth", "-ImageHeight",
        *FIXTURES,
    )
    records = TypeAdapter(list[ImageInfo]).validate_json(data)
    if sorted(row.SourceFile for row in records) != sorted(FIXTURES):
        raise SystemExit("ExifTool returned an unexpected set of files.")
    for row in records:
        source = ROOT / row.SourceFile
        with Image.open(source) as image:
            if image.format != row.FileType or image.size != (row.ImageWidth, row.ImageHeight):
                raise SystemExit(f"Image header mismatch for {row.SourceFile}")
        pixels = cv2.imread(str(source), cv2.IMREAD_UNCHANGED)
        if pixels is None or pixels.shape[:2] != (row.ImageHeight, row.ImageWidth):
            raise SystemExit(f"OpenCV could not verify dimensions for {row.SourceFile}")
    print(json.dumps({
        "python": sys.version.split()[0],
        "packages": {name: version(name) for name in (
            "pydantic", "numpy", "scipy", "svgpathtools", "pillow", "opencv-python-headless"
        )},
        "exiftool": command("exiftool", "-ver").strip(),
        "renderer": command("rsvg-convert", "--version").splitlines()[0],
        "verified": list(FIXTURES),
    }))


if __name__ == "__main__":
    main()
