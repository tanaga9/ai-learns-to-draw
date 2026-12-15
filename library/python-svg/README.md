# Drawing SVG with Python

[![The same curve drawn with a uniform stroke, Faux G-Pen and kasure](strokes.svg)](strokes.svg)

[Source functions](svg_pen.py) · [Editable example](strokes.svg) · [Brush technique](../../techniques/strand-groups.md#faux-g-pen)

Run `python3 library/python-svg/svg_pen.py` from the repository root with Python 3.9 or later. It uses only the standard library and writes `scratch/python-svg/strokes.svg`. The saved illustration above stays untouched.

## Draw a curve

Copy [svg_pen.py](svg_pen.py) next to a new Python script. This example writes `wave.svg` in the current directory. The four points are the start, two Bézier controls and the end. Positive y points down.

```python
from svg_pen import canvas, group, path, cubic, faux_g_pen, save

page = canvas(300, 440, "Four variations on a wave")
path(page, "M0 0H300V440H0Z", fill="#fffaf0")
wave = ((34, 92), (104, -20), (178, 143), (266, 25))
ink = "#203c41"
cubic(group(page, "guide"), wave, ink, 2)
faux_g_pen(group(page, "early", y=105), wave, ink, width=5, spread=(24, 4))
faux_g_pen(group(page, "late", y=210), wave, ink, width=5, spread=(4, 24))
faux_g_pen(group(page, "broken", y=315), wave, ink, width=5, spread=(4, 24), dry=True)
save(page, "wave.svg")
```

## Adjust the mark

| Function or parameter | What it controls |
| --- | --- |
| `canvas(width, height, title)` | Sets the SVG dimensions, coordinate system and accessible title. |
| `group(parent, name, x=0, y=0)` | Creates an editable group and translates it. Give each group a unique name. |
| `path(parent, d, ...)` | Takes SVG path data and optional `stroke`, `width` and `fill`. Set a stroke or fill to make it visible. |
| `cubic(parent, points, color, width)` | Draws one open cubic with round caps. |
| `faux_g_pen(..., width=5)` | Sets the width of **each** of seven strokes. All seven meet at both tips. |
| `spread=(11, 22)` | Moves each outer control point up to 11 or 22 units from its original position. Increase the first value for an earlier swell, the second for a later one. |
| `dry=True` | Redistributes the four inner strokes around the centre line. Gaps depend on width, spread and display size. |
| `save(page, filename)` | Writes the SVG as UTF-8 XML. |

The preview uses a new cubic and the same width for all three marks. Compare the middle and right groups. Their outer paths match, so the paper shows through without widening the silhouette.

**Limit.** The function offsets both controls perpendicular to the straight line joining the endpoints. On a tight turn the apparent width can shrink. For a loop, split the curve into open segments with distinct endpoints. Check the joins, since the strands converge there.

## Checking changes

From the repository root, run `python3 -B -m unittest discover -s library/python-svg -v`. The checks parse a fresh demo, exercise the code above and inspect its stroke groups. The [check workflow](../../.github/workflows/svg-examples.yml) repeats them when these files change on GitHub.

Inspect the current demo at normal size and close up after visual changes. Refresh the illustration here if it no longer explains the technique. Historical drawings and production scripts are outside the [compatibility policy](../README.md#compatibility) checks.
