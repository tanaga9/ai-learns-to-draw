# Drawing a concept diagram

Use this guide for an explanatory illustration that shows how a system works. A **visual metaphor** gives an abstract relationship a familiar physical form. A **concept diagram** shows which things are related and how. One picture can do both. The visual style, from flat symbols to shaded miniatures, is a separate choice.

When the picture explains a choice, try making a different choice **using only the parts visible in the picture**. A drawing can faithfully show the starting arrangement while making it look permanent.

## Write the action before drawing the objects

In the [visual brief](visual-brief.md), describe what a person can change, what stays fixed and which action is impossible. Check the rule against the product or ask its author. Record the starting state separately. A reference can establish the look of a control or the pose of a hand. Check what it actually establishes about the action.

| Try on the rough | What to inspect |
| --- | --- |
| Identify the starting state. | Which marks show the current choice? Which show what else is available? |
| Make one allowed change. | Can the reader follow the change while everything that should stay fixed remains visible? |
| Act again from the new state. | Would the same marks still explain the next action? Could the first arrangement look permanent? |
| Try a forbidden action. | Which visible constraint rules it out? Could a reader reasonably expect it to work? |

If a single pose looks permanent, try a second position on a copy. Decide whether the reader needs both views in the finished picture. Keep track of what only the test view explains.

## Find a visual metaphor

When the explanation is open, [explore different mechanisms](visual-metaphor.md) before fixing the composition. Choose the one that makes the important rule visible with the fewest repairs. When adapting a reference, describe its moving parts in words before borrowing its silhouettes. Consult the separate [worked examples](visual-metaphor-examples.md) only when the brief permits them.

## Test the physical analogy

1. **Assign each part a role.** List the options, the controls and the thing being acted on. Mark what belongs together, what moves and what remains attached. Trace the route from each label to its endpoint.
2. **Choose a revealing moment.** Compare the action in progress with the resting state. Does a visible gap suggest motion or damage? Could a completed action hide how the parts fit?
3. **Make the drawing obey its own rules.** Check counts, orientation, clearance and reach across the permitted arrangements. Use shared measurements for parts that have to fit.
4. **Give motion space.** Trace the full path between positions. Check for false joints, crossed labels and parts that would have to pass through each other. Try more room in the frame before distorting the path.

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

For a first-reading test, show a new reader the picture alone, including any text inside it. Ask “What do you think this picture shows?” Record the answer before mentioning any possible change. Then ask “What could you change here?” and “What would happen next?” Keep those prompted answers separate. Finally, show the normal caption and check what it adds. If a reader sees several versions of the same explanation, record which one they saw first.

### Review the explanation and the illustration

Use the questions that matter to the brief. Record the evidence for each answer and leave untested claims open. An appealing picture can still teach a wrong rule.

| Quality | Evidence to look for |
| --- | --- |
| Accuracy | Trace an allowed change and a forbidden one against the actual behaviour. |
| First impression | Compare the reader's spontaneous account with the intended message. |
| Discoverability | Ask the reader to demonstrate another arrangement and predict what stays fixed. |
| Physical plausibility | Check that the action works with the visible parts and that the gesture makes sense to the reader. |
| Originality | Identify what the artist supplied beyond the given examples. Compare the mechanisms separately from the surface designs. |
| Appeal | Ask what drew the reader in and whether the picture made them want to try the product. Record preference separately. |
| Recall | If memory matters, ask the reader to explain the rule later without the picture. Record the delay and what else they saw. |
| Legibility | Repeat the critical trace at the narrow display width. Record which cue disappeared first. |

Keep three judgments distinct.

- **Construction.** The depicted parts satisfy the tested relationships.
- **Acceptance.** The person commissioning the diagram approved this version.
- **Comprehension.** A new viewer could explain the operation and its limits. Leave this open until tested.

## Preserve the next edit

For a scripted diagram, keep the geometry and approved raster inputs together. If an earlier step used a generator, preserve the approved pixels and document where they enter the build. A guide alone cannot reproduce the same surface detail. Check embedded sheets for unused or restricted imagery before sharing.

Test an edit to one part and inspect the surrounding area. Then copy only the intended source files to an empty directory. Rebuild all deliverables there and compare them with the approved versions. This catches accidental dependencies on old exports. A file comparison can catch drift. It cannot tell whether the diagram taught the rule.
