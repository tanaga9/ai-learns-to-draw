# Choosing a medium

Prefer SVG for editable drawings. Keep the final SVG even if a Python script produced the first draft. Use Canvas when interaction is part of the experiment.

| Intended edit | Starting point | Check before handoff |
| --- | --- | --- |
| Move a few large shapes on a board | tldraw | Inspect overlapping colors on the intended background. |
| Reshape a contour in a vector editor | SVG | Reopen the file there and inspect clipping, filters and group names. An editor may flatten effects. |
| Replay a sequence or vary brush parameters | Canvas 2D with JavaScript | Save a representative frame. For a live demo, verify that the controls change the drawing. |
| Paint over separate raster layers | OpenRaster experiment | Check whether the receiving application preserves the blend modes you used. |

For [Reeds at dusk](../studies/001-reeds/README.md), the question was how density affects the silhouette. Canvas lets the viewer adjust one parameter without moving the stems. To study the contour of a single leaf, try editing its control points in SVG.
