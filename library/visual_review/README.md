# Visual Review Toolkit

Use [separate findings and redraw comparisons](quality.md) at 00a, 07, 08 and 11. Check the exact files before proposing a mix of original and edited parts.

Use [Project State](../project_state/README.md) to select the artwork and its revision. Run the demonstration from the repository root with the [shared environment](../README.md#agent-environment).

```sh
uv run --locked python -m library.visual_review.demo
```

The fixture changes a sleeve and moves the head of the figure in the doorway. Open `whole` first, then `context` and `detail`. The earlier revision occupies the left panel. The doorway edit appears in `outside_change_bounds`. The separate `redline` SVG outlines the intended crop in blue and the bounds of the outside changes in red.

## Check structure at 03

[Prepare saved-camera guides and compare roughs](structure.md) offline. Review the construction before colour and verify the same drawing and guides when work resumes.

## Measure regions and cross-sections

Use [measure.py](measure.py) to check a specific observation, such as whether a stroke widened or the ground beside it darkened. Choose a region and a line across the feature before comparing. Use opaque 8-bit sRGB stills in stored orientation. Flatten transparency on the intended background first. The tool does no registration, rescaling or colour management.

After the [detail protection example](../compositing/README.md#protect-existing-detail), compare a section across the upper ring with its original. Run from the repository root.

```sh
d=scratch/ring-test
uv run --locked python -B -m library.visual_review.measure "$d/retained/protected.png" --against "$d/assembly/scene.png" \
  --box 435 86 490 127 --line 450 86 450 123 --threshold 180 --flank 3 --reference 38
```

The command prints JSON. Omit `--against` for one image. For registered pairs, `delta` is candidate minus baseline, including the sample-by-sample signal difference. Keep the report with the exact inputs and selections. For different compositions, measure corresponding features separately and specify each object's reference length in pixels.

- **Region.** Supply `--box LEFT TOP RIGHT BOTTOM` with right and bottom excluded, or a full-frame binary grayscale `--mask` with white selecting pixels. Together they select the intersection. With no region or line the whole image is measured. The report gives mean and nearest-rank percentiles for Pillow luma and HSV saturation on 0–255 scales. Hue bins use RGB directly to avoid rounding near boundaries. Each of the twelve bins includes its lower bound and excludes its upper bound, starting with red at 0° to below 30°. Zero-saturation samples are counted separately.
- **Section.** Supply `--line X0 Y0 X1 Y1` and `--threshold` from 0 to 255. Both endpoints are included. The line samples the nearest pixel at each step along the longer axis, independently of the region. Inspect luma, saturation and Pillow hue (0–255, null for grey). The signal defaults to `luma`. Choose `--channel min_rgb` to require all three channels to reach the threshold, or `--channel darkness` for 255 minus luma.
- **Width.** Choose a zero-based `--focus` sample inside the intended band. The default is the first signal maximum in the baseline or single image. The same index is tested in both frames. A band is the contiguous run at or above threshold containing that index. A missing band gives null. Width is the sample count times the pitch along the line, an estimate for oblique lines. A run touching an endpoint has unknown width. `--reference` divides width by the specified length to give `relative_width`.
- **Surroundings.** `before` and `after` follow line order. Each side uses the adjacent `--flank` samples (default 3) for mean luma and saturation. An incomplete window gives null. For each edge, follow the signal inward across rises and flat steps until the first drop or the opposite edge. That side's `peak` gives the sample index used for contrast against the mean flank signal. `transition_px` measures the distance between the first 90% and 10% crossings of that contrast from the local peak outwards, interpolated between samples.
- **Multiple peaks.** The band's `peak` is the first maximum. When a valley separates the two edge peaks, `multiple_peaks` is true. Inspect the profile before interpreting the widths as softness. A flat top alone counts as one peak. Other marks in the flank can still distort the estimate.

For repeated checks, import `region`, `section` or `measure` and pass Pillow images. Repeat at several positions. Record [visual findings](quality.md) separately. Pixel measurements cannot determine whether a material looks convincing.

## Offline feedback

Choose a [review question](../../docs/visual-review-benchmark.md#choose-a-question). Use a new revision for any change to images, order, side assignment, prompt, scale or display conditions. Only opaque IDs, rendered works and viewer instructions belong in the viewer. [Keep predictions and scoring separate](benchmark/README.md).

Load [review-session.js](review-session.js) and the relevant feedback script as classic scripts in an offline page. The same scripts support Node via `require`. This example assumes the page supplies its revision, ordered IDs, export buttons and a hidden read-only textarea for manual copy.

```js
const codec = SingleFeedback.create(revision, ids)
const session = ReviewSession.create(codec)
try {
  session.resume()
} catch {
  showMessage('Could not resume. You can import a saved JSON file.')
}
function answer(index, rating, note) {
  session.set(index, {rating, note})
  try {
    session.save()
  } catch {
    showMessage('Local storage unavailable. Save a JSON file before leaving.')
  }
  showItem(session.next()) // -1 when every slot has an answer
}
saveButton.onclick = () => session.download()
copyButton.onclick = async () => {
  const copied = await session.copy(copyField)
  showMessage(copied ? 'Copied' : 'Copy the selected text.')
}
```

Use a separate browser profile or storage per respondent. `save()` and `resume()` use local storage keyed by format, revision and role where applicable. A local file may have no persistent storage. Make JSON export available throughout. To import, confirm replacement of any current answers, call `session.restore(await file.text())` and save again. Invalid data throws before replacing any answer. `session.json()` returns the same text used for download and copy. `session.answers()` returns a snapshot. Use zero-based indices and `session.set(index, null)` to undo. Keep notes and responses private.

Changing or restoring answers clears and hides the manual copy field. Copy or download again after an edit. A previous download or system clipboard entry still contains the earlier answers.

### Single feedback

[single-feedback.js](single-feedback.js) accepts a 1–5 integer grade or the string `"skip"` in `rating`. A note, viewport and displayed image dimensions are optional. Record dimensions as positive integer pairs in CSS pixels. Supply the scale on the page. Keep the grade anchors and viewing conditions with the protocol. Where exact size matters, check recorded dimensions against that protocol before interpreting scores.

```js
const single = SingleFeedback.create('example-edition', ['a', 'b', 'c'])
const partial = single.encode([
  {rating: 4, note: 'Clear gaze', viewport: [960, 720], display: [400, 500]},
  {rating: 'skip'},
  null
])
const answers = single.decode(partial)
```

All formats require one ordered slot per ID. In the single and paired formats an answer object passed to `encode` or `session.set` may include an `id`. If present, it must match the ID assigned to that slot. A mismatch rejects the update and preserves existing answers. A skip is a completed response. A null slot is unanswered. The [scorer](benchmark/README.md) rejects unfinished rounds.

### Paired feedback

For a custom left/right study, embed [paired-feedback.js](paired-feedback.js) in the offline page or load it as a classic script. Give `PairedFeedback.create(revision, ids)` a revision string and the ordered array of unique string IDs. Derive the revision from the source image digests, pair order, left/right assignment, prompt and viewing conditions. Keep the answer key in the study. Use opaque IDs to preserve masking.

Use `ReviewSession.create(PairedFeedback.create(revision, ids, 'viewer'))` with `session.set(index, choice)`. Each `paired-feedback/v2` file carries a required `role`. The codec defaults to `viewer`. Use a separate [prediction codec](benchmark/README.md#before-feedback) with the role `prediction` for each method. Import rejects missing or mismatched roles. Preserve the distinction between a completed decision, an explicit skip and an unanswered pair.

| Choice | Meaning |
| --- | --- |
| `left` or `right` | Choose that side |
| `tie` | Both alternatives are equally good for this question |
| `neither` | Both alternatives are unacceptable |
| `skip` | Cannot judge |
| `null` | No answer yet |

To record viewing conditions, pass an object with `choice` and optional `viewport` and `display`. Record each size as a positive integer width and height in CSS pixels at the moment of the answer. Use the actual displayed image sizes in left, right order. For a correction, supply the measurements again with the new choice. An unanswered slot stays `null`.

```js
const paired = PairedFeedback.create('example-edition', ['a', 'b'], 'viewer')
const session = ReviewSession.create(paired)
session.set(0, {choice: 'left', viewport: [960, 720], display: [[320, 500], [410, 500]]})
session.set(1, 'tie')
const reply = JSON.parse(session.json())
const entries = paired.decode(reply) // Measured entry and plain 'tie'
const choices = paired.decodeChoices(reply) // ['left', 'tie']
```

For a page that already maintains its own state, pass the array of choices or measured entries to the codec's `encode`, then call `PairedFeedback.download(reply)` and offer the same JSON as copyable text. Use `decode` to preserve dimensions across imports and `decodeChoices` to compare choices alone. Both accept v2 replies without measurements. The [paired scoring rules](benchmark/README.md#after-submission) exclude viewer skips and report reviewer abstentions separately.

**Earlier studies.** Files in `paired-feedback/v1` carry no role. The v2 reader rejects them and leaves older browser storage untouched. Keep the original answers, prediction manifest and digest together. Use the original study's viewer and scoring code to resume or verify that round. Check the source of each file before interpreting the results. Never infer its role from the choices. Start new rounds with v2 on both sides.

### Multi-axis feedback

Load [multi-axis-feedback.js](multi-axis-feedback.js) with the same session controls. Use the [planned schema](benchmark/README.md#several-questions-per-pair) for both viewer and predictions. Give each axis a distinct name and a visible question. Keep each pair open until every required field has an answer. Save one value per pair.

```js
const schema = {axes: ['balance', 'motion'], high: 3, neither: true}
const codec = MultiAxisFeedback.create(revision, ids, schema, 'viewer')
const session = ReviewSession.create(codec)
session.set(0, {
  choices: {balance: 'tie', motion: 'right'}, grades: [2, 3],
  note: 'The right pose leans into the turn.',
  viewport: [960, 720], display: [[320, 500], [410, 500]]
})
const reply = JSON.parse(session.json())
const values = codec.decode(reply)
```

Each axis accepts `left`, `tie`, `right` or `skip`. Enable `neither` explicitly when both can fail. Optional `high` sets the maximum integer grade from 2 through 5. When enabled, require one grade per side in left, right order from 1 through that maximum or `skip`. Otherwise omit `grades`. Notes and dimensions are optional. A null value leaves the whole pair unanswered. The exported `multi-axis-feedback/v1` JSON binds each value to its ordered ID and the revision. Use the same download, copy and restore handlers as above.

The codec writes a required `role` field. Viewer sessions use `viewer` (the default) and reject forecasts. Use `prediction` for method packets even if they contain no forecasts. Import rejects a missing or mismatched role before replacing answers. This helps catch file mix-ups. It cannot authenticate the author.

Check partial and full round trips before inviting feedback. Run `node --test library/visual_review/tests/*.test.cjs` from the repository root.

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
