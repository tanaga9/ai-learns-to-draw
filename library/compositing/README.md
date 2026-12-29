# Registered layers and protected pixels

These offline tools implement the [compositing checks](../../techniques/compositing.md). Run from the repository root with the [shared environment](../README.md#agent-environment). Work in a common sRGB frame with stored orientation, identical dimensions and no automatic cropping. The tools compare decoded RGBA bytes and omit metadata on PNG export. They perform no colour management.

## Try the example

Use a fresh output directory. The [demo](demo.py) constructs a planet and a ring. It writes synthetic metadata, an editable layered SVG, registered inputs and two PNG states. No model is involved. The commands below can run sequentially in the same shell.

```sh
d=scratch/ring-test
uv run --locked python -B -m library.compositing.demo "$d"
uv run --locked python -B -m library.compositing mask "$d/matte.png" "$d/open.png" --grow 4
```

The mask command opens every nonzero pixel of a grayscale image. A positive radius expands the area by a square neighbourhood. A negative radius contracts it. Optional `--protect fixed.png` excludes white pixels of a binary mask last. Use an opaque grayscale file. An empty or completely open result fails. Check the final opening before any submission.

## Restore and verify

```sh
uv run --locked python -B -m library.compositing restore "$d/assembly/scene.png" "$d/return.png" "$d/mask.png" "$d/lock"
uv run --locked python -B -m library.compositing verify "$d/assembly/scene.png" "$d/return.png" "$d/mask.png" "$d/lock/protected.png"
```

The binary mask uses white for edits and black for preservation. Restore writes a fresh folder containing `protected.png` and `check.json`. The report counts protected pixels, changes in the raw return outside the edit and mismatches in each part of the export. Verify exits with failure if even one channel differs from the guide outside or from the return inside. Use [Forge protect](../forge_neo/README.md#matched-inpaint-pairs) to additionally check generation records and input digests. A perfect pixel check says nothing about the quality of a visible join.

## Assemble a scene

```sh
uv run --locked python -B -m library.compositing scene "$d/sky.png" "$d/extraction/cutout.png" "$d/ring.png" "$d/front.png" "$d/scene" --shadow "$d/shadow.png"
```

Supply background, RGBA lead, complete RGBA addition, binary front selector and a new folder. Where the selector is white the addition sits in front. Black places it behind. The optional RGBA shadow changes the lead's colour while preserving its alpha, including along soft edges. Keep the complete input for future movement. The helper cannot reconstruct a hidden contour from a flat picture.

Inspect `scene.png` beside `without.png`. In `layers.svg` the editable raster planes are background, rear, lead, shadow and front. The lead and shadow share a group mask. Its `coverage` image applies the lead's alpha once to the shaded surface. Move the group as a unit to keep the mask aligned. Change the CSS rule for `.addition` from `display: inline` to `display: none` to hide rear, shadow and front together. Different SVG renderers can round soft edges differently. Use the lossless PNG for exact sample comparisons. The SVG includes hidden content and inherits its sharing limits.
