# Local production log

For a process diary or a later article, enable logging once in the owning project. The [Project State manifest](README.md) remains the source of decisions. Run from the repository root.

```sh
project=private/artworks/example
uv run --locked python -B -m library.project_state.production_log enable "$project"
```

This creates a Git-ignored `production-log/` folder and imports existing decisions and available files. Automatic logging starts only after the first successful write of both files. If initial setup fails, correct the problem and retry `enable`. Other projects stay off.

Successful Project State `record` calls, including replays, and [structure guide exports and comparisons](../visual_review/structure.md) refresh the log. A log error leaves the saved decision or output intact. Restore access and run `sync` to retry. It recognizes comparison HTML by its stage marker or the previous viewer's title and data header, even under `scratch/`. Use `--include` for other supplements missed on first export.

- **timeline.md** lists the project revision, goal, reviewer, verdict, observation, reason and cited versions. Agent, human and automated judgments occupy separate entries. Each refresh rechecks earlier supplements and removes links to missing files and symlinks while retaining the CSV history. Review the latest decision for the relevant version before writing about a result.
- **assets.csv** retains observations of registered files and unregistered PNG, WebP, JPEG and SVG images outside hidden and scratch directories. Rows include project-relative paths, SHA-256, first observed UTC time for that version, dimensions where available, operation, input revisions, credit and source when recorded. A file whose bytes differ from its registered digest is marked changed. Repeated scans avoid duplicating unchanged rows.
- **Storage** is local only. This repository ignores `production-log/` at every depth. The logger makes no uploads or external requests.

On setup and refresh, the logger checks the Git index in a working tree. If any file under `production-log/` is tracked or Git cannot verify the index, the logger stops before writing and reports the problem. Review the tracking status before retrying. The logger never changes the index or removes tracked files.

Each log has its own `.gitignore`. The logger keeps existing lines and appends a final `*` when needed, overriding earlier exceptions. It rejects symlinked ignore files. Never force-add the log.

For paths that could start a spreadsheet formula, the CSV uses a relative `./` prefix. The history and links use the original filename, including literal apostrophes.

## Correction cases

The lead maintains `production-log/corrections.jsonl` by hand using the [study template](../../templates/study.md#correction-cases). This local file can stand alone. Creating it does not enable automatic logging. The logger leaves it intact on `enable` and `sync`. Reuse registered versions and findings instead of copying artwork, prompts or entire reviews into each line.

Use a real project-local directory and a regular, Git-ignored file. Check that neither is a symlink and that the log has no tracked files before writing. Follow the [private workspace rules](../../WORKFLOW.md#private-workspace) for restricted evidence. Keep raw cases, personal judgments and local links out of shared notes and commits.

For example, set `ROOT` to the permitted project and look up earlier grip repairs with jq. Supply additional permitted case files explicitly to include other projects.

```sh
jq -c 'select(.feature == "grip") | {case, attempt, change, effect, regression, decision, review}' \
  "$ROOT/production-log/corrections.jsonl"
```

Check the cited versions and the scope of any later user decision before reusing a lesson. If the evidence is missing, treat the idea as unverified. Add only transferable, independently shareable observations to [technique notes](../../techniques/README.md#reading-the-evidence).

## At handoff

After manual edits or tools outside these hooks, run a refresh. Add specific scratch images, HTML comparisons or other supplements with repeated `--include` paths relative to the project.

```sh
uv run --locked python -B -m library.project_state.production_log sync "$project" \
  --include scratch/pose-check.png --include review/a-structure.json
```

The log indexes files in place. It cannot recover overwritten pixels or infer when historical work was made. Save every revision separately. Add missing credits and sources to the registered artifact, then sync. Keep hand-written notes outside the generated files. To pause automatic updates, rename the local `.enabled` marker and restore it to resume.

## Article handoff

Keep the raw log and working notes local and outside Git. Collecting material for a future article stops here. The logger never copies files to another repository. A general commit or push request for this project excludes logs and articles.

By default, manage the article from first draft through publication in the user's dedicated publishing repository, such as their Zenn repository. Keep a single working manuscript there.

1. Transfer material only on explicit user instruction. Check the destination repository's guidance and select only authorized observations and illustrations. Keep the original log here.
2. In the publishing repository, edit the selected material for readers. Explain the goal, decisions, changes and outcome. Distinguish observations from hypotheses. Add captions and credits.
3. Remove private feedback, identifying details, local paths and unapproved references. Check links, image metadata and embedded content. Preview the formatted article and images before staging.
4. Require explicit instructions for Git tracking and publication. Stage only the edited material and cleared assets in the destination repository. Inspect its staged diff and check whether a push triggers publication. Permission to commit alone does not authorize publication.
