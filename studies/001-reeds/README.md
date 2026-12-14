# Reeds at dusk

![Reeds, sunset and reflections](reeds.webp)

**Session** — 2026-12-14 · Codex · Canvas 2D and JavaScript · Chrome

**Question** — How many tapered strokes suggest a seed head without drawing every seed?

This is an original composition made without a reference image. The sky and water share one gradient. A pale disc, two distant banks and a broken column of horizontal strokes put the sun over the lake. Eight dark stems cross the foreground.

Open [index.html](index.html) locally with [the brush library](../../library/brushes.js) in its original relative location. The slider changes the number of dark strands per plume. One warm stroke is added for every three dark ones. The centre stroke stays visible at zero.

At the default density of 18, the gold edges separate the plumes from the hills. Several tips still point in nearly identical directions. A next trial could vary the arc length while keeping the wind direction fixed.

The water uses seed 210. Each plume has separate seeds for dark strands (200–207) and highlights (300–307). Move from 18 to 19 to add one dark strand per plume while keeping all six highlights in place. Rendering at 0 and 48 changed the frame. Returning to 18 restored the original pixels in the same browser.

See [Strand groups](../../techniques/strand-groups.md) for the transfer test.
