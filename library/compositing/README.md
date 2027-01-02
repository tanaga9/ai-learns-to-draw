# Registered layers and protected pixels

These offline tools implement the [compositing checks](../../techniques/compositing.md). Run from the repository root with the [shared environment](../README.md#agent-environment). Work in a common sRGB frame with stored orientation, identical dimensions and no automatic cropping. The tools compare decoded RGBA bytes and omit metadata on PNG export. They perform no colour management.

Use 8-bit sRGB inputs. For higher precision sources, retain the originals and deliberately prepare 8-bit working copies. The CLI and `still()` reject 16-bit PNGs before decoding. Use `still()` when reading files in Python too. Once another decoder has reduced colour depth to RGB or RGBA bytes, the original precision cannot be checked. Pixel guarantees apply to the working copies.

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

## Protect existing detail

Keep separate source layers when available. For a flattened image, mark the allowed edit first. Use the **unedited** guide to suggest additional locks inside it. Inspect the masks before editing and reuse the same ones across trials. A detector can miss a faint mark or select an unwanted contour.

Try the [ring example](#try-the-example) above. This stress test puts the original planet without rings underneath selected ring details. Inspect what survives over the sky and over the planet.

```sh
guide="$d/assembly/scene.png"
uv run --locked python -B -m library.compositing details "$guide" "$d/mask.png" "$d/features" --peaks 40 --texture 28 --edges 140 --blur 1.5
weights="$d/features/protection.png"
uv run --locked python -B -m library.compositing restore "$guide" "$d/source.png" "$d/mask.png" "$d/retained" --protection "$weights"
uv run --locked python -B -m library.compositing verify "$guide" "$d/source.png" "$d/mask.png" "$d/retained/protected.png" --protection "$weights"
```

Choose one or more detectors. Each writes a binary PNG named after the option. The thresholds are inclusive differences in Pillow luma from 1 to 255. Detection needs an opaque 8-bit sRGB guide. The shared `--radius` defaults to one pixel.

| Option | Response | Watch for |
| --- | --- | --- |
| `--peaks` | Rise above the brightest of four samples at the radius along the axes | Flat tops can be missed. The outer margin of that radius is excluded. |
| `--texture` | Absolute difference from a Gaussian blur at the radius | Both light and dark fine marks, including noise and edges |
| `--edges` | Local maximum minus minimum in a square of side 2 × radius + 1 | Both sides of a boundary. Equal-luma colour changes can disappear. |

The binary edit mask always sets the outer limit. White **allows** edits there. In `protection.png`, white **locks** the guide, black takes the result and grey mixes the two within that limit. The union of detections gets an optional outward Gaussian feather (`--blur` in pixels) and a common `--strength` from 0 to 1, default 1. Only full strength locks detected pixels exactly. Add `--protect fixed.png` to `details` for unconditional white locks in a separate binary mask. Review `details.json` for settings and counts. Selections can overlap or be empty.

For individual strengths, use `detail_masks(guide, area, ...)` and `protection_mask(area, [mask], strength=..., blur=...)` from [details.py](details.py). Combine the resulting weights with Pillow's `ImageChops.lighter` and pass the same image as `protection=` to `restore` and `verify`. A hand-painted opaque grayscale weight map also works. Partial weights require opaque pixels in both inputs and mix stored RGB values.

With protection, `protected` includes the outside and `locked_inside`. The verifier also checks the fully editable pixels against the result and `blended` pixels against the expected mix. Any export mismatch fails, including `blended_drift`. The raw drift count describes the input. Review the visible contrast around preserved marks with [matched sections](../visual_review/README.md#measure-regions-and-cross-sections) and inspect the whole picture at delivery size.

## Assemble a scene

```sh
uv run --locked python -B -m library.compositing scene "$d/sky.png" "$d/extraction/cutout.png" "$d/ring.png" "$d/front.png" "$d/scene" --shadow "$d/shadow.png"
```

Supply background, RGBA lead, complete RGBA addition, binary front selector and a new folder. Where the selector is white the addition sits in front. Black places it behind. The optional RGBA shadow changes the lead's colour while preserving its alpha, including along soft edges. Keep the complete input for future movement. The helper cannot reconstruct a hidden contour from a flat picture.

Inspect `scene.png` beside `without.png`. In `layers.svg` the editable raster planes are background, rear, lead, shadow and front. The lead and shadow share a group mask. Its `coverage` image applies the lead's alpha once to the shaded surface. Move the group as a unit to keep the mask aligned. Change the CSS rule for `.addition` from `display: inline` to `display: none` to hide rear, shadow and front together. Different SVG renderers can round soft edges differently. Use the lossless PNG for exact sample comparisons. The SVG includes hidden content and inherits its sharing limits.
