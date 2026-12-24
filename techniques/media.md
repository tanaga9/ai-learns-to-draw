# Choosing a medium

For [Drawing as Code (DaC)](../DRAWING_AS_CODE.md), choose a medium by the visual decisions you need to control. Write SVG paths directly for a local contour, use Python to compare calculated variations or use a Canvas control to adjust marks while viewing them.

Prefer SVG for editable drawings. Keep the final SVG even if a Python script produced the first draft. Use Canvas when interaction is part of the experiment.

| Intended edit | Starting point | Check before handoff |
| --- | --- | --- |
| Move a few large shapes on a board | tldraw | Inspect overlapping colors on the intended background. |
| Reshape a contour in a vector editor | SVG | Reopen the file there and inspect clipping, filters and group names. An editor may flatten effects. |
| Replay a sequence or vary brush parameters | Canvas 2D with JavaScript | Save a representative frame. For a live demo, verify that the controls change the drawing. |
| Test placement of provisional [model-assisted layers](model-assisted-cleanup.md) independently | SVG with named raster images, transforms and masks | Embed the images for a standalone file or package relative assets. Reopen and check transparency and cropping. Disclose retained raster layers. [Reconstruct](code-reconstruction.md#generated-outputs) marks that need individual editing and all visible raster content for fully vector delivery. |
| Edit marks inside a reference layer | [Code Reconstruction](code-reconstruction.md) with named SVG paths, groups and clips | Hide the source, change one mark and inspect the whole. Check which regions still depend on bitmaps. |
| Paint over separate raster layers | OpenRaster experiment | Check whether the receiving application preserves the blend modes you used. |

For [Reeds at dusk](../studies/001-reeds/README.md), the question was how density affects the silhouette. Canvas lets the viewer adjust one parameter without moving the stems. To study the contour of a single leaf, try editing its control points in SVG.
