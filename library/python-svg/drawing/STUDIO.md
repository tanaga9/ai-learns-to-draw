# Finish Studio

Use the offline studio at 09–10 when the user wants to compare versions, tune the finish or point out a local change. Keep the approved master intact. A small [FinishPanel](README.md#interactive-finish-controls) still works for a single decision.

## Create a page

Run from the repository root. Choose new output paths in the artwork's working directory. Open the HTML locally in a modern browser. No server, login, package installation or network access is needed to use the page.

```sh
uv run --locked python -B library/python-svg/finish_studio.py master.png adjust.html --language ja
```

A flat PNG or a [trusted static SVG](README.md#build-a-panel-for-an-artwork) gets comparison, history, color, finish, hand-drawn masks and pins with no setup. Use an opaque frame, with matching pixel dimensions and SVG viewBox size. The page contains the full master including hidden sources. Keep it, all downloads and notes within the source permissions.

For named targets, reuse the SVG's **full-frame white-on-black or white-on-transparent masks** in canvas coordinates. A leading `!` selects the complement. Commas combine masks. Use `--layer` for effects already painted in unmasked, canvas-aligned groups. Choose labels and IDs from the artwork.

```sh
uv run --locked python -B library/python-svg/finish_studio.py master.svg adjust.html \
  --region 'Figure=!cut-room' --region 'Room=cut-room' --region 'Hands=cut-left,cut-right' \
  --layer 'Highlights=shine,sparkles'
```

For an existing panel keep its `part`, `slider`, `compare` and `detail` definitions. After setup replace the final save call with:

```python
panel.studio(regions={"Figure": "!cut-room", "Room": "cut-room"},
             layers={"Highlights": ["shine", "sparkles"]}).save("adjust.html")
```

For paint with a known proportional baseline, `panel.opacity_mix("shine", "Shine", ["paint"], initial=40, exclude=["trim"])` before freezing the page adds a 0–100% control. Each branch scales its first explicit opacity relative to 40%, capped at 1. Use `slider` for other mappings. Check the endpoints visually. Reserve IDs beginning with `fs-` for the compiler.

## Slider ranges

Choose **Widen** to extend a slider without changing its current value or step. The endpoint value appears in amber. **Narrow** works once the value is back in the compact interval. A restored value outside that interval opens the wider control automatically. Width is a viewing aid. The session stores the actual value. See [what to do at a limit](../../../techniques/finish-board.md#when-a-slider-reaches-its-limit).

Exposure, contrast, saturation, temperature, RGB, glow, sharpening, film grain and particle geometry have wider ranges. For an artwork slider, sample the full safe domain in advance and pass two sampled endpoints as `window`. The smaller picker always displays the full domain. For example, given a named blur on the master,

```python
panel.slider("soft", "Softness", values=range(21), window=(0, 6),
             initial=2, unit=" px", targets={("haze", "stdDeviation"): float})
```

Test the outer samples at delivery size. Increasing a gain may clip colours. Zero opacity hides added paint. Removing an existing mark from a flattened source requires a separate correction.

## Particle layers

Run the [lantern example](../particle_demo.py) from the repository root with Node, Pillow and librsvg installed. It writes the editable master, a page, session JSON and the combined SVG and PNG to `scratch/python-svg/particles/`.

```sh
uv run --locked python -B library/python-svg/particle_demo.py --language en
```

Open `adjust.html`. Compare B with the original and the saved soft layer alone. Select **Reflection**, switch between the two particle targets and uncheck opacity to hide one. Both layers follow the same ripples. The banks are excluded after blurring. Check the [material cues](../../../techniques/materials-and-lighting.md#diagnose-a-material) in the whole picture before keeping the result.

For a new master, repeat `--particles` for independent layers. With a PNG omit the mask names and paint a limit in **Mask & pins**. New layers start at zero opacity. Raise it to see the marks.

```sh
uv run --locked python -B library/python-svg/finish_studio.py master.svg adjust.html \
  --particles 'Near=water-mask' --particles 'Far=water-mask'
```

To place clusters explicitly, use the Python API with a full-frame SVG mask and points in viewBox coordinates. The master below needs a mask named `water-mask`.

```python
from drawing.studio import create

centres = [(100, 85), (120, 89), (130, 95)]
studio = create("master.svg", particles={
    "Close": dict(seed=12, anchors=centres, mask="water-mask", color="#fff3cc"),
    "Loose": dict(seed=34, anchors=centres, mask="water-mask", color="#fffafa"),
})
studio.save("adjust.html")
```

The [JavaScript library](particles.js) also works as a classic script or a Node module. `Particles.points(frame, layer, settings)` yields centres, radii and alpha for custom drawing. `Particles.render(frame, layer, settings, id)` returns an SVG fragment. Supply trusted geometry, a distinct SVG ID and an unsigned 32-bit seed per layer. Wrap the fragment in the receiving mask. Use `[x, y, width, height]` for the frame.

```js
const Particles = require("./library/python-svg/drawing/particles.js")
const layer = {seed: 12, anchors: [[100, 85], [120, 89]], color: "#fff3cc"}
const settings = {strength: 65, count: 180, radius: 1, spread: 5, blur: 0.4}
const marks = Particles.render([0, 0, 240, 160], layer, settings, "mist")
```

| Setting | Meaning |
| --- | --- |
| Strength | Group opacity from 0 to 100%. Bypass retains the values. |
| Count | Number of marks before clipping, up to 12,000 per layer. More marks append to the existing sequence. Large counts can slow SVG previews. |
| Spread | Standard deviation per axis around the supplied centres, up to 512 px. With no anchors the generator picks 64 stable centres in the frame. A small mask may miss them. |
| Radius | Mean radius from 0.1 to 24 px. Individual radii range from half to one and a half times this value. |
| Blur | Gaussian standard deviation from 0 to 24 px. Applied separately to each group before masking. |

Particle targets stack in declaration order above the region treatments and below whole-image adjustments. Changing count, opacity, radius or blur retains the shared positions. Changing spread moves the same samples relative to their centres. The seed, centres, colour, mask and compiler belong to the revision.

## Review with the user

1. **Compare.** B starts from the configured artwork. Select A from the initial view, a comparison source or a saved version. Hold Space to inspect A or drag the split. Wheel to zoom, drag to pan and use Fit or a named detail. Both views share one transform. Save named versions, duplicate, restore or delete them. Undo and redo work across these edits.
2. **Adjust.** Pick the whole frame or a region. Tune exposure, contrast, saturation, warmth, RGB, the three movable curve points, glow, vignette, sharpening and grain. Uncheck a treatment to bypass it. Double-click its value to reset. Artwork-specific controls stay under Whole image.
3. **Limit the area.** A first addition paints into an empty mask. A first subtraction erases from full coverage. Adjust diameter, softness and opacity before drawing. Hold Shift for a circle. Drag handles to move a stroke, change an ellipse or set a gradient's endpoints. Select earlier marks from the list to edit or remove them. Alt-drag pans. Invert affects the drawn mask within its target. Reuse a mask across targets or save and load the mask separately on the same revision. Pins store review notes and positions.
4. **Return the choice.** Save JSON before closing. It contains current B, pins and named versions. Copy settings returns just B with an empty version list. Restore the desired version to B before exporting. Ask which changes to try or accept. Downloading a file never establishes approval.

## Replay and verify

The page and command share the same SVG compiler. Command-line replay needs Node.js 18+ and the original trusted page with its matching compiler revision. The command reads page data and executes the repository compiler. It rejects a different master, control table, scope order, compiler or invalid session. Preserve the page and the matching repository version.

Use `studio.save("resume.html", session=session)` to open a validated state as B and keep A unchanged. Reset B returns to the master. The page embeds the supplied pins and versions. Keep its sharing limits and [record preference separately](../../../techniques/finish-board.md#learn-from-a-users-adjustments).

```sh
uv run --locked python -B library/python-svg/finish_studio.py adjust.html selected.svg --apply settings.json
rsvg-convert selected.svg -o selected.png
```

With a configured studio object, `studio.session()` returns initial settings and `studio.render(session)` returns the full SVG. For partial edits use the last agreed JSON as the starting point. The page exports full-frame B even during a zoom, split or temporary A view. Guides and notes stay out of the artwork. Recheck the whole, changed area and protected neighbours at 11. Follow [selection and delivery](../../../techniques/finish-board.md#apply-the-selection).

Paint-layer masks limit existing marks. Region treatments use the same assembled base, with later regions taking precedence where they overlap. The whole-image treatment runs last. Hand masks on color targets affect those treatments only. A named layer mask can suppress existing paint without replacing the underlying image. Use opaque art because overlaying treated pixels can change transparency. SVG filter appearance, especially grain, blur and sharpening, can vary by renderer and zoom. Inspect the actual export at delivery size.

The bundled [perfect-freehand](https://github.com/steveruizok/perfect-freehand) 1.2.2 CommonJS build supplies stroke outlines. Its [MIT license](vendor/perfect-freehand.LICENSE) travels with each page. SVG masks, gradients, filters and the comparison interface use browser primitives.
