const $ = (id) => document.getElementById(id),
  d = JSON.parse($("data").textContent);
const t = (en, ja) => (d.language === "ja" ? ja : en),
  clone = structuredClone;
const [X, Y, W, H] = d.frame,
  stage = $("stage"),
  body = $("body"),
  limit = (n, a, b) => Math.max(a, Math.min(b, n));
const original = initial(d),
  undo = [],
  redo = [];
let session = JSON.parse($("start").textContent) ?? { revision: d.revision, current: clone(original), snapshots: [] },
  pending = null;
checkSession(d, session);
let tab = 0,
  scope = 0,
  reference = "base",
  view = 1,
  holding = false,
  reveal = false,
  selected = -1;
let tool = "brush",
  op = "add",
  size = Math.max(1, Math.round(Math.min(W, H) / 15)),
  feather = 0.4,
  alpha = 1;
let scale = 1,
  left = 0,
  topY = 0,
  ratio = 0.5,
  drag = null,
  timer,
  frame = 0,
  refreshA = true;
const current = () => session.current,
  scopeInfo = () => d.scopes[scope];
const edit = () => (current().edits[scope] ??= blankEdit());
const read = () => current().edits[scope] || blankEdit();
// View state is deliberately independent of the exported artwork and its undo stack.
const names = [t("Adjust", "調整"), t("Mask & pins", "マスク・ピン"), t("Versions", "保存案")];
const tools = {
  brush: t("Brush", "ブラシ"),
  erase: t("Eraser", "消しゴム"),
  ellipse: t("Ellipse", "楕円"),
  gradient: t("Gradient", "グラデーション"),
  pin: t("Pin", "ピン"),
  move: t("Move", "移動"),
};
const button = (el, label, fn, active = false) => {
  const b = document.createElement("button");
  b.textContent = label;
  b.onclick = fn;
  b.classList.toggle("active", active);
  el.append(b);
  return b;
};
function add(parent, tag, text = "", cls = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  el.className = cls;
  parent.append(el);
  return el;
}
function message(text) {
  clearTimeout(timer);
  $("toast").textContent = text;
  $("toast").hidden = false;
  timer = setTimeout(() => ($("toast").hidden = true), 3000);
}
function historyUI() {
  $("undo").disabled = !undo.length;
  $("redo").disabled = !redo.length;
}
function begin() {
  if (!pending) pending = clone(session);
}
function commit() {
  if (!pending) return true;
  const old = pending;
  pending = null;
  try {
    checkSession(d, session);
  } catch (err) {
    session = old;
    all();
    message(t("Limit reached or invalid setting", "設定が無効か保存上限に達しました"));
    return false;
  }
  if (JSON.stringify(old) !== JSON.stringify(session)) {
    undo.push(old);
    if (undo.length > 50) undo.shift();
    redo.length = 0;
    historyUI();
  }
  return true;
}
function change(fn, full = false) {
  begin();
  fn();
  if (commit()) full ? all() : sidebar();
  paint();
}
function step(from, to) {
  if (drag || !from.length) return;
  to.push(session);
  session = from.pop();
  all();
}
function chooseView(i) {
  view = i;
  [...$("views").children].forEach((b, j) => b.classList.toggle("active", i === j));
  place();
}
function showB() {
  holding = false;
  if (view === 0) chooseView(1);
}
function all() {
  selected = -1;
  refreshA = true;
  const el = $("reference");
  el.replaceChildren();
  el.add(new Option(t("A · Original", "A · 元画像"), "base"));
  Object.keys(d.comparisons).forEach((v, i) => el.add(new Option("A · " + v, "c" + i)));
  session.snapshots.forEach((v, i) => el.add(new Option("A · " + v.name, "s" + i)));
  el.value = reference;
  if (!el.value) el.value = reference = "base";
  historyUI();
  sidebar();
  paint();
}
function place() {
  const w = W * scale,
    h = H * scale;
  Object.assign($("canvas").style, {
    left: left + "px",
    top: topY + "px",
    width: w + "px",
    height: h + "px",
  });
  const mode = holding ? 0 : view;
  const divider = limit(left + w * ratio, Math.max(0, left) + 4, Math.min(stage.clientWidth, left + w) - 4);
  $("a").hidden = mode === 1;
  $("a").style.clipPath = mode === 2 ? `inset(0 ${((left + w - divider) / w) * 100}% 0 0)` : "none";
  $("guide").style.display = mode === 1 ? "" : "none";
  $("split").hidden = mode !== 2;
  Object.assign($("split").style, {
    left: divider + "px",
    top: Math.max(topY, 0) + "px",
    height: Math.max(0, Math.min(stage.clientHeight, topY + h) - Math.max(0, topY)) + "px",
  });
  $("zoom").textContent = Math.round(scale * 100) + "%";
  handles();
}
function fit([x, y, w, h] = d.frame, actual = false) {
  scale = actual ? 1 : Math.min((stage.clientWidth - 20) / w, (stage.clientHeight - 8) / h);
  left = stage.clientWidth / 2 - (x - X + w / 2) * scale;
  topY = stage.clientHeight / 2 - (y - Y + h / 2) * scale;
  ratio = 0.5;
  place();
}
function zoom(factor, x = stage.clientWidth / 2, y = stage.clientHeight / 2) {
  const next = limit(
    scale * factor,
    Math.min(stage.clientWidth / W, stage.clientHeight / H) * 0.25,
    Math.max(12, (stage.clientWidth / W) * 6)
  );
  left = x - ((x - left) * next) / scale;
  topY = y - ((y - topY) * next) / scale;
  scale = next;
  place();
}
const svgBlob = (xml) => new Blob([xml], { type: "image/svg+xml;charset=utf-8" });
// Both panes share canvas coordinates. Tint, pins and handles are display-only.
function preview(img, xml) {
  const prev = img.src;
  img.src = URL.createObjectURL(svgBlob(xml));
  if (prev.startsWith("blob:")) URL.revokeObjectURL(prev);
}
function paint() {
  if (frame) return;
  frame = requestAnimationFrame(() => {
    frame = 0;
    if (refreshA) {
      const a = reference[0] === "s" ? session.snapshots[+reference.slice(1)].state : original;
      const comparison = reference[0] === "c" ? Object.values(d.comparisons)[+reference.slice(1)] : null;
      preview($("a"), compile(d, a, { comparison }));
      refreshA = false;
    }
    preview($("b"), compile(d, current(), { overlay: tab === 1 && reveal ? scope : -1 }));
    place();
  });
}

// One undo entry per continuous drag. Artwork controls use indexes into sampled tables.
function field(
  parent,
  label,
  lo,
  hi,
  step,
  value,
  unit,
  update,
  reset,
  enabled = null,
  toggle = null,
  format = (n) => n + unit,
  compact = null
) {
  const row = add(parent, "div", "", "field"),
    caption = add(row, "div", "", "row"),
    name = add(caption, "label");
  if (enabled !== null) {
    const check = add(name, "input");
    check.type = "checkbox";
    check.checked = enabled;
    check.onchange = () => toggle(check.checked);
    check.setAttribute("aria-label", label + " on/off");
  }
  add(name, "span", label);
  const out = add(caption, "output"),
    input = add(row, "input");
  Object.assign(input, { type: "range", min: lo, max: hi, step, value, disabled: enabled === false });
  input.setAttribute("aria-label", label);
  const display = () => {
    const min = +input.min, max = +input.max;
    out.textContent = format(+input.value);
    input.setAttribute("aria-valuetext", out.textContent);
    input.style.setProperty("--fill", (100 * (input.value - min)) / (max - min) + "%");
    row.classList.toggle("limit", +input.value === min || +input.value === max);
  };
  if (compact && (compact[0] !== lo || compact[1] !== hi)) {
    const [low, high, control] = compact;
    const key = scope + ":" + control;
    const wide = wideRanges.has(key) || value < low || value > high;
    if (!wide) {
      input.min = low;
      input.max = high;
    }
    const btn = button(caption, wide ? t("Narrow", "標準幅") : t("Widen", "範囲拡張"), () => {
      if (wide && (+input.value < low || +input.value > high)) {
        message(t("Return to the compact range first", "標準範囲内の値に戻してから縮小してください"));
        return;
      }
      wide ? wideRanges.delete(key) : wideRanges.add(key);
      sidebar();
    });
    btn.className = "range-mode";
    btn.title = [lo, hi].map(format).join(" … ");
    btn.setAttribute("aria-label", label + " · " + btn.textContent);
  }
  input.oninput = () => {
    showB();
    begin();
    update(+input.value);
    display();
    paint();
  };
  input.onchange = () => commit();
  out.title = t("Double-click to reset", "ダブルクリックで初期値");
  out.ondblclick = (event) => {
    event.preventDefault();
    change(() => update(reset));
  };
  display();
  return input;
}
const expanded = new Set(["custom", "color", "texture", "particles"]);
const wideRanges = new Set();
function group(id, title) {
  const g = add(body, "details");
  g.open = expanded.has(id);
  add(g, "summary", title);
  g.ontoggle = () => (g.open ? expanded.add(id) : expanded.delete(id));
  return g;
}
const curveKeys = ["shadows", "mids", "lights"];
function graph(g) {
  const c = add(g, "canvas");
  c.width = 600;
  c.height = 188;
  c.id = "curve";
  function draw() {
    const ctx = c.getContext("2d");
    ctx.clearRect(0, 0, 600, 188);
    ctx.strokeStyle = "#3d424d";
    ctx.lineWidth = 2;
    ctx.beginPath();
    for (const i of [1, 2, 3]) {
      ctx.moveTo(i * 150, 0);
      ctx.lineTo(i * 150, 188);
      ctx.moveTo(0, i * 47);
      ctx.lineTo(600, i * 47);
    }
    ctx.moveTo(0, 188);
    ctx.lineTo(600, 0);
    ctx.stroke();
    ctx.strokeStyle = ctx.fillStyle = "#8ee3ce";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(0, 188);
    curveKeys.forEach((k, i) => {
      const v = read().disabled.includes(k) ? 0 : read().settings[k] || 0;
      const x = (i + 1) * 150,
        y = 188 * (1 - (i + 1) / 4 - v / 100);
      ctx.lineTo(x, y);
      ctx.fillRect(x - 6, y - 6, 12, 12);
    });
    ctx.lineTo(600, 0);
    ctx.stroke();
  }
  let index = -1;
  c.onpointerdown = (e) => {
    c.setPointerCapture(e.pointerId);
    index = limit(Math.round((e.offsetX / c.clientWidth) * 4) - 1, 0, 2);
    c.onpointermove(e);
  };
  c.onpointermove = (e) => {
    if (index < 0) return;
    const input = g.querySelectorAll('input[type="range"]')[index];
    if (!input.disabled) {
      input.value = Math.round((1 - e.offsetY / c.clientHeight - (index + 1) / 4) * 100);
      input.oninput();
    }
  };
  c.onlostpointercapture = () => {
    index = -1;
    commit();
  };
  draw();
  return draw;
}
function particlePanel() {
  const g = group("particles", t("Particles", "粒状レイヤー"));
  const fine = group("particle-detail", t("Shape & placement", "粒の形と配置"));
  for (const [key, spec] of entries(Particles.controls)) {
    const [en, ja, lo, hi, zero, step, unit, compact] = spec;
    field(key === "strength" || key === "count" ? g : fine, t(en, ja), lo, hi, step,
      read().settings[key] ?? zero, unit, (n) => { edit().settings[key] = n; }, zero,
      key === "strength" ? !read().disabled.includes(key) : null,
      (on) => change(() => {
        showB();
        edit().disabled = on ? [] : [key];
      }), undefined, compact ? [lo, compact, key] : null);
  }
  add(body, "p", t("Raise opacity to show marks. Count includes marks outside the mask.",
    "不透明度を上げると粒が見えます。粒の数にはマスク外も含みます。"));
  const actions = add(body, "div", "", "tools");
  button(actions, names[1], () => switchTab(1));
  button(actions, t("Reset particles", "粒の設定を戻す"), () => change(() => {
    showB();
    edit().settings = {};
    edit().disabled = [];
  }));
}
function adjust() {
  if (scopeInfo().kind === "particles") return particlePanel();
  if (scope === 0 && Object.keys(d.controls).length) {
    const g = group("custom", t("Artwork", "作品固有の調整"));
    for (const [k, { label, choices, initial, unit, window: compact }] of entries(d.controls)) {
      if (unit === null) {
        const row = add(g, "label", label, "row item");
        const select = add(row, "select", "", "grow");
        choices.forEach((v) => select.add(new Option(v, v)));
        select.value = current().values[k];
        select.onchange = () =>
          change(() => {
            showB();
            current().values[k] = select.value;
          });
      } else
        field(
          g,
          label,
          0,
          choices.length - 1,
          1,
          choices.indexOf(current().values[k]),
          unit,
          (i) => (current().values[k] = choices[i]),
          choices.indexOf(initial),
          null,
          null,
          (i) => choices[i] + unit,
          compact && [...compact, "custom-" + k]
        );
    }
  }
  if (scopeInfo().kind === "layer") {
    add(
      body,
      "p",
      t(
        "Mask the existing paint here. Subtract to soften only this layer.",
        "マスクでこのレイヤーの表示範囲を調整できます。「引く」で塗ると、この効果だけが弱まります。"
      )
    );
    button(body, names[1], () => switchTab(1));
    return;
  }
  for (const [id, title, keys] of [
    ["color", t("Light & color", "明るさ・色"), ["exposure", "contrast", "saturation", "warmth"]],
    ["rgb", "RGB", ["red", "green", "blue"]],
    ["curve", t("Tone curve", "トーンカーブ"), curveKeys],
    ["texture", t("Finish", "質感"), ["glow", "vignette", "sharp", "grain"]],
  ]) {
    const g = group(id, title),
      draw = id === "curve" ? graph(g) : () => {};
    for (const k of keys) {
      const [en, ja, lo, hi, zero, step, unit] = effects[k];
      field(
        g,
        t(en, ja),
        ...bounds(k, effects[k]),
        step,
        read().settings[k] ?? zero,
        unit,
        (v) => {
          edit().settings[k] = v;
          draw();
        },
        zero,
        !read().disabled.includes(k),
        (on) =>
          change(() => {
            showB();
            const e = edit();
            e.disabled = on ? e.disabled.filter((n) => n !== k) : [...e.disabled, k];
          }),
        undefined,
        [lo, hi, k]
      );
    }
  }
  add(
    body,
    "p",
    t(
      "Double-click a value to reset it. Uncheck to bypass.",
      "数値をダブルクリックで初期値に戻します。チェックを外すと効果を一時停止します。"
    )
  );
  button(body, t("Reset tone & finish", "この範囲の色と質感をリセット"), () =>
    change(() => {
      edit().settings = {};
      edit().disabled = [];
    })
  );
}
function maskPanel() {
  const row = add(body, "div", "", "tools");
  for (const [k, name] of entries(tools))
    button(
      row,
      name,
      () => {
        tool = k;
        selected = -1;
        chooseView(1);
        sidebar();
      },
      tool === k
    );
  const a = read().shapes[selected];
  if (scopeInfo().kind === "layer")
    add(
      body,
      "p",
      t("Subtract to fade this layer. Add to reveal it.", "「引く」でこの効果を弱め、「足す」で戻します。")
    );
  if (tool === "pin") {
    add(
      body,
      "p",
      t(
        "Click the artwork to leave a review note. Pins are saved in JSON only.",
        "画像をクリックして修正メモを追加。ピンは設定JSONだけに保存されます。"
      )
    );
  } else if (tool !== "move") {
    const ops = add(body, "div", "", "tools");
    for (const [key, text] of [
      ["add", t("＋ Add", "＋ 足す")],
      ["subtract", t("− Subtract", "− 引く")],
    ]) {
      button(
        ops,
        text,
        () => {
          op = key;
          if (tool === "erase") tool = "brush";
          sidebar();
        },
        (tool === "erase" ? "subtract" : op) === key
      );
    }
    if (tool === "erase" || tool === "brush")
      field(
        body,
        t("Diameter", "直径"),
        1,
        Math.max(2, Math.round(Math.min(W, H) * 0.6)),
        1,
        size,
        " px",
        (v) => (size = v),
        Math.round(Math.min(W, H) / 15)
      );
    field(body, t("Opacity", "不透明度"), 1, 100, 1, alpha * 100, "%", (v) => (alpha = v / 100), 100);
    if (tool !== "gradient")
      field(body, t("Softness", "ぼかし"), 0, 100, 1, feather * 100, "%", (v) => (feather = v / 100), 40);
    add(
      body,
      "p",
      t(
        "First + starts empty, − starts full. Shift-drag an ellipse for a circle. Drag handles to edit. Alt-drag to pan.",
        "最初の「足す」は空から、「引く」は全面から開始。Shift＋ドラッグで正円。取っ手で位置を調整。Option＋ドラッグで画面移動。"
      )
    );
  }
  const maskTools = add(body, "div", "", "tools");
  button(
    maskTools,
    t("Show mask", "範囲を表示"),
    () => {
      reveal = !reveal;
      chooseView(1);
      sidebar();
      paint();
    },
    reveal
  );
  button(
    maskTools,
    t("Invert", "反転"),
    () => change(() => (edit().invert = !edit().invert)),
    read().invert
  );
  button(maskTools, t("Clear", "消去"), () =>
    change(() => {
      selected = -1;
      edit().shapes = [];
      edit().invert = false;
    })
  );
  if (scopeInfo().kind !== "layer")
    add(
      body,
      "p",
      t(
        "This mask limits color and finish sliders for this target. Set a slider to see the effect.",
        "この範囲の色・質感に適用します。調整タブのスライダーで効果を確認できます。作品固有の値は対象外です。"
      )
    );
  const copy = add(body, "select");
  copy.style.width = "100%";
  copy.add(new Option(t("Copy mask from…", "別の範囲からマスクをコピー…"), ""));
  d.scopes.forEach((r, i) => {
    if (i !== scope && current().edits[i]?.shapes.length) copy.add(new Option(scopeLabel(r), i));
  });
  copy.onchange = () => {
    if (copy.value)
      change(() => {
        const from = current().edits[+copy.value];
        edit().shapes = clone(from.shapes);
        edit().invert = from.invert;
        selected = -1;
      });
  };
  if (a) {
    add(body, "div", tools[a.tool] + "  #" + (selected + 1), "section");
    field(
      body,
      t("Selected opacity", "選択中の不透明度"),
      1,
      100,
      1,
      a.alpha * 100,
      "%",
      (v) => (a.alpha = v / 100),
      100
    );
    if (a.tool !== "gradient")
      field(
        body,
        t("Selected softness", "選択中のぼかし"),
        0,
        100,
        1,
        a.feather * 100,
        "%",
        (v) => (a.feather = v / 100),
        40
      );
  }
  const files = add(body, "div", "", "tools");
  const load = add(files, "input");
  load.type = "file";
  load.accept = ".json";
  load.hidden = true;
  button(files, t("Save mask", "マスク保存"), () => {
    const data = { revision: d.revision, mask: { shapes: read().shapes, invert: read().invert } };
    download(new Blob([JSON.stringify(data)], { type: "application/json" }), "mask.json");
  });
  button(files, t("Load mask", "マスク読込"), () => load.click());
  load.onchange = async () => {
    const file = load.files[0];
    load.value = "";
    if (!file) return;
    try {
      if (file.size > 32000000) throw Error();
      const { revision, mask } = JSON.parse(await file.text());
      const test = { revision, current: initial(d), snapshots: [] };
      test.current.edits[scope] = { ...blankEdit(), shapes: mask.shapes, invert: mask.invert };
      checkSession(d, test);
      change(() => {
        selected = -1;
        edit().shapes = mask.shapes;
        edit().invert = mask.invert;
      });
    } catch {
      message(t("Invalid mask or revision", "マスクの形式または版が一致しません"));
    }
  };
  current().pins.forEach((p, i) => {
    const r = add(body, "div", "", "item row");
    button(r, "⌖ " + (i + 1), () => fit([p.at[0] - W / 6, p.at[1] - H / 6, W / 3, H / 3]));
    const input = add(r, "input", "", "grow");
    input.type = "text";
    input.value = p.text;
    input.maxLength = 200;
    input.onchange = () => change(() => (p.text = input.value.trim() || p.text));
    button(r, "×", () => change(() => current().pins.splice(i, 1)));
  });
  for (let i = read().shapes.length - 1; i >= 0; i--) {
    const shape = read().shapes[i],
      r = add(body, "div", "", "item row");
    button(
      r,
      i + 1 + " · " + (shape.op === "add" ? "+ " : "− ") + tools[shape.tool],
      () => {
        selected = i;
        tool = "move";
        sidebar();
      },
      selected === i
    ).className += " grow";
    button(r, "×", () =>
      change(() => {
        selected = -1;
        edit().shapes.splice(i, 1);
      })
    );
  }
}
// Snapshots contain artwork state only, avoiding recursive history.
function snapshots() {
  add(
    body,
    "p",
    t(
      "Keep a named copy of B. Download JSON to reopen the session later.",
      "現在の B に名前を付けて保存。終了前に「設定保存」で全案をJSONに書き出してください。"
    )
  );
  const row = add(body, "div", "", "row");
  const input = add(row, "input", "", "grow");
  input.type = "text";
  input.maxLength = 170;
  input.placeholder = t("Name", "案の名前");
  const save = button(row, t("Save B", "Bを保存"), () =>
    change(() => {
      const name = input.value.trim() || t("Version ", "案 ") + (session.snapshots.length + 1);
      session.snapshots.push({ name, state: clone(current()) });
    }, true)
  );
  save.className = "primary";
  input.onkeydown = (e) => {
    if (e.key === "Enter" && !e.isComposing) save.click();
  };
  session.snapshots.forEach(({ name, state }, i) => {
    const item = add(body, "div", "", "item");
    add(item, "strong", name);
    const tools = add(item, "div", "", "tools");
    button(
      tools,
      t("Compare A", "Aで比較"),
      () => {
        reference = "s" + i;
        all();
        chooseView(2);
      },
      reference === "s" + i
    );
    button(tools, t("Restore B", "Bに復元"), () =>
      change(() => {
        session.current = clone(state);
        chooseView(1);
      }, true)
    );
    button(tools, t("Duplicate", "複製"), () =>
      change(() => session.snapshots.push({ name: name.slice(0, 190) + " +", state: clone(state) }), true)
    );
    button(tools, t("Delete", "削除"), () =>
      change(() => {
        reference = "base";
        session.snapshots.splice(i, 1);
      }, true)
    );
  });
  add(
    body,
    "p",
    t(
      "B includes all scopes. SVG and PNG omit pins, mask guides and the comparison divider.",
      "SVGとPNGには全範囲の調整を反映した B だけが入ります。ピン・範囲表示・比較線は含みません。"
    )
  );
}
function scopeLabel(r) {
  if (r.kind === "all") return t("Whole image", "全体");
  if (r.kind === "particles") return t("Particles · ", "粒 · ") + r.label;
  if (r.kind === "layer") return t("Layer · ", "効果のみ · ") + r.label;
  return r.label;
}
function sidebar() {
  const y = body.scrollTop;
  body.replaceChildren();
  $("scopeBox").hidden = tab === 2;
  [...$("tabs").children].forEach((b, i) => b.classList.toggle("active", i === tab));
  [adjust, maskPanel, snapshots][tab]();
  body.scrollTop = y;
  stage.classList.toggle("draw", tab === 1 && tool !== "move");
  handles();
}
function switchTab(i) {
  tab = i;
  body.scrollTop = 0;
  selected = -1;
  reveal = false;
  if (i === 1) chooseView(1);
  sidebar();
  paint();
}
function handles() {
  const g = $("guide");
  g.replaceChildren();
  if (tab !== 1) return;
  const el = (tag, attrs) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [k, v] of entries(attrs)) node.setAttribute(k, v);
    g.append(node);
    return node;
  };
  const dot = (p, fill, r) =>
    el("circle", {
      cx: (p[0] - X) * scale,
      cy: (p[1] - Y) * scale,
      r,
      fill,
      stroke: "#122027",
      "stroke-width": 2,
    });
  const a = read().shapes[selected];
  if (a) {
    const [p, q] = a.points,
      x = (p[0] - X) * scale,
      y = (p[1] - Y) * scale;
    const style = { stroke: "white", "stroke-dasharray": "4 4", fill: "none" };
    if (a.tool === "ellipse")
      el("ellipse", {
        cx: x,
        cy: y,
        rx: Math.abs(p[0] - q[0]) * scale,
        ry: Math.abs(p[1] - q[1]) * scale,
        ...style,
      });
    if (a.tool === "gradient")
      el("line", { x1: x, y1: y, x2: (q[0] - X) * scale, y2: (q[1] - Y) * scale, ...style });
    if (a.tool === "brush" && drag?.type === "draw")
      el("polyline", {
        points: a.points.map(([u, v]) => [(u - X) * scale, (v - Y) * scale].join(",")).join(" "),
        fill: "none",
        stroke: "#8ee3ce",
        "stroke-opacity": 0.6,
        "stroke-width": a.size * scale,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      });
    dot(p, "#8ee3ce", 6);
    if (a.tool !== "brush") dot(q, "white", 6);
  }
  current().pins.forEach(({ at }, i) => {
    dot(at, "#ffdb8e", 12);
    el("text", {
      x: (at[0] - X) * scale,
      y: (at[1] - Y) * scale + 4,
      "text-anchor": "middle",
      fill: "#121923",
      "font-weight": "bold",
    }).textContent = i + 1;
  });
}
// Store all mask and pin coordinates in the source viewBox, including nonzero origins.
function screen(e) {
  const r = stage.getBoundingClientRect();
  return [e.clientX - r.left, e.clientY - r.top];
}
function pos(e) {
  const [u, v] = screen(e);
  return [limit(round(X + (u - left) / scale), X, X + W), limit(round(Y + (v - topY) / scale), Y, Y + H)];
}
stage.onpointerdown = (e) => {
  if (drag || e.button > 1) return;
  const [u, v] = screen(e),
    p = pos(e);
  const near = (q) =>
    u >= left &&
    u <= left + W * scale &&
    v >= topY &&
    v <= topY + H * scale &&
    scale * Math.hypot(q[0] - p[0], q[1] - p[1]) < 13;
  const start = (type, props = {}) => {
    stage.setPointerCapture(e.pointerId);
    drag = { type, id: e.pointerId, ...props };
  };
  if (e.target === $("split") && !holding) return start("split");
  if (
    tab !== 1 ||
    view !== 1 ||
    e.altKey ||
    e.button === 1 ||
    u < left ||
    v < topY ||
    u > left + W * scale ||
    v > topY + H * scale
  )
    return start("pan", { u, v, left, topY });
  const pin = current().pins.findIndex((a) => near(a.at));
  if (pin >= 0) {
    begin();
    return start("pin", { pin });
  }
  const shape = read().shapes[selected];
  if (
    tool !== "pin" &&
    shape &&
    (near(shape.points[0]) || (shape.tool !== "brush" && near(shape.points[1])))
  ) {
    begin();
    return start("handle", { p, points: clone(shape.points), first: near(shape.points[0]) });
  }
  if (tool === "move") return start("pan", { u, v, left, topY });
  if (tool === "pin") {
    const text = prompt(t("Review note", "修正メモ"))?.trim();
    if (text) change(() => current().pins.push({ at: p, text }));
    return;
  }
  begin();
  const brush = tool === "brush" || tool === "erase";
  selected =
    edit().shapes.push({
      tool: brush ? "brush" : tool,
      op: tool === "erase" ? "subtract" : op,
      size,
      feather,
      alpha,
      points: brush ? [p] : [p, p],
    }) - 1;
  start("draw", { p });
  handles();
};
stage.onpointermove = (e) => {
  if (!drag || e.pointerId !== drag.id) return;
  const [u, v] = screen(e),
    p = pos(e);
  if (drag.type === "pan") {
    left = drag.left + u - drag.u;
    topY = drag.topY + v - drag.v;
    return place();
  }
  if (drag.type === "split") {
    ratio = limit((u - left) / (W * scale), 0, 1);
    return place();
  }
  const a = read().shapes[selected];
  if (drag.type === "pin") current().pins[drag.pin].at = p;
  if (drag.type === "handle") {
    if (!drag.first || a.tool === "gradient") a.points[drag.first ? 0 : 1] = p;
    else {
      const delta = p.map((v, i) => {
        const coords = drag.points.map((q) => q[i]),
          low = i ? Y : X;
        return limit(v - drag.p[i], low - Math.min(...coords), low + (i ? H : W) - Math.max(...coords));
      });
      a.points = drag.points.map(([x, y]) => [
        limit(x + delta[0], X, X + W),
        limit(y + delta[1], Y, Y + H),
      ]);
    }
  }
  if (drag.type === "draw") {
    if (a.tool === "brush") {
      const last = a.points.at(-1);
      if (a.points.length < 12000 && Math.hypot(p[0] - last[0], p[1] - last[1]) * scale > 1)
        a.points.push(p);
    } else {
      if (e.shiftKey && a.tool === "ellipse") {
        const delta = p.map((x, i) => x - drag.p[i]),
          r = Math.min(...delta.map(Math.abs));
        p.forEach((v, i) => (p[i] = drag.p[i] + Math.sign(delta[i]) * r));
      }
      a.points[1] = p;
    }
  }
  handles();
};
stage.onlostpointercapture = (e) => {
  if (!drag || e.pointerId !== drag.id) return;
  const type = drag.type;
  drag = null;
  if (type === "pan" || type === "split") return;
  if (type === "draw" || type === "handle") {
    const a = read().shapes[selected];
    if (a.tool === "brush") selected = -1;
    if (a.tool !== "brush" && degenerate(a)) {
      // A collapsed first ellipse would hide the entire target. Cancel the gesture.
      session = pending;
      pending = null;
      selected = -1;
    }
  }
  commit();
  sidebar();
  paint();
};
stage.onwheel = (e) => {
  e.preventDefault();
  zoom(Math.exp(-e.deltaY * 0.002), ...screen(e));
};
function download(blob, ext) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "finish-" + d.revision + "." + ext;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
}
async function exportPNG() {
  const img = new Image();
  img.src = URL.createObjectURL(svgBlob(compile(d, current())));
  try {
    await img.decode();
    const c = document.createElement("canvas");
    c.width = Math.round(W);
    c.height = Math.round(H);
    c.getContext("2d").drawImage(img, 0, 0, c.width, c.height);
    c.toBlob((b) => (b ? download(b, "png") : message("PNG error")));
  } catch (err) {
    message("PNG error");
  } finally {
    URL.revokeObjectURL(img.src);
  }
}

document.documentElement.lang = d.language;
document.title = d.title + " · Finish Studio";
$("title").textContent = d.title;
function bind(id, title, fn) {
  const el = $(id);
  el.textContent = title;
  el.onclick = fn;
}
bind("save", t("Save JSON", "設定保存"), () =>
  download(new Blob([JSON.stringify(session)], { type: "application/json" }), "json")
);
bind("load", t("Load", "読込"), () => $("file").click());
$("file").onchange = async (e) => {
  const file = e.target.files[0];
  e.target.value = "";
  if (!file) return;
  try {
    if (file.size > 32000000) throw Error();
    const data = JSON.parse(await file.text());
    checkSession(d, data);
    change(() => {
      session = data;
      reference = "base";
      chooseView(1);
    }, true);
    message(t("Loaded", "設定を読み込みました"));
  } catch {
    message(t("Invalid file or different revision", "形式または元画像・設定の版が一致しません"));
  }
};
bind("copy", t("Copy settings", "設定をコピー"), async () => {
  const text = JSON.stringify({ ...session, snapshots: [] });
  try {
    await navigator.clipboard.writeText(text);
    message(t("B copied", "現在の B をコピーしました"));
  } catch {
    prompt(t("Copy these settings", "設定をコピー"), text);
  }
});
$("svg").onclick = () => download(svgBlob(compile(d, current())), "svg");
$("png").onclick = exportPNG;
bind("reset", t("Reset B", "Bを初期化"), () =>
  change(() => {
    session.current = clone(original);
    chooseView(1);
  }, true)
);
$("undo").onclick = () => step(undo, redo);
$("redo").onclick = () => step(redo, undo);
$("undo").title = t("Undo", "元に戻す");
$("redo").title = t("Redo", "やり直す");
$("target").textContent = t("Target", "対象");
d.scopes.forEach((r, i) => $("scope").add(new Option(scopeLabel(r), i)));
if (!Object.keys(d.controls).length && d.scopes[1]?.kind === "particles") {
  scope = 1;
  $("scope").value = "1";
}
$("scope").onchange = (e) => {
  scope = +e.target.value;
  op = scopeInfo().kind === "layer" ? "subtract" : "add";
  switchTab(scopeInfo().kind === "layer" ? 1 : tab);
};
$("reference").onchange = (e) => {
  reference = e.target.value;
  refreshA = true;
  chooseView(2);
  paint();
};
["A", "B", t("Split", "分割")].forEach((s, i) => button($("views"), s, () => chooseView(i)));
$("hold").textContent = t("Hold A", "長押しで A");
$("hold").onpointerdown = (e) => {
  $("hold").setPointerCapture(e.pointerId);
  holding = true;
  place();
};
$("hold").onlostpointercapture = () => {
  holding = false;
  place();
};
$("in").onclick = () => zoom(1.25);
$("out").onclick = () => zoom(0.8);
bind("fit", t("Fit", "全体"), () => fit());
$("actual").onclick = () => fit(d.frame, true);
for (const [label, box] of entries(d.details)) button($("details"), label, () => fit(box));
names.forEach((name, i) => button($("tabs"), name, () => switchTab(i)));
window.onkeydown = (e) => {
  if (e.target.matches("input[type=text],select") || drag) return;
  if (e.key.toLowerCase() === "z" && (e.metaKey || e.ctrlKey)) {
    e.preventDefault();
    e.shiftKey ? step(redo, undo) : step(undo, redo);
  }
  if (e.code === "Space") {
    e.preventDefault();
    holding = true;
    place();
  }
};
window.onkeyup = (e) => {
  if (e.code === "Space") {
    holding = false;
    place();
  }
};
window.onblur = () => {
  holding = false;
  place();
};
new ResizeObserver(() => fit()).observe(stage);
fit();
chooseView(1);
all();
