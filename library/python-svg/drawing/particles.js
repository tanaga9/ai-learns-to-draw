// Deterministic SVG marks. Every point consumes the same random draws, even
// outside a mask. Increasing the count preserves the existing sequence.
const Particles = (() => {
  // English, Japanese, min, max, default, step, unit, compact maximum
  const controls = {
    strength: ["Opacity", "不透明度", 0, 100, 0, 1, "%"],
    count: ["Count", "粒の数", 0, 12000, 480, 1, "", 1500],
    spread: ["Spread", "分散", 0, 512, 20, 0.5, " px", 80],
    radius: ["Radius", "半径", 0.1, 24, 1, 0.1, " px", 4],
    blur: ["Blur", "ぼかし", 0, 24, 0.5, 0.05, " px", 4],
  };

  function* points(frame, { seed, anchors }, { count, radius, spread }) {
    if (!Array.isArray(frame) || frame.length !== 4 || !frame.every(Number.isFinite) ||
        frame[2] <= 0 || frame[3] <= 0 || !Number.isInteger(seed) || seed < 0 || seed >= 2 ** 32 ||
        !Number.isInteger(count) || count < 0 || count > controls.count[3] ||
        !Number.isFinite(radius) || radius <= 0 || !Number.isFinite(spread) || spread < 0)
      throw Error("Invalid particle geometry");
    if (anchors != null && (!Array.isArray(anchors) || !anchors.length ||
        anchors.some((p) => !Array.isArray(p) || p.length !== 2 || !p.every(Number.isFinite))))
      throw Error("Invalid particle anchors");
    const [x, y, width, height] = frame;
    function random() {
      seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
      return seed / 4294967296;
    }
    // Automatic centres are fixed even when the number of marks changes.
    const centers = anchors ?? Array.from({ length: 64 }, () =>
      [x + random() * width, y + random() * height]);
    for (let i = 0; i < count; i++) {
      const [cx, cy] = centers[Math.floor(random() * centers.length)];
      const angle = random() * 2 * Math.PI;
      const offset = spread * Math.sqrt(-2 * Math.log(1 - random()));
      yield {
        x: cx + offset * Math.cos(angle), y: cy + offset * Math.sin(angle),
        radius: radius * (0.5 + random()), alpha: 0.35 + 0.65 * random(),
      };
    }
  }

  function render(frame, layer, settings, id) {
    const v = {};
    for (const [key, [, , min, max, fallback]] of Object.entries(controls)) {
      const n = settings[key] ?? fallback;
      if (!Number.isFinite(n) || n < min || n > max) throw Error("Invalid particle " + key);
      v[key] = n;
    }
    if (typeof layer.color !== "string" || !/^#[a-f0-9]{6}$/i.test(layer.color) ||
        typeof id !== "string" || !/^[a-z][\w.-]*$/i.test(id))
      throw Error("Invalid particle layer");
    if (!v.strength || !v.count) return "";
    const [x, y, w, h] = frame;
    const fmt = (n) => Math.round(n * 1000) / 1000;
    let svg = "";
    if (v.blur) {
      svg += `<defs><filter id="${id}-blur" filterUnits="userSpaceOnUse" x="${x}" y="${y}" width="${w}" height="${h}"><feGaussianBlur stdDeviation="${v.blur}"/></filter></defs>`;
    }
    svg += `<g id="${id}" fill="${layer.color}" stroke="none" fill-opacity="1" opacity="${v.strength / 100}"`;
    svg += v.blur ? ` filter="url(#${id}-blur)">` : ">";
    for (const p of points(frame, layer, v)) {
      svg += `<circle cx="${fmt(p.x)}" cy="${fmt(p.y)}" r="${fmt(p.radius)}" opacity="${fmt(p.alpha)}"/>`;
    }
    return svg + "</g>";
  }
  return { controls, points, render };
})();
if (typeof module !== "undefined") module.exports = Particles;
