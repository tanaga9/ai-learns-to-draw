# Workflow diagrams

Edit the ordered YAML steps. The renderer places the cards, user decisions, forks and joins on a 1080-unit canvas. [Common production](../../workflows/common.yaml) is the full example. [Concept exploration](../../workflows/conceptual-illustration.yaml) shows an exit that stops before production.

## Build and check

Use Node.js 20 or newer and npm. Run from the repository root. The first command installs the locked YAML parser locally.

```sh
npm --prefix library/workflow ci --ignore-scripts
npm --prefix library/workflow run build
npm --prefix library/workflow run check
npm --prefix library/workflow test
```

The build reads each top-level `.yaml` or `.yml` in [workflows](../../workflows/README.md) and writes `workflows/diagrams/<name>.svg`. Keep the source and SVG together in version control. The full read-only check rejects invalid definitions, duplicate output names, missing or stale SVGs and SVGs left behind after deleting a source. CI runs it and the tests. The build never deletes files. Remove a retired diagram together with its definition. Checks with an explicit destination compare only the requested file.

The same build discovers `styles/<name>/workflow.yaml` or `workflow.yml` and writes `workflow.svg` beside the source. Use one extension per style. The full check covers these pairs and ignores unrelated files in style folders. See [Refined Anime](../../styles/refined-anime/workflow.yaml) for checks that apply within the shared stages.

For a single diagram, run the CLI directly. An omitted destination uses the same style convention or a sibling `diagrams/` folder for other inputs. PNG output requires `rsvg-convert` from librsvg. Use an explicit local output path for non-public work.

```sh
node library/workflow/render.mjs workflows/common.yaml
node library/workflow/render.mjs styles/refined-anime/workflow.yaml
node library/workflow/render.mjs workflows/common.yaml scratch/common.png
node library/workflow/render.mjs --check workflows/common.yaml
```

## Write a definition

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
- Optionally list every possible immediate predecessor in `inputs`. Include both the bypass and the continuing lanes, excluding stopped lanes. For instance, `roughs` accepts `[layout, render]` because a 2D layout needs no 3D render. These are possible connections. Only a parallel join requires every active lane. A step that can be first has `data-entry="true"` in the SVG. Keep earlier evidence and file dependencies in [Project State](../project_state/README.md).
- Use `choice` for **USER CHOICE**, `approval` for **APPROVAL REQUIRED** and `check` for **AGENT CHECK**. Stop for agreement at an applicable approval. A preference or agent check cannot grant it. A step can declare `requires_approval` for an earlier unconditional approval or an earlier approval in the same conditional unit. The latter cannot satisfy a requirement outside that unit.
- The `gate` field names the applicable Project State check. Only Project State verifies the recorded decision for a work. The renderer never runs commands from YAML.
- Pair a specific `check` with an earlier step ID in `on_failure` for a recovery case. The SVG includes these notes and gate details in its step descriptions. Keep the full [retry guidance](../../WORKFLOW.md#where-to-resume) separate from the forward diagram.
- Optional fields include a quoted `stage` such as `"00"`, `"02a"` or `"08–10"`, an independent `goal` badge from 1 to 99, an [icon name](pictograms.mjs) and a card `kind` of `main`, `dark`, `keep` or `ref`. Stages may repeat. Reserve goal badges for separately numbered deliverables.

[Model validation](model.mjs) and [drawing](workflow.mjs) run locally. The SVG primitives and icons were adapted from the author's earlier Zenn figures. This library has no dependency on the article checkout. [Line wrapping](wrap.mjs) estimates character widths for repeatable layout and supports explicit line breaks. Inspect changes at full and narrow widths, especially with different fonts. Follow every arrow and confirm which lanes end.

## Intermediate goals

Use [Hierarchical Goal Decomposition](../../techniques/production-planning.md#hierarchical-goal-decomposition) when a decision can be checked separately. Group outputs under a shared aim. A workflow can start with one aim and one output while the final appearance remains open. The [Refined Anime source](../../styles/refined-anime/workflow.yaml) and [map](../../styles/refined-anime/workflow.goals.svg) show a longer example.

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

Use [Project State](../project_state/README.md) to track individual checks. Keep a work's scope (`local`, `relational` or `global`), effect, evidence and decisions in its own manifest. Match an output ID exactly, or append an underscore and an instance name such as `rough_a`, `rough_b` or `controls_reflection`. Keep the approval IDs `direction` and `layout-approval` exact. Unrelated IDs are ignored. No manifest changes are needed to build the shared diagrams.

With Node dependencies installed and `uv` available, set `ROOT` to the project directory. Save the preview inside that project's scratch folder. The file contains local IDs and decisions and inherits the project's sharing limits.

```sh
mkdir -p "${ROOT:?Set ROOT to the project directory}/scratch"
node library/workflow/progress.mjs styles/refined-anime/workflow.yaml "$ROOT" > "$ROOT/scratch/goal-progress.svg"
uv run --locked python -B -m unittest library.workflow.test_progress
```

The preview reads the verified status for each matching instance. It shows agent, human and automated decisions separately. A dash means no current verdict is shown. Blocked attempts and missing or changed evidence suppress verdicts. A pending rejection remains visible. An absent record can mean the route was unused. No child result settles an aim or the final picture.

Check the scope in the preview header. While `production.exploration_only` is true or the project has no registered production brief, the header lists any direction and camera reviews separately. Only production reviews appear in those two goal cards. Refresh after changes and use the actual [production gates](../project_state/README.md#check-user-approval) before proceeding.
