# Refined Anime

*Cool, composed and stylish, with an understated sense of cuteness.*

Refined Anime is the default [project style](../README.md) for new [figure illustrations](../../workflows/figure-illustration.md) when the brief leaves style open. **Restraint is part of the design.** Give the viewer a strong first impression and leave room to discover a softer detail. A confident stance might carry the picture while a slight lift of the lower lid gives the face warmth.

## Required

- **Composure and charm together.** At delivery size the character has presence. A gesture, expression or shape adds charm without turning the entire design toward sweetness. Composure can come from the composition even when the character laughs or cries.
- **A clear anime silhouette and expression.** Selective contours and distinct shapes of light and shadow make the pose, gaze and major forms easy to read wherever visible.
- **A clear order of emphasis.** Decide where the strongest contrast belongs. Secondary accents support that choice across the whole frame.

## Workflow

[Overview and step guide](workflow.md) · [Goal map](workflow.goals.svg) · [Workflow diagram](workflow.svg) · [YAML](workflow.yaml) · [Figure stages](../../workflows/figure-illustration.md) · [Review checklist](review-checklist.md)

Use these checks at the corresponding [production stages](../../WORKFLOW.md#what-to-check-at-each-step). The brief at 00 and the camera render at 02, when using 3D, are the same decisions recorded for the figure. No extra style approval is needed. For an edit, start at the first affected stage.

Use the [Mermaid overview](workflow.mmd) at the top of the [guide](workflow.md) to find a phase. Read the step for the agent action, any user choice or required approval and the condition for moving on. To change the procedure, edit [workflow.yaml](workflow.yaml) and [rebuild the views](../../library/workflow/README.md#build-and-check). Keep decisions about a particular picture in [local progress](../../library/workflow/README.md#local-progress).

### Intermediate goals

Start with the next [goal](../../GLOSSARY.md#reading-a-workflow) you can judge independently. The dark headings group goals by phase. Each card names the shared production stage, the intended outcome and its criteria. The right column shows any user choice or required approval. Follow each condition in the map. Skip an unused route without marking it complete.

![Eight goals with outcomes, criteria, user choices, approvals and reasons to reopen them](workflow.goals.svg)

At 07 judge every cleanup on its own and against its guide. One passing image can go straight to final review. With two or more comparable candidates, [offer the viewer](../../WORKFLOW.md#choosing-a-cleanup) if the user wants to compare them or a single sheet is hard to read. Verify that switching images keeps the same crop and returns the correct ID. The user can choose a candidate or request another comparison.

At 10, repeat the control goal for a new adjustment while preserving the previous settings. [Record each instance separately](../../library/workflow/README.md#local-progress).

### Stage sequence

The yellow labels connect goals to their stages. Planning, averaging, guide inspection, final review and delivery still matter even without separate goal numbers. At 09 check lighting whenever layers come together. Offer the region picker for a requested mix. At 10 check emphasis after any refinement. A precise instruction can be applied directly. Offer sliders when the user requests them or the strength is still open. At 11 judge the whole independently, even if every intermediate check passed.

![Refined Anime from the paired cues in the brief through roughs, cleanup, optional edits and review at delivery size](workflow.svg)

### Where to return

Find the first version that lost a cue. Compare the detail, its surrounding forms and the whole picture at matched scale. Keep the accepted action and change one variable at a time.

| What changed? | First comparison | Where to resume |
| --- | --- | --- |
| The pose feels stiff even in silhouette. | Compare the shoulder angle, weight and support in the crop with the intended gesture. | **02** if the layout already lost the gesture. Reconfirm a changed 3D view. |
| The mean loses the direction of the gaze. | Compare both [eyes](eyes.md) against the head turn in each rough. | **03** for conflicting anchors, **04** for misregistration. Preserve the mean and test a local repair at **05** if the blend alone obscures a cue. |
| The face looks blank after cleanup. | Compare the [cheek, lower lid and mouth corner](face.md) with the submitted guide. | **06** if the guide still conveys warmth. Repeat **07** on the revised result. |
| The redraw loses a contact. | Check the [contour](linework.md) at the joint against the selected cleanup. | **08** if a simplified edge erased the turn. Restore the smallest useful section. |
| Shine competes with the gaze. | Inspect [hair volume](hair.md) and [material highlights](rendering.md) in context. | **09** for mismatched layers. At **10**, test a single competing reflection. Recheck the whole at **11**. |

Use the [common recovery rules](../../WORKFLOW.md#where-to-resume) if the evidence points to an earlier step. A strong finish can still fail the brief. Record the user's response separately from the style judgment.

## Preferred starting points

Use crisp lines, cel shading and subtle gradients. Let the subject and lighting determine how far to push each. A pale palette, a broad smile or vivid cheek colour can all work. No fixed eye ratio, palette, level of blush or number of highlights defines this style.

| Decision | Guide |
| --- | --- |
| How can the gaze stay precise with fewer marks? | [Eyes](eyes.md) |
| How can the face show warmth or strong emotion? | [Face](face.md) |
| Where should shine describe the head turn? | [Hair](hair.md) |
| Which contours need emphasis or a break? | [Linework](linework.md) |
| How should skin, cloth and lighting work together? | [Rendering](rendering.md) |
| What if individually successful details compete? | [Common failures](anti-patterns.md) |
| How do we decide whether to keep an edit? | [Review checklist](review-checklist.md) |

## Two possible directions

**A conductor on stage.** Let the raised arm, baton and jacket form a decisive silhouette. A small smile toward the orchestra supplies warmth. Keep the baton visible against the stage lights.

**A cyclist after a climb.** Keep the flushed cheeks and open grin. Use a steady gaze, a strong diagonal through the shoulders and broad shadow shapes to hold the composition together. If the face reads as much younger than intended, compare the eye treatment before sacrificing the flush that tells the story.

These are planning examples. Check the [figure construction](../../techniques/figure-drawing.md) separately. A beautiful finish cannot resolve a missing shoulder or an unclear grip.
