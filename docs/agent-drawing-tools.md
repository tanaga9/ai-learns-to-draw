# Development plan for AI drawing agents

**Status — Phases 0 through 2 implemented.** [Project State](../library/project_state/README.md) uses Pydantic in the [shared Python environment](../library/README.md#agent-environment). Try the [offline example](../library/project_state/README.md#run-a-small-example) and the [visual review demo](../library/visual_review/README.md). Phase 2 provides the [Blender Scene Builder](../library/mannequin/scene-builder.md) for pose, camera, lighting and contact guides. The [production workflow](../WORKFLOW.md) remains in force.

**First milestone.** Give a fresh agent a project path and a goal ID. It should be able to find the relevant reference, see the latest drawing in context, identify the next unresolved decision and resume without rereading the conversation or repeating a completed generation.

[Research and cost assumptions](../techniques/hgd-tools.md) · [Planning partial goals](../techniques/production-planning.md#hierarchical-goal-decomposition) · [How to evaluate an improvement](../PHILOSOPHY.md#what-counts-as-improvement)

## Design for an agent as the operator

Use local Python functions and a thin command-line interface. Each command should work in a fresh process with explicit inputs. Give agents a small JSON result, stable IDs within the project and paths to images they can inspect on demand. A desktop interface, always-running service, vector database and interactive setup wizard are outside the first release.

The lead agent chooses the next drawing decision. Tools retrieve evidence, render views, track dependencies and report what changed. Keep an agent’s choice, a mechanical check and a viewer’s judgment separate. A command succeeding never marks an illustration as visually successful.

| Agent question | Tool responsibility |
| --- | --- |
| What matters now? | Return the goal, evidence, unresolved questions, changed inputs and next eligible actions. |
| What may I use? | Filter by permissions before ranking references. Return a few relevant IDs with reasons and limits. |
| What do I need to see? | Show the whole first. Produce a matched detail and its surroundings when requested. |
| What will this change affect? | Preview work to reuse, rebuild or recheck, including external requests and their destinations. |
| Can I continue safely? | Check existing outputs and uncertain submissions before doing work. Preserve earlier versions. |

## Reuse existing software

Start with a small working path through each phase. The project owns the meaning of a reference, permissions, artistic decisions and when a result needs review. Use established tools for computation and storage.

| Phase | Use first | What to implement or verify here |
| --- | --- | --- |
| Setup | [uv](https://docs.astral.sh/uv/concepts/projects/sync/) with the committed [lockfile](../uv.lock), [Pydantic](https://docs.pydantic.dev/latest/concepts/json_schema/) and [ExifTool](https://github.com/exiftool/exiftool) | Run the [environment check](../library/check_environment.py) on public fixtures. It validates selected metadata and pixel dimensions. A publication audit must also inspect other tags, the actual image and sharing permissions. |
| 0 · State | Pydantic v2 models and JSON files | Validate records at the boundary, export JSON Schema for agent callers and test invalid inputs. Implement revision checks, atomic writes and recovery separately. |
| 1A · Review | [librsvg layer geometry](https://gnome.pages.gitlab.gnome.org/librsvg/Rsvg-2.0/method.Handle.get_geometry_for_layer.html), Pillow, OpenCV and existing [review helpers](../library/python-svg/review.py) | A local trial located both wing IDs in the lantern example. Use bounds to propose a crop, clamp to the viewport and check visible pixels after clipping. Keep explicit crop coordinates as a fallback. Use ImageMagick for occasional conversions. |
| 1B · References | [Structured tags in manifests](../library/reference_board/README.md#register-and-query) | Filter by use and destination, validate source revisions and match exact tags such as `目元`. Add a disposable SQLite index if repeated scans become a measured cost. |
| 2 and 3A · Scenes and characters | Blender Python, pose assets, IK, VRM and the [projection exporter](../library/mannequin/README.md) | Store character-specific mappings and selected views. Test contact and visibility in the actual pose. Keep Blender’s Python isolated. |
| 3B · Layered production | Existing backend handoffs and explicit dependencies | Automate repeatable local operations first. Keep external submissions, uncertain outcomes and visual decisions under lead control. |
| 4 · Cloth | [Blender cloth cache](https://docs.blender.org/manual/en/latest/physics/cloth/settings/cache.html) | Try one garment. Separate changes requiring a new simulation from camera-only changes. |

### Optional trials

These are adoption decisions for later. Keep heavy experiments in their own environments. Compare each candidate against the simpler method on the same inputs before making it a dependency.

| Recurring problem | Candidate and trial | Reason to defer |
| --- | --- | --- |
| SVG bounds disagree with the render | Compare [Inkscape CLI](https://wiki.inkscape.org/wiki/index.php/Using_the_Command_Line) on transformed and clipped groups. | A second renderer adds setup and may disagree with the delivery renderer. |
| Filtering and cropping dominate reference lookup | Compare [FiftyOne patches](https://docs.voxel51.com/user_guide/using_views.html) with SQLite and a contact sheet. | Account for indexing, storage and permission filtering. |
| Scene setup or pass extraction repeats | Test [BlenderProc](https://github.com/DLR-RM/BlenderProc) against native Blender on a two-figure scene. Try [OpenImageIO](https://openimageio.readthedocs.io/en/latest/oiiotool.html) for EXR channel extraction. | Verify Blender and VRM compatibility in isolation. Measure startup time and compare masks at the same resolution. |
| The pipeline keeps rebuilding unchanged files | Try [doit](https://pydoit.org/tasks.html) on local projections, previews and review sheets. | Avoid a second dependency tracker unless it saves work. Exclude external generation and approval decisions. |
| Separating cleaned layers consumes most redraw time | Compare [SAM 2](https://github.com/facebookresearch/sam2) masks with manual selection around fingers and hair. | Count model loading, corrections and missed strands. A mask still requires an editable redraw of adopted material. |

## Build order

Sizes express relative engineering scope. Start with one useful operation per tool. Expand when a second drawing exposes a repeated cost or failure.

| Phase | Deliverable | Depends on | Ready to use when… |
| --- | --- | --- | --- |
| 0 · Foundation | **Project state** · small. Record goals, artifact revisions, permissions and decisions in project-local JSON. Add read-only status and dependency inspection. | Existing [drawing plan](../templates/drawing-plan.md) and saved artwork | A fresh process finds the current revision and missing evidence. An interrupted write leaves the last valid state readable. |
| 1A · Inspection | **Visual Review Toolkit** · medium. Extend [review.py](../library/python-svg/review.py) with a whole view, paired detail and context, then optional mirror, greyscale and separate SVG redlines. | 0 | A known local edit appears at matching coordinates in both versions. An unrelated edit is flagged. A reviewer can hide every overlay and inspect the untouched drawing. |
| 1B · Retrieval | **Reference Board** · medium. Index permitted images and crops by subject, angle, feature, intended use and exclusions. Build a contact sheet only on request. | 0, independent of 1A | An eyelid query returns a useful crop and its original context. A reference approved only for clothing cannot count as an approved face. Restricted items stay out of unauthorized results and sheets. |
| 2 · Construction | **Blender Scene Builder** · large. [Build guides from saved presets](../library/mannequin/scene-builder.md). The example uses two figures and one shoulder contact. Renders include lighting and shadows. Add separate passes as needed. | 0 and 1A | A headless run exports labelled guides in one frame. Moving the camera updates the projections. A missing joint or untested occlusion is reported explicitly. |
| 3A · Recurring subjects | **Character Reference System** · large. Connect a small turn sheet and model revision to selected drawings, expression references and their individual approval scopes. | 1A, 1B and 2 | A new angle reuses the rig, projects fresh landmarks and retrieves comparable drawings. Changing the rig invalidates old projections without deleting accepted artwork. |
| 3B · Layered work | **Layered Generation Pipeline** · large. Track the guide, backend handoff, evaluation, optional reconstruction and assembly for each interacting group. | 0, 1A and 1B. Use 2 when needed. | Reopening one group preserves unrelated redraws. A restart after an uncertain model request cannot submit it again. Delivery checks flag regions still awaiting required reconstruction and report retained rasters. |
| 4 · Optional simulation | **Cloth Simulation Pipeline** · large. Pilot one garment in Blender with a reusable pattern and collision setup. | 2 and evidence that folds repeatedly cause rework | A camera move reuses simulated geometry. A pose or collision change requires a fresh simulation. Keep the feature only if the comparison justifies its cost. |

After the minimal state record, try inspection first. The existing lantern SVG and review helpers make it possible to test useful crops before building a catalogue. Phases 3A and 3B can proceed independently. Move 3B ahead of scene automation if repeated cleanup or lost work is the larger measured expense. Defer general retargeting, automatic finger contact, exhaustive pose libraries and similarity search until simpler methods fail on recorded cases.

## Minimal shared contract

Keep the first implementation in the repository. Use separate Python modules for project state, retrieval and orchestration. Let Blender run its own Python process and exchange files with the caller. Reuse the existing SVG renderer and [Forge Neo client](../library/forge_neo/README.md). Keep the ImageGen handoff explicit so the lead can use the available image tool without assuming a local ImageGen API.

| Record | Minimum fields |
| --- | --- |
| Goal | ID, local / relational / global scope, intended effect, affected parts, check, reason to reopen |
| Reference | ID, source, crop and original frame, permitted use, excluded use, sharing scope, reviewer and exact feedback if available |
| Artifact | ID, revision, project-relative path, input revisions, operation settings, tool version, coordinate frame and sharing restrictions |
| Decision | Goal and artifact revisions, reviewer type, observation, keep / revise / reject / uncertain, reason and remaining question |
| External attempt | Unique case ID, backend, reviewed input revision, submission state and output reference if known |

Use one lead writer for project state. Subagents receive only their assigned brief, allowed inputs and distinct output paths. Collect independent roughs after all passes finish. Store durable decisions beside the work. Treat search indexes, contact sheets and render caches as replaceable. Add a rebuildable SQLite index if scanning manifests becomes expensive.

### First command set

Phase 0 provides `status`, `plan` and `record` against `project-state.json` in the project root. The [command reference](../library/project_state/README.md#operations) includes Python calls and schema export. Phase 1A adds [`inspect`](../library/visual_review/README.md#inspect-a-registered-image). Phase 1B adds [`references`](../library/reference_board/README.md#search-for-a-reference).

| Operation | Additional inputs | Result and side effects |
| --- | --- | --- |
| `status` | Goal ID | Read-only summary of the current decision, pending work and any blocked attempts |
| `references` | Goal ID, intended use, destination and result limit | Ranked metadata, with an optional local sheet. An empty result is valid. |
| `inspect` | Artifact revision, requested view and optional comparison revision | Paths to requested previews, source bounds and scale. Writes only derived views. |
| `plan` | Proposed change and input revision | Read-only list of affected artifacts, checks and expected external calls |
| `record` | Goal ID, expected revision, evidence IDs, decision and request ID | Append a decision once. Repeating the same request returns the existing result. Conflicting content requires a new decision. |

Start from an explicit fixture manifest. Add project creation and asset registration when moving to the second drawing. Keep model submission outside this command set.

### Example impact preview

Run `uv run --locked python -m library.project_state plan library/project_state/example pair 1`. A change to the foreground pair affects two judgments even though only one file needs rebuilding.

```json
{
  "revision": 1,
  "change": "pair",
  "input_revision": 1,
  "rebuild": ["scene"],
  "recheck": ["shoulder-contact", "whole-scene"],
  "unaffected": ["doorway"],
  "external_requests": 0
}
```

Return machine-readable errors with the affected ID, reason and safe recovery action. Send diagnostic logs separately. A read or preview must never trigger generation. Reject stale writes if the input revision changed. Missing evidence should leave a question open.

## Reuse and recovery

Track two kinds of dependencies. **Rebuild** a derived file when an input that produced it changed. **Recheck** a visual decision when its context changed, even if the file itself is identical. A request to recheck an expression should cost one inspection before it costs another generation.

| Change in the [backstage scene](../techniques/production-planning.md#worked-plan-for-a-group-scene) | Reuse | Rebuild or inspect |
| --- | --- | --- |
| Move the figure in the doorway | Room geometry and the foreground pair | Update placement, overlaps and affected shadows. Inspect the focal point again. |
| Move the camera | Rigs, world poses and unchanged cloth geometry | Reproject guides and masks. Reassess framing, visible contacts and any view-dependent drawing. |
| Change a sleeve contour | Unaffected artwork and pose guides | Refresh the crop and composite. Inspect the wrist, shoulder contact and overall gesture. |
| Tighten a reference’s sharing scope | Original files within their permitted boundary | Re-evaluate every derivative before use or export. Exclude stale previews and search results from restricted destinations. |

Key cached renders by relevant inputs, including asset revision, camera, frame, settings and renderer version. Check permissions on every read. Follow the [workspace boundaries](../WORKFLOW.md#private-workspace) for manifests, logs, previews and caches. Keep credentials and local preferences outside shared records. Preserve finished artwork under the [library compatibility policy](../library/README.md#compatibility).

For original work, keep the three independent roughs and use their reviewed unblurred equal-weight mean under the [guide rules](../WORKFLOW.md#route-choices-and-exceptions). Keep ImageGen as the default. Require explicit selection and a usable private profile for Forge Neo. Verify sharing permission for all visible context.

Preserve the client’s submission marker. If a request may have been sent but no result is recorded, report the outcome as unknown and reconcile the existing attempt before considering another. Never switch services automatically. Retain a reviewed raster when it meets the brief, or reconstruct the regions required for editable delivery.

## First development trial

1. **Record the baseline.** Use a small original SVG fixture with a foreground pair, a doorway figure and a controlled sleeve edit. Capture current lookup, rendering and review effort. Use synthetic references and a simulated backend for failure tests.
2. **Implement phases 0 and 1.** Deliver status, reference selection, inspection and decision recording with one runnable example. Reuse the same fixture and introduce one deliberate change outside the intended area.
3. **Test a fresh session.** Provide only the project location and goal ID. Check that the agent can inspect the whole, retrieve permitted evidence, find both edits, record uncertainty and stop without submitting a generation. Exercise missing files, denied access, a stale revision and interruption after submission in automated tests.
4. **Try a different drawing.** Compare the next revision with the existing workflow. Record missed defects as well as savings. Choose the next phase from the most expensive recurring problem. A fixture alone cannot validate artistic judgment.

### Cost and continuation criteria

Record one-time development, asset preparation and maintenance separately. Per run, capture elapsed time, agent turns, images inspected, render time, external attempts, redraw effort and rework. Use measured token or service costs where available. Mark unavailable figures as unknown. Compare equivalent tasks at the same delivery size.

Pre-render frequent views only after observing reuse. Generate rare views on demand. Count retrieval, verification, storage and invalidation against the savings. If setup takes 60 minutes and reuse saves 5 minutes **net** each time, it takes 12 uses to recover setup time. This example illustrates the calculation only.

Continue when repeated runs save effort without losing required checks, or when a documented quality improvement warrants the extra effort. If neither occurs, keep the simpler workflow. Evaluate [visual quality](../WORKFLOW.md#visual-quality-first) independently of speed and record human feedback separately.
