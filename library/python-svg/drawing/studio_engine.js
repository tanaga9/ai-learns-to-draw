"use strict";
// [English, Japanese, min, max, default, step, suffix]
const effects = {
  exposure: ["Exposure", "露出", -2, 2, 0, 0.05, " EV"],
  contrast: ["Contrast", "コントラスト", -80, 80, 0, 1, "%"],
  saturation: ["Saturation", "彩度", -100, 100, 0, 1, "%"],
  warmth: ["Temperature", "色温度", -100, 100, 0, 1, ""],
  red: ["Red", "赤", -50, 50, 0, 1, "%"],
  green: ["Green", "緑", -50, 50, 0, 1, "%"],
  blue: ["Blue", "青", -50, 50, 0, 1, "%"],
  shadows: ["Shadows", "暗部", -24, 24, 0, 1, ""],
  mids: ["Midtones", "中間調", -24, 24, 0, 1, ""],
  lights: ["Highlights", "明部", -24, 24, 0, 1, ""],
  glow: ["Glow", "グロー", 0, 100, 0, 1, "%"],
  vignette: ["Vignette", "周辺減光", 0, 100, 0, 1, "%"],
  sharp: ["Sharpen", "シャープ", 0, 100, 0, 1, "%"],
  grain: ["Film grain", "フィルム粒子", 0, 100, 0, 1, "%"],
};
const entries = Object.entries;
// Compact endpoints are for interaction only. Replay always uses the full domain.
const wideLimits = {
  exposure: [-5, 5], contrast: [-100, 200], saturation: [-100, 400],
  warmth: [-200, 200], red: [-100, 200], green: [-100, 200], blue: [-100, 200],
  glow: [0, 160], sharp: [0, 300], grain: [0, 200],
};
function bounds(key, spec) {
  return wideLimits[key] ?? [spec[2], spec[3]];
}
const blankEdit = () => ({ settings: {}, disabled: [], shapes: [], invert: false });
function initial(d) {
  return {
    values: Object.fromEntries(entries(d.controls).map(([k, v]) => [k, v.initial])),
    edits: {},
    pins: [],
  };
}
function degenerate({ tool, points: [p, q] }) {
  if (tool === "brush") return false;
  return tool === "ellipse" ? p[0] === q[0] || p[1] === q[1] : p[0] === q[0] && p[1] === q[1];
}
function checkSession(d, session) {
  function assert(test) {
    if (!test) throw Error("Invalid finish settings");
  }
  const list = (arr, n) => assert(Array.isArray(arr) && arr.length <= n);
  const bounded = (x, min, max) => Number.isFinite(x) && min <= x && x <= max;
  const record = (obj) => obj && typeof obj === "object" && !Array.isArray(obj);
  const keys = (obj, names) => {
    const expected = names.split(" ");
    assert(
      record(obj) &&
        Object.keys(obj).length === expected.length &&
        expected.every((k) => Object.hasOwn(obj, k))
    );
  };
  const label = (s) => assert(typeof s === "string" && s.trim() && s.length <= 200);
  const [x, y, w, h] = d.frame;
  let budget = 250000;
  function point(p) {
    list(p, 2);
    assert(bounded(p[0], x, x + w) && bounded(p[1], y, y + h) && --budget >= 0);
  }
  function state(s) {
    keys(s, "edits pins values");
    assert(record(s.values) && Object.keys(s.values).length === Object.keys(d.controls).length);
    for (const [k, spec] of entries(d.controls))
      assert(Object.hasOwn(s.values, k) && spec.choices.includes(s.values[k]));
    list(s.pins, 100);
    for (const p of s.pins) {
      keys(p, "at text");
      point(p.at);
      label(p.text);
    }
    assert(record(s.edits));
    for (const [k, e] of entries(s.edits)) {
      assert(/^(0|[1-9]\d*)$/.test(k) && +k < d.scopes.length);
      keys(e, "disabled invert settings shapes");
      assert(typeof e.invert === "boolean" && record(e.settings));
      const particles = d.scopes[k].kind === "particles";
      const specs = particles ? Particles.controls : effects;
      list(e.disabled, particles ? 1 : Object.keys(specs).length);
      for (const key of e.disabled)
        assert(typeof key === "string" && (particles ? key === "strength" : Object.hasOwn(specs, key)));
      for (const [key, v] of entries(e.settings)) {
        assert(Object.hasOwn(specs, key) && d.scopes[k].kind !== "layer");
        const [lo, hi] = bounds(key, specs[key]), step = specs[key][5];
        assert(bounded(v, lo, hi) && Math.abs(v / step - Math.round(v / step)) < 1e-7);
      }
      list(e.shapes, 500);
      for (const a of e.shapes) {
        keys(a, "alpha feather op points size tool");
        assert(["brush", "ellipse", "gradient"].includes(a.tool) && ["add", "subtract"].includes(a.op));
        assert(
          bounded(a.size, 0.01, 2 * Math.max(w, h)) && bounded(a.alpha, 0, 1) && bounded(a.feather, 0, 1)
        );
        list(a.points, 12000);
        assert(a.tool === "brush" ? a.points.length > 0 : a.points.length === 2);
        a.points.forEach(point);
        assert(!degenerate(a));
      }
    }
  }
  keys(session, "current revision snapshots");
  if (session.revision !== d.revision) throw Error("Different master or revision");
  state(session.current);
  list(session.snapshots, 32);
  for (const snap of session.snapshots) {
    keys(snap, "name state");
    label(snap.name);
    state(snap.state);
  }
}

function master(d, s, comparison) {
  const indexes = Object.fromEntries(
    entries(d.controls).map(([k, v]) => [k, v.choices.indexOf(s.values[k])])
  );
  const result = [d.chunks[0]];
  d.bindings.forEach(([k, table], i) => {
    result.push(
      k === null ? (table[0] === comparison ? "inline" : "none") : table[indexes[k]],
      d.chunks[i + 1]
    );
  });
  return result.join("");
}

const round = (x) => Math.round(x * 10000) / 10000;
function strokePath(a) {
  const poly = ink.getStroke(a.points, { size: a.size, thinning: 0, simulatePressure: false, last: true });
  return "M" + poly.map((p) => p.map(round).join(",")).join("L") + "Z";
}

// White reveals the effect. A first subtraction carves into a full mask.
function makeMask(ctx, k, e, scope) {
  const { defs, box, rect } = ctx,
    id = "fs-m" + k;
  function mask(name, body) {
    defs.push(
      `<mask id="${name}" maskUnits="userSpaceOnUse" ${box} stroke="none" fill-opacity="1" fill-rule="nonzero">${body}</mask>`
    );
    return `mask="url(#${name})"`;
  }
  let region = "";
  if (scope.kind === "region" || (scope.kind === "particles" && scope.ids.length)) {
    region = mask(
      id + "r",
      scope.ids
        .map((key, i) => {
          if (!key.startsWith("!")) return rect("white", `mask="url(#${key})"`);
          return rect(
            "white",
            mask(id + "n" + i, rect("white") + rect("black", `mask="url(#${key.slice(1)})"`))
          );
        })
        .join("")
    );
  }
  const color = (add) => (add !== e.invert ? "white" : "black");
  let body = rect(color(!e.shapes.length || e.shapes[0].op === "subtract"));
  e.shapes.forEach((a, i) => {
    const uid = id + "s" + i,
      paint = color(a.op === "add"),
      [[x, y], end] = a.points;
    let attr = `fill="${paint}" opacity="${a.alpha}"`;
    if (a.feather && a.tool !== "gradient") {
      const r = a.tool === "brush" ? a.size / 2 : Math.min(Math.abs(x - end[0]), Math.abs(y - end[1]));
      defs.push(
        `<filter id="${uid}" filterUnits="userSpaceOnUse" ${box}><feGaussianBlur stdDeviation="${r * a.feather * 0.5}"/></filter>`
      );
      attr += ` filter="url(#${uid})"`;
    }
    if (a.tool === "brush") body += `<path d="${strokePath(a)}" ${attr}/>`;
    if (a.tool === "ellipse")
      body += `<ellipse cx="${x}" cy="${y}" rx="${Math.abs(x - end[0])}" ry="${Math.abs(y - end[1])}" ${attr}/>`;
    if (a.tool === "gradient") {
      defs.push(
        `<linearGradient id="${uid}" gradientUnits="userSpaceOnUse" x1="${x}" y1="${y}" x2="${end[0]}" y2="${end[1]}"><stop stop-color="${paint}"/><stop offset="1" stop-color="${paint}" stop-opacity="0"/></linearGradient>`
      );
      body += rect(`url(#${uid})`, `opacity="${a.alpha}"`);
    }
  });
  return mask(id, `<g ${region}>${body}</g>`);
}

function treatment(ctx, k, e, base) {
  const { defs, box, rect, scale } = ctx;
  const v = Object.fromEntries(
    Object.keys(effects).map((key) => [key, e.disabled.includes(key) ? 0 : e.settings[key] || 0])
  );
  if (!Object.values(v).some(Boolean)) return null;
  const id = "fs-f" + k;
  const ops = [],
    rgb = (fn) =>
      `<feComponentTransfer>${["R", "G", "B"].map((c, i) => `<feFunc${c} ${fn(i)}/>`).join("")}</feComponentTransfer>`;
  const contrast = 1 + v.contrast / 100,
    gain = contrast * 2 ** v.exposure;
  if (v.exposure || v.contrast || v.warmth || v.red || v.green || v.blue) {
    const channels = [v.red + v.warmth * 0.25, v.green, v.blue - v.warmth * 0.25];
    ops.push(
      rgb(
        (i) => `type="linear" slope="${gain * (1 + channels[i] / 100)}" intercept="${(1 - contrast) / 2}"`
      )
    );
  }
  if (v.saturation) ops.push(`<feColorMatrix type="saturate" values="${1 + v.saturation / 100}"/>`);
  if (v.shadows || v.mids || v.lights)
    ops.push(
      rgb(
        () =>
          `type="table" tableValues="0 ${0.25 + v.shadows / 100} ${0.5 + v.mids / 100} ${0.75 + v.lights / 100} 1"`
      )
    );
  if (v.sharp) {
    const amount = v.sharp / 100;
    ops.push(
      `<feConvolveMatrix order="3" preserveAlpha="true" kernelMatrix="0 -${amount} 0 -${amount} ${1 + 4 * amount} -${amount} 0 -${amount} 0"/>`
    );
  }
  if (v.glow || v.grain) ops.push('<feOffset result="tone"/>');
  if (v.glow)
    ops.push(
      `<feGaussianBlur stdDeviation="${scale * 0.009}"/><feComponentTransfer><feFuncA type="linear" slope="${v.glow * 0.006}"/></feComponentTransfer><feBlend mode="screen" in2="tone" result="lit"/>`
    );
  if (v.grain)
    ops.push(
      `<feTurbulence type="fractalNoise" baseFrequency=".68" numOctaves="2" seed="17"/><feColorMatrix values="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 0 0 0 0 ${v.grain * 0.004}"/><feComposite operator="atop" in2="${v.glow ? "lit" : "tone"}"/>`
    );
  if (ops.length)
    defs.push(
      `<filter id="${id}" filterUnits="userSpaceOnUse" ${box} color-interpolation-filters="sRGB">${ops.join("")}</filter>`
    );
  let out = `<g ${ops.length ? `filter="url(#${id})"` : ""}>${base}</g>`;
  if (v.vignette) {
    defs.push(
      `<radialGradient id="${id}v" r="71%"><stop offset=".28" stop-opacity="0"/><stop offset="1" stop-opacity="${v.vignette * 0.009}"/></radialGradient>`
    );
    out += rect(`url(#${id}v)`);
  }
  return out;
}

// Mask paint groups first, then compose independent regional treatments over the
// same base in declaration order. The whole-image pass is last.
function compile(d, s, { overlay = -1, comparison = null } = {}) {
  let xml = master(d, s, comparison);
  if (comparison) return xml;
  const [x, y, w, h] = d.frame,
    defs = [],
    box = `x="${x}" y="${y}" width="${w}" height="${h}"`;
  const rect = (fill, attrs = "") => `<rect ${box} stroke="none" fill-opacity="1" fill="${fill}" ${attrs}/>`;
  const layerMasks = new Map();
  const ctx = { defs, box, rect, scale: Math.min(w, h) };
  const use = '<use xlink:href="#fs-base"/>';
  let base = use,
    regions = "",
    particles = "",
    tint = "";
  for (const [k, scope] of d.scopes.entries()) {
    if (!s.edits[k] && overlay !== k) continue;
    const e = s.edits[k] || blankEdit(),
      masked = e.invert || e.shapes.length || scope.kind === "region" ||
        (scope.kind === "particles" && scope.ids.length);
    const mask = masked ? makeMask(ctx, k, e, scope) : "";
    if (overlay === k) tint = rect("#19e6ce", `${mask} opacity=".39"`);
    if (scope.kind === "layer") {
      if (mask) for (const key of scope.ids) layerMasks.set(key, mask);
    } else if (scope.kind === "particles") {
      if (!e.disabled.includes("strength")) {
        const marks = Particles.render(d.frame, scope, e.settings, "fs-p" + k);
        if (marks) particles += `<g ${mask}>${marks}</g>`;
      }
    } else if (k !== 0) {
      const adjusted = treatment(ctx, k, e, use);
      if (adjusted) regions += `<g ${mask}>${adjusted}</g>`;
    }
  }
  if (layerMasks.size) {
    // minidom serializes attributes with double quotes and escapes angle brackets.
    // Ignore examples of group tags in comments, processing instructions and CDATA.
    xml = xml.replace(/<!--[\s\S]*?-->|<!\[CDATA\[[\s\S]*?\]\]>|<\?[\s\S]*?\?>|<g\s[^>]*>/g, (tag) => {
      if (!tag.startsWith("<g ")) return tag;
      const key = tag.match(/ id="([^"]+)"/)?.[1];
      const mask = layerMasks.get(key);
      if (!mask) return tag;
      layerMasks.delete(key);
      return tag.replace(` id="${key}"`, ` id="${key}" ${mask}`);
    });
    if (layerMasks.size) throw Error("Missing paint group");
  }
  base += regions;
  if (particles) {
    // A masked global adjustment uses the assembled base twice. Define each mark once.
    defs.push(`<g id="fs-particles">${particles}</g>`);
    base += '<use xlink:href="#fs-particles"/>';
  }
  const global = s.edits[0];
  if (global) {
    const adjusted = treatment(ctx, 0, global, base);
    if (adjusted)
      base =
        global.invert || global.shapes.length ? base + `<g mask="url(#fs-m0)">${adjusted}</g>` : adjusted;
  }
  if (!defs.length && !tint) return xml;
  const i = xml.indexOf(">") + 1;
  let root = xml.slice(0, i);
  if (!root.includes("xmlns:xlink="))
    root = root.slice(0, -1) + ' xmlns:xlink="http://www.w3.org/1999/xlink">';
  return (
    root +
    '<defs><g id="fs-base">' +
    xml.slice(i, -6) +
    "</g>" +
    defs.join("") +
    "</defs>" +
    base +
    tint +
    "</svg>"
  );
}
