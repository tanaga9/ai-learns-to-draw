# Refined Anime

*Cool, composed and stylish, with an understated sense of cuteness.*

Refined Anime is the default [project style](../README.md) for new [figure illustrations](../../workflows/figure-illustration.md) when the brief leaves style open. **Restraint is part of the design.** Give the viewer a strong first impression and leave room to discover a softer detail. A confident stance might carry the picture while a slight lift of the lower lid gives the face warmth.

## Required

- **Composure and charm together.** At delivery size the character has presence. A gesture, expression or shape adds charm without turning the entire design toward sweetness. Composure can come from the composition even when the character laughs or cries.
- **A clear anime silhouette and expression.** Selective contours and distinct shapes of light and shadow make the pose, gaze and major forms easy to read wherever visible.
- **A clear order of emphasis.** Decide where the strongest contrast belongs. Secondary accents support that choice across the whole frame.

## Workflow

[Overview and step guide](workflow.md) · [Goal map](workflow.goals.svg) · [Workflow diagram](workflow.svg) · [YAML](workflow.yaml) · [Figure stages](../../workflows/figure-illustration.md) · [Review checklist](review-checklist.md)

Apply these checks alongside the figure workflow. The [shared decisions](../../WORKFLOW.md#who-decides) cover the brief and any 3D render. No extra style approval is needed. For an edit, start at the first affected stage.

### Intermediate goals

Choose a [goal](../../GLOSSARY.md#reading-a-workflow) you can judge in the current image. For example, the silhouette may already establish composure while the warmth of the expression remains uncertain. Check the eyes in the context of the face, then shrink the whole picture to delivery size. Does the softer expression survive without weakening the stance?

![Refined Anime goals with outcomes, criteria, user choices, approvals and reasons to reopen them](workflow.goals.svg)

### Stage sequence

Follow the conditions in the [step guide](workflow.md) generated from [workflow.yaml](workflow.yaml). For example, at 07 check whether the expression still feels warm after cleanup. If assembling layers at 09, check whether the lighting still draws attention to the face.

Use 10 only when refinement is needed. If a hair highlight competes with the eyes, try [reducing its intensity](../../WORKFLOW.md#choose-parts-and-tune-the-finish) and compare the face and the whole picture. Keep [trial values](../../library/workflow/README.md#local-progress) separate from accepted settings. At 11, judge the whole picture afresh.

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
