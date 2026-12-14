// Canvas 2D brushes. Supply enqueue to record closures instead of painting immediately.
function createBrushes(ctx, { seed = 1, segments = 48, enqueue = draw => draw() } = {}) {
  if (!Number.isSafeInteger(segments) || segments < 2) {
    throw new RangeError('segments must be an integer of at least 2');
  }

  function checkStroke(curve, width, opacity) {
    if (!curve || curve.length !== 8 || !Array.from(curve).every(Number.isFinite)) {
      throw new TypeError('A cubic needs eight finite coordinates');
    }
    if (!Number.isFinite(width) || width <= 0) throw new RangeError('Width must be positive');
    if (!Number.isFinite(opacity)) throw new TypeError('Opacity must be finite');
  }

  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 4294967296;
  }

  function paint(opacity, mode, mask, draw) {
    enqueue(() => {
      ctx.save();
      try {
        if (mask) ctx.clip(typeof mask === 'string' ? new Path2D(mask) : mask);
        ctx.globalCompositeOperation = mode;
        ctx.globalAlpha = Math.min(1, Math.max(0, opacity));
        draw();
      } finally {
        ctx.restore();
      }
    });
  }

  function air(x, y, rx, ry, color, opacity, angle = 0, mode = 'source-over', mask) {
    if (![x, y, rx, ry, angle, opacity].every(Number.isFinite)) {
      throw new TypeError('Airbrush geometry and opacity must be finite');
    }
    if (rx <= 0 || ry <= 0) throw new RangeError('Airbrush radii must be positive');
    if (!/^#[a-f0-9]{6}$/i.test(color)) throw new Error('Use a six-digit hex color');
    paint(opacity, mode, mask, () => {
      ctx.translate(x, y);
      ctx.rotate(angle);
      ctx.scale(rx, ry);
      const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, color);
      g.addColorStop(0.5, color + '70');
      g.addColorStop(1, color + '00');
      ctx.fillStyle = g;
      ctx.fillRect(-1, -1, 2, 2);
    });
  }

  // Offset both sides of a cubic along its normal. Width tapers to zero at both ends.
  function pen(curve, color, width, opacity, mode = 'source-over', mask) {
    checkStroke(curve, width, opacity);
    const [x, y, a, b, d, e, u, v] = curve;
    const left = [], right = [];
    for (let i = 0; i <= segments; i++) {
      const t = i / segments, s = 1 - t;
      const px = s*s*s*x + 3*s*s*t*a + 3*s*t*t*d + t*t*t*u;
      const py = s*s*s*y + 3*s*s*t*b + 3*s*t*t*e + t*t*t*v;
      const dx = s*s*(a-x) + 2*s*t*(d-a) + t*t*(u-d);
      const dy = s*s*(b-y) + 2*s*t*(e-b) + t*t*(v-e);
      const radius = width * 0.5 * Math.sin(t * Math.PI)**0.68 * (1.23 - 0.48*t);
      const k = radius / (Math.hypot(dx, dy) || 1);
      left.push([px - dy*k, py + dx*k]);
      right.push([px + dy*k, py - dx*k]);
    }
    const path = new Path2D();
    for (const point of left.concat(right.reverse())) path.lineTo(...point);
    path.closePath();
    paint(opacity, mode, mask, () => {
      ctx.fillStyle = color;
      ctx.fill(path);
    });
  }

  function tuft(curve, spread, count, color, width, opacity, mask) {
    checkStroke(curve, width, opacity);
    if (!Number.isSafeInteger(count) || count < 0) throw new RangeError('Count must be a non-negative integer');
    if (!Number.isFinite(spread) || spread < 0) throw new RangeError('Spread must be finite and non-negative');
    for (let j = 0; j < count; j++) {
      const offset = (random() - 0.5) * spread;
      const strand = Array.from(curve, (v, i) => v +
        offset * (i % 2 ? 0.48 : 1) * Math.sin(i * 0.38 + 0.2) +
        (random() - 0.5) * spread * 0.11);
      pen(strand, color, width * (0.3 + random()), opacity * (0.38 + random() * 0.62),
          'source-over', mask);
    }
  }
  return { air, pen, tuft, random };
}
