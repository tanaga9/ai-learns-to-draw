const neutral = {
  ev: 0,
  shadow: 0,
  bounce: 0,
  p0: 0,
  p1: 0,
  r0: 78,
  r1: 67,
  x0: 12,
  y0: 34,
  x1: 88,
  y1: 65,
  c0: "#558eff",
  c1: "#ff639f",
};
const initial = () => ({ weights: [1 / 3, 1 / 3, 1 / 3], ...neutral });
const clamp = (v, low, high) => Math.max(low, Math.min(high, v));
const linear = Float32Array.from({ length: 256 }, (_, i) =>
  i <= 10 ? i / 3294.6 : ((i / 255 + 0.055) / 1.055) ** 2.4,
);
const srgb = Uint8ClampedArray.from(
  { length: 65536 },
  (_, i) => 255 * (i <= 205 ? (12.92 * i) / 65535 : 1.055 * (i / 65535) ** (1 / 2.4) - 0.055),
);
function renderPixels(buf, s) {
  const hasMask = buf.arrays.length === 6;
  const { w, h, arrays, out, mask, rim, cover } = buf,
    [a, b, c, ma, mb, mc] = arrays,
    d = out.data;
  const [wa, wb, wc] = s.weights,
    eq = wa === wb && wb === wc;
  const gain = 2 ** s.ev,
    shadows = hasMask ? s.shadow * 0.01 : 0,
    bounce = hasMask ? s.bounce * 0.01 : 0;
  const lit = !!(s.p0 || s.p1 || shadows || bounce);
  if (hasMask && lit && buf.weights !== s.weights.join()) {
    for (let j = 0, k = 0; j < mask.length; j++, k += 4) {
      cover[j] = Math.round(ma[k] * wa + mb[k] * wb + mc[k] * wc);
      mask[j] = Math.round(ma[k + 1] * wa + mb[k + 1] * wb + mc[k + 1] * wc);
      rim[j] = Math.round(ma[k + 2] * wa + mb[k + 2] * wb + mc[k + 2] * wc);
    }
    buf.weights = s.weights.join();
  }
  const lights = [0, 1].map((i) => {
    const u = s["x" + i] / 100,
      v = s["y" + i] / 100,
      scale = 1 / (w * s["r" + i] * 0.01) ** 2;
    return {
      x: Float32Array.from({ length: w }, (_, j) => (j - u * w) ** 2 * scale),
      y: Float32Array.from({ length: h }, (_, j) => (j - v * h) ** 2 * scale),
      rgb: s["c" + i]
        .slice(1)
        .match(/../g)
        .map((k) => linear[parseInt(k, 16)]),
      power: s["p" + i] / 100,
      dx: Math.round((u - 0.5) * 0.087 * w),
      dy: Math.round((v - 0.5) * 0.087 * w),
    };
  });
  const [L, R] = lights;
  for (let y = 0, k = 0, j = 0; y < h; y++) {
    const offsetL = clamp(y + L.dy, 0, h - 1) * w,
      offsetR = clamp(y + R.dy, 0, h - 1) * w;
    for (let x = 0; x < w; x++, k += 4, j++) {
      let blue = 0,
        pink = 0,
        edge = 0,
        shade = 1;
      if (lit) {
        blue = L.power / (1 + 2.6 * (L.x[x] + L.y[y])) ** 2;
        pink = R.power / (1 + 2.6 * (R.x[x] + R.y[y])) ** 2;
        if (hasMask) {
          if (shadows) {
            const m0 = mask[offsetL + clamp(x + L.dx, 0, w - 1)],
              m1 = mask[offsetR + clamp(x + R.dx, 0, w - 1)];
            shade -=
              (shadows *
                (1 - cover[j] / 255) *
                (0.4 * mask[j] +
                  (0.6 * (m0 * (blue + 0.025) + m1 * (pink + 0.025))) / (blue + pink + 0.05))) /
              255;
          }
          edge = (bounce * rim[j]) / 255;
        }
      }
      for (let f = 0; f < 3; f++) {
        const p = k + f;
        const avg = eq
          ? Math.floor((a[p] + b[p] + c[p] + 1) / 3)
          : Math.round(a[p] * wa + b[p] * wb + c[p] * wc + 1e-10);
        if (!lit && gain === 1) {
          d[p] = avg;
          continue;
        }
        const base = linear[avg],
          light = L.rgb[f] * blue + R.rgb[f] * pink;
        // Keep dark linework while letting a reflected light catch the silhouette.
        const reflect = 0.012 + base * 0.89 + Math.sqrt(base) * 0.1;
        const value = base * gain * shade + light * reflect * shade + edge * (0.025 + light * 2.55);
        d[p] = srgb[Math.min(65535, Math.round(value * 65535))];
      }
      d[k + 3] = 255;
    }
  }
  return out;
}

function validateSettings(s) {
  if (!Array.isArray(s.weights) || s.weights.length !== 3 ||
      s.weights.some(x => !Number.isFinite(x) || x < 0 || x > 1) ||
      Math.abs(s.weights.reduce((a, b) => a + b, 0) - 1) > 1e-9) {
    throw Error("Invalid blend weights");
  }
  for (const k of Object.keys(neutral)) {
    if (k[0] === "c") {
      if (typeof s[k] !== "string" || !/^#[0-9a-f]{6}$/i.test(s[k])) throw Error("Invalid light colour");
      continue;
    }
    const [lo, hi] = {ev: [-4, 2], p: [0, 150], r: [12, 160]}[k === "ev" ? k : k[0]] || [0, 100];
    if (!Number.isFinite(s[k]) || s[k] < lo || s[k] > hi) throw Error("Invalid setting " + k);
  }
  return Object.fromEntries(Object.keys(initial()).map(k => [k, s[k]]));
}

if (typeof module !== "undefined") module.exports = {renderPixels, validateSettings, initial};
