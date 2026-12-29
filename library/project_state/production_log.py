"""Opt-in, local production history derived from Project State and review outputs."""
import argparse
import csv
from datetime import datetime, timezone
import fcntl
import hashlib
from html import escape
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import NamedTemporaryFile
from urllib.parse import quote

from .state import StateError, load

FOLDER = "production-log"
IMAGES = {".jpg", ".jpeg", ".png", ".webp", ".svg"}
FIELDS = ("observed_utc", "project_revision", "path", "sha256", "status", "asset",
          "revision", "operation", "pixels", "inputs", "source", "credit", "publication")


def safe_cell(value):
    text = str(value)
    return "'" + text if text.lstrip().startswith(("=", "-", "+", "@")) else text


def csv_path(path):
    # "./" cannot occur at the start of a canonical project-relative path.
    return "./" + path if safe_cell(path) != path else path


def regular_file(root, path):
    if not path.is_relative_to(root) or path == root or path.relative_to(root).parts[0] == FOLDER:
        return False
    try:
        return path.resolve() == path and path.is_file()
    except (OSError, RuntimeError):
        # Inaccessible paths and symlink loops are not valid working links.
        return False


def comparison_stage(path):
    """Recognize a saved comparison without loading its embedded artwork."""
    try:
        with path.open("rb") as stream:
            header = stream.read(8192)
    except OSError:
        return None
    match = re.search(rb'<meta name="structure-review" content="(audit|structure|colour)">', header)
    if not match and b"<title>Structure review</title>" in header:
        # Pages produced before the marker was added have the stage in the payload header.
        match = re.search(rb'const data = \{"size": \[\d+, \d+\], "stage": "(audit|structure|colour)", "render":', header)
    return match[1].decode("ascii") if match else None


def inventory(root, project, extra, known):
    registered = {asset.path: (key, asset) for key, asset in project.artifacts.items()}
    paths = set(registered) | set(known)
    for directory, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d != FOLDER and not d.startswith(".")]
        folder = Path(directory)
        scratch = "scratch" in folder.relative_to(root).parts
        for name in names:
            if name.startswith("."):
                continue
            path = folder / name
            rel = path.relative_to(root).as_posix()
            if not scratch and path.suffix.lower() in IMAGES:
                paths.add(rel)
            elif (path.suffix.lower() == ".html" and rel not in extra and rel not in known
                  and regular_file(root, path)):
                # Recover standalone comparisons even if the log was unwritable at export.
                stage = comparison_stage(path)
                if stage:
                    extra[rel] = stage + " comparison"
    paths.update(extra)
    for rel in sorted(paths):
        path = root / rel
        if not regular_file(root, path):
            continue
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            for block in iter(lambda: stream.read(1 << 20), b""):
                digest.update(block)
            sha = digest.hexdigest()
        key, asset = registered.get(rel, ("", None))
        valid = asset and sha == asset.sha256
        settings = asset.settings if valid else {}
        source = settings.get("source", "")
        if not isinstance(source, str) or os.path.isabs(source):
            source = ""
        pixels = "vector" if path.suffix.lower() == ".svg" else ""
        if path.suffix.lower() in IMAGES - {".svg"}:
            from PIL import Image

            try:
                with Image.open(path) as image:
                    pixels = f"{image.width}x{image.height}"
            except OSError:
                pixels = "unreadable"
        row = dict(path=rel, sha256=sha, asset=key, pixels=pixels,
                   status="registered" if valid else "changed" if asset else "unregistered",
                   revision=asset.revision if valid else "",
                   operation=asset.operation if valid else extra.get(rel, ""),
                   inputs=" ".join(f"{k}@{v}" for k, v in asset.inputs.items()) if valid else "",
                   source=source, credit=settings.get("credit", ""), publication="local only")
        yield {k: v if k == "path" else safe_cell(v) for k, v in row.items()}


def plain(value):
    """Keep quoted feedback literal, including embedded Markdown images."""
    return re.sub(r"([\\`*_{}\[\]#!|])", r"\\\1", escape(value))


def timeline(project, rows, current):
    latest = {row["path"]: row for row in rows}

    def cite(key, revision):
        asset = project.artifacts[key]
        label = f"{key}@{revision}"
        row = latest.get(asset.path)
        if (asset.revision == revision and row and asset.path in current and row["sha256"] == asset.sha256
                and row["status"] == "registered"):
            return f"[{label}](../{quote(asset.path)})"
        return label

    lines = ["# Production log", "", "Local only. Keep this log out of Git. "
             "Manage articles in the dedicated publishing repository. "
             "Transfer edited material only at the user's explicit request.",
             "", f"Project revision {project.revision} · [Asset history](assets.csv)", "",
             "## Decisions", ""]
    for entry in project.decisions:
        r = entry.request
        evidence = ", ".join(cite(key, entry.artifacts[key]) for key in r.evidence)
        lines.extend([f"### {entry.revision} · {r.goal} · {r.reviewer} · {r.decision}", "",
                      f"**Observation**　{plain(r.observation)}", "",
                      f"**Reason**　{plain(r.reason)}", ""])
        if r.early:
            lines.extend([f"**00a**　{r.early.route}", ""])
            if r.early.route == "redraw":
                lines.extend([f"**Change**　{plain(r.early.change)}", "",
                              f"**Preserve**　{plain(r.early.preserve)}", ""])
        if r.question:
            lines.extend([f"**Open question**　{plain(r.question)}", ""])
        lines.extend([f"Evidence — {evidence or 'written brief'}", ""])
    lines.extend(["## Current files", "",
                  "Links refer to working files. Check versions in the CSV before reuse.", ""])
    for name, row in sorted(latest.items()):
        if name not in current:
            continue
        label = quote(name, safe="/-._")
        lines.append(f"- [{label}](../{label}) · {row['status']} · {plain(row['operation'])} · "
                     f"`{row['sha256'][:12]}`")
    return "\n".join(lines) + "\n"


def replace(path, write):
    with NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", newline="",
                            delete=False) as temp:
        try:
            write(temp)
            temp.flush()
            os.replace(temp.name, path)
        finally:
            Path(temp.name).unlink(missing_ok=True)


class LogProtectionError(ValueError):
    """A local-only log cannot safely be refreshed."""


def protect_log(folder):
    # Worktrees can have a .git file. Ignore inherited Git paths from callers.
    if any((parent / ".git").exists() for parent in (folder, *folder.parents)):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        try:
            tracked = subprocess.check_output(
                ["git", "ls-files", "-z", "--", "."], cwd=folder, env=env,
                stderr=subprocess.DEVNULL)
        except (OSError, subprocess.CalledProcessError) as exc:
            raise LogProtectionError("Cannot verify Git tracking for the production log.") from exc
        if tracked:
            raise LogProtectionError(
                "Review the Git-tracked files in production-log/ before syncing.")

    guard = folder / ".gitignore"
    if guard.is_symlink() or (guard.exists() and not guard.is_file()):
        raise LogProtectionError("Use a regular production-log/.gitignore file.")
    previous = guard.read_bytes() if guard.exists() else b""
    # Put the catch-all after any negations. Preserve existing bytes and line endings.
    if previous.rstrip(b"\n").rsplit(b"\n", 1)[-1] not in (b"*", b"*\r"):
        separator = b"\n" if previous and not previous.endswith(b"\n") else b""
        replace(guard, lambda stream: stream.buffer.write(previous + separator + b"*\n"))


def sync(root, *, enable=False, files=()):
    root = Path(root).resolve()
    folder = root / FOLDER
    marker = folder / ".enabled"
    if folder.is_symlink() or marker.is_symlink():
        raise ValueError("Use a real local log folder")
    if not enable and not marker.is_file():
        raise ValueError("Enable this project's production log first")
    extra = {}
    for path, operation in files:
        path = root / path
        if not regular_file(root, path):
            raise ValueError("Log only regular project files")
        extra[path.relative_to(root).as_posix()] = operation
    if enable and not folder.exists():
        load(root)
        folder.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if marker.exists() and not marker.is_file():
            raise ValueError("Use a regular production log marker")
        project = load(root)
        protect_log(folder)
        ledger, report = folder / "assets.csv", folder / "timeline.md"
        if ledger.is_symlink() or report.is_symlink():
            raise ValueError("Do not redirect log outputs")
        rows = []
        if ledger.exists():
            with ledger.open(encoding="utf-8", newline="") as stream:
                reader = csv.DictReader(stream)
                if reader.fieldnames != list(FIELDS):
                    raise ValueError("Unexpected production log columns")
                for row in reader:
                    name = row["path"].removeprefix("./")
                    if Path(name).is_absolute() or ".." in Path(name).parts or not Path(name).parts:
                        raise ValueError("Expected a project-relative path in the production log")
                    rows.append(dict(row, path=name))
        latest = {row["path"]: row for row in rows}
        current = set()
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for row in inventory(root, project, extra, latest):
            current.add(row["path"])
            old = latest.get(row["path"], {})
            if old.get("sha256") == row["sha256"] and not row["operation"]:
                row["operation"] = old["operation"]
            if any(old.get(k) != v for k, v in row.items()):
                rows.append(dict(row, observed_utc=now, project_revision=project.revision))

        def write_rows(stream):
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(dict(row, path=csv_path(row["path"])) for row in rows)

        replace(ledger, write_rows)
        replace(report, lambda stream: stream.write(timeline(project, rows, current)))
        if enable and not marker.exists():
            marker.touch(exist_ok=False)
        return report
    finally:
        os.close(fd)


def after_write(root, files=()):
    """A log failure must never turn a committed decision into a failed request."""
    try:
        try:
            (Path(root) / FOLDER / ".enabled").stat()
        except FileNotFoundError:
            return
        sync(root, files=files)
    except LogProtectionError as exc:
        print(f"Production log update paused. {exc}", file=sys.stderr)
    except Exception as exc:
        print(f"Production log update failed ({type(exc).__name__}). Run production_log sync.",
              file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("enable", "sync"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--include", type=Path, action="append", default=[])
    args = parser.parse_args()
    try:
        print(sync(args.root, enable=args.action == "enable",
                   files=[(path, "supplement") for path in args.include]))
    except (OSError, ValueError, StateError, csv.Error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
