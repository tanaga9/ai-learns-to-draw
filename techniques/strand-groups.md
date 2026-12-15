# Strand groups

**Working hypothesis.** A solid centre shape can carry the direction of a bundle while a few bright edges describe the material.

In [Reeds](../studies/001-reeds/README.md), a tapered stroke provides the centre and the outer strands cross its silhouette.

1. Sketch one cubic following the main flow. Check it at thumbnail size.
2. Vary the control points of nearby strokes with a fixed seed. A mask keeps the texture inside an existing shape. Leave it open for a frayed edge.
3. Temporarily hide the strand group. If the silhouette collapses, strengthen the base first.
4. Compare the brightest strand to the focal point. Lower opacity when a repeated pattern draws the eye away.

**Limit.** The current [tuft brush](../library/brushes.js) perturbs coordinates along the screen axes. A rotated bundle may appear wider. Compare horizontal and vertical samples before using this for fur.

## Faux G-Pen

To vary apparent line weight in SVG, start with a thin open path and duplicate it within a group with `fill="none"`. Keep the endpoints together and spread the control points on either side of the centre line. Each stroke keeps a constant width. On a cubic curve, spread the first control points for an early swell or the second for a late one. [Study 003](../studies/003-stroke-width/strokes.svg) uses seven strokes per mark.

## Kasure (dry brush)

Let the paper show through a mark in streaks that follow the movement of the brush. Control where the streaks begin, how wide they open and where they close. A short break can catch the eye at a bend. Longer gaps can suggest bristles pulling apart.

In [Faux G-Pen on bamboo](../studies/003-stroke-width/README.md#b--dry-brush-on-bamboo), the same seven strokes can suggest solid ink, dry streaks or split bristles. Keep the two outer strokes and the centre fixed. Move one interior stroke closer to a neighbour to open a narrow gap on its other side. Check the result at the final display size. If the mark looks striped, narrow the widest channel first. If the streak disappears after reduction, widen it locally near the bend.
