# AI Learns to Draw

*Stroke by stroke, one drawing at a time.*

Can an AI agent capture a niche illustration style and recognise when a revision brings the picture closer to what its fans want? [Why we draw](PHILOSOPHY.md)

An agent draws with code, inspects the result and revises individual marks. We combine this practice, [**Drawing as Code (DaC)**](DRAWING_AS_CODE.md), with specialist models. We test the agent’s judgments against human feedback and share what worked and where it failed.

[**Explore all studies →**](https://tanaga9.github.io/ai-learns-to-draw/) · [Standard production workflow](WORKFLOW.md) · [See the drawing loop](docs/images/drawing-as-code.svg) · [Browse study ideas](IDEAS.md)

## Choose a starting point

Choose the [workflow](workflows/README.md) by what the picture must achieve. The [shared stages](WORKFLOW.md) cover other subjects as well. The [glossary](GLOSSARY.md) explains how to read a step, its goal and any required approval.

| I want to… | Start here |
| --- | --- |
| Capture a character's identity or gesture | [Figure illustration](workflows/figure-illustration.md) |
| Communicate an idea in a cover or article | [Conceptual illustration](workflows/conceptual-illustration.md) |
| Explain a rule, process or comparison accurately | [Information graphics](workflows/information-graphics.md) |
| Test a drawing technique or a judgment | [Focused study](workflows/study.md) |

Start at 00 with a [Visual Brief](templates/visual-brief.md). Explore references on a [Mood Board](techniques/visual-brief.md) when important visual choices are open. If the explanation itself is open, compare different sketches on a [Concept Board](techniques/concept-board.md) within an agreed scope. Check what a viewer can infer before committing to a composition. A settled direction can proceed directly to production after agreement.

## Produce a selected illustration

Once the user approves a 3DCG blockout, an [optional cleanup preview](techniques/3d-reference.md#direct-cleanup-preview) can show which details the roughs should clarify.

For one selected original composition, the standard drawing route is **three independent roughs → reviewed blend → model-assisted cleanup → visual review**. Deliver the reviewed raster when it meets the brief. Redraw in code when individual marks need editing or a specific correction warrants it. The [cleanup backend](techniques/model-assisted-cleanup.md#cleanup-backends) defaults to ImageGen. Forge Neo is an option for configured local workflows. [Judge the picture on its own](WORKFLOW.md#visual-quality-first) before assessing its style.

Keep the chosen first cleanup intact. An [optional finishing pass](techniques/model-assisted-cleanup.md#optional-finishing-pass) uses that whole image as its guide and preserves it closely. Compare both versions on a [Finish Board](techniques/finish-board.md) when useful. For a requested mix, a [layered SVG](library/python-svg/drawing/README.md#combine-cleanup-images) can combine one version’s figure, another’s cloth texture and a vector background.

At the finish, the user can [choose sources by part and tune light or other effects with sliders](WORKFLOW.md#choose-parts-and-tune-the-finish). The [local lantern demo](library/python-svg/drawing/README.md#interactive-finish-controls) shows how to return the choices in chat and reproduce the mix.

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
- **Select** a [production route](DRAWING_AS_CODE.md#production-framework). When [starting from scratch](techniques/production-planning.md#starting-from-scratch), create three independent subagent roughs and their [ERS blend](techniques/ensemble-rough-sketching.md). Compare all four and use the blend by default.
- **Choose** [art direction](styles/README.md) separately. New figure illustrations default to [Refined Anime](styles/refined-anime/README.md) when the brief leaves style open.
- **Look up** a drawing problem in the [technique index](techniques/README.md) or revisit the [study notes](studies/001-reeds/README.md).
- **Clean up** a rough with [Model-Assisted Cleanup (MAC)](techniques/model-assisted-cleanup.md) when the brief allows generated imagery.
- **Choose** the reviewed raster or use [Code Reconstruction (CR)](techniques/code-reconstruction.md) where editable marks or a specific correction matter.
- **Try** a [brush](library/README.md) on a different subject. Save the finished artwork and a preview.
- **Compare** at the intended viewing size. See [how to judge a group of strands](techniques/strand-groups.md).
- **Test a judgment** on a fresh drawing. Can the agent [recognise an improvement](CAPABILITIES.md#testing-a-review-criterion) before hearing what viewers think?
- **Record** what changed and what remains uncertain in a [short study](templates/study.md).
- **Revisit** a technique on another subject or save a new question in [Study ideas](IDEAS.md).

**Preserve the artwork. Evolve the tools.** We keep finished drawings and previews. Production scripts may stop working as the [drawing tools](library/README.md#compatibility) change.

“Learning” here means that the next session can use earlier decisions, tests and tools. No model weights are updated.

[Working files](WORKFLOW.md#working-files) · [Publishing guide](site/README.md) · [Roadmap](ROADMAP.md) · [Choosing a medium](techniques/media.md) · [Agent instructions](AGENTS.md) · [Project skill](.agents/skills/ai-drawing/SKILL.md)
