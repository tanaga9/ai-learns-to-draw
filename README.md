# AI Learns to Draw

*Stroke by stroke, one drawing at a time.*

Can an AI agent capture a niche illustration style and recognise when a revision brings the picture closer to what its fans want? [Why we draw](PHILOSOPHY.md)

An agent draws with code, inspects the result and revises individual marks. We combine this practice, [**Drawing as Code (DaC)**](DRAWING_AS_CODE.md), with specialist models. We test the agent’s judgments against human feedback and share what worked and where it failed.

[**Explore all studies →**](https://tanaga9.github.io/ai-learns-to-draw/) · [Standard production workflow](WORKFLOW.md) · [See the drawing loop](docs/images/drawing-as-code.svg) · [Browse study ideas](IDEAS.md)

## Choose a starting point

[Choose a workflow](workflows/README.md) for a character, an explanation, an information graphic or a study. For other subjects, start with the [common guide](workflows/diagrams/common.md). The [glossary](GLOSSARY.md) explains the terms used in the diagrams.

At 00, write a [Visual Brief](templates/visual-brief.md). Use the [Visual Development Board](techniques/visual-brief.md) to compare references and user sketches. After 3D render approval, return to that board to refine the design before roughs. A [Concept Board](techniques/concept-board.md) helps test which action communicates the idea. Check [what needs agreement](WORKFLOW.md#who-decides) before drawing.

## Produce a selected illustration

Once the three independent roughs are ready, open [Rough Mixer](library/rough_mixer/README.md#prepare-a-round). Compare their equal mean with adjustments to weights and light, then review the chosen image before cleanup.

Follow the [workflow diagram](workflows/diagrams/common.svg) for the sequence and the [goal map](workflows/diagrams/common.goals.svg) for what to check. See the [production policy](WORKFLOW.md#route-choices-and-exceptions) for delivery options and [where to resume](WORKFLOW.md#where-to-resume) if a check fails.

Try the [local lantern demo](library/python-svg/drawing/README.md#interactive-finish-controls) to choose parts, tune the light and return exact settings in chat. To improve the workflow itself, see [where to edit](workflows/README.md#where-to-edit).

## Selected studies

| [Reeds at dusk](studies/001-reeds/README.md) | [First light](studies/002-ceramic-cup/README.md) | [Faux G-Pen](studies/003-stroke-width/README.md) |
| :---: | :---: | :---: |
| [![Sunset over a lake](studies/001-reeds/reeds.webp)](https://tanaga9.github.io/ai-learns-to-draw/001.html) | [![A cup in three colours](studies/002-ceramic-cup/cup.svg)](https://tanaga9.github.io/ai-learns-to-draw/002.html) | [![Bamboo drawn with dry strokes](studies/003-stroke-width/dry-brush.png)](https://tanaga9.github.io/ai-learns-to-draw/003.html) |
| Try the strand density slider. | Trace the light through the handle. | See how seven lines become one. |

## Apps and libraries

For one environment across linework, image review and agent tooling, follow the [uv setup and environment check](library/README.md#agent-environment). Basic SVG examples and the gallery still run with the standard library alone.

| Task | Requirements |
| --- | --- |
| Browse the gallery or try a Canvas study | A modern web browser with JavaScript enabled for interactive studies. The [Canvas brush library](library/README.md#canvas-brushes) ships with the project and runs directly in the browser. |
| Build the gallery locally or run the basic SVG examples and tests | Python 3.9 or later. These commands use the Python standard library. See the [gallery preview instructions](site/README.md) and the [Python SVG examples](library/python-svg/README.md). |
| Fit curves, use pressure presets or place motifs along a path | Python 3.10+ and the [linework dependencies](library/python-svg/linework/README.md#run-the-example). |
| Compare rendered SVG crops | Pillow and librsvg. Follow the [lantern example](library/python-svg/drawing/README.md#run-the-lantern) for the full workflow. |
| Export an SVG to PNG from the command line | [librsvg](https://formulae.brew.sh/formula/librsvg) provides `rsvg-convert`, the renderer used in the [PNG export instructions](library/python-svg/README.md#export-a-png). On macOS with Homebrew, install it with `brew install librsvg`. |

Optional apps include [Inkscape](https://inkscape.org/) for visually editing SVGs and exporting PNGs, [ImageMagick](https://imagemagick.org/) for cropping or resizing rendered previews, and [tldraw](https://www.tldraw.com/) for working out compositions on a board. See [Choosing a medium](techniques/media.md) for when to use each drawing format.

## How the practice grows

- **Plan** around [documented capabilities](CAPABILITIES.md). Use a [drawing plan](templates/drawing-plan.md) to decide [what to check in each part, between parts and in the whole picture](techniques/production-planning.md#hierarchical-goal-decomposition).
- **Delegate** a visual choice when useful with [Specialist Model Delegation (SMD)](techniques/specialist-model-delegation.md). Plan how to check the result first.
- **Explore** how [independent roughs](techniques/ensemble-rough-sketching.md) reveal different solutions to the same visual problem.
- **Choose** [art direction](styles/README.md) separately. New figure illustrations default to [Refined Anime](styles/refined-anime/README.md) when the brief leaves style open.
- **Look up** a drawing problem in the [technique index](techniques/README.md) or revisit the [study notes](studies/001-reeds/README.md).
- **Clean up** a rough with [Model-Assisted Cleanup (MAC)](techniques/model-assisted-cleanup.md) when the brief allows generated imagery.
- **Choose** the reviewed raster or use [Code Reconstruction (CR)](techniques/code-reconstruction.md) where editable marks or a specific correction matter.
- **Try** a [brush](library/README.md) on a different subject. Save the finished artwork and a preview.
- **Compare** at the intended viewing size. See [how to judge a group of strands](techniques/strand-groups.md).
- **Correct** a fault [without losing what works](techniques/corrections.md). Track who noticed it, what fixed it and what else changed.
- **Test a judgment** on a fresh drawing. Can the agent [recognise an improvement](CAPABILITIES.md#testing-a-review-criterion) before hearing what viewers think?
- **Record** what changed and what remains uncertain in a [short study](templates/study.md).
- **Revisit** a technique on another subject or save a new question in [Study ideas](IDEAS.md).

**Preserve the artwork. Evolve the tools.** We keep finished drawings and previews. Production scripts may stop working as the [drawing tools](library/README.md#compatibility) change.

“Learning” here means that the next session can use earlier decisions, tests and tools. No model weights are updated.

[Working files](WORKFLOW.md#working-files) · [Publishing guide](site/README.md) · [Roadmap](ROADMAP.md) · [Choosing a medium](techniques/media.md) · [Agent instructions](AGENTS.md) · [Project skill](.agents/skills/ai-drawing/SKILL.md)
