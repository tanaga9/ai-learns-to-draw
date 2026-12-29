"""Compare a sleeve edit that also changes the doorway figure."""
import json
from hashlib import sha256
from pathlib import Path
import shutil
import tempfile

from . import inspect


def prepare(root):
    source = Path(__file__).resolve().parents[1] / "project_state" / "example"
    shutil.copytree(source, root, dirs_exist_ok=True)
    manifest = root / "project-state.json"
    state = json.loads(manifest.read_text())
    candidate = (root / "scene.svg").read_text().replace("M81 83Q99 73 116 75", "M81 83Q99 81 116 75")
    candidate = candidate.replace('cx="253" cy="69"', 'cx="260" cy="69"')
    data = candidate.encode()
    (root / "candidate.svg").write_bytes(data)
    source = state["artifacts"]["scene"]
    state["artifacts"]["candidate"] = dict(source, inputs={"scene": source["revision"]},
                                            path="candidate.svg", sha256=sha256(data).hexdigest())
    manifest.write_text(json.dumps(state), encoding="utf-8")


if __name__ == "__main__":
    scratch = Path("scratch")
    scratch.mkdir(exist_ok=True)
    project = Path(tempfile.mkdtemp(prefix="visual-review-demo-", dir=scratch))
    prepare(project)
    result = inspect(project, "candidate", 1, against=("scene", 1), element="sleeve",
                     mirror=True, grayscale=True, redline=True)
    print(json.dumps({"project": str(project), **result}, indent=2))
