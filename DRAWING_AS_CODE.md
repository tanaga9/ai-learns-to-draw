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

Respect the brief's restrictions on references and reuse. For an original DaC piece, invent the composition and construct its forms. Do not delegate the picture to an image generator and trace it as evidence of independent drawing. If a study uses tracing, inherited paths or generated material, identify the contribution and limit conclusions to the work actually done. Keep private sources and derived material private.

## What survives a session

- **Artwork.** Keep the finished work, a representative preview and notes. The saved SVG, including hand edits, is the editable original. For Canvas experiments, preserve a representative frame. Keep a production script when it helps explain a choice. Historical scripts and Canvas experiments have no replay guarantee.
- **Tools.** Put reusable operations in the [library](library/README.md#maintaining-examples) with runnable examples and tests. [Evolve the tools](library/README.md#compatibility) even when older callers break. Check affected live gallery controls.
- **Judgment.** Keep repeatable observations and their limits in [techniques](techniques/README.md), aesthetic directions in [styles](styles/README.md) and evidence about what we can deliver in [capabilities](CAPABILITIES.md). A passing tool test cannot establish artistic proficiency. Only explicit human acceptance can confirm a capability.

Git records changes to the work and tools. The next session learns from those records, the images and the critiques. No model weights are updated.
