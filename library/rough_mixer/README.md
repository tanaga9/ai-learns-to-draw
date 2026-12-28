# Rough Mixer

At 04 the lead opens this offline Japanese panel as soon as the three [independent roughs](../../techniques/ensemble-rough-sketching.md#choose-a-mix) are ready. Repeat for each revision round. Keep the unmodified equal mean and record any proposed variation separately. A trial does not change the approved direction or select a cleanup guide.

## Prepare a round

Run from the repository with Node.js and the shared Python environment. Replace the example paths with a new folder under the project's `rough/` and the current registered, opaque sRGB inputs in A, B, C order.

```sh
uv run --locked python -B -m library.rough_mixer prepare rough/mix-01 rough/a.png rough/b.png rough/c.png
```

This saves `index.html` and the unblurred `mean.png`, then opens the page in the default browser. Use `--mattes a-mask.png b-mask.png c-mask.png` for optional grayscale silhouettes, `--detail 0.5 0.5 2.5` for a focal crop and `--title` for the work's name. The browser needs no server or network. On a headless machine use `--no-open`, then provide the page to the user for local review. Keep all embedded sources private to the same audience.

## Render a selection

Keep `mean.png` if the user chose the unchanged mix. For an adjustment, **設定付きPNG** saves a full-size candidate with the settings and revision embedded in a PNG text field. Keep this local file intact. Image editors or messaging apps may discard metadata. **設定を読み込む** restores settings from this file or a saved JSON on the matching page. **画像のみ** saves just the pixels. Record the user's choice or delegation separately from downloads.

The lead renders the chosen candidate using the same three current sources. Replace `candidate.png` with the local download. A settings JSON from **JSON 保存** or **設定をコピー** also works, including earlier versions with a matching revision.

```sh
uv run --locked python -B -m library.rough_mixer render rough/mix-01/index.html rough/mix-01/candidate.png rough/mix-01/guide.png --sources rough/a.png rough/b.png rough/c.png
```

The renderer reads only data from the page and runs the same local pixel code as the browser. It checks the revision, dimensions and ordered source pixels and refuses to overwrite an export. For a settings PNG it also checks the reproduced pixels against the saved preview before writing a clean guide. JSON alone contains no preview to check. If a source or mask changes, prepare a fresh round and revisit the choice. Check current mask dependencies separately. At 05 compare the result with the chosen preview, mean and each rough. Record the actual input in [Project State](../project_state/README.md#record-a-rough-mixer-round).

## Verify before cleanup

Use one of these read-only checks for a full-frame guide, including on resume.

```sh
uv run --locked python -B -m library.rough_mixer verify rough/mix-01/index.html rough/mix-01/guide.png --selection rough/mix-01/candidate.png --sources rough/a.png rough/b.png rough/c.png
uv run --locked python -B -m library.rough_mixer verify rough/mix-01/index.html rough/mix-01/mean.png --mean --sources rough/a.png rough/b.png rough/c.png
```

Use the same selection file as for rendering. Stop on mismatch and check the round and source order. For a deliberate repair or layer crop, verify the parent guide and review the [derivation](../../techniques/model-assisted-cleanup.md#prepare-layer-guides) separately. Share only the reviewed clean PNG within the authorized scope. Keep the page, settings PNG and JSON local.

Verification accepts the plain PNGs written by the mixer. It rejects extra chunks, including EXIF, comments, colour profiles and settings, and any data following the PNG. If needed, render a new clean guide from the original selection.

### Fit a smaller cleanup frame

When the requested or [backend dimensions](../forge_neo/README.md#one-guide-one-case) require a smaller frame, preserve the verified master. Choose a supported size close to its aspect ratio. For example, with a larger portrait master, run the following from the project environment.

```sh
round=rough/mix-01
uv run --locked python -B -m library.rough_mixer fit "$round/index.html" "$round/guide.png" "$round/small.png" --size 768 1024 --selection "$round/candidate.png" --sources rough/a.png rough/b.png rough/c.png
uv run --locked python -B -m library.rough_mixer verify "$round/index.html" "$round/small.png" --master "$round/guide.png" --size 768 1024 --selection "$round/candidate.png" --sources rough/a.png rough/b.png rough/c.png
```

For the equal mean, use `mean.png` as the master and replace `--selection FILE` with `--mean`. Both commands replay the mix and check the full-size master first. The fit uses Pillow Lanczos, preserves the entire frame and repeats edge pixels to fill the centred margins. An odd extra pixel goes to the right or bottom. The read-only check repeats the same fit and compares every output pixel. Other resizing methods can produce different pixels.

Inspect the smaller guide and margins before submission. Register it separately with the master revision, dimensions and method. Cite the smaller guide in the cleanup attempt and repeat the paired check on resume.

## Artwork scripts

From an artwork script running in the repository environment, pass three registered, opaque sRGB images in A, B, C order. Set the detail centre in fractions of frame width and height, followed by the magnification relative to fit.

```python
from library.rough_mixer.build import prepare

prepare("rough/mix-01", ["rough/a.png", "rough/b.png", "rough/c.png"],
        title="Rough review", detail=(0.5, 0.5, 2.5))
```

For optional cast shadows and reflected light, supply `mattes=[a, b, c]` as three same-size Pillow L images with white subjects on black. Derive them from each artist's shapes without existing cast shadows. Keep artwork-specific extraction in the project. The output embeds all sources and masks. Keep the HTML and exports within the source sharing boundary.

- Start from the equal sRGB channel mean. Moving one weight rescales the other two proportionally. Lock one weight to set the remaining split directly. Clicking a thumbnail gives that source full weight. The displayed percentages are rounded.
- Exposure scales the linearized base. The two light controls add colour independently. Drag the handles in placement mode. Shadow and bounce use offset soft silhouettes and inner edges as two-dimensional approximations. The light presets preserve the blend.
- Hold the comparison button to see the untouched mean. During interaction the preview uses smaller buffers. The settled view and PNG use the full frame. The footer shows the last six characters of the revision. The full revision covers the source pixels, masks and view configuration. Bump the format prefix for an incompatible rendering change.
- Check the default and each solo export against their sources, then test a known uneven ratio. Compare a relit export before and after a settings round trip. Inspect the silhouette for doubled edges and the face for lost detail.
