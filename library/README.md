# Canvas brushes

Load [brushes.js](brushes.js) as a classic script in a browser. See [Reeds](../studies/001-reeds/index.html) for a complete local example.

```js
const ctx = document.querySelector('canvas').getContext('2d');
const { pen, air, tuft } = createBrushes(ctx, { seed: 42 });
const arc = [20, 105, 55, 40, 140, 20, 200, 55];
air(105, 60, 100, 44, '#f5b164', 0.4);
pen(arc, '#35242c', 12, 1);
tuft(arc, 30, 12, '#86412d', 2, 0.7);
```

- **pen** takes a cubic curve (start, two controls, end), color, width and opacity. Its tapered profile is synthetic. The brush samples 48 intervals by default. For large curves, try `createBrushes(ctx, { segments: 96 })`. The minimum is two intervals.
- **air** takes a centre, two radii, a six-digit hex color, opacity and an optional angle in radians.
- **tuft** takes a cubic, spread, count, color, width and opacity. Each strand uses a seeded offset.
- **pen** and **air** accept an optional composite mode followed by a clip mask. **tuft** takes the mask directly after opacity. Use a path string or Path2D.

Supply eight finite coordinates per cubic, positive widths and radii, and a non-negative spread and integer strand count. Opacity is clamped to [0, 1]. For independently adjustable groups, create a brush instance with a separate seed for each group. Recreate the instances at the start of each redraw.

To defer drawing, pass `enqueue: fn => queue.push(fn)` in the options. Replay the closures in order on a cleared canvas with the same transform. Keep the source for long-term storage. Closures live only in the current page.
