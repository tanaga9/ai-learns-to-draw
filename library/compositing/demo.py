"""Draw a ring passing behind and in front of a planet. No private files or model."""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, PngImagePlugin

from library import cutout, image_metadata
from . import edit_mask, planes, png, render, save_restored, save_scene


def example(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    size = (640, 400)
    sky = Image.new("RGB", size, "#182745")
    stars = ImageDraw.Draw(sky)
    for x, y, radius in [(74, 95, 3), (144, 58, 6), (543, 287, 5), (577, 337, 2),
                         (489, 354, 2), (457, 48, 3), (202, 355, 3), (90, 218, 2)]:
        stars.line((x-radius, y, x+radius, y), fill="#ffe7ae", width=2)
        stars.line((x, y-radius, x, y+radius), fill="#ffe7ae", width=2)

    matte = Image.new("L", (1280, 800))
    ImageDraw.Draw(matte).ellipse((372, 132, 907, 667), fill=255)
    matte = matte.resize(size, Image.Resampling.LANCZOS)
    surface = Image.new("RGB", size, "#69c4be")
    bands = ImageDraw.Draw(surface)
    for y, colour, width in [(118, "#94ded0", 15), (165, "#51aaa9", 7),
                             (193, "#409aab", 19), (269, "#358da1", 23)]:
        bands.arc((95, y-150, 545, y+58), 0, 180, fill=colour, width=width)
    daylight = Image.new("L", (1280, 800))
    ImageDraw.Draw(daylight).ellipse((305, 58, 863, 609), fill=255)
    surface = Image.composite(surface, Image.new("RGB", size, "#346c95"),
                              daylight.resize(size, Image.Resampling.LANCZOS))
    ground = (24, 39, 69)
    source = Image.composite(surface, Image.new("RGB", size, ground), matte)
    info = PngImagePlugin.PngInfo()
    info.add_text("parameters", "ringless planet, cool shadows\nSteps: 1, Seed: 0, Model: synthetic")
    source.save(folder / "source.png", pnginfo=info)
    (folder / "matte.png").write_bytes(png(matte))
    lead = cutout.extract(source, matte, ground=ground)
    cutout.save(folder / "extraction", lead, matte)
    scale = 3
    large = tuple(n * scale for n in size)
    addition = Image.new("RGBA", large)
    front = Image.new("L", size)
    shadow = Image.new("RGBA", large)
    angle = math.radians(-18)
    c, s = math.cos(angle), math.sin(angle)

    def orbit(radius, start=0, end=360):
        for degree in range(start, end+1):
            theta = math.radians(degree)
            x, y = radius * math.cos(theta), radius * 0.29 * math.sin(theta)
            yield round(scale * (320 + c*x - s*y)), round(scale * (200 + s*x + c*y))

    for r, width, hue in [(255, 3, "#ffa083"), (237, 15, "#ffb58d"), (222, 9, "#ffdbab"),
                          (211, 3, "#fff1bf")]:
        ImageDraw.Draw(addition).line(list(orbit(r)), fill=hue, width=width*scale, joint="curve")
    addition = addition.resize(size, Image.Resampling.LANCZOS)
    ImageDraw.Draw(front).polygon([(0, 200 - 320*s/c), (640, 200 + 320*s/c),
                                   (640, 400), (0, 400)], fill=255)
    ImageDraw.Draw(shadow).line([(x, y+19*scale) for x, y in orbit(232, 0, 180)],
                                fill=(20, 36, 72, 115), width=25*scale, joint="curve")
    shadow = shadow.resize(size, Image.Resampling.LANCZOS)
    layers = planes(sky, lead, addition, front, shadow)
    save_scene(folder / "assembly", layers)
    mask = edit_mask(addition.getchannel("A"), grow=3)
    for name, image in (("sky", sky), ("ring", addition), ("front", front),
                        ("shadow", shadow), ("mask", mask)):
        (folder / f"{name}.png").write_bytes(png(image))
    # Simulate an encoder that changed one protected pixel.
    scene = render(layers)
    returned = scene.copy()
    returned.putpixel((0, 0), (0, 0, 0, 255))
    (folder / "return.png").write_bytes(png(returned))
    save_restored(folder / "repair", scene, returned, mask)
    return image_metadata.inspect(folder / "source.png", {"lighting": ["cool shadows"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    example(parser.parse_args().folder)
