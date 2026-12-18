# Adaptive French Curve and Faux G-Pen

[![Wave centres with individual uniform weights on the left and selective pressure on the right](../waves.svg)](../waves.svg)

[Drawing decisions](../../../techniques/linework.md) · [Wave source](../linework_demo.py) · [Editable SVG](../waves.svg)

## Run the example

From the repository root with Python 3.10 or newer, install the optional numerical tools in a virtual environment. The [single-cubic brush](../README.md#adjust-the-mark) remains usable with the standard library alone.

```sh
python3 -m venv scratch/linework-env
. scratch/linework-env/bin/activate
python -m pip install -r library/python-svg/linework/requirements.txt
python library/python-svg/linework_demo.py
rsvg-convert -o scratch/python-svg/waves.png scratch/python-svg/waves.svg
```

The last command requires librsvg. The example fits six original wave guides once, then reuses the results in both panels. The sun and bubbles use exact SVG arcs. No image input is needed.

## Draw with D

Run this from `library/python-svg/` or put that directory on the Python import path. Each call appends an editable element and returns it.

```python
from linework import stroke
from linework.afc import fit_path
from svg_pen import canvas, save

page = canvas(280, 140, "A swell and a reflection")
guide = "M20 80 C80 80 120 5 250 54"
center, reports = fit_path(guide)
if len(reports) != 1 or reports[0]["output"] not in ("line", "cubic"):
    raise ValueError(reports)
stroke(page, center, width=8, nib=1.2, pressure=[(0, 0), (0.65, 1), (1, 0)])
stroke(page, "M42 101H162", width=2)
stroke(page, "M104 112H138", width=1)
save(page, "swell.svg")
```

- Omit `nib` for one constant-width path. Set `width` independently for each mark. Any valid SVG path data passes through unchanged.
- Supply `nib` for Faux G-Pen. Here `width` is the total target width at full pressure and `nib` is the width of each strand, including the common tips. Use `0 < nib <= width`. The older single-cubic helper calls the strand width `width`.
- Set `pressure` with increasing fractions of arc length paired with strengths from 0 to 1. Begin and end at zero strength. The default peaks at 38%. Local normals carry the pressure across cubic joins. Use `dry=True` for seven unevenly spaced strands when the bundle spreads. Solid marks allow up to 1,025 strands.
- To compare inks, draw the same `center` again with only `width` in another group. Fit once. Skip fitting entirely when the existing centre already works.

## Pen presets

Use a [drawing layer](../drawing/README.md) or an ElementTree parent. A reusable pen keeps settings local to the mark.

```python
from drawing import Drawing
from linework import Pen

page = Drawing(80, 100, "Early and late pressure")
layer = page.layer("curves")
pen = Pen(6, nib=1, color="#112337", pressure="early")
pen.draw(layer, "M10 50Q40 10 70 50")
pen.draw(layer, "M10 90Q40 50 70 90", pressure="late")
page.save("curves.svg")
```

Choose `early`, `balanced` or `late` for peak pressure at 25%, 50% or 75% of arc length. `taper_in` rises gradually and releases near the end. `taper_out` reverses that pattern. Both retain shared tips. Use `dry=True` for gaps. Omit nib, pressure and dry for a uniform pen. Use `stroke` directly for custom pressure pairs.

Direct inking accepts smooth open chains of lines, quadratic and cubic Béziers. Quadratics are elevated exactly to cubics for offset calculations. The centre strand keeps the original commands. This operation skips AFC fitting. [Compare the swallows](../drawing/README.md#compare-local-changes).

## Fit and inspect

[afc.fit_path](afc.py) separates moves and corners above `corner=12` degrees, then fits each run with a baseline turn and up to `max_pulses=5` raised-cosine curvature pulses. It checks sampled displacement and rejects extra detected turns. Move commands and endpoints anchor the fit. Split at essential interior landmarks first. Convert elliptical arcs to Béziers before fitting or keep the original arc as uniform ink.

[cubic_fit.compress](cubic_fit.py) tries increasing numbers of cubic segments up to `max_segments=8` per run. It fits a cubic spline with matching tangent direction and curvature at regular internal joins. The default sampled limits are `tolerance=1.25` against the guide and `cubic_tolerance=0.25` against AFC, in SVG user units. Scale them to the drawing. Sampling can miss local errors.

| Report field `output` | Action |
| --- | --- |
| `line` or `cubic` | Inspect the fitted geometry. For a cubic, check `report["cubic"]["segments"]` and `source_error` inside the same dictionary. |
| `original` | AFC rejected the fit or preserved a zero-length subpath. Keep dots as uniform strokes with round caps. Split other guides into simpler runs if needed. |
| `polyline` | The cubic budget failed or `cubic_tolerance=None` requested samples. Inspect the samples or revise the budget before inking. |

[pen.ink](pen.py) returns a detached SVG group for one smooth open line or Bézier chain. `pen.fit_and_ink(guide, fit_options={"tolerance": 1}, width=6, nib=1)` returns the group and one report. It rejects multiple runs and fallback outputs. Split at corners, avoid stationary tangents and reduce spread on tight bends. Inspect self-intersections and close approaches visually.

## Check changes

Run the [standard checks](../README.md#checking-changes) and then, in the environment above, run the numerical suite from the repository root.

```sh
(cd library/python-svg && python -B -m unittest discover -s linework/tests -v)
```

Inspect the wave example at 820 px wide and zoom in on the crest. Refresh the editable example when the comparison changes.
