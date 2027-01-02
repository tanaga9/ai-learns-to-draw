"""Standalone finish studio. The browser and Node replay share one SVG compiler."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .checks import color, identifier
from .finish import FinishPanel, _json, _label, _number

_HOME = Path(__file__).parent


def _read(name):
    return (_HOME / name).read_text(encoding="utf-8")


def _engine():
    return ("/* perfect-freehand 1.2.2\n" + _read("vendor/perfect-freehand.LICENSE")
            + "*/\nconst ink = {};\n(function(exports){\n"
            + _read("vendor/perfect-freehand.cjs") + "\n})(ink);\n"
            + _read("particles.js") + "\n" + _read("studio_engine.js"))


def _revision(data):
    digest = hashlib.sha256(_engine().encode())
    digest.update(_json(data).encode())
    return digest.hexdigest()[:16]


def _render(data, session):
    # Only the installed compiler executes. Never evaluate script from a saved page.
    worker = _engine() + """
    const [data, session] = JSON.parse(require("node:fs").readFileSync(0,"utf8"));
    try {
        checkSession(data, session);
        process.stdout.write(compile(data, session.current));
    } catch (e) { console.error(e.message); process.exitCode = 1; }
    """
    result = subprocess.run(["node", "-e", worker], input=_json([data, session]),
                            text=True, capture_output=True, timeout=60)
    if result.returncode:
        raise ValueError(result.stderr.strip())
    return result.stdout


def _particle_scope(panel, label, options, index):
    if not isinstance(options, dict) or options.keys() - {"seed", "anchors", "color", "mask"}:
        raise ValueError("Expected particle seed, anchors, color or mask")
    seed = options.get("seed", index)
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("Expected an unsigned 32-bit particle seed")
    mask = options.get("mask")
    if mask is not None:
        node = panel.nodes.get(identifier(mask))
        if node is None or node.localName != "mask":
            raise ValueError("Expected a full-frame particle mask")
    anchors = options.get("anchors")
    if anchors is not None:
        x, y, w, h = panel.frame
        if (not isinstance(anchors, (list, tuple)) or not anchors
                or any(not isinstance(p, (tuple, list)) or len(p) != 2 or not all(map(_number, p))
                       or not x <= p[0] <= x + w or not y <= p[1] <= y + h for p in anchors)):
            raise ValueError("Expected particle centres in the SVG viewBox")
    return dict(kind="particles", label=_label(label), seed=seed, anchors=anchors,
                color=color(options.get("color", "#ffffff")), ids=[mask] if mask else [])


class FinishStudio:
    def __init__(self, panel, regions, layers, particles):
        if panel.root.tagName != "svg" or not panel.root.hasChildNodes():
            raise ValueError("Use a nonempty SVG with the default SVG namespace")
        if any(key.startswith("fs-") for key in panel.nodes):
            raise ValueError("Reserve the fs- id prefix for the studio")
        scopes = [dict(kind="all")]
        assigned = set()
        for kind, entries in (("region", regions), ("layer", layers)):
            for label, ids in entries.items():
                ids = [ids] if isinstance(ids, str) else list(ids)
                if not ids:
                    raise ValueError("Empty scope")
                for key in ids:
                    node = panel.nodes.get(identifier(key.removeprefix("!") if kind == "region" else key))
                    if kind == "region":
                        if node is None or node.localName != "mask":
                            raise ValueError(f"Expected a full-frame mask for {key}")
                    else:
                        if (node is None or node.tagName != "g" or node.hasAttribute("mask")
                                or "mask" in node.getAttribute("style") or key in assigned):
                            raise ValueError(f"Expected an unmasked, unique group for {key}")
                        ancestor = node
                        while ancestor.nodeType == ancestor.ELEMENT_NODE:
                            if ancestor.hasAttribute("transform") or "transform" in ancestor.getAttribute("style"):
                                raise ValueError(f"Use a canvas-aligned wrapper for {key}")
                            ancestor = ancestor.parentNode
                        assigned.add(key)
                scopes.append(dict(kind=kind, label=_label(label), ids=ids))
        for index, (label, options) in enumerate(particles.items(), 1):
            scopes.append(_particle_scope(panel, label, options, index))
        data = panel._data(allow_empty=True)
        data.pop("revision")
        data["scopes"] = scopes
        self._data = json.loads(_json(data))
        self._data["revision"] = _revision(self._data)

    def session(self):
        state = dict(values={k: v["initial"] for k, v in self._data["controls"].items()},
                     edits={}, pins=[])
        return dict(revision=self._data["revision"], current=state, snapshots=[])

    def render(self, session):
        return _render(self._data, session)

    def save(self, filename, *, session=None):
        dest = Path(filename)
        if dest.suffix.lower() != ".html":
            raise ValueError("Expected an .html destination")
        page = _read("studio.html").replace("/*ENGINE*/", _engine()).replace("/*UI*/", _read("studio.js"))
        if session is not None:
            self.render(session)  # Validate every saved choice before embedding it.
        prefix, suffix = page.split("/*DATA*/")
        suffix = suffix.replace("/*SESSION*/", _json(session).replace("<", "\\u003c"))
        dest.write_text(prefix + _json(self._data).replace("<", "\\u003c") + suffix, encoding="utf-8")


def replay(page, session):
    """Replay against the data embedded in a trusted local studio, including custom bindings."""
    text = Path(page).read_text(encoding="utf-8")
    data = json.loads(text.split('<script id="data" type="application/json">', 1)[1].split("</script>", 1)[0])
    revision = data.pop("revision")
    if revision != _revision(data):
        raise ValueError("Studio data or rendering engine changed")
    data["revision"] = revision
    return _render(data, session)


def create(source, *, title=None, language="en", regions=None, layers=None, particles=None):
    """One-call setup for flat PNGs or prepared SVGs."""
    path = Path(source)
    title = title or path.stem
    if path.suffix.lower() == ".png":
        from PIL import Image
        with Image.open(path) as image:
            if image.format != "PNG":
                raise ValueError("Expected PNG")
            w, h = image.size
            image.verify()
        content = base64.b64encode(path.read_bytes()).decode("ascii")
        with TemporaryDirectory() as directory:
            svg = Path(directory) / "image.svg"
            svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                           f'width="{w}" height="{h}" viewBox="0 0 {w} {h}"><image width="{w}" height="{h}" '
                           f'xlink:href="data:image/png;base64,{content}"/></svg>', encoding="utf-8")
            panel = FinishPanel(svg, title, language=language)
    else:
        panel = FinishPanel(path, title, language=language)
    return panel.studio(regions=regions, layers=layers, particles=particles)
