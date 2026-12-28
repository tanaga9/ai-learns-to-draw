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

The build reads each top-level `.yaml` or `.yml` in [workflows](../../workflows/README.md) and writes `workflows/diagrams/<name>.svg`. Keep the source and SVG together in version control. The full read-only check rejects invalid definitions, duplicate output names, missing or stale SVGs and SVGs left behind after deleting a source. CI runs it and the tests. The build never deletes files. Remove a retired diagram together with its definition. Single-file checks compare only the requested pair.

For a single diagram, run the CLI directly. An omitted destination places the SVG in a sibling `diagrams/` folder. PNG output requires `rsvg-convert` from librsvg. Use an explicit local output path for non-public work.

```sh
node library/workflow/render.mjs workflows/common.yaml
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
