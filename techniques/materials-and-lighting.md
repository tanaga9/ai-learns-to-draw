# Materials and lighting

[Standard workflow](../WORKFLOW.md#choose-parts-and-tune-the-finish) · 08–11 · Separate adjacent forms and describe how light moves across them

**Working hypothesis.** A small change in reflected light or sheen can make two dark surfaces legible while preserving a low-key scene. Test it in the whole picture. Some [lost edges](edges-and-focus.md#choose-a-boundary) help the composition.

## Find the missing boundary

At delivery size, trace the action with your eye. Where does a sleeve disappear into a chair, or a shoe merge with its shadow? Check a thumbnail and a greyscale copy. Inspect the same area at native size with enough context to see what supports the figure. Name the contact, silhouette and focal point to preserve.

| Observation | First change to try | Reject the change if… |
| --- | --- | --- |
| Two dark materials merge along a necessary edge | Add a soft band of reflected light inside the turning form, picking up a nearby colour. Taper it before the point of contact. | A bright outline surrounds the figure or the limb seems to float. |
| A bright reflection competes with the figure | Reduce the reflection's contrast or saturation in a copy. Preserve the contact shadow and the direction of the light. | The supporting surface loses its plane or the reflection draws the eye first. |
| A glossy stripe flattens a rounded form | Sketch cross-sections along the form. Place the highlight on the lit turn of each section, then connect them with varying width and softness. | The stripe follows the silhouette at a constant offset or changes the apparent anatomy. |
| Light bridges a deep fold | Break the sheen and fine glints where the surface turns away. Let them return gradually on the next plane. | The fold becomes a painted dark stripe or a dent in the silhouette. |

If the underlying shape, overlap or support is wrong, [repair it first](../WORKFLOW.md#where-to-resume). When borrowing a [treatment](finish-board.md#rebuild-a-treatment), locate the light and the folds on the selected composition.

## Build the effect in layers

Keep an untouched version for comparison. Clip the following groups to the owning material. Give each group its own strength and start with only the effect needed to solve the visible problem.

1. **Reflected light** establishes a broad, subtle shift in value or hue near another surface. Follow the receiving plane and keep the darkest contact readable.
2. **Sheen** describes a larger turn in the material. Shape a soft band around the volume. Vary its width and direction at bends. Check the form with fine texture hidden.
3. **Glints** add sparse accents within the lit area. Keep their locations fixed during strength comparisons. Check whether they merge into distracting speckles when the image is reduced.

Toggle each group alone and in combination. If a stronger highlight obscures a seam, restore the seam locally before increasing contrast elsewhere.

## Interrupt a highlight at a fold

Draw the path of the fold on the selected form. Apply a shared mask to sheen and glints where both should recede. Leave the base colour, silhouette and cast shadow untouched. Keep reflected light independent when it still reaches the fold.

| Control | Drawing operation | Hold fixed while testing |
| --- | --- | --- |
| Centre suppression | Reduce the effect at the deepest part of the fold. Full suppression removes the added light there. | Fold position and width |
| Width | Expand the affected band across the fold, measured from the original width. | Centre strength and the path along the fold |
| Falloff | Change how much light remains suppressed between the centre and the outer edge. Restore the full effect at the edge. | Centre strength and outer width |

For a short, straight fold in SVG, fill the mask area with a single white gradient across the band. Use full opacity outside the band, lower opacity at the centre and paired intermediate stops for the falloff. Keep intermediate opacity between the centre and the outer edge. An opaque backing would fill the gap. For a curved fold, shape the band along the crease and soften its ends. Check the mask on its own for abrupt steps.

## Review with the user

Offer [sliders](finish-board.md#tune-the-effect) for the open settings. Once the material reads well, keep its strengths fixed while adjusting a local fold. Compare the previous and proposed finishes at matching scale, first in the whole image and then at the crease and nearby contact. Check that the intended light returns on the far side, the focal point still leads and changes stay within the agreed area. Save the selected state and respect the user's decision to stop.
