# Drawing as Code (DaC)

**Drawing as Code is the creative practice of AI Learns to Draw.** We express visual decisions as drawing operations, render them, and use what we see to decide what to change. The finished picture is the measure of success.

[![An AI agent plans a picture, writes Python to build an SVG and inspects a PNG preview. It revises the code and renders again or saves the artwork and preview.](docs/images/drawing-as-code.svg)](docs/images/drawing-as-code.svg)

*One SVG workflow. The same cycle works with direct SVG edits or a Canvas frame.*

## One decision at a time

In [First light](studies/002-ceramic-cup/README.md), a narrow band of light merged with the top of the cup handle at 600 pixels. Moving the band up made it touch the rim. Removing it left a continuous strip of terracotta above the handle. The broader band still showed through the opening. The useful lesson was knowing which mark to leave out.

In the [lantern example](library/python-svg/drawing/README.md#compare-local-changes), two versions of a swallow share the same wing paths. Changing the pressure profile moves the widest part of each stroke. A pixel comparison can tell us whether anything else changed. A viewer can tell us which gesture feels right.

## Visual feedback loop

The AI agent opens the rendered image, checks it against the brief and chooses a change to test. It renders again and compares both versions at the same size. It can keep the edit, refine it or go back. If it cannot inspect the image, it reports what remains unchecked.

Consider the [swallow in the lantern example](library/python-svg/drawing/README.md#compare-local-changes). Move the widest part of a stroke along the wing while keeping the curve fixed.

| Review | What it can tell us |
| --- | --- |
| Automated checks | A pixel comparison shows whether anything outside the birds changed. |
| AI visual inspection | The agent checks the wing tip close up, then judges whether the bird still reads at display size. It can miss a flaw. |
| Human critique | A viewer may notice a different problem or prefer the earlier gesture. Record what they actually said and which version, if any, they accepted. |

The agent can choose a working version on its own. Record human acceptance only when someone explicitly gives it, and keep unresolved concerns visible.

## How we work

1. **Observe and plan.** Name the intended impression, the viewing size and the relationship most at risk. Choose permitted references and decide what needs independent control. A [short plan](templates/drawing-plan.md) is enough.
2. **Draw.** Build the image from explicit paths, fills, layers, brush marks and transformations. Direct SVG, Python emitting SVG and JavaScript drawing on Canvas all count. Choose the [medium](techniques/media.md) that makes the next important edit practical.
3. **Render and inspect.** Look at the whole image at delivery size. When something looks wrong, [inspect the detail and its surroundings](techniques/perceptual-sensitivity-map.md#inspect-and-correct-a-small-area). A valid file can still contain an unconvincing pose.
4. **Revise.** Change the suspected cause while keeping relevant context fixed. Compare at the same scale. Keep, refine or undo the edit based on the picture. A direct edit to the final SVG is a valid way to finish a drawing.
5. **Record and share what transfers.** When a comparison matters, [record the decision](templates/study.md#drawing-decision-optional) alongside the study. Separate observations, hypotheses and human feedback. Keep unresolved problems visible. Revisit the plan when the evidence changes.

## What the code contributes

Use a function when it helps control a drawing decision. A pressure curve can serve many subjects. The exact bend of a character's eyelid belongs to that drawing. Leave room to vary individual marks even when a loop supplies the first pass.

Respect the brief's restrictions on references and reuse. For independent drawing, invent the composition and construct its forms. Do not delegate the picture to an image generator and trace it as evidence of independent drawing. If a study uses tracing, inherited paths or generated material, identify the contribution and limit conclusions to the work actually done. Keep private sources and derived material private.

## Production framework

The [standard production workflow](WORKFLOW.md) puts these decisions in order from brief to delivery. Apply the [visual feedback loop](#visual-feedback-loop) within each step. Use the [return table](WORKFLOW.md#where-to-resume) when an earlier decision needs revision.

DaC is the creative practice. A [production plan](templates/drawing-plan.md) selects methods for each part of the picture. The same style and review standard can apply across different routes.

| Decision | Options |
| --- | --- |
| What should the viewer feel? | Start new illustrations in [Refined Anime](styles/refined-anime/README.md) unless the brief sets another [direction](styles/README.md). |
| What support is needed? | Check [capabilities](CAPABILITIES.md). Choose permitted references, a [3D mannequin](techniques/3d-reference.md), landmarks or colour blocks. |
| Who should resolve a visual choice? | Assess [production and evaluation](CAPABILITIES.md#production-and-evaluation) separately. Draw directly or delegate a bounded choice with [SMD](#specialist-model-delegation). |
| How will the forms be proposed? | When [starting from scratch](techniques/production-planning.md#starting-from-scratch), save three independent subagent roughs and their equal-weight [ERS](techniques/ensemble-rough-sketching.md) blend. Compare all four and favour the blend as the guide. |
| How will the picture be made? | Draw directly in code, use [MAC](techniques/model-assisted-cleanup.md) for cleanup or rebuild a permitted reference with [CR](techniques/code-reconstruction.md). Combine methods by layer when useful. |
| How will the marks be controlled? | Choose [techniques](techniques/README.md) such as AFC, Faux G-Pen, selective line weight, cel shading, gradients, clipping and focus control. |
| How will the result be judged? | Plan [sensitive relationships](techniques/perceptual-sensitivity-map.md), inspect the whole and matched crops, check structure and [review](techniques/production-planning.md#review-the-result) after each change. |

### Production routes

- **Direct DaC.** Construct and finish the marks directly. A single rough or an ensemble can guide the drawing.
- **DaC with MAC.** Clean up a rough with a model. For ImageGen, reconstruct the chosen forms in code before final assembly.
- **DaC with CR.** Rebuild all or part of a permitted reference. The reference can come from MAC or another source.

One possible sequence is a shared spatial guide → ERS → ImageGen cleanup → CR → composition and refinement → review. Direct drawing can bypass cleanup and reconstruction. If a relationship fails, return to the earliest step where it changed. Combining methods does not establish that the full sequence is reliable.

## Specialist Model Delegation

[Specialist Model Delegation (SMD)](techniques/specialist-model-delegation.md) is an optional strategy for assigning visual decisions within a drawing. The lead defines the intent and checks the result. A specialist may suggest an alternative, resolve a local shape or produce a layer. The lead decides what to use and how to integrate it. A single rough can suffice. Use ERS for multiple proposals, MAC for cleanup and CR when a permitted reference needs to become editable.

## Shape uncertainty

**Shape uncertainty** means that several shapes or positions are still under consideration. Decide which relationships to fix, which alternatives to keep visible and when to choose between them. For example, fix where a character is looking while exploring several eyelid curves.

Disagreement is a visible difference between proposals. It cannot tell us how difficult the drawing was or how confident the artist was. An error violates a structural constraint or the brief, and every proposal can share it.

## Ensemble Rough Sketching

[Ensemble Rough Sketching (ERS)](techniques/ensemble-rough-sketching.md) combines independent drawings of the same composition into an equal-weight guide. Inspect where contours diverge before choosing a line or passing the guide to cleanup. Agreement can also reflect shared assumptions.

## Model-Assisted Cleanup

[Model-Assisted Cleanup (MAC)](techniques/model-assisted-cleanup.md) is an optional production method within DaC. Start from a designed rough. An image model can resolve lines, colour boundaries or lighting where the brief allows it. The artist or agent directs the composition, evaluates the returned forms and controls the final assembly in code. For example, keep a figure and a street on separate layers so you can shift the street without changing the pose.

Label provisional composites and standalone raster experiments as hybrids when they include generated pixels. Name the decisions you controlled and the parts the model supplied. The same visual feedback loop and quality standard apply.

## Code Reconstruction

[Code Reconstruction (CR)](techniques/code-reconstruction.md) turns a permitted visual reference into editable drawing operations. For [ImageGen outputs](techniques/code-reconstruction.md#imagegen-outputs), CR is required for every adopted part, including backgrounds and effects. Only a standalone experiment with no further production may stop at the raster. If work resumes, reconstruct the selected material first.

For example, a model may suggest an expression. Rebuild the eye openings, irises and highlights separately to control the gaze. Check the result in the whole face and test the edit. Describe the source of the design separately from the final file format.

## What survives a session

- **Artwork.** Keep the finished work, a representative preview and notes. The saved SVG, including hand edits, is the editable original. For Canvas experiments, preserve a representative frame. Keep a production script when it helps explain a choice. Historical scripts and Canvas experiments have no replay guarantee.
- **Tools.** Put reusable operations in the [library](library/README.md#maintaining-examples) with runnable examples and tests. [Evolve the tools](library/README.md#compatibility) even when older callers break. Check affected live gallery controls.
- **Judgment.** Keep repeatable observations and their limits in [techniques](techniques/README.md), aesthetic directions in [styles](styles/README.md) and evidence about what we can deliver in [capabilities](CAPABILITIES.md). A passing tool test cannot establish artistic proficiency. Only explicit human acceptance can confirm a capability.

Git records changes to the work and tools. The next session learns from those records, the images and the critiques. No model weights are updated.
