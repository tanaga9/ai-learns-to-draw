"""A riverside scene clipped to a paper lantern. Run from any working directory."""

from pathlib import Path

from drawing import Drawing
from drawing.color import darken, lighten, mix, saturate, shift_hue
from drawing.motifs import scatter_along_path
from linework import Pen

INK = "#112337"
GOLD = "#ffce78"
PAPER = "#ffebbd"
OUT = Path(__file__).resolve().parents[2] / "scratch" / "python-svg"
BANKS = "M111 186Q233 213 270 243H110ZM508 194Q388 227 379 257H510Z"
RIPPLES = [(350 + i % 3 * 4, 229 + i * 6, w) for i, w in enumerate([35, 21, 39, 16, 26, 10, 14, 7])]


def spark(layer):
    layer.path("M-5 0Q0 -1 0 -8Q1 0 5 0Q0 1 0 8Q-1 0 -5 0Z", fill=GOLD)


def demo(pressure="late"):
    doc = Drawing(640, 400, "Dusk on the river • a lantern with two swallows")
    sky = doc.linear_gradient("sunset", ["#604166", "#e36754", GOLD])
    light = doc.radial_gradient("halo", [(0, PAPER, 0.9), (1, GOLD, 0)])
    water = doc.linear_gradient("water", ["#58a0a1", "#174251", INK])
    frame = doc.layer("frame")
    backdrop = doc.layer("twilight", before="frame")
    backdrop.rect(0, 0, 640, 400, fill=INK)
    backdrop.ellipse(320, 200, 330, 260, fill=light, opacity=0.17)
    for i in range(3):
        backdrop.circle(320, 195, 190 + i * 22, stroke=GOLD, opacity=0.24 - i * 0.065)
    for side in (backdrop.layer("west"), backdrop.mirror_x("east", 320)):
        for i in range(5):
            side.path(
                f"M0 {142 + 22 * i}h{55 + 17 * (i % 3)}", stroke=GOLD, opacity=0.34
            )
        spark(
            side.layer(
                "glint-" + side.element.get("id"), translate=(108, 198), scale=1.6
            )
        )

    frame.path("M320 0V55M320 337V400", stroke=GOLD, width=3)
    for y in (32, 340):
        frame.rect(260, y, 120, 19, fill=INK, stroke=GOLD, width=2)
        frame.path(f"M272 {y + 9}H368", stroke=GOLD, opacity=0.6)
    frame.circle(320, 378, 7, fill=GOLD)
    opening = frame.path(
        "M260 51C124 82 124 309 260 340H380C516 309 516 82 380 51Z",
        fill=sky,
        stroke=GOLD,
        width=4,
    )
    inside = frame.clip(opening, "landscape")
    inside.circle(354, 167, 124, fill=light)
    inside.circle(354, 167, 47, fill=PAPER)
    inside.path(
        "M128 220L248 154L305 192L343 180L392 207L489 149V255H128Z",
        fill=mix(INK, "#be5765", 0.55),
    )
    inside.path(
        "M120 153L250 212L289 201L320 220L388 195L409 198L493 158V237H120Z",
        fill=shift_hue("#24445a", 14),
    )
    inside.rect(110, 224, 420, 121, fill=water)
    inside.path(BANKS, fill=INK)
    reflection = Pen(2.4, color=lighten(GOLD, 0.3))
    for x, y, w in RIPPLES:
        reflection.draw(inside, f"M{x - w} {y}h{w * 2}")
    for i in range(6):
        inside.path(
            f"M144 {263 + i * 13}h{98 + i * 11}m48 0h34",
            stroke=saturate("#489698", 0.16),
            opacity=0.6,
        )
    inside.path("M146 246Q196 291 369 309L400 350H140Z", fill=darken(INK, 0.2))
    bird = Pen(6, nib=1, color=INK, pressure=pressure)
    for i, (x, y, k) in enumerate([(262, 132, 1), (215, 107, 0.61)]):
        wings = inside.layer(f"wings-{i}", translate=(x, y), scale=k, rotate=-10)
        bird.draw(wings, "M-29 -15Q-5 -11 0 3")
        bird.draw(wings, "M32 -10Q12 -13 0 3")
    scatter_along_path(
        inside,
        "sparks",
        spark,
        "M222 87Q340 111 416 80",
        spacing=37,
        rotation=(-16, 16),
        scale=(0.35, 0.9),
        seed=15,
    )
    return doc


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    demo().save(OUT / "lantern.svg")
    demo("early").save(OUT / "early.svg")
