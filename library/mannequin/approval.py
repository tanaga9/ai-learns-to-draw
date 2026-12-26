"""Check production approval from Blender without installing packages into Blender."""
from pathlib import Path
import subprocess

REPO = Path(__file__).resolve().parents[2]


def require_layout_approval(output):
    path = Path(output).resolve()
    if not path.is_relative_to(REPO):
        return
    base = REPO / "private" if path.is_relative_to(REPO / "private") else REPO
    parts = path.relative_to(base).parts
    if len(parts) < 2 or parts[0] not in ("artworks", "studies"):
        return
    project = base.joinpath(*parts[:2])
    manifest = project / "project-state.json"
    if parts[0] == "studies" and not (manifest.exists() or manifest.is_symlink()):
        return
    subprocess.run(["uv", "run", "--locked", "python", "-B", "-m", "library.project_state",
                    "gate", str(project), "layout"], cwd=REPO, check=True)
