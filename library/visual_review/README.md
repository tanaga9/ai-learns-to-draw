# Visual Review Toolkit

Use [Project State](../project_state/README.md) to select the artwork and its revision. Run the demonstration from the repository root with the [shared environment](../README.md#agent-environment).

```sh
uv run --locked python -m library.visual_review.demo
```

The fixture changes a sleeve and moves the head of the figure in the doorway. Open `whole` first, then `context` and `detail`. The earlier revision occupies the left panel. The doorway edit appears in `outside_change_bounds`. The separate `redline` SVG outlines the intended crop in blue and the bounds of the outside changes in red.

## Inspect a registered image

```sh
uv run --locked python -m library.project_state inspect "$project" candidate 1 \
  --against scene 1 --element sleeve --context 24 --scale 2 --redline
```

Set `project` to the directory returned by the demo or use your own project and artifact IDs. Register the earlier and later files under separate IDs when comparing historical revisions. Both files must share the same native frame, crop and camera. Equal dimensions alone cannot establish alignment.

- Omit `--against` for one artwork. With no crop option, the command renders the whole at native size.
- Use `--element ID` for an SVG crop proposal. The tool combines the ink bounds across the two versions and clips them to the frame with one pixel of padding for antialiasing. SVG clips and effects can make the proposal differ from the visible mark. Check the surrounding view and override the proposal with `--bounds X Y WIDTH HEIGHT` when needed.
- Use `--bounds` for an explicit region in native pixels from the upper left. Outside-change detection compares native pixels outside that region, without the context margin. Its result is one enclosing rectangle and can include gaps between changed marks. It measures pixel changes, including alpha, without judging the edit.
- Use `--mirror` and `--grayscale` for additional whole views. Use `--redline` for a separate transparent overlay in native coordinates. Inspect the untouched previews whenever a mark is obscured by the overlay.

The Python entry point is `from library.visual_review import inspect`. The CLI prints JSON with panel order, frame, crop, context, scale, output paths, sharing and whether outside changes were checked. Output paths resolve from the project root. Each run writes a fresh directory under that project's `scratch/`. Keep private outputs with their owning artwork.

The toolkit checks the registered bytes and dependency revisions and inherits sharing restrictions. It preserves the manifest and assets. The renderer receives self-contained SVG bytes without a filesystem base URL. For PNG, WebP and JPEG, use explicit coordinates and an unanimated file in its stored orientation. Pixel comparisons use the local renderer. Use the same machine and settings when comparing exports across sessions.

```sh
uv run --locked python -B -m unittest discover -s library/visual_review/tests
```
