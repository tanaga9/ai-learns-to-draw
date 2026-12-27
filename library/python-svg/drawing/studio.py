"""Standalone finish studio. The browser and Node replay share one SVG compiler."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .checks import identifier
from .finish import FinishPanel, _json, _label

_HOME = Path(__file__).parent


def _read(name):
    return (_HOME / name).read_text(encoding="utf-8")


def _engine():
    return ("/* perfect-freehand 1.2.2\n" + _read("vendor/perfect-freehand.LICENSE")
            + "*/\nconst ink = {};\n(function(exports){\n"
            + _read("vendor/perfect-freehand.cjs") + "\n})(ink);\n" + _read("studio_engine.js"))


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


class FinishStudio:
    def __init__(self, panel, regions, layers):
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
        self._data = json.loads(_json(panel._data(allow_empty=True)))
        self._data.pop("revision")
        self._data["scopes"] = scopes
        self._data["revision"] = _revision(self._data)

    def session(self):
        state = dict(values={k: v["initial"] for k, v in self._data["controls"].items()},
                     edits={}, pins=[])
        return dict(revision=self._data["revision"], current=state, snapshots=[])

    def render(self, session):
        return _render(self._data, session)

    def save(self, filename):
        dest = Path(filename)
        if dest.suffix.lower() != ".html":
            raise ValueError("Expected an .html destination")
        page = _read("studio.html").replace("/*ENGINE*/", _engine()).replace("/*UI*/", _read("studio.js"))
        dest.write_text(page.replace("/*DATA*/", _json(self._data).replace("<", "\\u003c")), encoding="utf-8")


def replay(page, session):
    """Replay against the data embedded in a trusted local studio, including custom bindings."""
    text = Path(page).read_text(encoding="utf-8")
    data = json.loads(text.split('<script id="data" type="application/json">', 1)[1].split("</script>", 1)[0])
    revision = data.pop("revision")
    if revision != _revision(data):
        raise ValueError("Studio data or rendering engine changed")
    data["revision"] = revision
    return _render(data, session)


def create(source, *, title=None, language="en", regions=None, layers=None):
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
    return panel.studio(regions=regions, layers=layers)
