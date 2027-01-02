# Layered SVG drawings

[![A paper lantern framing swallows over a river at sunset](../lantern.svg)](../lantern.svg)

[Editable example](../lantern.svg) · [Drawing script](../lantern.py) · [Review script](../review_demo.py) · [Selective ink](../../../techniques/linework.md)

## Start a drawing

Run snippets from `library/python-svg/` or add that directory to the Python import path. Python 3.9+ and the standard library cover this first example. Each layer is an explicit drawing target. You can keep drawing into an earlier layer without changing the stacking order.

```python
from drawing import Drawing
from linework import Pen

doc = Drawing(240, 160, "A window at dusk")
frame = doc.layer("frame", translate=(120, 80))
paper = doc.layer("paper", before="frame")
paper.rect(0, 0, 240, 160, fill="#102738")
sky = doc.linear_gradient("sunset", ["#95445c", "#ffbb69"])
window = frame.circle(0, 0, 62, fill=sky, stroke="#ffdc91", width=3)
view = frame.clip(window, "inside")
view.circle(15, -8, 24, fill="#ffeabe")
view.path("M-80 5Q-30 -24 80 25V80H-80Z", fill="#336579")
Pen(2, color="#f1cb83").draw(view, "M-24 24H36M-9 31H29")
print(doc.save("window.svg"))
```

- **Layers.** `before` names an existing sibling. Names are unique across the document. Start with an ASCII letter or underscore, then use letters, digits, underscores, periods or hyphens. Access raw XML via `.element`.
- **Geometry.** Use `path(d)`, `circle(x,y,r)`, `ellipse(x,y,rx,ry)` or `rect(x,y,w,h)`. Set `fill` or `stroke` to make a shape visible. Both default to `"none"`. Use `width` for stroke width and `opacity` from 0 to 1.
- **Clips.** A shape returned by the same parent becomes the shared boundary via an SVG use reference. Editing its geometry updates the clip. Use a closed outline. A clip called `inside` creates `inside-clip` and, if needed, `inside-boundary`. Paint inside the group can cover the inner half of the boundary stroke.
- **Paint.** Pass a literal `#RRGGBB` or the reference returned by a gradient. Use equally spaced colours or ordered triples of offset, colour and opacity. Offsets range from 0 to 1 and can coincide for a hard edge. Linear gradients default to top to bottom. Override `start` and `end` in bounding-box fractions. For a soft light try `doc.radial_gradient("glow", [(0, "#ffeabe", .8), (1, "#ffeabe", 0)])`. The default centre and radius are `(.5, .5)` and `.5`. A box with zero width or height cannot support these gradients.
- **Palette.** In [drawing.color](color.py), `mix(a,b,t)`, `lighten(c,t)` and `darken(c,t)` interpolate encoded sRGB channels with t in [0,1]. `shift_hue(c,degrees)` and `saturate(c,delta)` use HLS. Saturation adds a delta in [−1,1] and clamps the result. Judge the rendered contrast by eye.
- **Placement.** `layer("stamp", translate=(x,y), rotate=30, scale=(2,1))` scales around the local origin, rotates in degrees, then translates. A scalar scales both axes. `mirror_x("other", axis=120)` reflects across x=120. Transforms affect ink widths too. Keep highlights separate if their direction depends on a light source.
- **Checks.** `doc.validate()` and `doc.save(path)` return notes for empty groups and unused definitions. Duplicate IDs, missing or mistyped references, invalid paint and non-finite coordinates raise before writing. These checks cover the builder's subset. They do not parse arbitrary SVG path syntax or judge the picture. Inspect the render.

## Editable shadows

Use [Shadows](shadows.py) on a painted sibling shape. Choose the [receiving surface](../../../techniques/materials-and-lighting.md#shadows-in-the-rough) for each mark. A sleeve's form shadow belongs on the sleeve. Its cast shadow on a desk belongs on the desk.

```python
from drawing import Drawing
from drawing.shadows import Shadows

doc = Drawing(240, 120)
desk = doc.rect(0, 40, 240, 80, fill="#e4d7bb")
shade = Shadows(doc, desk, "desk-light", ink="#293550")
shade.shape("cast", "M35 88 L99 52 Q160 42 185 70 L108 98 Q52 102 35 88Z")
shade.set_strength("cast", .25)
shade.soft("contact", 72, 91, 44, 7, angle=4, opacity=.65)
doc.save("desk.svg")
```

The first use of each kind (`form`, `cast`, `contact`, `ao`) creates an Inkscape layer in drawing order under one shared clip. Draw the projected shape yourself. Use `shape` for a path, `soft` for a fading ellipse or `layer(kind)` for custom marks. Group strength runs from 0 to 1 and preserves each mark's own opacity. Adjust `desk-light-cast` independently of `desk-light-contact` in the editor or with [finish controls](#interactive-finish-controls).

Run `uv run --locked python -B library/python-svg/shadow_demo.py scratch/shadows.svg` from the repository root with a fresh filename in an existing directory. Open the adjacent `shadows.html`. The first two cylinders show flat colour and form alone. The four controls affect the last cylinder and its floor. The example values are local to this demo.

## Place marks from anchors

Use [drawing.anchors](anchors.py) with canvas points picked by eye or projected by [Scene Builder](../../mannequin/scene-builder.md#run-the-example). Run the first Scene Builder demo, then run this snippet from the repository root with `PYTHONPATH=library/python-svg` and `uv run --locked python -B`. This registration check draws a cuff and a head guide over the demo. Keep guides and embedded references out of production roughs.

```python
from pathlib import Path
from drawing import Drawing
from drawing.anchors import Frame, load_landmarks

view = Path("scratch/shoulder-contact/views/01-front")
doc = Drawing(720, 500, "Check the cuff and head guides")
doc.layer("reference").place_raster(doc.embed_raster("layout", view / "render.png"))
p = load_landmarks(doc, view / "landmarks.json", camera="front", pose="shoulder-touch",
                   unchecked=["friend-elbow", "friend-wrist", "friend-temple-a", "friend-temple-b"])

arm = Frame(p["friend-elbow"], p["friend-wrist"])
arm.layer(doc, "cuff").path("M .78 -.14 L .96 -.14 Q 1 0 .96 .14 L .78 .14 Q .82 0 .78 -.14 Z",
                            fill="#f6de96", stroke="#21353a", width=.018)
head = Frame.head(p["friend-temple-a"], p["friend-temple-b"])
head.layer(doc, "guides").path("M -1 0 Q 0 .24 1 0 M 0 -1.2 Q .22 0 0 1.23",
                               stroke="#24354e", width=.06)
x, y = head.point(-.94, -.32)
doc.layer("tie").circle(x, y, 3, fill="#f6de96", stroke="#24354e")
print(doc.save(view / "placement.svg"))
```

- **Body.** `Frame(elbow, wrist)` maps local (0, 0) to the elbow and (1, 0) to the wrist. One unit is the projected forearm length. Positive local y is 90° clockwise from the axis. Use separate frames on opposite sides of a bend.
- **Head.** `Frame.head(left, right)` maps (−1, 0) and (1, 0) to two guides in screen order. The midpoint is the origin. Use stable construction points. Redraw perspective and hidden features for the actual turn. If a span collapses, pick another pair or draw in canvas coordinates.
- **Hair and layers.** `point(along, across)` returns canvas coordinates. Attach a tie to the head, then draw the hanging length in the scene's gravity direction. `layer(doc, name)` applies the frame to all local marks including ink width. Use the document or an untransformed parent.
- **Registration.** Manual anchors are ordinary pixel pairs with y down. The loader checks canvas size, camera and pose names. Verify the exact approved render, crop and revision separately. It returns clear points and explicitly listed unchecked points such as internal joints. Occluded and outside points are omitted and cannot be enabled via `unchecked`. Confirm visibility and overlap in the rendered scene.

## Combine cleanup images

Use a [Finish Board](../../../techniques/finish-board.md) to discuss alternatives and a working SVG to test them. With Pillow installed, `embed_raster` reads one full-frame PNG, JPEG or WebP still, converts its pixels to RGBA and embeds a PNG without the original metadata. Prepare aligned sRGB inputs with stored orientation first. Match the native canvas dimensions and check landmarks separately. Keep the original files.

```python
from drawing import Drawing

doc = Drawing(800, 1000, "Jacket comparison")
a = doc.embed_raster("A", "a.png")
b = doc.embed_raster("B", "b.png")
doc.layer("sky").as_editor_layer().rect(0, 0, 800, 1000, fill="#aacada")

# Supply closed paths in the shared canvas coordinates from the artwork.
figure = doc.clip(doc.path(figure_path), "figure").as_editor_layer()
figure.layer("base-A").as_editor_layer().place_raster(a)
jacket = figure.clip(figure.path(jacket_path), "jacket-B").as_editor_layer()
jacket.place_raster(b)
doc.layer("compare-B").as_editor_layer(visible=False).place_raster(b)
doc.save("mix.svg")
jacket.set_visible(False)
doc.save("without-jacket-swap.svg")
```

Clips nest. Use a smaller boundary for a seam or cuff. Keep patches as siblings when they should toggle independently. Place a transformed child layer inside a clip to adjust the source without moving the clip. `as_editor_layer()` adds Inkscape layer labels and visibility controls. Ordinary SVG viewers render the saved state. Reusing a raster creates another local reference to the same image. The full pixels remain accessible even when clipped or hidden. Keep a private master and prepare a separate cleared export.

For a runnable example, run `uv run --locked python -B library/python-svg/finish_demo.py` at the repository root. [The demo](../finish_demo.py) uses three rendered variants of the existing lantern as test images. No model is called. Open `scratch/python-svg/finish/mix.svg` and toggle `water-B` or `wing-C`. The landscape starts with A and the surrounding background stays vector. Compare `base.png` with `mix.png`. The full-image comparison layers start hidden.

## Interactive finish controls

Start with [Finish Studio](STUDIO.md) for a standalone SVG or PNG adjustment page. Use `panel.studio().save("adjust.html")` to add version comparison, color and texture tools, masks and pins to an existing setup. The smaller picker below handles part switches and sliders alone.

For a compact slider with a wider optional range, see [slider ranges](STUDIO.md#slider-ranges). For deterministic clusters of marks with independent strength, count, spread, radius and blur, see [particle layers](STUDIO.md#particle-layers).

Run `uv run --locked python -B library/python-svg/finish_demo.py --language ja` at the repository root. Omit the language flag for English. Open `scratch/python-svg/finish/choose.html` locally. Switch the water and wing independently, adjust the light and compare the whole sources at the same zoom. Undo reverses a change. Reset restores the initial proposal. A browser may remember a draft for that revision.

Copy the choices into the conversation and say whether to try the result or finish. To replay the example, assign the copied JSON to the shell variable `selection` and run `uv run --locked python -B library/python-svg/finish_demo.py --language ja --apply "$selection"` with the original language. Inspect `selected.svg` and `selected.png` beside the unchanged `mix.svg`. Both replay and the browser's SVG download use the full mix even while inspecting a detail or a comparison.

### Build a panel for an artwork

Use [FinishPanel](finish.py) with a trusted, self-contained static SVG. Prepare a matching canvas and `viewBox`, named groups, local references and embedded PNGs. Set controlled attributes directly on elements. Avoid stylesheets, inline overrides, scripts and animation. The builder assumes trusted input and provides no general SVG sanitization. Keep the page and downloaded master local because both include hidden sources.

This smaller panel uses the demo master. Parts and sliders also work separately.

```python
from pathlib import Path
from drawing.finish import FinishPanel

panel = FinishPanel("mix.svg", "River at dusk")
panel.part("water", "Water", {"A": None, "B": "water-B"}, initial="B")
panel.slider("halo", "Halo strength", values=range(101), initial=17, unit="%",
             targets={("lamplight", "opacity"): lambda percent: percent / 100})
panel.detail("Water", (110, 208, 420, 146))
panel.compare("A", "compare-A")
panel.save("water.html")

# For a direct request to keep water A and try 30% light.
trial = panel.selection(water="A", halo=30)
Path("trial.svg").write_text(panel.render(trial), encoding="utf-8")
```

- Each part maps a user-facing option to a group ID. Use `None` to show the underlying base. A group can contain clipped raster, vector marks or both. Keep independent switches on separate branches with visible ancestors. Combine dependent changes into one option. Place each comparison in an opaque full-frame group above the mix. The panel rejects nested switches and sliders on a comparison group, its ancestors or its descendants. Check shared definitions such as gradients and filters separately so adjusting the mix leaves the original unchanged. Detail boxes use `(x, y, width, height)` in canvas units.
- A slider samples an increasing sequence of numbers. Give each target attribute one owner. A single control can drive multiple attributes, such as two ellipse radii. Supported targets include opacity, fill and stroke opacity, stop opacity, coordinates, radii, dimensions, stroke width and blur deviation. The browser and Python use the same sampled strings. Check the starting values against the saved master and inspect both extremes.
- Keep the master, panel definition and returned selection together. Pass the decoded JSON to `panel.render(selection)` to check the revision, every key and each value. For a partial change, use `updated = panel.revise(selection, halo=30)`. It validates the last agreed selection and preserves all unnamed choices. Use `panel.selection()` only when starting from the initial proposal. Follow the [selection and review steps](../../../techniques/finish-board.md#apply-the-selection) before delivery.

## Run the lantern

Use Python 3.10+ in a virtual environment from `library/python-svg/`. The numerical dependencies support pressure and motif placement. Only review needs Pillow and the system command `rsvg-convert` from librsvg.

```sh
python -m pip install -r linework/requirements.txt
python -B lantern.py
python -m pip install -r render_tests/requirements.txt
python -B review_demo.py
python -B -m unittest discover -s render_tests -v
```

The scripts write to `scratch/python-svg/` at the project root. Compare the editable `early.svg` and `lantern.svg`. Both use the same quadratic wing paths. The [pens](../linework/README.md#pen-presets) move the peak from the wing tips toward the body.

The stars demonstrate [scatter_along_path](motifs.py). Pass a function drawing one motif around its local origin. The helper stamps it from the start at equal arc-length intervals before the end, rotating the local x-axis along the tangent. Scale and extra rotation are sampled from the supplied ranges with a local seed. Use one continuous open guide with nonzero segments and at most 10,000 placements. Check spacing near tight bends. Keep the motif design in the artwork.

## Compare local changes

![The same wings with early and late pressure peaks](../wings.png)

[Review helpers](../review.py) return RGBA Pillow images. Use the [inspection sequence](../../../techniques/perceptual-sensitivity-map.md#inspect-and-correct-a-small-area) to relate a crop to its surroundings.

```python
from review import compare_crops, difference_bounds, render, render_crop
from lantern import OUT

a, b = OUT / "early.svg", OUT / "lantern.svg"
compare_crops([a, b], (224, 103, 80, 44), scale=4).save(OUT / "wings.png")
render_crop(b, (170, 70, 220, 120), scale=2).save(OUT / "sky.png")
print(difference_bounds(render(a), render(b), ignore=[(188, 87, 122, 60)]))
```

Use integer (x, y, width, height) bounds in **native render pixels** for crops. The renderer scales the full SVG by a positive integer before cropping. Large scale factors can use substantial memory. Match the canvas size, framing and renderer yourself. Equal image dimensions alone cannot establish alignment.

Difference bounds and ignored rectangles use **actual input image pixels**. The result covers every changed RGBA channel outside ignored rectangles, or returns `None` for no changes. Exclude only intended edits. Compare the whole picture separately.
