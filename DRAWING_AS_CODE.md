# Drawing as Code (DaC)

**Drawing as Code is the creative practice of AI Learns to Draw.** We express visual decisions as drawing operations, render them, and use what we see to decide what to change. The finished picture is the measure of success.

[![An AI agent plans a picture, writes Python to build an SVG and inspects a PNG preview. It revises the code and renders again or saves the artwork and preview.](docs/images/drawing-as-code.svg)](docs/images/drawing-as-code.svg)

*One SVG workflow. The same cycle works with direct SVG edits or a Canvas frame.*

## One decision at a time

In [First light](studies/002-ceramic-cup/README.md), a narrow band of light merged with the top of the cup handle at 600 pixels. Moving the band up made it touch the rim. Removing it left a continuous strip of terracotta above the handle. The broader band still showed through the opening. The useful lesson was knowing which mark to leave out.

In the [lantern example](library/python-svg/drawing/README.md#compare-local-changes), two versions of a swallow share the same wing paths. Changing the pressure profile moves the widest part of each stroke. A pixel comparison can tell us whether anything else changed. A viewer can tell us which gesture feels right.

## Visual feedback loop

Before editing, state the visible effect you want and what would make you undo the change. Inspect the rendered image against the brief, make the edit and compare both versions at the same size. If you cannot inspect the image, report what remains unchecked.

Separate [production, evaluation and correction](CAPABILITIES.md#production-evaluation-and-correction). Who drew the mark? Who noticed the problem, and with what clues? Who could fix it without losing what worked? When the artist's knowledge might mask a consequential error, [try an independent critique](techniques/corrections.md#independent-critique) before suggesting a fix.

Consider the [swallow in the lantern example](library/python-svg/drawing/README.md#compare-local-changes). Move the widest part of a stroke along the wing while keeping the curve fixed.

| Review | What it can tell us |
| --- | --- |
| Automated checks | A pixel comparison shows whether anything outside the birds changed. |
| AI visual inspection | The agent checks the wing tip close up, then judges whether the bird still reads at display size. It can miss a flaw. |
| Human critique | A viewer may notice a different problem or prefer the earlier gesture. Record what they actually said and which version, if any, they accepted. |

Suppose the intent is to make the wing feel lighter without losing the tip at delivery size. The stroke can taper exactly as planned and still make the wing look clipped. In that case, restore the tip and try a different taper. Once the gesture reads and the rest of the picture holds up, stop adjusting the stroke unless there is another visible problem to solve.

If the tip still looks clipped after a repair, [reconsider the structure](techniques/corrections.md#when-the-same-fault-returns) before adjusting the taper again. Would changing the wing curve give the tip more room? Keep a [correction case](templates/study.md#correction-cases) for a consequential repair. A later artist looking up “wing tip” should find the taper that clipped it as well as the one that worked. Use the earlier observation to choose a test on the new picture. Check the result again at its own delivery size.

These checks have different roles in [judging improvement](PHILOSOPHY.md#what-counts-as-improvement). The agent can choose a working version on its own. Record human acceptance only when someone explicitly gives it, and keep unresolved concerns visible.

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

The [common guide](workflows/diagrams/common.md) puts these decisions in order from brief to delivery. Apply the [visual feedback loop](#visual-feedback-loop) within each step. Use the [return table](WORKFLOW.md#where-to-resume) when an earlier decision needs revision.

DaC is the creative practice. A [production plan](templates/drawing-plan.md) selects methods for each part of the picture. The same style and review standard can apply across different routes.

| Decision | Options |
| --- | --- |
| What should the picture accomplish? | Choose a [workflow by purpose](workflows/README.md) and a visible test. Use the shared stages for other work. |
| Which explanation should we develop? | If open, compare distinct [concept sketches](techniques/concept-board.md) before fixing a composition. Keep the readings and the user's choice separate. |
| How should it feel? | Choose [art direction](styles/README.md) independently. Use the figure workflow's default only for a new figure illustration with unspecified style. |
| Which decisions can we settle along the way? | Use [Hierarchical Goal Decomposition (HGD)](techniques/production-planning.md#hierarchical-goal-decomposition) to set local targets, test relationships and revisit the effect of the whole. Keep each decision reversible where practical. |
| What support is needed? | Check [capabilities](CAPABILITIES.md). Choose permitted references, a [3D mannequin](techniques/3d-reference.md), landmarks or colour blocks. |
| Who should resolve a visual choice? | Assess [production, evaluation and correction](CAPABILITIES.md#production-evaluation-and-correction) separately. Draw directly or delegate a bounded choice with [SMD](#specialist-model-delegation). |
| Which forms can vary? | Fix the gesture and contact points. Look for useful differences between [independent roughs](#ensemble-rough-sketching) and check for shared errors. |
| Which parts need individual control? | Plan [cleanup](#model-assisted-cleanup) groups around interacting forms. Identify marks that need [reconstruction](#code-reconstruction) for later edits. |
| How will the marks be controlled? | Choose [techniques](techniques/README.md) such as AFC, Faux G-Pen, selective line weight, cel shading, gradients, clipping and focus control. |
| How will the result be judged? | Plan [sensitive relationships](techniques/perceptual-sensitivity-map.md), inspect the whole and matched crops, check structure and [review](techniques/production-planning.md#review-the-result) after each change. |

### Production routes

A supplied design can support direct reconstruction when permitted. An original scene may need several proposals for the same gesture. Decide what the artist must control and what the viewer must see. Follow the [route and guide rules](WORKFLOW.md#route-choices-and-exceptions) for the chosen assignment. Direct SVG revisions remain available throughout.

## Specialist Model Delegation

[Specialist Model Delegation (SMD)](techniques/specialist-model-delegation.md) assigns bounded visual decisions such as the standard cleanup pass to a specialist. The lead defines the intent and checks the result. A specialist may suggest an alternative, resolve a local shape or produce a layer. The lead decides what to use and how to integrate it. Use ERS for multiple proposals, MAC for cleanup and CR when adopted shapes need editable marks.

## Shape uncertainty

**Shape uncertainty** means that several shapes or positions are still under consideration. Decide which relationships to fix, which alternatives to keep visible and when to choose between them. For example, fix where a character is looking while exploring several eyelid curves.

Disagreement is a visible difference between proposals. It cannot tell us how difficult the drawing was or how confident the artist was. An error violates a structural constraint or the brief, and every proposal can share it.

## Ensemble Rough Sketching

[Ensemble Rough Sketching (ERS)](techniques/ensemble-rough-sketching.md) combines independent drawings of the same composition into an equal-weight guide. Inspect where contours diverge before choosing a line or passing the guide to cleanup. Agreement can also reflect shared assumptions.

## Model-Assisted Cleanup

[Model-Assisted Cleanup (MAC)](techniques/model-assisted-cleanup.md) is the standard cleanup step for new finished illustrations. Start from a designed rough. An image model can resolve lines, colour boundaries or lighting where the brief allows it. The artist or agent directs the composition, evaluates the returned forms and chooses the delivery route. A layered assembly can keep a figure and a street separate so the street can move independently.

Identify generated pixels in delivered rasters, layered composites and experiments. Name the decisions you controlled and the parts the model supplied. The same visual feedback loop and quality standard apply.

## Code Reconstruction

[Code Reconstruction (CR)](techniques/code-reconstruction.md) turns a permitted visual reference into editable drawing operations. Choose the scope from the required edit and intended format. [Fully vector work](techniques/code-reconstruction.md#generated-outputs) includes vector redraws of all adopted generated marks, including backgrounds and effects. When a raster meets the brief, it can be delivered directly or incorporated in a disclosed mixed-media composition.

For example, a model may suggest an expression. Rebuild the eye openings, irises and highlights separately to control the gaze. Check the result in the whole face and test the edit. Describe the source of the design separately from the final file format.

## What survives a session

- **Artwork.** Keep the finished work, a representative preview and notes. The saved SVG, including hand edits, is the editable original. For Canvas experiments, preserve a representative frame. Keep a production script when it helps explain a choice. Historical scripts and Canvas experiments have no replay guarantee.
- **Tools.** Put reusable operations in the [library](library/README.md#maintaining-examples) with runnable examples and tests. [Evolve the tools](library/README.md#compatibility) even when older callers break. Check affected live gallery controls.
- **Judgment.** Keep repeatable observations and their limits in [techniques](techniques/README.md), aesthetic directions in [styles](styles/README.md) and evidence about what we can deliver in [capabilities](CAPABILITIES.md). A passing tool test cannot establish artistic proficiency. Only explicit human acceptance can confirm a capability.

Git records changes to the work and tools. The next session learns from those records, the images and the critiques. No model weights are updated.
