# Reference Board

Search project references by intended use, sharing destination and exact tags. The board reads the [Project State manifest](../project_state/README.md) and works without a catalogue service.

At [00 · Visual Brief & Mood Board](../../techniques/visual-brief.md), use this tool to find candidates for each decision. Transfer permitted images to the [selected tldraw editor](../../techniques/visual-brief.md#editor-order-and-stop-condition). The search and optional sheet do not create an editable board or record user approval.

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
