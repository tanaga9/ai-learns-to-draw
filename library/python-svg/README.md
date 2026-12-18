# Drawing SVG with Python

Start with [layered drawings](drawing/README.md) for a complete illustration. The document builder, palette and uniform pen use the standard library. The [lantern](drawing/README.md#run-the-lantern) adds pressure, motif placement and optional image comparisons.

Use [D, selective line weight](../../techniques/linework.md), as the default. See [AFC and Faux G-Pen](linework/README.md) for automatic curve fitting, smooth cubic chains and pressure along a whole stroke. The examples below cover a single cubic with no dependencies.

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
faux_g_pen(group(page, "early", y=105), wave, ink, width=1.25, spread=(24, 4))
faux_g_pen(group(page, "late", y=210), wave, ink, width=1.25, spread=(4, 24))
faux_g_pen(group(page, "broken", y=315), wave, ink, width=1.25, spread=(4, 24), dry=True)
save(page, "wave.svg")
```

## Adjust the mark

| Function or parameter | What it controls |
| --- | --- |
| `canvas(width, height, title)` | Sets the SVG dimensions, coordinate system and accessible title. |
| `group(parent, name, x=0, y=0)` | Creates an editable group and translates it. Give each group a unique name. |
| `path(parent, d, ...)` | Takes SVG path data and optional `stroke`, `width` and `fill`. Set a stroke or fill to make it visible. |
| `cubic(parent, points, color, width)` | Draws one open cubic with round caps. |
| `faux_g_pen(..., width=1.25)` | Sets each strand's width, which also sets the weight at the shared tips. The solid brush adds strands as needed to keep adjacent paths overlapping. |
| `spread=(11, 22)` | Moves each outer control point up to 11 or 22 units from its original position. Increase the first value for an earlier swell, the second for a later one. |
| `dry=True` | Uses seven strands and clusters four of them to leave gaps. The outer strands and the centre line follow the same paths as in the solid stroke. Gaps depend on width, spread and display size. |
| `save(page, filename)` | Writes the SVG as UTF-8 XML. |

Each solid mark can contain up to 1,025 strands (512 pairs and a centre line). If the mark would exceed that limit, the function raises `ValueError` before drawing. Increase `width` or reduce `spread`. Dry marks always use seven strands. Coordinates retain Python's floating-point precision to keep fine strands distinct at small scales.

The three swatches use the same curve and hairline width. Compare the middle and right swatches. Their outer paths match, so the paper shows through without widening the silhouette.

**Limit.** The function offsets both controls perpendicular to the straight line joining the endpoints. On a tight turn the apparent width can shrink. For a loop, split the curve into open segments with distinct endpoints. Check the joins, since the strands converge there.

## Export a PNG

With librsvg's `rsvg-convert` installed, render the demo at twice its SVG dimensions from the repository root.

```sh
python3 library/python-svg/svg_pen.py
rsvg-convert -z 2 -o scratch/python-svg/strokes.png scratch/python-svg/strokes.svg
```

Open the PNG at the intended display size and zoom in on a thin, unfilled stroke. Its tapered tips and any intentional gaps should read as they do in the SVG. If paint fills survive but the strokes disappear, compare the same SVG using librsvg before changing the drawing.

## Checking changes

From the repository root, run `python3 -B -m unittest discover -s library/python-svg -v`. The checks parse a fresh demo, exercise the code above and inspect its stroke groups. The [check workflow](../../.github/workflows/svg-examples.yml) repeats them when these files change on GitHub.

For AFC, pressure profiles and the mixed example, also run the [linework checks](linework/README.md#check-changes). CI runs both suites.

For the rendered [lantern checks](drawing/README.md#run-the-lantern), install Pillow and librsvg as well. CI runs the standard, numerical and render suites separately.

Inspect the current demo at normal size and close up after visual changes. Refresh the illustration here if it no longer explains the technique. Historical drawings and production scripts are outside the [compatibility policy](../README.md#compatibility) checks.
