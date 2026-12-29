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
| `record ROOT` | Read one request on stdin. Use the **project** revision from status as `expected_revision`. Cite relevant artifacts, or an empty list for a written direction alone. For production approvals, also supply the digest described below. |
| [`gate ROOT STAGE`](#check-user-approval) | Read-only. Require current user approval for the next step and return the decision revisions and digests. |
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

Use the [workflow glossary](../../GLOSSARY.md#recording-a-review) to translate a reusable goal into a project record. Put the intended outcome in `effect`, a question testing its criteria in `check` and a reason to reassess it in `reopen_if`. These are text fields in the manifest. A review records what happened in `observation` with the artifact IDs in `evidence`. Its `decision` is the reviewer’s verdict. A user choice in a workflow does not by itself grant approval.

Start with [project-state.json](example/project-state.json) in the project root. Phase 0 uses explicit files and IDs. The lead prepares the initial manifest and registers later revisions manually between commands. Keep the previous artwork under a separate filename. Preserve IDs and decision history. Use the [Visual Review Toolkit](../visual_review/README.md) for registered files. Use the [Reference Board](../reference_board/README.md) to search registered references.

- **Project.** Use format `version` 1. Begin each revision counter at 1. Increment the project revision for every manual update. A recorded decision does this automatically. Coordinate manual edits with the single lead writer.
- **Artifacts.** Give each asset its own project-relative path. Use the SHA-256 of the actual file bytes (for example, `shasum -a 256 image.svg`). Record the original frame, operation, tool version, settings, and exact input revisions. Use an empty input map for source files. Advance the artifact revision when any of these change. After a source edit, leave dependent inputs at their old revisions until those files are rebuilt. Never put secrets or personal settings in a shared manifest.
- **Goals.** Identify the local, relational or global question. Include every part needed to judge it, including the assembled scene when relevant. Map reference IDs to their intended use. Advance the goal revision when changing the goal, its criteria or reference choices.
- **References.** Pin the source artifact revision. Optional crops are in source frame units from the top left. If the source advances, only goals using that reference report `reference_changed`. Status returns the old `source_revision`, a null crop and local sharing for that reference. The manifest retains the original coordinates. Reassess the crop and prior feedback before updating the pin. Current crops must fit their frame. Future pins are invalid. Exclusions take precedence over permitted uses.
- **Sharing.** The caller is the local project owner. Sharing defaults to `local`. A local reference restricts its source and the restriction follows derived inputs. Missing, modified, unreadable and stale artifacts and their descendants stay local. Replacing a private source with a public revision cannot make an old composite public. Rebuild it and update its input revisions before reassessing sharing. Keep status reports inside the owning project. A `public` label does not authorize publication or an external submission.
- **Attempts.** Record the backend and reviewed guide revision under a unique case ID. For `early-txt2img` omit both `guide` and `guide_revision`. A `submitted` or `unknown` case blocks new decisions on its goal. Reconcile with the backend’s records before editing the case to `completed` with an output ID or confirmed `failed`. Keep the original submission marker. Attach adopted evidence to the goal explicitly. The tool has no network or generation command.

## Resume safely

For an article or process diary, [enable a production log](production-log.md). The local history is derived from this manifest and never grants approval.

Check `state` first. A pending external outcome takes precedence and returns `blocked`. Unverified files and changed reference sources leave the goal at `needs_evidence`. Resolve these issues before recording. None of these states trigger retries.

Three fields distinguish the latest event from the visual judgment.

- `last_decision` is the most recent entry for the goal, even if it concerns an earlier revision.
- `current_decisions` gives the latest entry for each reviewer type (`human`, `agent`, `automated`) on the current goal revision and exact set of supporting revisions. Automated results remain separate. A mechanical pass alone leaves the goal at `needs_review`.
- `unresolved_human_rejection` retains the human rejection and reason until a human explicitly records `keep` for the same version. While unresolved, it takes priority over other visual decisions. Otherwise the human judgment takes priority, followed by the agent’s. A new goal or supporting revision requires a fresh review and preserves the old decisions in the manifest.

A visual decision is `keep`, `revise`, `reject` or `uncertain`. The last requires a question. A local keep leaves the global judgment independent.

The writer locks the project directory, checks the request ID and revision again under the lock, flushes a temporary file and replaces the manifest atomically. A stale revision requires a fresh review. Reusing an ID with different content is a conflict. If the writer stops before replacement, the old manifest remains authoritative. After a lost response, retry the same request. This assumes a local filesystem with POSIX advisory locks and atomic rename. External editors must cooperate.

### Record a Rough Mixer round

For [three production roughs](../../techniques/ensemble-rough-sketching.md#choose-a-mix), track the current A, B and C as inputs to both the unblurred mean and the mixer page. Include any mask dependencies for the page. Record the selected guide as the mean or a separate full-resolution PNG with the page revision and exact settings. Keep the observed choice and the lead's review distinct. Cite the actual guide revision in the cleanup attempt. If a source changes, reopen the mix and guide checks. The cleanup gate checks the brief and applicable render approval. Verify guide selection and sharing separately.

### Check user approval

Use this gate for [new illustrations](../../WORKFLOW.md#who-decides), with or without a board. Reference gathering, discussion and recording decisions stay available while production is paused.

1. Save the proposed [combination](../../techniques/visual-brief.md#confirm-the-direction) as a nonempty UTF-8 `visual-brief.md` in the project root. Keep working notes and feedback separate. Create or update `project-state.json`. This minimal example starts **paused**.

```json
{
  "version": 1, "revision": 1,
  "production": {
    "use_3d": true,
    "open_questions": ["Does the user accept this combination?"],
    "render": null
  },
  "goals": {
    "direction": {
      "revision": 1, "scope": "global", "parts": [],
      "effect": "Two friends waiting at dusk, framed from the side.",
      "check": "Has the user agreed to the figures, framing and lighting together?",
      "reopen_if": "The figures, action, camera direction or mood changes."
    }
  },
  "artifacts": {}
}
```

2. Register the saved board and other visual evidence in `artifacts` and `direction.parts` when used. List only blocking questions. Leave delegated choices in the brief. Run `status ROOT direction` and retain the `approval_digest` of the proposal shown to the user. Once the user settles the combination, clear `open_questions` and advance the manifest revision. Clearing questions alone leaves this digest unchanged. If the proposal changed, confirm the revised version.

   Use [record](#operations) with the current project revision, `expected_approval_digest` set to the retained digest, `goal` set to `direction`, `reviewer` set to `human` and `decision` set to `keep`. Cite the actual user instruction and scope in `observation` and `reason`. A board mark, previous version or agent's judgment cannot supply consent.
3. Run the read-only check from the repository root. Replace `ROOT` with the project directory and choose the next stage.

```sh
uv run --locked python -B -m library.project_state gate ROOT direction
```

| Stage | Required current human decision |
| --- | --- |
| `concepts` before limited 2D studies at 00 | [Agreed exploration scope](#explore-and-select-a-concept) with `exploration_only: true` and `use_3d: false`. |
| `direction` before 00a or 01 | Agreed brief |
| `early-txt2img` before 00a | [Explicit text-only production scope](#00a-early-txt2img) in that brief |
| `early-delivery` before 11–12 from 00a | Exact original reviewed and accepted as finished |
| `early-redraw` before 08 from 00a | Exact source and agreed correction and preservation instructions |
| `layout` before building 3D | Agreed brief with `use_3d` enabled. For a limited exploration at 00, set `production.exploration_only` to `true` and agree on that scope. Only this stage can pass until a production brief is agreed. |
| `comparison` before a separately requested txt2img study | Agreed brief. Check permission for the study separately. |
| `preview` before 02a | Agreed brief and approved 3D render |
| `rough` before drawing or delegation, `cleanup` before production model work | Agreed brief and, if using 3D, approved render |

4. For 3D, register the chosen camera render as an artifact and set `production.render` to its ID. Create a separate `layout-approval` goal with that ID in `parts`. Specify the camera, crop, pose, contacts and lighting in the goal. Retain the digest from `status ROOT layout-approval` when showing that version. Record explicit human approval with this `expected_approval_digest` and the render ID in `evidence`. Changing the selection leaves the direction intact. A new direction decision requires a new layout decision.
5. Recheck before each stage and on resume. Exit 2 means stop. Inspect the named goal and resolve the issue with the user. For a material change, immediately reopen the affected question, update the brief and advance the goal and project revisions. Preserve history. The tool fingerprints the brief, route, goal and supporting files and checks their revisions. Editing the brief can invalidate approval even if a revision bump was missed. Unrelated goals do not invalidate it.

The [scene builder](../mannequin/scene-builder.md) and [Forge Neo client](../forge_neo/README.md) run checks automatically for artwork projects. The lead must run the gate before other tools, including ImageGen, and verify that the recorded decision matches the user's actual words and the planned action. The tool cannot authenticate a conversation or authorize sharing.

### 00a Early txt2img

For [Refined Anime](../../styles/refined-anime/README.md#00a-early-txt2img), register `production.early_txt2img: true` before direction approval. Use a full brief with `use_3d: false`, no render and no blocking questions. Specify the frame, allowed generation, candidate budget and whether raster delivery is possible. The flag defaults to false. Selecting it after approval changes the direction digest. Required 3D and limited exploration cannot use 00a.

1. Run `gate ROOT early-txt2img` and verify backend and sharing permission. Save its `approvals` object with the generation record. Submit text alone. Keep originals, prompts, seeds or provider IDs, settings and receipts private. A global `early-txt2img` goal can start with `parts: []` before any image exists. For an uncertain first submission, record an attempt such as `{"goal":"early-txt2img","backend":"forge-neo","state":"unknown"}`. During a [Forge Neo batch](../forge_neo/README.md#early-txt2img) the client reserves each submission across the whole project. Register completed attempts after the run and reconcile any pending case before proceeding.
2. Register each saved original as a distinct artifact with its real path, SHA-256, frame and version. Use `operation: "early-txt2img"` and put the unchanged approvals object in `settings.approvals`. [Forge Neo](../forge_neo/README.md#early-txt2img) returns this fragment. Other authorized backends use the same contract. Never relabel a comparison. Use a global goal named `early-txt2img` with the current candidate IDs in `parts`, the brief's visible test in `check` and new alternatives as a reason to reopen. Advance goal and project revisions when replacing the round.
3. Inspect all originals, show them at equal size and preserve the user's actual response separately from your assessment. For a selected candidate use `status ROOT early-txt2img`. Retain the digest shown for this round. Record an agent review and then the explicit human decision, each via `record ROOT` with a distinct request ID and the latest project revision. Both must cite the **same single original** and purpose. A keep for redraw says the image is suitable as a source. State any remaining defects. For example, these fields supplement the [regular request](#operations).

```json
{
  "goal": "early-txt2img",
  "evidence": ["option-b"],
  "decision": "keep",
  "early": {"route": "redraw", "change": "Repair the hand on the cup", "preserve": "Keep the gaze and framing"}
}
```

4. Set `expected_approval_digest` on **both** requests. For an original that passes all requirements and is accepted unchanged, use `"early": {"route": "deliver"}`. A user who wants another round or the full route can be recorded with `revise` and no `early` field. A shortlist confers no permission. Use a new review and user decision if the purpose changes.
5. Run `gate ROOT early-redraw` or `gate ROOT early-delivery` immediately before use and on resume. Verify the returned candidate, revision, hash and use. A changed file, stale direction, changed review or unresolved submission blocks the handoff. At [08](../../techniques/code-reconstruction.md#redraw-from-00a), save a new artifact with the selected ID and revision in `inputs` and review it under `redraw`. Only the unmodified selected original is covered by early delivery. Apply 11–12 to either result. Use the ordinary planning and approval gates if returning to 01.

Once a human selects delivery or redraw, the generation gate closes. A later `revise`, edited file or new round alone cannot reopen it. On an explicit request for further generation, record a new human `direction` approval covering 00a and its budget. This changes the approval identity, so prepare new cases and review the new round. The previous decisions remain in history.

The library checks recorded evidence and scope. The lead checks the actual words of consent, the provenance of the saved bytes, visual quality, permissions and delivery requirements.

### Record the board review

For 3D production, [return to the original Visual Development Board](../../techniques/visual-brief.md#return-to-the-board-at-02) after render approval. Store the editable location and page with an immutable snapshot at 00. Register the later snapshot as a separate artifact with the earlier snapshot, the exact approved render and any new visual inputs as dependencies. Keep its board revision in the settings. Preserve the files and revisions bound to `direction` and `layout-approval`.

Use a separate `design-review` goal with the snapshots and render in `parts`. Record refinements and outstanding questions separately from the frozen brief. Check the current board and `production.render` against the review before a preview or rough assignment. The existing gates verify approvals. The lead checks this review separately. Renew affected approvals for material changes and repeat the review for a replacement render. A review or badge cannot approve a render.

### Explore and select a concept

Use this branch for alternative explanations or [explicitly requested composition sketches](../../styles/refined-anime/README.md#optional-composition-sketches-at-00). For the usual Mood Board and Visual Brief, register the agreed reference evidence under `direction` and omit `concept`. The selected sketch, the commissioner's decision and an independent reader's interpretation are different evidence.

1. **Limit the scope at 00.** Use the [exploration brief](../../templates/concept/exploration.md) as `visual-brief.md`. Set the following production fields. Use the same direction goal, status, explicit human decision and digest procedure as above. Record only the permission actually granted. Resolve questions about the scope before recording. The final concept is deliberately open.

   ```json
   {"use_3d": false, "exploration_only": true, "open_questions": []}
   ```

   Run `uv run --locked python -B -m library.project_state gate ROOT concepts`. Only this gate can pass in this mode. Changing `use_3d` to true selects the existing limited 3D layout route and requires agreement to that different scope.

   For [Refined Anime compositions](../../techniques/concept-board.md#compare-compositions), default to DaC. If [optional ImageGen](../../techniques/concept-board.md#optional-imagegen-at-00) changes the scope, revise the limited brief and record agreement on the new version. Run `concepts` before each submission. The lead verifies the actual scope and sharing permissions separately. The `comparison` gate is for a later text-only study.
2. **Compare.** Register separate thumbnail artifacts, the [Concept Board](../../techniques/concept-board.md) snapshot and its inputs. Use a separate goal such as `concept-reading` for evaluating the candidates. Preserve the limited direction while reviewing them. Log the agent's prediction, any reader evidence and the actual user choice separately. If exploration was the deliverable, end here.
3. **Adopt a candidate.** Archive the limited brief and replace it with the proposed production brief. Advance the direction and project revisions. Set `exploration_only` to false, choose the production `use_3d` value and set `production.concept` to the selected artifact ID. Include that ID in `goals.direction.parts` along with the board evidence used for this decision. For a mixed proposal register its own approved composition. Example for a selected thumbnail named `crossing-b` without 3D.

   ```json
   {"use_3d": false, "exploration_only": false, "concept": "crossing-b", "open_questions": []}
   ```

4. **Check the combination.** Get the new direction digest. Show the exact sketch and full proposed brief together. A single reply may cover both. Cite `crossing-b` in the human direction decision's `evidence`. Run `gate ROOT direction` before 01. The receipt identifies the selection. Switching even between two sketches already registered in the same goal changes the digest. A missing or changed sketch also blocks production. Limited approval never carries over. If using 3D, the separate camera approval still applies.

Keep the selection attached when revising the brief. Only clear it when retiring that decision and seeking a new direction. The gate checks the recorded scope and cited files. The lead still checks what the user saw and what was actually accepted.

Run the [offline tests](tests/test_state.py) with `uv run --locked python -B -m unittest discover -s library/project_state/tests -v`.
