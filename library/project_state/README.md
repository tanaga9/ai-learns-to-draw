# Project State

[Development plan](../../docs/agent-drawing-tools.md) · [Goal planning](../../techniques/production-planning.md#hierarchical-goal-decomposition) · [Environment](../README.md#agent-environment)

Phase 0 gives a local lead agent a way to resume a drawing from a project folder and a goal ID. It checks the files behind a decision, previews dependencies and appends review notes. All commands work offline. The tool never renders, submits, retries or approves a drawing.

## Run a small example

![Two foreground figures and a smaller figure in a doorway](example/scene.svg)

The [example](example/project-state.json) is a diagram for testing file dependencies. The pair and doorway are independent inputs to a saved scene. The marked contact is a layout cue. The shapes provide no evidence about anatomy.

Run from the repository root on macOS or Linux. Copy the example before recording a decision. Keep the same shell variable for the whole example.

```sh
mkdir -p scratch
project=$(mktemp -d scratch/state.XXXXXXXX)
cp -R library/project_state/example/. "$project/"
uv run --locked python -m library.project_state status "$project" shoulder-contact
uv run --locked python -m library.project_state plan "$project" pair 1
uv run --locked python -m library.project_state record "$project" < "$project/request.json"
uv run --locked python -m library.project_state status "$project" shoulder-contact
```

The first status requests a review. Changing the pair would rebuild the scene and reopen the contact and whole-scene checks. The doorway drawing stays usable. The [request](example/request.json) records an unresolved question. The next process finds revision 2 and the question under `last_decision.request.question`. Repeating that exact request returns the original receipt without another write.

## Operations

Each successful invocation prints one JSON value on stdout. A rejected operation exits with code 2 and a JSON object on stderr with `error`, `id` and `recovery`. Use `schema NAME` for the Pydantic JSON Schema of `manifest`, `status`, `plan`, `record` (request) or `decision` (receipt). Cross-record checks run when loading the manifest.

| Command after `python -m library.project_state` | Contract |
| --- | --- |
| `status ROOT GOAL` | Read-only. Inspect the goal, current project revision, selected references, evidence files, last decision, unresolved attempts and next step. Inspect the whole image before judging details. |
| `plan ROOT ARTIFACT REVISION` | Read-only. Supply the current **artifact** revision. Preview a change without touching assets. `rebuild` lists dependent artifacts in input order. `recheck` lists goals that depend on the changed context, including via a reference. `unaffected` is relative to this edit alone. |
| `record ROOT` | Read one request on stdin. Use the **project** revision from status as `expected_revision`. Cite one or more relevant artifact IDs as evidence. The receipt includes every supporting revision and the new project revision. |
| [`inspect ROOT ARTIFACT REVISION`](../visual_review/README.md#inspect-a-registered-image) | Render whole and matched local previews against an optional earlier artifact. |
| [`references ROOT GOAL USE`](../reference_board/README.md#search-for-a-reference) | Search by permitted use, destination and optional tags. Render a sheet on request. |
| `schema NAME` | Print a schema without opening a project. |

Python callers can use the same operations. The functions return dictionaries and raise `StateError` for project errors. Pydantic raises `ValidationError` for invalid model construction.

```python
from library.project_state import RecordRequest, plan, record, status

root = "library/project_state/example"
info = status(root, "shoulder-contact")
preview = plan(root, "pair", info["artifacts"]["pair"]["revision"])
# For a writable project, pass a validated request to record(project, request).
```

## Maintain a manifest

Start with [project-state.json](example/project-state.json) in the project root. Phase 0 uses explicit files and IDs. The lead prepares the initial manifest and registers later revisions manually between commands. Keep the previous artwork under a separate filename. Preserve IDs and decision history. Use the [Visual Review Toolkit](../visual_review/README.md) for registered files. Use the [Reference Board](../reference_board/README.md) to search registered references.

- **Project.** Use format `version` 1. Begin each revision counter at 1. Increment the project revision for every manual update. A recorded decision does this automatically. Coordinate manual edits with the single lead writer.
- **Artifacts.** Give each asset its own project-relative path. Use the SHA-256 of the actual file bytes (for example, `shasum -a 256 image.svg`). Record the original frame, operation, tool version, settings, and exact input revisions. Use an empty input map for source files. Advance the artifact revision when any of these change. After a source edit, leave dependent inputs at their old revisions until those files are rebuilt. Never put secrets or personal settings in a shared manifest.
- **Goals.** Identify the local, relational or global question. Include every part needed to judge it, including the assembled scene when relevant. Map reference IDs to their intended use. Advance the goal revision when changing the goal, its criteria or reference choices.
- **References.** Pin the source artifact revision. Optional crops are in source frame units from the top left. If the source advances, only goals using that reference report `reference_changed`. Status returns the old `source_revision`, a null crop and local sharing for that reference. The manifest retains the original coordinates. Reassess the crop and prior feedback before updating the pin. Current crops must fit their frame. Future pins are invalid. Exclusions take precedence over permitted uses.
- **Sharing.** The caller is the local project owner. Sharing defaults to `local`. A local reference restricts its source and the restriction follows derived inputs. Missing, modified, unreadable and stale artifacts and their descendants stay local. Replacing a private source with a public revision cannot make an old composite public. Rebuild it and update its input revisions before reassessing sharing. Keep status reports inside the owning project. A `public` label does not authorize publication or an external submission.
- **Attempts.** Record the backend and reviewed guide revision under a unique case ID. A `submitted` or `unknown` case blocks new decisions on its goal. Reconcile with the backend’s records before editing the case to `completed` with an output ID or confirmed `failed`. Keep the original submission marker. Attach adopted evidence to the goal explicitly. The tool has no network or generation command.

## Resume safely

Check `state` first. A pending external outcome takes precedence and returns `blocked`. Unverified files and changed reference sources leave the goal at `needs_evidence`. Resolve these issues before recording. None of these states trigger retries.

Three fields distinguish the latest event from the visual judgment.

- `last_decision` is the most recent entry for the goal, even if it concerns an earlier revision.
- `current_decisions` gives the latest entry for each reviewer type (`human`, `agent`, `automated`) on the current goal revision and exact set of supporting revisions. Automated results remain separate. A mechanical pass alone leaves the goal at `needs_review`.
- `unresolved_human_rejection` retains the human rejection and reason until a human explicitly records `keep` for the same version. While unresolved, it takes priority over other visual decisions. Otherwise the human judgment takes priority, followed by the agent’s. A new goal or supporting revision requires a fresh review and preserves the old decisions in the manifest.

A visual decision is `keep`, `revise`, `reject` or `uncertain`. The last requires a question. A local keep leaves the global judgment independent.

The writer locks the project directory, checks the request ID and revision again under the lock, flushes a temporary file and replaces the manifest atomically. A stale revision requires a fresh review. Reusing an ID with different content is a conflict. If the writer stops before replacement, the old manifest remains authoritative. After a lost response, retry the same request. This assumes a local filesystem with POSIX advisory locks and atomic rename. External editors must cooperate.

### Check user approval

For a [required user decision](../../WORKFLOW.md#who-decides) about an artifact, give the decision its own goal. For a 3D blockout, include the actual render shown to the user in `parts`. State which camera, crop, pose, contacts and lighting choices it establishes in `check` and what would reopen them in `reopen_if`. Keep unrelated downstream artwork out of this goal.

The lead records explicit user acceptance with `record` using `reviewer: "human"`, `decision: "keep"` and the shown render ID in `evidence`. Describe the accepted scope in `observation` and `reason`. Preserve any conditions and keep private feedback private. Record an agent's assessment separately.

On resume, run `status` for that goal and resolve blocked attempts or missing evidence first. Check that `current_decisions.human.request.decision` is `keep` and that the evidence, file path, artifact revision and scope match the setup in use. A bare `state: "keep"` can come from an agent. A historical `last_decision` can concern an earlier version. Neither proves current user approval.

If the record is missing, recover and record explicit evidence for this version or wait for the user's decision. Show a substantially changed setup for fresh approval. The lead performs this check before continuing. The tool does not enforce user approval.

Run the [offline tests](tests/test_state.py) with `uv run --locked python -B -m unittest discover -s library/project_state/tests -v`.
