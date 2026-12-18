# D — Selective line weight

Choose two things independently for each mark. Where should the centre line go? Where would a change in pressure help the viewer read it?

[![The same six waves in individual uniform widths and selective pressure](../library/python-svg/waves.svg)](../library/python-svg/waves.svg)

## Establish the centre line

Check the drawing with simple strokes. Correct misplaced landmarks and broken connections first. Mark corners, contact points and deliberate pen lifts. Split the path at any anchor that must stay fixed.

Try **Adaptive French Curve (AFC)** when a sweep wobbles or a join catches the eye. Compare the result to the guide at the same scale. A curvature comb can help locate a sudden change in bending. Keep a purposeful inflection even when the smoother line fits within tolerance. Leave precise circles and straight construction alone.

## Choose the ink

| Role | Starting point | Check |
| --- | --- | --- |
| Small rings, pupils, fasteners, dense hatching | One uniform stroke with its own width | Keep openings clear and repeated marks distinct. |
| Upper lids, lashes, brows, hair locks, long folds | [Faux G-Pen](strand-groups.md#faux-g-pen) | Place the swell where the gesture needs weight. Check the direction of both tips. |
| A silhouette passing behind another shape | Choose by segment | Keep contact legible. Avoid an accidental taper at the occlusion. |
| Surface texture | Try [kasure](strand-groups.md#kasure-dry-brush) | Preserve deliberate gaps while checking which ones survive reduction. |

Carry one pressure profile through smooth Bézier joins. Restart it at an actual pen lift. If a taper crowds a detail, try an individually weighted uniform stroke before editing the geometry. A drawing may need only one of the two treatments.

## Compare

Try [pressure presets](../library/python-svg/linework/README.md#pen-presets) on the same quadratic or cubic sweep. Compare where the width peaks before changing the guide.

Keep the centre lines, colour and display scale fixed. For a close comparison, adjust each uniform width to roughly match the apparent amount of ink in its tapered counterpart. Check the focal point at thumbnail size, then inspect gaps, tips and joins close up.

**Observation.** In the [wave example](../library/python-svg/linework_demo.py), the right crest narrows to a point and the lower ripples taper at both ends. The sun, bubbles and horizontal lines are identical on both sides. The widths were chosen by eye, so ink area can differ.

**Working hypothesis.** Selective taper can draw attention to movement while keeping small geometric details quiet. Check this again on the actual subject. The comparison cannot establish anatomical accuracy.

[Python implementation and limits](../library/python-svg/linework/README.md)
