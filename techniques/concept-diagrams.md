# Drawing a concept diagram

Use this guide for an explanatory illustration that shows how a system works. A **visual metaphor** gives an abstract relationship a familiar physical form. A **concept diagram** shows which things are related and how. One picture can do both. The visual style, from flat symbols to shaded miniatures, is a separate choice.

When the picture explains a choice, try making a different choice **using only the parts visible in the picture**. A drawing can faithfully show the starting arrangement while making it look permanent.

## Write the action before drawing the objects

In the [visual brief](visual-brief.md), describe what a person can change, what stays fixed and which action is impossible. Check the rule against the product or ask its author. Record the starting state separately. A reference can establish the look of a control or the pose of a hand. Check what it actually establishes about the action.

Imagine a sound editor with three beats in sequence, A, B and C. A loop must start before it ends, so the valid loops are A–B, A–C and B–C. If the start and end flags appear free to trade places, a reader might infer six possibilities, including the three reversed pairs.

| Try on the rough | What to inspect |
| --- | --- |
| Start with A–B. | Can you tell which end starts playback and which stops it? |
| Extend to A–C, then shorten to B–C. | Both ends must look movable. Check that C is visibly available even in the first state. |
| Try C–A or B–B. | Does the picture invite reverse playback or an empty loop? Consider a directed span with a handle at each end. Show a second position if a single pose still looks fixed. |

The forbidden move is often the most informative test. If the product actually allows reverse playback, the directed span needs another look. An ordered choice and an unordered pair can need different marks even when they use the same objects.

## Find a visual metaphor

Start with the verb. Sketch two familiar objects that do something similar. For each, name one useful property and one misleading implication. Treat the following examples as hypotheses to test.

| Action | Candidate | What carries across | What might mislead |
| --- | --- | --- | --- |
| Set a range | Two bookends | The ends enclose a span. | They say little about direction. |
| Set a range | A strip of tape with a cut at each end | The selected stretch is easy to see. | The cuts can suggest deleting the rest. |
| Assign an option to a control | A removable tag | The tag can travel while the control stays put. | Two copies of the same tag might suggest a duplicate assignment is allowed. |

Choose the candidate that makes the most important rule visible with the fewest repairs. If both need a paragraph to explain, sketch a literal diagram as a baseline. When adapting a reference, describe its moving parts in words before borrowing its silhouettes.

## Test the physical analogy

1. **Assign each part a role.** List the options, the controls and the thing being acted on. Mark what belongs together, what moves and what remains attached. Trace the route from each label to its endpoint.
2. **Choose a revealing moment.** For a change of connection, try drawing the movable part just before contact. Leave enough air to see both mating faces. A small cue for motion can then explain the gesture. Compare with an attached pose if the result could look broken.
3. **Make the drawing obey its own rules.** For a rigid piece with two pegs, compare the peg spacing with every permitted pair of holes. Drive both parts from a shared measurement. Check orientation, clearance and reach as well. Equal distances alone cannot prove that a housing can turn or that a viewer will think to turn it.
4. **Give motion space.** Fix the endpoints and the directions in which a lead exits its fittings. Let it leave each fitting straight before bending. Try more room in the frame before tightening the curve. Check for a taut lead, a false joint, a crossed label or a blank margin hiding a segment.

If an accurate physical model suggests the wrong operation, reopen the analogy. A stronger shadow or a more emphatic caption will leave that structural problem in place.

## Divide the work by what can change

| Decision | Keep editable | Check |
| --- | --- | --- |
| The rule | Counts, spacing, contacts, connectors and captions | Try the alternate and forbidden actions before surface cleanup. |
| The material | Isolated objects, each with its own crop and placement | When using [model-assisted cleanup](model-assisted-cleanup.md), leave enough space for shadows. Inspect counts, glyphs and clipped margins after placement. |
| The symbol | Meaning, surrounding objects and lightness as separate choices | Compare motifs first. Hold the chosen motif fixed and try it alone. Then adjust its contrast beside its neighbours. |
| A picture inside the picture | Foreground art, its backing and the enclosing frame | Toggle the backing on the actual surrounding colour. An opaque rectangle can become the strongest shape in the scene. |

Use [matched comparisons](production-planning.md#help-the-user-decide) to answer one question at a time. A vote for a symbol settles only that symbol. Preserve the rest of the drawing and check the full image again after each local decision.

## Read it at the size people will see

Look at the whole diagram at its actual embed width and at a narrow width. Inspect the smallest meaningful gaps and follow the lines again. Then zoom in to diagnose a suspected defect. Compare the final encoded image with the working render.

For a first-reading test, show the picture without the surrounding prose. Ask “What do you think this picture shows?” Record the answer before mentioning any possible change. Then ask “What could you change here?” and “Can you show me another way to set it up?” Keep those prompted answers separate. Finally, show the normal caption and check what it adds.

Keep three judgments distinct.

- **Construction.** The depicted parts satisfy the tested relationships.
- **Acceptance.** The person commissioning the diagram approved this version.
- **Comprehension.** A new viewer could explain the operation and its limits. Leave this open until tested.

## Preserve the next edit

For a scripted diagram, keep the geometry and approved raster inputs together. If an earlier step used a generator, preserve the approved pixels and document where they enter the build. A guide alone cannot reproduce the same surface detail. Check embedded sheets for unused or restricted imagery before sharing.

Test an edit to one part and inspect the surrounding area. Then copy only the intended source files to an empty directory. Rebuild all deliverables there and compare them with the approved versions. This catches accidental dependencies on old exports. A file comparison can catch drift. It cannot tell whether the diagram taught the rule.
