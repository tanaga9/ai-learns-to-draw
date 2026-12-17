# Strand groups

**Working hypothesis.** A solid centre shape can carry the direction of a bundle while a few bright edges describe the material.

In [Reeds](../studies/001-reeds/README.md), a tapered stroke provides the centre and the outer strands cross its silhouette.

1. Sketch one cubic following the main flow. Check it at thumbnail size.
2. Vary the control points of nearby strokes with a fixed seed. A mask keeps the texture inside an existing shape. Leave it open for a frayed edge.
3. Temporarily hide the strand group. If the silhouette collapses, strengthen the base first.
4. Compare the brightest strand to the focal point. Lower opacity when a repeated pattern draws the eye away.

**Limit.** The current [tuft brush](../library/brushes.js) perturbs coordinates along the screen axes. A rotated bundle may appear wider. Compare horizontal and vertical samples before using this for fur.

## Choosing which marks to break

Hide the mark at the intended viewing size. If the direction of a gaze, the lip of a cup or the silhouette of a leaf changes, keep enough of that line connected to carry the shape. Try a break on an adjacent texture stroke first. If hiding the mark only changes the surface, experiment with wider gaps.

In [the bamboo comparison](../studies/003-stroke-width/README.md#b--dry-brush-on-bamboo), the outer strokes stay fixed while the interior spacing changes. The same gap may be too small to survive reduction. Check the actual preview before widening it.

## Varying a repeated shape

**Working hypothesis.** A shared direction and uneven groups can make a bundle look less mechanical while preserving its flow.

Try this on [a reed plume](../studies/001-reeds/README.md). Keep its centre curve, wind direction, strand count and colour fixed. Save an evenly spaced version. Cluster the strands in pairs and threes, leaving wider gaps between clusters. Compare the two silhouettes at thumbnail size.

- If a regular comb pattern remains, vary tip lengths within each cluster. Leave the roots in place.
- If the flow disappears, restore the centre curve and reduce the angle variation.
- If a bright tip pulls attention away from the subject, try the [edge comparison](edges-and-focus.md#check-the-focal-point).

For procedural marks, reuse the same seed for each comparison. Change one property at a time so you can tell which edit helped.

## Faux G-Pen

Use [D, selective line weight](linework.md), as the default. For long sweeps, the [AFC and Faux G-Pen library](../library/python-svg/linework/README.md) carries pressure across a chain of cubics. Keep small geometric details individually uniform.

To vary apparent line weight in SVG, start with a thin open path and duplicate it within a group with `fill="none"`. Keep the endpoints together and spread the control points on either side of the centre line. Each stroke keeps a constant width. On a cubic curve, spread the first control points for an early swell or the second for a late one. [Study 003](../studies/003-stroke-width/strokes.svg) uses seven strokes per mark.

When a short solid stroke looks striped up close, keep its tips and outer strands in place and add strands between them until the ink joins. The [Python SVG example](../library/python-svg/README.md#adjust-the-mark) calculates this spacing from strand width and spread. Compare the solid and dry marks at the same scale before choosing where to leave gaps.

## Kasure (dry brush)

Let the paper show through a mark in streaks that follow the movement of the brush. Control where the streaks begin, how wide they open and where they close. A short break can catch the eye at a bend. Longer gaps can suggest bristles pulling apart.

In [Faux G-Pen on bamboo](../studies/003-stroke-width/README.md#b--dry-brush-on-bamboo), the same seven strokes can suggest solid ink, dry streaks or split bristles. Keep the two outer strokes and the centre fixed. Move one interior stroke closer to a neighbour to open a narrow gap on its other side. Check the result at the final display size. If the mark looks striped, narrow the widest channel first. If the streak disappears after reduction, widen it locally near the bend.
