# Visual Review Toolkit

Use [separate findings and redraw comparisons](quality.md) at 00a, 07, 08 and 11. Check the exact files before proposing a mix of original and edited parts.

Use [Project State](../project_state/README.md) to select the artwork and its revision. Run the demonstration from the repository root with the [shared environment](../README.md#agent-environment).

```sh
uv run --locked python -m library.visual_review.demo
```

The fixture changes a sleeve and moves the head of the figure in the doorway. Open `whole` first, then `context` and `detail`. The earlier revision occupies the left panel. The doorway edit appears in `outside_change_bounds`. The separate `redline` SVG outlines the intended crop in blue and the bounds of the outside changes in red.

## Check structure at 03

[Prepare saved-camera guides and compare roughs](structure.md) offline. Review the construction before colour and verify the same drawing and guides when work resumes.

## Compare cleanup candidates

For masked edits, compare [verified seed pairs](../forge_neo/README.md#matched-inpaint-pairs) with protected pixels restored. Use the [composite template](quality.md#review-a-composite) to record the visual findings separately.

### Project gallery

At 07 the lead maintains one [offline gallery](gallery.py) for the project. Open it as soon as two cleanups are comparable. Append later returns to the same ordered list, including variants from earlier favourites. Keep one stage, guide and framing per set. Start a separate set when any of these changes. Keep previews and text-only trials separate.

Create `cleanup-gallery.json` in the owning private artwork or study. Paths are project-relative. Give each candidate a permanent project-wide ID. Use `parent` only for a known variation of an earlier ID. For example, the third entry below could be appended on a later trial.

```json
{
  "language": "ja",
  "sets": [
    {
      "stage": 1,
      "items": [
        {"id": "A1", "case": "cleanup/first"},
        {"id": "A2", "case": "cleanup/second"},
        {"id": "B1", "case": "cleanup/third", "parent": "A2"}
      ],
      "details": [["Face", 90, 12, 116, 124]]
    }
  ]
}
```

- For Forge Neo use `case` to read the [checked generation records](../forge_neo/README.md#interactive-cleanup-comparison). Prompt comparison omits adapter triggers, including multiline text. Keep the original `input.json` for older adapter cases without a recorded prompt boundary. If that text cannot be matched to the reviewed request, the positive prompt stays blank. Check the prepared settings separately for stack differences.
- For other permitted stills use `image` and `guide` file paths instead of `case`. Supply known `model`, `strength`, `seed`, `prompt` and `negative_prompt` fields when available. Verify the original, settings and permissions yourself. Missing prompt text appears blank. The tool checks matching guide bytes and return dimensions. The lead checks stage and alignment.
- Use stage 1 or 2. Optional detail jumps use a label and native pixel bounds in x, y, width, height order. Do not reorder or replace earlier entries. Preserve the manifest and `comparisons/cleanup-gallery-state.json` with the original returns.

```sh
project=private/artworks/example
uv run --locked python -B -m library.visual_review.gallery "$project"
```

Open or reload `comparisons/cleanup-gallery.html`. The gallery starts with the last set. Search IDs or prompt text, combine filters, assign A and B and open **Compare A/B**. **Prompt changes** highlights the span between the common beginning and end for each prompt. The parent button compares a variant with its source or opens the source set if it belongs to another stage or guide.

Before extending the list, validate and save any returned marks for the displayed set. Put the user's copied JSON in `reply`.

```sh
uv run --locked python -B -m library.visual_review.gallery "$project" --choices "$reply"
```

The command rejects stale replies and changes to earlier candidates. Rebuild after appending. Checked marks and the pair carry forward. New IDs start unmarked. Browser drafts are local and may be unavailable. The whole page contains full images and private prompt text. Keep it under the strictest input restrictions. For an isolated comparison without prompt text, [CandidateReview](candidates.py) still writes a standalone page.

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
