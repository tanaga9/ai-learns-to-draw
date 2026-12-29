# Adding a figure to an existing picture

Use [Refined Anime Compositing](../workflows/refined-anime-compositing.md) when a solo image already works. Write down the viewer's likely first impression and what the addition should change. Save a matched view without the addition. It is the quickest way to see whether the new gesture or colour competes with the lead.

## Start from the source

Keep the original file. A cutout, screenshot or exported copy can lose the [generation record](../library/image_metadata/README.md). Read available settings locally. Record the visible light separately, including which side of the face is in shadow, the rim on the hair, the receiving surface under the hand and the strongest contrast. A prompt can describe a light the picture never shows.

| Source cue | Use in the addition |
| --- | --- |
| Checkpoint, modules and adapter evidence | Compare against the permitted stack. Confirm actual settings in the return where possible. |
| Style and lighting phrases | Select individually. Check the rendered edges and light against the lead. |
| Identity, clothing and pose | Assign each cue to its owner. Remove any conflicting solo instruction when adding another person. |
| Sampling settings, exclusions and seed | Record the baseline, intentional changes and unknowns. Treat several simultaneous changes as one comparison. |

Check the [cutout](../library/cutout/README.md) on light, dark and actual grounds. Inspect wisps, enclosed gaps and clothes close to the background colour. Keep the original and the refined edge colours together with their respective masks. The soft alpha describes coverage. A separate binary stencil grants permission to change pixels.

## Decide what can move

For an independently movable addition, draw the complete form at its final coordinates. Keep the [scene and solo views](model-assisted-cleanup.md#clean-up-a-supporting-figure-behind-a-fixed-lead) in register. A prop or temporary support can clarify a grip during review. If it enters a generation trial, inspect the result for copied geometry, missing skin and extra limbs. Keep a complete version without the support.

For a local correction, retain a copy of the placed draft. Limit the redraw to the failing area and enough context to resolve the joint. If the question is where a new figure could stand, explore an open region on the lead-only frame. Treat these as distinct inputs with separate permission. Refer to [route choices and exceptions](../WORKFLOW.md#route-choices-and-exceptions) before substituting a guide.

## Check a masked pass

1. Save the exact full frame and paint the allowed area white. Black protects the rest. Give a crossing hand room for the wrist, fingertips and their shadow. Exclude fixed features **after** growing a region. Inspect the final stencil over the picture at native size. The entire image is visible to the backend.
2. Use the [approved client](../library/forge_neo/README.md#optional-inpainting) only when explicitly chosen. Preserve the raw return. Reapply the saved guide outside the reviewed mask into a new lossless export. [Check both sides](../library/compositing/README.md#restore-and-verify) after decoding. Even a tiny global colour change matters for a pixel lock.
3. Judge the whole first. Account for each arm from shoulder to wrist. Look at the waist, sleeves and frame edges even when the intended grip reads well. Then inspect the contact, the colour along its edge and the shadow falling on the receiver. Recheck the whole after any repair.
4. For [paired trials](../library/forge_neo/README.md#matched-inpaint-pairs), reuse the exact guide, stencil, frame and explicit seeds. Record every changed setting. A pair can show a visual difference without explaining which setting caused it. Keep the earlier selection until a new decision is recorded.

## Assemble and review

For a figure behind the lead with a hand in front, split one registered drawing using a [depth mask](../library/compositing/README.md#assemble-a-scene). Draw the seam where the lead hides it. Clip the contact shadow to its receiver. Compare the assembly with the shadow off and then hide all parts of the addition together. Check the recovered picture against the saved starting frame. A patch can conceal a seam while leaving a hole when moved. Test every promised movement.

Use the [composite review questions](../library/visual_review/quality.md#review-a-composite) at the same size on each candidate. Distinguish placement, anatomical plausibility and stylistic fit. Record the user's choice separately. Keep private inputs, hidden layers, prompts and comparisons within the approved workspace.
