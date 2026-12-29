# Workflow diagrams

Each [workflow definition](../../workflows/README.md#read-the-diagrams) uses the version 2 schema and produces four views. See [where to edit](../../workflows/README.md#where-to-edit) for changes to production policy, techniques or workflow content.

| Question | Generated view |
| --- | --- |
| Which phases and approvals apply? | [Mermaid overview](../../styles/refined-anime/workflow.mmd), also embedded in the guide |
| What should the agent do and when can we move on? | [Markdown step guide](../../styles/refined-anime/workflow.md) |
| Where do steps branch or join? | [Detailed workflow](../../styles/refined-anime/workflow.svg) |
| What can we check separately and when should we reopen it? | [Goal map](../../styles/refined-anime/workflow.goals.svg) |
| What has actually been reviewed on this picture? | [Local progress](#local-progress) from a project manifest |

## Route advice

At [00](../../WORKFLOW.md#recommend-a-route-at-00), use this offline adviser to explain a recommendation. Enter only known constraints. Keep the input and result in the owning project when recording a proposal. The command reads stdin and writes JSON to stdout.

```sh
uv run --locked python -B -m library.workflow.route <<'JSON'
{
  "task": "new", "refined_anime": true, "framing": "open",
  "required_guides": [], "spatial": "resolved", "required_3d": false,
  "independent": false, "text_trial": "undecided", "delivery": "raster",
  "fixed": ["quiet smile", "green scarf"], "flexible": ["crop"],
  "precedents": ["A previous wide crop lost the expression. Check at thumbnail size."]
}
JSON
```

This example produces `offer-00a`. It grants no approval. Discuss the route, confirm the brief and use the [actual gates](../project_state/README.md#check-user-approval) before production.

| Field | Choices and interpretation |
| --- | --- |
| `task` | `new`, `local-edit` for a selected permitted source, or `recompose` when the existing layout must change |
| `spatial` | `resolved` when 2D suffices, `detail` for an isolated unresolved contact or `scene` for connected forms. A spatial question or `required_3d` takes precedence over a local edit. |
| `framing`, `required_guides` | `open`, `guided` or `fixed`. List any compulsory visual guides by feature using `pose`, `contact`, `identity`, `costume` or `other`. A fixed camera or required image rules out 00a. |
| `text_trial` | `permitted` or `undecided` allows an offer. `declined`, `unavailable`, independent drawing or a different style skips the offer. |
| `delivery` | `raster`, `editable` or `vector`. The latter two require additional edit checks or reconstruction even after an excellent early trial. |
| `fixed`, `flexible`, optional `precedents` | Record required cues, room for interpretation and relevant observations. The adviser carries these notes forward verbatim. Classify any actual constraint in the fields above. |

The possible suggestions are `layout-3d`, `redraw`, `offer-00a` and `layout-2d`. Revisit the reasons and fallback if the crop or intent changes. The adviser never calls a model or edits the manifest.

## Build and check

Use Node.js 20 or newer and npm. From the repository root, install the locked dependencies once with `npm --prefix library/workflow ci --ignore-scripts`. Repeat after a lockfile change.

After editing YAML or the renderer, run one command to rebuild the views, check them and run the workflow tests. A failure stops the sequence. The command leaves staging and commits to you.

```sh
npm --prefix library/workflow run update
```

The individual commands remain available as `npm --prefix library/workflow run build`, `npm --prefix library/workflow run check` and `npm --prefix library/workflow test`. CI runs the check and tests against the committed files without rebuilding them.

The build reads top-level YAML files in [workflows](../../workflows/README.md) and writes to `workflows/diagrams/`. It also reads `styles/<name>/workflow.yaml` or `workflow.yml` and writes beside that source. Use one extension per definition. Reserve `.svg` for the detailed diagram, `.goals.svg` for a map when goals exist, and `.md` and `.mmd` for the version 2 guide and overview. Commit generated files with their source. The public build reads no project manifests.

The read-only check rejects invalid definitions, duplicate output names, missing or stale views and files left behind when a definition or view is retired. Remove retired files yourself. The build never deletes them.

### Review a change

[Git attributes](../../.gitattributes) mark the generated guides, overviews and SVGs for folding on GitHub. Review the YAML, renderer and tests first. Locally, list every staged file and filter the patch by the same attribute. Omit `--cached` for unstaged work.

```sh
git diff --cached --name-status
git diff --cached -- . ':(exclude,attr:linguist-generated)'
```

Inspect the affected views for legibility, arrows, choices and approvals. Check the full set of files for private material before publication. Use an ordinary `git diff --cached` to investigate any unexpected output. Keep the views tracked alongside the source.

### Render a single view

For a single diagram, run the CLI directly. An omitted destination uses the same style convention or a sibling `diagrams/` folder for other inputs. PNG output requires `rsvg-convert` from librsvg. Use an explicit local output path for non-public work.

```sh
node library/workflow/render.mjs workflows/common.yaml
node library/workflow/render.mjs --overview styles/refined-anime/workflow.yaml scratch/overview.mmd
node library/workflow/render.mjs --guide styles/refined-anime/workflow.yaml scratch/guide.md
node library/workflow/render.mjs styles/refined-anime/workflow.yaml
node library/workflow/render.mjs workflows/common.yaml scratch/common.png
node library/workflow/render.mjs --check workflows/common.yaml
```

Without a destination or a view flag the CLI builds or checks every view for the selected source. An explicit destination limits the operation to one view. The guide embeds the exact `.mmd` file in a Mermaid code block. A Mermaid renderer is only needed for viewing that diagram.

## Write a definition

Use [version 2](workflow.schema.json) to put a step's instructions, user role and optional goal together. A phase states the shared purpose. Its ordered steps define the route. Each [goal](../../GLOSSARY.md#reading-a-workflow) describes an independently testable outcome. This applies [Hierarchical Goal Decomposition](../../techniques/production-planning.md#hierarchical-goal-decomposition) without requiring a fixed target for the whole picture.

```yaml
version: 2
title: Cleanup review
phases:
  - id: cleanup
    title: Preserve the expression
    steps:
      - id: compare
        stage: "07"
        title: Inspect each result
        agent:
          action: Judge each image on its own and against its guide.
          must:
            - Inspect even a single candidate.
          check: Did the expression survive cleanup?
        goal:
          id: comparison
          number: 5
          title: Comparison viewer
          outcome: Users can see the same detail in each image.
          when: {min_cleanup_candidates: 2}
          criteria:
            - Switching candidates keeps the crop fixed.
            - The selected ID matches the visible image.
          reopen_if:
            - The crops differ or no candidate works.
        user:
          choice: Pick one or request another comparison.
        done_when: A passing image is saved and any requested comparison is resolved.
```

- Use a stable phase ID and a unique step ID. Quote the stage. Several steps can share a stage. Each step has one `agent.action`, a `done_when` condition and at most one goal. Keep these sentences on one logical line. Use a folded YAML scalar with `>-` for long prose.
- Use `agent.must` and `agent.must_not` for constraints, `should` for a recommended default and `may` for an option. Each is a list. Use `agent.check` for a question to test. Add `resume_at` to name the earlier step to resume if that check fails. The guide keeps recovery separate from the forward route.
- A step's `when` controls entry. Adjacent steps share a bypass only when they have the same explicit `group` ID and condition in the same phase. Otherwise even identical conditions are independent. Use `inputs`, `type`, `branches`, `gate` and `requires_approval` as in the [shared definitions](#shared-definitions).
- Give each goal a stable ID, a unique number from 1 to 99, a title and a short `outcome` displayed below it. List observable conditions under `criteria` and reasons to reassess the goal under `reopen_if`. The map groups goals by phase. A phase without goals still appears in the route and guide.
- `goal.when` scopes the offer and its `user.choice`. In the example the single-image review still runs. Write `done_when` to cover both paths. Use `user.approval` for a required human decision on the step. A conditional approval belongs on a conditional step, as at 02 for 3D. A passing check cannot supply that decision.
- The [schema](workflow.schema.json) checks structure and field types. The [compiler](definition.mjs) and [graph validator](model.mjs) check identities, group boundaries, joins and approval dependencies. Rendering displays the conditions for the user and agent. It never executes them or records approval.

### Shared safeguards

Most rules and conditions are plain text. These production checks use structured values.

- Use `recommend-route` at direction, `separate-verdicts` at 00a and cleanup and final reviews, and `review-redraw` at the redraw or its enclosing finish step. See [picture review](../visual_review/quality.md).

- In `agent.must`, use `- rule: choose-layout` before the optional 3D group and `- rule: finalize-rough-brief` where both routes rejoin before assignment.
- Use `transfer-layout` at the shared brief, `review-structure` at the internal `structure` goal with the rough gate, then `check-colour` at the roughs. The lead [verifies each review](../visual_review/structure.md) before colour. Rendering the diagram does not run the check.
- In `agent.must`, use `- rule: revise-independent-roughs` at the rough assignment to keep revisions with each artist and repeat blending and review.
- Use `- rule: open-rough-mixer` at 04 and `- rule: use-selected-guide` at 05. The figure summary combines these in its 03–05 step. The lead runs the [mixer command](../rough_mixer/README.md) when the current set is complete. Rendering the workflow only describes this action.
- Use `- rule: repair-mean-on-copy` for the guide check. If the mean obscures a required cue or relationship, preserve the original and try the repair on a copy. Edit the shared wording in [the compiler](definition.mjs). The tests verify the rule ID, its placement and its appearance in the views. Review changes to the meaning of the wording directly.
- For a cleanup comparison, use `goal.when: {min_cleanup_candidates: 2}` as in the example. The number determines the offer label. The schema rejects values below two. Both published cleanup viewers use two and still require the agent to review a single return.

### Updating an earlier v2 file

Keep `version: 2`, all IDs and the existing values. Rename the keys together before rebuilding. The schema rejects mixed spellings. [Unversioned input](#unversioned-input) and [Project State](../project_state/README.md#maintain-a-manifest) have separate formats.

| Earlier step field | Current step field |
| --- | --- |
| `milestone` | `goal` |
| `milestone.goal` | `goal.outcome` |
| `milestone.acceptance` | `goal.criteria` |
| `milestone.when`, `milestone.reopen_if` | `goal.when`, `goal.reopen_if` |
| `user.decision` | `user.choice` |
| `on_failure` | `resume_at` |

## Shared definitions

[Common production](../../workflows/common.yaml) and [concept exploration](../../workflows/conceptual-illustration.yaml) both allow a comparison to end at 00. Only production requires the full brief. The [concept overview](../../workflows/diagrams/conceptual-illustration.md) groups three steps under one condition. In [information graphics](../../workflows/information-graphics.yaml), every route checks the representation before finishing. Only interactive rules need the two additional tests in parallel.

- Put two to four lanes on a branching card. Use `type: parallel` for all lanes or `type: choice` for one. A lane marked `stop: true` ends there. Group steps that must run together with a shared `group` and `when` inside one phase.
- In a v2 choice at the end of a phase, give a lane `to: redraw` to enter the first step of a later phase directly. This executes that step even when it is optional on the regular path. The overview draws the labelled edge and the detailed diagram prints the target stage. Leave the ordinary lane without `to` or `stop`. A transfer cannot rely on approvals it bypassed.
- List possible immediate predecessors in `inputs` to check a join, including bypasses and excluding stopped lanes. A parallel join waits for all active lanes. Use `requires_approval` for an earlier unconditional approval or an earlier one in the same conditional group. A `gate` names the applicable Project State check.
- Keep stage numbers aligned across workflows. Number goals within each definition. Reuse a goal ID only when the evidence applies to the same outcome. For example, the character brief uses `direction` and the approved camera render uses `layout-approval` across the figure and style guides.

### Unversioned input

The renderer also accepts the earlier flat format for standalone diagrams. Its grouping and field names differ from version 2.

```yaml
title: Compare two treatments
steps:
  - id: brief
    stage: "00"
    icon: agree
    title: Agree on the test
    action: Fix the subject and framing.
    approval: Confirm the scope.

  - id: trials
    type: parallel
    requires_approval: brief
    title: Vary the light
    action: Keep the camera fixed.
    branches:
      - {id: morning, title: Morning, action: Low sun}
      - {id: noon, title: Noon, action: High sun}

  - id: review
    inputs: [morning, noon]
    title: Compare shadows
    action: Inspect both pictures at the same size.
    check: Did the camera stay fixed?
    on_failure: trials
```

- Give the diagram a `title` and a nonempty `steps` list. Each step and lane needs a unique lowercase `id` beginning with a letter, a `title` and an `action`. IDs can include digits and hyphens. Duplicate keys, aliases and unknown fields fail validation.
- List steps in reading order. A plain step continues downwards. A `type: parallel` step runs all two to four branches. A `type: choice` step takes one. Each branch is a single card. A branch with `stop: true` ends there. The next step joins all continuing parallel results or accepts any one continuing choice. For deeper branches, use a separate detail diagram.
- Use `when` to describe a condition. Adjacent steps with identical `when` text form one unit. Run them together when it holds. Otherwise follow the dashed **SKIP** path around the entire unit, including its branches. Each different condition creates a separate decision. The renderer draws both routes and leaves evaluation of the condition to the reader.
- Optionally list every possible immediate predecessor in `inputs`. Include both the bypass and the continuing lanes, excluding stopped lanes. For instance, the common `rough-brief` step accepts `[layout, board-review]`. A 2D layout goes directly to the shared brief. The 3D route groups render approval and the return to the same board. These are possible connections. Only a parallel join requires every active lane. A step that can be first has `data-entry="true"` in the SVG. Keep earlier evidence and file dependencies in [Project State](../project_state/README.md).
- Use `choice` for **USER CHOICE**, `approval` for **APPROVAL REQUIRED** and `check` for **AGENT CHECK**. Stop for agreement at an applicable approval. A preference or agent check cannot grant it. A step can declare `requires_approval` for an earlier unconditional approval or an earlier approval in the same conditional unit. The latter cannot satisfy a requirement outside that unit.
- The `gate` field names the applicable Project State check. Only Project State verifies the recorded decision for a work. The renderer never runs commands from YAML.
- Pair a specific `check` with an earlier step ID in `on_failure` for a recovery case. The SVG includes these notes and gate details in its step descriptions. Keep the full [retry guidance](../../WORKFLOW.md#where-to-resume) separate from the forward diagram.
- Optional fields include a quoted `stage` such as `"00"`, `"02a"` or `"08–10"`, an independent `goal` badge from 1 to 99, an [icon name](pictograms.mjs) and a card `kind` of `main`, `dark`, `keep` or `ref`. Stages may repeat. Reserve goal badges for independently testable goals.

[Model validation](model.mjs) and [drawing](workflow.mjs) run locally. The SVG primitives and icons were adapted from the author's earlier Zenn figures. This library has no dependency on the article checkout. [Line wrapping](wrap.mjs) estimates character widths for repeatable layout and supports explicit line breaks. Inspect changes at full and narrow widths, especially with different fonts. Follow every arrow and confirm which lanes end.

## Intermediate goals

Unversioned definitions can also link a separate goal tree to several steps. For version 2, use the [inline goal](#write-a-definition) instead.

```yaml
title: Cleanup review
goals:
  - aim: Help the user choose a cleanup
    outputs:
      - id: comparison
        number: 5
        title: Comparable candidates
        when: two or more cleanups need comparison
        choice: Pick one or request another comparison.
        effect: Whole images and matching detail views.
        check: Switch images and verify the crop and image ID.
        reopen_if: The views differ or no option works.
steps:
  - id: compare
    stage: "07"
    goals: [comparison]
    title: Inspect each result
    action: Judge each image on its own and against its guide.
```

- Give each output a stable lowercase ID and unique number from 1 to 99. Write `effect` as one short sentence describing what the output makes possible. It appears below the goal title in the workflow and beside the user role in the map. Keep one-off preferences, settings and evidence with the artwork. Use the order of aims and outputs for the map and the order of steps for the workflow.
- Link each output to at least one numbered stage using a list of IDs in `steps[].goals`. A stage can serve several goals. Use the standalone numeric `goal` badge only in workflows without goal definitions.
- A step's `when` controls the entire stage card and its bypass. An output's optional `when` describes when to offer that output within the stage. Put the related `choice` on the output if it only applies to that offer. For example, at 09 check the light across all assembled layers. Offer a picker when the user wants to mix sources by region.
- The map includes user roles from the linked steps and the output. An omitted user role leaves the check with the agent. Keep required approvals and gates on the steps.
- A build without an explicit destination writes both `<name>.svg` and `<name>.goals.svg` when goals are present. The corresponding check covers both. The suffix `.goals.svg` is reserved for maps, including single-file builds and explicit destinations. Use `--goals` for a map or choose another filename for a workflow preview.

```sh
node library/workflow/render.mjs --goals styles/refined-anime/workflow.yaml scratch/goals.png
```

## Local progress

Use [Project State](../project_state/README.md) to track individual checks. Keep a work's scope (`local`, `relational` or `global`), effect, evidence and decisions in its own manifest. Match a goal ID exactly, or append an underscore and an instance name such as `rough_a`, `rough_b` or `controls_reflection`. Keep the approval IDs `direction`, `early-txt2img` and `layout-approval` exact. Unrelated IDs are ignored. No manifest changes are needed to build the shared diagrams.

With Node dependencies installed and `uv` available, set `ROOT` to the project directory. Choose any workflow YAML. The example uses the common production route. Save the preview inside that project's scratch folder. The file contains local IDs and decisions and inherits the project's sharing limits.

```sh
mkdir -p "${ROOT:?Set ROOT to the project directory}/scratch"
node library/workflow/progress.mjs workflows/common.yaml "$ROOT" > "$ROOT/scratch/goal-progress.svg"
uv run --locked python -B -m unittest library.workflow.test_progress
```

The preview reads the verified status for each matching instance. It shows agent, human and automated decisions separately. A dash means no current verdict is shown. Blocked attempts and missing or changed evidence suppress verdicts. A pending rejection remains visible. An absent record can mean the route was unused. Judge the whole picture independently.

Check the scope in the preview header. While `production.exploration_only` is true or the project has no registered production brief, the header lists any direction and camera reviews separately. Only production reviews appear in those two goal cards. Refresh after changes and use the actual [production gates](../project_state/README.md#check-user-approval) before proceeding.
