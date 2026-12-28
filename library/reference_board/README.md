# Reference Board

Search project references by intended use, sharing destination and exact tags. The board reads the [Project State manifest](../project_state/README.md) and works without a catalogue service.

At [00 · Visual Development Board](../../techniques/visual-brief.md), use this tool to find candidates for each decision. Place permitted images in the Mood Board area of the [selected tldraw editor](../../techniques/visual-brief.md#editor-order-and-stop-condition). Preserve this page for the [return after render approval](../../techniques/visual-brief.md#return-to-the-board-at-02). The search and optional sheet do not create an editable board or record user approval.

## Search for a reference

Run from the repository root. The example records a hand and shoulder crop for checking contact.

```sh
uv run --locked python -m library.project_state references \
  library/project_state/example shoulder-contact contact \
  --destination local --feature shoulder --limit 3
```

For a contact sheet, copy the example with the [Project State setup commands](../project_state/README.md#run-a-small-example), pass the copy's path as the project root and add `--sheet`. Open the PNG path returned in the response, relative to that project. Each row shows the reference crop alongside its source with the crop outlined. Without a crop, both views show the full source. An empty result produces no sheet.

## Register and query

Add a reference to `references` in the manifest and register its source as an artifact. Pin the source revision. Use the optional `subject`, `angle` and `feature` arrays for searchable labels. Each flag can be repeated. All supplied tags must match within their own fields, after Unicode normalization and case folding. For example, a tag of `目元` matches that exact label while `目` requires its own label.

Set `permitted` and `excluded` for the reference's purposes. Exclusions take precedence. A reference permitted for clothing is unavailable for contact unless contact is permitted separately. The returned `match` values describe the selection. Results linked to the goal for the requested use come first, followed by other eligible references. Within each group, cropped references come first and IDs break ties. The limit applies to eligible results with verified artifacts.

- **Local** queries can return local and public references. Existing reviewer feedback is reported as recorded metadata.
- **Public** queries omit local references, local sources and derivatives of local sources. Reviewer feedback stays local.
- Old revision pins, changed files and missing or unverified inputs are skipped. A result includes the project-relative source path, revision, frame, crop and effective sharing. A `public` label describes eligibility under this manifest. Confirm publication or backend authorization separately.

A search reads the current manifest each time. It writes a new project-local scratch PNG only when a sheet is requested and results are available. Requery before using old results after revisions or sharing changes. Keep prior sheets within the project's permitted scope and preserve source provenance when reusing any crop.

The Python entry point is `library.reference_board.references`. Its query arguments follow the CLI. Pass a sequence of tags for each optional field. The sheet uses the same SVG and raster reader as the [Visual Review Toolkit](../visual_review/README.md).

```sh
uv run --locked python -B -m unittest discover -s library/reference_board/tests
```

## Selection badges

Use the [badge convention](../../techniques/visual-brief.md#selection-badges) on Mood Boards and Finish Boards. The Python helpers prepare plain data offline. They never open a vault, change a board or write a decision.

For [Concept Boards](../../techniques/concept-board.md), place original thumbnail candidates separately from the Mood Board references. Keep pitches away from the initial reading view. For an Obsidian Tldraw Bridge board, observe the current page first. Choose a fresh ID prefix and an empty strip in the margin. Create the tray after placing the images so the badges stay visible. The defaults need about 1,120 × 50 page units. Adapt the origin, short labels and counts to the board.

```python
from library.reference_board.badges import badge_tray

shapes = badge_tray("options", 0, 800, labels=("Use", "Hold", "Skip"), counts=(6, 3, 3))
operations = [{"op": "createShapes", "shapes": shapes}]
```

Pass the JSON operations to the bridge's `apply` with the observed page ID and revision. Verify persistence, legibility and stacking in the preview. Reuse an existing tray. On tldraw Offline, use equivalent native movable shapes and inspect the saved canvas directly.

After edits, use an unfiltered `observe` response for the whole page. If paginated, collect all pages of results for the same document, page ID and revision before supplying the combined shapes with offset zero and no next offset.

```python
from library.reference_board.badges import badge_overlaps

report = badge_overlaps(observation)
for mark in report["marks"]:
    print(mark["badge"], mark["symbol"], mark["images"])
```

The report includes the revision, page, badge bounds and every image shape whose page bounds intersect a matching symbol's bounds. It includes spare badges and duplicate symbols. An empty list can also mean a mark on text. Check the preview for actual overlap, clipping, rotation, stacking and annotations. Resolve each shape ID to its labelled card and source version before reading back a choice. Keep observations and reports in the owning project.
