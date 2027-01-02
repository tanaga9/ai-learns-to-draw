# Materials and lighting

[Standard workflow](../WORKFLOW.md) · 02–07 and 08–11 · Describe volume, support and material with light

## Shadows in the rough

**Default for lit figure roughs.** Keep [moderate drawing detail](figure-drawing.md#default-detail-for-colour-roughs). In each pass, draw broad **form shadows**, the main **cast shadows** and narrow **contact shadows** at visible points of support. Carry the light across the figure and onto the surrounding surfaces. For example, shade the turn of a sleeve, show where it casts onto a desk and darken the spot where the wrist rests. Where the wrist lifts, end the contact accent even if the cast shadow continues.

**Stop when the volume, light direction and support read at delivery size.** Leave ambient occlusion (AO) and a second shadow value to cleanup by default. Add either locally if an important overlap is still ambiguous or the brief calls for it. Follow the agreed treatment for line art, flat colours and focused studies.

| Cue | What to look for | What to draw |
| --- | --- | --- |
| Form shadow (陰) | A surface turns away from the key light. The terminator separates the directly lit and unlit sides. | Wrap one broad shape around the volume. Follow the turn of the sleeve and its bend at the elbow. |
| Cast shadow (落ち影) | A form blocks light reaching another surface, including another part of the same figure. | Identify the caster and receiver. Bend a fringe's shadow over the forehead. With a broad source, widen the soft edge (penumbra) as the gap grows. |
| Contact shadow (接触影) | A narrow dark accent where two surfaces meet. | Place it at the bearing edge of a planted foot. Release it under a raised heel. Check the actual support with the shadow hidden. |
| Ambient occlusion (AO) | Nearby surfaces block light from much of the surroundings, even across a small gap. | Deepen a recess under a collar or between folds if needed. Check for double darkening where a contact or cast shadow already explains the recess. |
| Core shadow and reflected light | Bounced light can lift the far side of a turning form, leaving a darker band near the terminator. | Use a restrained second value if the turn would otherwise disappear. Let the reflected colour follow the receiving plane and taper at contact. |

In a cel treatment, **first, second and third shadow** (1影・2影・3影) describe steps of increasing darkness. One step may include both form and cast shadows. Start with the first, reserve the second for selected turns or overlaps and leave the third for rare deep accents. A specular highlight follows the material, light and viewpoint. Rim light catches a backlit edge. Include either in a rough only when the brief relies on it.

### From layout to cleanup

1. **02 · Locate the light.** Note the key direction in the image, edge softness and major supporting planes. Optional [Blender guides](../library/mannequin/scene-builder.md#lighting-guides) help distinguish a dark material from a shadow. Verify their frame against the approved render.
2. **03 · Share the relationships.** Put the same light, essential caster–receiver pairs and contact locations in the [rough brief](../templates/rough-brief.md). Each artist draws their own boundaries. Reconsider the light when replacing mannequin hair or clothing. A new skirt can cast onto the legs, while the old shadow of the torso may disappear.
3. **04–05 · Inspect all three, the mean and the [chosen mix](ensemble-rough-sketching.md#choose-a-mix).** At thumbnail size, check the main value groups and cast shadow directions. At native size, look for doubled edges, lost contacts and dark marks bridging intended gaps. Check added shadows against those already drawn. Repair misplaced geometry before darkening it. Keep the raw mean and test necessary repairs on a copy. Exclude construction passes from the blend and model input.
4. **07 · Check the return.** Cleanup can invent a plausible shadow even where the guide left the surface blank. Compare where each important shadow starts, which way it falls and which surface receives it. Check the pose and points of support separately. Allow changes in edge softness, length and small folds within the brief.

For SVG, [clip independent shadow groups to each receiver](../library/python-svg/drawing/README.md#editable-shadows). Toggle one group at a time before judging the whole.

## Materials in the finish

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

## Diagnose a material

Name what the surface should feel like at delivery size. Pick two places on the same material, such as a broad sleeve and a folded cuff, and one neighbouring material that should read differently. Describe the visible cues in a permitted reference. Use the questions below to locate a mismatch. Skip cues that do not belong in the intended treatment.

| Cue | Reversible test | What would count against it? |
| --- | --- | --- |
| Volume and orientation | Mark the broad planes and compare where each would catch the same light. | Bright marks make a round surface read flat. |
| Deformation | Trace tension from a support or seam. Turn, split or compress the reflection across the resulting folds. | Extra ridges change the silhouette or look like surface decoration. |
| Local colour and shadow | Hold the brightest patch fixed. Vary the value and saturation on either side. | Darkening loses a seam or changes the material's colour identity. |
| Environment | Let a nearby colour appear on the planes that face it. Limit its extent. | The colour becomes a continuous stripe across unrelated surfaces. |
| Broad sheen | Adjust the width and direction of the lighter area around a turn. | The whole surface looks uniformly lit. |
| Bright core | Within that area, vary the shape, taper and edge softness of the strongest reflection. | A hard tube or a repeated white outline appears. |
| Fine texture | Compare a cluster near the reflection, a looser falloff and both together. | Points float outside the light or compete with the main form. |
| Optical softness | Vary the blur of the marks separately from the glow around them. | Blur erases small folds or spills onto another material. |

Start with the earliest relationship that fails. If the reflection already reaches white, compare its width and the values beside it before raising brightness. [Measure matching cross-sections](../library/visual_review/README.md#measure-regions-and-cross-sections) across the highlight and compare how quickly it fades on each side. The intended impression still needs a visual check.

Hide fine texture and compare the broad shapes, then restore it at the intended scale. Check whether the two parts still suggest the same material under different orientations. For example, a narrow fold can have a thinner, sharper return than a broad panel. A uniform brightness across both can hide their different shapes.

## Build the effect in layers

Keep an untouched version for comparison. Clip the following groups to the owning material. Give each group its own strength and start with only the effect needed to solve the visible problem.

1. **Reflected light** establishes a broad, subtle shift in value or hue near another surface. Follow the receiving plane and keep the darkest contact readable.
2. **Sheen** describes a larger turn in the material. Shape a soft band around the volume. Vary its width and direction at bends. Check the form with fine texture hidden.
3. **Glints** can be sparse or locally dense. Keep their locations fixed during strength comparisons. Check whether they merge into distracting speckles when the image is reduced.

For [two particle layers](../library/python-svg/drawing/STUDIO.md#particle-layers), place centres along the lit turns. Try a narrow spread with soft edges and a wider spread with fewer points. Vary one property at a time and compare each layer alone and together. When testing the underlying colour, freeze both overlays. Their apparent strength can change against a darker ground. When a fold moves, check registration again before keeping the result. Moving the centres creates a new comparison.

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
