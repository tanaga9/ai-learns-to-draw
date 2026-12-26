# Visual Review Toolkit

Use [Project State](../project_state/README.md) to select the artwork and its revision. Run the demonstration from the repository root with the [shared environment](../README.md#agent-environment).

```sh
uv run --locked python -m library.visual_review.demo
```

The fixture changes a sleeve and moves the head of the figure in the doorway. Open `whole` first, then `context` and `detail`. The earlier revision occupies the left panel. The doorway edit appears in `outside_change_bounds`. The separate `redline` SVG outlines the intended crop in blue and the bounds of the outside changes in red.

## Compare cleanup candidates

Use [CandidateReview](candidates.py) at 07 to help a person inspect several full-frame returns from the same stage and guide. It produces a single offline HTML file containing all the images. For Forge Neo, use the [checked case reader](../forge_neo/README.md#interactive-cleanup-comparison). The Python API also works with other permitted local stills.

### Use the viewer

- Select **A** and **B** on the thumbnail cards. Clicking a thumbnail puts it in B. Assigning the opposite slot swaps the pair. Use the arrow keys to step through filtered alternatives for B.
- Compare side by side, show A or B alone, or use the wipe slider. Space or a double click switches between A and B. Drag either picture to pan both. Zoom with the wheel or the buttons. Use **1:1** for one CSS pixel per source pixel and **Fit** to restore the full frame.
- Jump to a named detail to centre and fit its bounds. The two views use the same canvas coordinates. Check nearby structure when a landmark moves.
- Mark either image **Favorite**, **Hold** or **Skip**. Repeat a mark to clear it. Filters intersect across model, strength, reported seed and mark. They affect the thumbnail list and leave the pair and marks intact. A browser may remember the last pair and marks for that revision.
- Open **Review marks** and copy the text into chat. Say which action you want. The reply contains the set revision, pair in A/B order and three lists of IDs. It omits images and run settings. [Confirm the scope](../../techniques/model-assisted-cleanup.md#shortlist-with-the-user) separately. A draft or favourite never selects a production input automatically.

### Try the lantern example

From the repository root, use the existing [lantern variants](../python-svg/finish_demo.py) as stand-ins. This example makes no model requests. It leaves unknown settings blank or marked with a question mark.

```sh
uv run --locked python -B library/python-svg/finish_demo.py
uv run --locked python -B - <<'PY'
from pathlib import Path
from library.visual_review.candidates import Candidate, CandidateReview

folder = Path("scratch/python-svg/finish")
review = CandidateReview(Candidate(k, (folder / f"{k}.png").read_bytes()) for k in "ABC")
review.save(folder / "candidates.html", title="夕暮れの川", language="ja", pair=["B", "C"],
            details=[("翼", 201, 79, 130, 97), ("水面", 110, 208, 420, 146)])
PY
```

Open `scratch/python-svg/finish/candidates.html`. Each save requires a fresh filename. Use an ordered list of distinct short IDs with same-size PNG, JPEG or WebP stills in stored orientation. Prepare sRGB inputs. The page uses decoded RGBA previews with embedded metadata removed. Provide optional `model`, `strength`, `seed` (reported), `requested_seed` and `source` (private provenance) on each candidate. Pass detail labels and integer `x, y, width, height` in native pixels from the top left.

Keep the page with the project under the strictest input restrictions. All frames and supplied comparison labels remain accessible. Save the case map separately. Rebuild the same ordered review from the source files and call `review.validate(json.loads(reply))` on the copied JSON. A changed ID, order, image, setting or provenance invalidates the revision. Unknown IDs and conflicting marks are rejected. The generic API relies on the lead to verify guide, stage and permissions.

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

Set `CHROME_BIN` to the local Chrome or Chromium executable to include the viewer interaction test. It uses synthetic images and a temporary browser profile to check model labels, frame switching, marks, filtering and the handoff to chat.
