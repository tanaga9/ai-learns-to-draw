# 003 · Faux G-Pen

[![Seven hairlines merge into a single swelling ink line above two rows of comparisons](strokes.png)](strokes.svg)

**Session** — 2026-12-15 · Codex · SVG · resvg-js

**Question** — Can seven constant-width strokes suggest a change in nib pressure? Can we move the broadest part of the mark while keeping its centre line fixed?

**Inputs** — The three arches retain the quadratic paths from the earlier version of this study. The S-curve and the three pressure examples use new cubic paths. Each Faux G-Pen mark uses seven open paths with shared endpoints, round caps and `fill="none"`.

**View** — [Editable SVG](strokes.svg) · [PNG preview](strokes.png). In the SVG, change `stroke-width` on the `ink` group from 8.5 to 5 to reveal gaps. The red and black examples share the same local path coordinates.

## Observations

- At 1200 pixels wide, the S-curve showed six light gaps near the lower bend with a stroke width of 5. At 8.5 the bend looked solid even at 3× magnification.
- In the arch comparison, the filled outline ends in points. The seven strokes meet in a rounded tip. At the crown their centres sit 1 unit apart, so six intervals plus a stroke width of 1.5 give a total width of 7.5 units before scaling.
- Reading left to right, the bottom marks swell early, midway and late. The difference remains visible at 420 pixels wide.

**Interpretation** — Spreading the first cubic control points puts more weight near the start. Spreading the second set moves it toward the end. The middle path stays fixed in all three examples. As in [Strand groups](../../techniques/strand-groups.md), spacing determines whether individual strands remain visible.

**Next test** — Keep the outer paths and centre line fixed. Add intermediate paths and reduce their stroke width. How fine can the tips get before gaps appear?

## B · Dry brush on bamboo

[![Three ink curves and bamboo branches with increasing gaps between strokes](dry-brush.png)](dry-brush.svg)

**Session** — 2026-12-15 · Codex · SVG · resvg-js

**Question** — How much paper can show through a mark before the eye starts to follow separate lines?

**Inputs** — The upper row reuses the S-curve from part A at 65% scale. The bamboo is an original drawing repeated across all three columns. Each leaf and S-curve uses seven open strokes. The branch uses single strokes. The outer pair, centre path, endpoints and line widths stay fixed. Only four interior paths move. All light streaks are exposed paper.

**View** — [Editable SVG](dry-brush.svg) · [PNG preview](dry-brush.png). Compare the lower right cluster on each branch at full size and half size.

**Observation** — At 1200 pixels wide, the middle leaves have fine, interrupted streaks that narrow toward the tips. At 600 pixels wide, several fade to grey. The two broad channels in the right-hand curve remain distinct at both sizes.

For a spot check, I sampled a vertical slice through the lower bend of each S-curve, 250 pixels from the left edge of its column at full size. Between the first and last dark pixels (8-bit grey below 70), I counted pixels brighter than 128. These are pixel counts across one slice, not counts of distinct gaps.

| Preview width | Solid | Light breaks | Wide breaks |
| --- | ---: | ---: | ---: |
| 1200 px | 0 | 3 | 10 |
| 600 px | 0 | 1 | 5 |

**Interpretation** — I prefer the middle setting for bamboo. The streaks follow the bend while the silhouette still reads as one leaf. The wide setting suggests split bristles. The repeating channels look more regular than dry ink on rough paper. See [Kasure (dry brush)](../../techniques/strand-groups.md#kasure-dry-brush).

**Next test** — Vary where the gaps open from leaf to leaf while holding each silhouette fixed.
