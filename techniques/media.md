# Choosing a medium

Start with the edit someone will want to make after the drawing is finished.

| Intended edit | Starting point | Check before handoff |
| --- | --- | --- |
| Move a few large shapes on a board | tldraw | Inspect overlapping colors on the intended background. |
| Reshape a contour in a vector editor | SVG | Reopen the file there and inspect clipping, filters and group names. An editor may flatten effects. |
| Replay a sequence or vary brush parameters | Canvas 2D with JavaScript | Keep the source, seeds and any imported scripts. A PNG holds one frame. |
| Paint over separate raster layers | OpenRaster experiment | Check whether the receiving application preserves the blend modes you used. |

For [Reeds at dusk](../studies/001-reeds/README.md), the question was how density affects the silhouette. Canvas lets the viewer adjust one parameter without moving the stems. To study the contour of a single leaf, try editing its control points in SVG.
