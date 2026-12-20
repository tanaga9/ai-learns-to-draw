# Perceptual Sensitivity Map

Use this project worksheet to decide **what to test before committing to detail**. A map can be a few notes beside a rough, a marked overlay or one line in a [drawing plan](../templates/drawing-plan.md). It records predictions for a specific picture. It has no validated score or universal ranking of body parts.

## Make the map

Start with the viewing task, framing and delivery size. Name a relationship small enough to change in one pass. “Thumb overlaps the bow” gives a clearer test than “hand”. Include a quiet supporting detail if losing it could break the action.

| Question | What to write | How to check |
| --- | --- | --- |
| Attention | Where might a viewer look first or return to? What competes with the intended focus? | Look at the whole image before naming a suspect region. Record the first impression and who reported it. |
| Sensitivity to a change | Which particular difference might a viewer notice, spontaneously or on inspection? | Hold other cues steady. Compare a single change at the same size. Record whether a prompt or enlargement was needed. |
| Consequence | If the difference is noticed, what changes for this brief? | Ask what the subject is doing, feeling or looking at. Separate a preference from a failure to communicate the required action. |

Use plain descriptions or **unknown**. Keep confidence in the construction separate. A well-supported focal point may need less work than a small, uncertain contact. Test a consequential uncertainty early even if it may attract little attention. A conspicuous detail that preserves the intended reading may need only a [focus check](edges-and-focus.md#check-the-focal-point). Avoid multiplying ratings or averaging away a failed requirement.

## Worked plan

A poster 480 px wide must show a player watching the conductor while bowing. These are predictions for the rough.

| Relationship | Expected attention | Change to test | Consequence | Support and fallback |
| --- | --- | --- | --- | --- |
| Pupils relative to lids and head turn | Face likely to draw the first look | A small shift could redirect the gaze. | Looking down at the strings changes the story. | Check the full head with the conductor in view. Rebuild the gaze on the head construction before adding lashes. |
| Thumb behind bow stick | Small and away from the face | An impossible bend may show up only on inspection. | A floating bow undermines the action. | Check a permitted grip photo from the same side. Draw through the overlap and separate fused edges. Keep the grip visible. |
| Highlight on the bow | Bright enough to compete | A break in the highlight may be obvious. | Harmless if the stick still reads as continuous. | Dim one segment and check where attention goes. Restore it if the bow appears broken. |

In a bow-grip lesson the contact itself becomes the intended focus. In a portrait the same hand might fall outside the frame. Revisit the map when the task, crop, scale or feedback changes.

For a consequential feature, check [evaluation evidence](../CAPABILITIES.md#production-and-evaluation) before relying on your own inspection. A reviewer who catches a marked error in a close-up may miss it in the full picture. Plan a second check suited to the risk, including for specialist returns.

## Compare landmarks

When reviewing [independent roughs](ensemble-rough-sketching.md), compare the spread of proposals with the consequence of a change. Inspect a disputed contact early if it could change the action. Check a critical contact against permitted evidence even if the roughs agree. Give a loose strand more freedom if its position leaves the expression and silhouette intact. Pixel differences alone cannot predict what a viewer will notice.

1. Compare the same landmark in a common canvas frame. Account for changes in crop, scale and transforms.
2. Measure its offset from a nearby anchor in **each** drawing, then compare the offsets. For a pupil, try `pupil_x - inner_corner_x`. If eye widths vary, also compare the distance as a fraction of the visible eye width, provided both corners are identifiable. For a turning head, check the eye axis and perspective first.
3. Locate the change before editing. If a pupil and its inner corner both shift 6 px to the right, their horizontal offset stays fixed. Check the eye against the head before moving the pupil. A stationary pupil can also shift relative to a moving lid. Check both eyes and their target at delivery size.

For three or more proposals the range (maximum minus minimum) is a simple descriptive measure. Subtracting two ranges loses the pairing between landmarks. Record the reference frame and units, and leave the comparison open if an anchor is obscured.

## Inspect and correct a small area

1. **Whole image first.** Save the baseline. At delivery size, describe the action and expression before zooming. If a viewer has already flagged a location, label that inspection as prompted.
2. **Tight crop.** Isolate one suspected fault with enough margin to see both sides of the join. Inspect at native size, then enlarge to locate a kink, tangent, stray line or merged gap. For SVG, render the same area at higher resolution to distinguish path geometry from resampling. Keep the full view beside the crop if useful.
3. **Wider crop.** Include the structures that constrain the mark. For a fingertip include the next joint, palm, wrist and object. For a pupil include both eyes, nose and head turn. For a contact shadow include both surfaces and the light direction. If the cause is upstream, correct the construction before polishing the local line.
4. **Local edit.** Work on a copy of the editable source. Preserve unrelated layers, adjoining endpoints and intentional breaks. Compare the same crop before and after with identical bounds, scale, renderer and reduction filter. For an ambiguous hand, check a matching permitted pose before inventing hidden joints. An illustration can supply design while leaving anatomy unresolved.
5. **Return to the whole.** Review the wider crop and the entire export at delivery size. Check the original requirement, a neighbouring relationship and any unintended changes outside the edit. Keep the previous version if the local improvement hurts the overall reading. An unresolved structural problem stays open even if it disappears in a thumbnail.

For example, on a 480 × 640 export, a 64 × 64 crop at (180, 300) might isolate the thumb. A 192 × 160 crop at (116, 252) includes the wrist and bow. With ImageMagick, run these commands from the project root on two equally sized previews in `scratch/`. Each output places the original on the left. Adapt the bounds to the artwork.

```sh
magick scratch/before.png scratch/after.png -crop 64x64+180+300 +repage +append scratch/thumb-check.png
magick scratch/before.png scratch/after.png -crop 192x160+116+252 +repage +append scratch/grip-check.png
```

The [SVG comparison example](../library/python-svg/drawing/README.md#compare-local-changes) shows how to export matching views and check for changes outside the planned region.

## Collect feedback

For an independent check, show one full version first without naming a defect. Ask “What is happening?” Then show the matched crops and ask “What changed?” Finally ask whether that change affects the intended reading. Once cued, a reviewer cannot provide a fresh first impression of the same issue. A single comparison gives a case observation, not a population threshold. Record human reports separately from AI judgments in the [study](../templates/study.md).

## Evidence and limits

The following findings inform the questions. The prioritization rule, crop sequence and poster example are project decisions. The studies do not establish an error tolerance for anime illustration.

| Evidence | Implication for drawing |
| --- | --- |
| [Castelhano, Mack and Henderson](https://pubmed.ncbi.nlm.nih.gov/19757945/) found that searching and memorizing scenes produced different fixation counts and viewing times on objects. [Reading Without Words](https://doi.org/10.1002/acp.3229) found that narrative order affected fixation patterns in comics. | State what the viewer is trying to understand. A prompted inspection changes the task. |
| [Failures to see](https://pubmed.ncbi.nlm.nih.gov/17931887/) found that changes could go undetected even when observers fixated on their location in a flicker experiment. | Looking at a region alone cannot establish that an error was detected. A self-reported first impression is also distinct from eye tracking. |
| [Sensitivity to facial identity cues](https://pubmed.ncbi.nlm.nih.gov/20698476/) found that sensitivity to feature spacing did not predict identity matching across viewpoints in that task. | Check the specific outcome. Noticing a spacing difference and losing a character's identity are separate judgments. |
| [Hecht, Siebrand and Thönes](https://pubmed.ncbi.nlm.nih.gov/32279602/) varied surrounding facial features while holding the eyes fixed and changed perceived gaze. [Posture recognition experiments](https://pubmed.ncbi.nlm.nih.gov/20597354/) found better matching for natural than impossible poses in rendered figures. | Restore the head or limb context after a close-up. The pose result does not show that viewers can reliably locate a particular bad joint. |
| [Are faces processed like words?](https://pubmed.ncbi.nlm.nih.gov/15831067/) tested how nearby features interfere with identification away from fixation. | Check feature separation in context. Magnifying a crop changes the viewing conditions. The study supplies no minimum SVG gap. |
| [Zell and colleagues](https://www.eduardzell.com/publication/siga2015/sigasia_2015.pdf) found different influences of shape and material on realism and appeal in rendered faces. | Ask about appeal separately from plausibility and adherence to the brief. |
| [つのじゅ's inking demonstration](https://tips.clip-studio.com/ja-jp/articles/1208) uses two independently zoomable views to monitor overall balance. | This is a practical precedent for checking the whole while working locally. It does not measure how often artists do so. |
