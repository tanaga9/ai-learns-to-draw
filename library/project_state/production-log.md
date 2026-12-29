# Local production log

For a process diary or a later article, enable logging once in the owning project. The [Project State manifest](README.md) remains the source of decisions. Run from the repository root.

```sh
project=private/artworks/example
uv run --locked python -B -m library.project_state.production_log enable "$project"
```

This creates a Git-ignored `production-log/` folder and imports existing decisions and available files. The log stays off for other projects. Successful Project State `record` calls, including replays, and [structure guide exports and comparisons](../visual_review/structure.md) refresh it. A log error leaves the saved decision or output intact. Restore access and run `sync` to retry. It recognizes comparison HTML by its stage marker or the previous viewer's title and data header, even under `scratch/`. Use `--include` for other supplements missed on first export.

- **timeline.md** lists the project revision, goal, reviewer, verdict, observation, reason and cited versions. Agent, human and automated judgments occupy separate entries. Each refresh rechecks earlier supplements and removes links to missing files and symlinks while retaining the CSV history. Review the latest decision for the relevant version before writing about a result.
- **assets.csv** retains observations of registered files and unregistered PNG, WebP, JPEG and SVG images outside hidden and scratch directories. Rows include project-relative paths, SHA-256, first observed UTC time for that version, dimensions where available, operation, input revisions, credit and source when recorded. A file whose bytes differ from its registered digest is marked changed. Repeated scans avoid duplicating unchanged rows.
- **Publication** stays local only. Keep the history private, including user feedback, rejected versions and original references. Review sharing rights and remove identifying details before preparing any public excerpts. No automatic uploads or external requests occur.

For paths that could start a spreadsheet formula, the CSV uses a relative `./` prefix. The history and links use the original filename, including literal apostrophes.

## At handoff

After manual edits or tools outside these hooks, run a refresh. Add specific scratch images, HTML comparisons or other supplements with repeated `--include` paths relative to the project.

```sh
uv run --locked python -B -m library.project_state.production_log sync "$project" \
  --include scratch/pose-check.png --include review/a-structure.json
```

The log indexes files in place. It cannot recover overwritten pixels or infer when historical work was made. Save every revision separately. Add missing credits and sources to the registered artifact, then sync. Keep hand-written notes outside the generated files. To pause automatic updates, rename the local `.enabled` marker and restore it to resume.
