"""Offline project inspection and a single atomic operation for recording a decision."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from pydantic import ValidationError

from .models import Decision, Impact, Project, RecordRequest, Status

MANIFEST = "project-state.json"
STAGES = ("concepts", "direction", "layout", "preview", "rough", "cleanup", "comparison")


class StateError(Exception):
    def __init__(self, code, item, recovery):
        self.code, self.item, self.recovery = code, item, recovery
        super().__init__(f"{code}: {item}. {recovery}")

    def as_dict(self):
        return {"error": self.code, "id": self.item, "recovery": self.recovery}


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def parse(model, data):
    """Validate JSON without echoing values from a private manifest."""
    try:
        return model.model_validate(json.loads(data, object_pairs_hook=_unique))
    except ValidationError as exc:
        first = exc.errors(include_input=False)[0]
        location = ".".join(map(str, first["loc"])) or model.__name__
        code = "invalid_manifest" if model is Project else "invalid_request"
        raise StateError(code, location, first["msg"]) from exc
    except (ValueError, TypeError) as exc:
        raise StateError("invalid_json", model.__name__, "Check JSON syntax and duplicate keys.") from exc


def load(root):
    path = Path(root) / MANIFEST
    if path.is_symlink():
        raise StateError("unsafe_path", MANIFEST, "Use a regular manifest inside the project.")
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise StateError("unreadable_manifest", MANIFEST, "Check the root and file access.") from exc
    return parse(Project, data)


def _goal(project, key):
    if key not in project.goals:
        raise StateError("unknown_goal", key, "Choose a goal ID in the current manifest.")
    return project.goals[key]


def _dependencies(project, goal):
    ids = set(goal.parts)
    for key, use in goal.references.items():
        ref = project.references[key]
        if use not in ref.permitted or use in ref.excluded:
            raise StateError("use_denied", key, "Choose a reference permitted for this use.")
        ids.add(ref.source)
    ids = artifact_closure(project, ids)
    return {key: project.artifacts[key].revision for key in sorted(ids)}


def artifact_closure(project, ids):
    ids = set(ids)
    for key in reversed(project.order()):
        if key in ids:
            ids.update(project.artifacts[key].inputs)
    return ids


def _check_file(root, key, asset):
    path = root / asset.path
    try:
        if not path.resolve().is_relative_to(root) or path.is_symlink():
            raise StateError("unsafe_path", key, "Use an asset inside the project.")
        if not path.is_file():
            return "missing"
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1 << 20), b""):
                digest.update(chunk)
        if digest.hexdigest() != asset.sha256:
            return "modified"
    except (OSError, RuntimeError):
        return "unreadable"
    return None


def _approval_digest(root, project, key, snapshot, issues):
    """Bind a decision to the brief and the exact scope shown to the user."""
    production = project.production
    if not production or key not in ("direction", "layout-approval"):
        return None
    path = root / "visual-brief.md"
    try:
        if path.is_symlink() or not path.is_file():
            raise ValueError
        brief = path.read_text(encoding="utf-8").strip()
        if not brief:
            raise ValueError
    except (OSError, ValueError):
        issues["visual-brief"] = "missing_or_invalid"
        return None
    goal = project.goals[key]
    scope = {
        "brief": brief,
        # Clearing a question cannot change the proposal the user saw.
        # Omit an unused concept so existing direction and layout receipts stay valid.
        "production": production.model_dump(exclude={"render", "open_questions"}, exclude_none=True),
        "goal": goal.model_dump(),
        "assets": {k: project.artifacts[k].model_dump() for k in snapshot},
        "references": {k: project.references[k].model_dump(exclude={"reviewer", "feedback"})
                       for k in goal.references},
    }
    if key == "layout-approval":
        scope["render"] = production.render
        scope["direction"] = next((d.revision for d in reversed(project.decisions)
                                   if d.request.goal == "direction" and d.request.reviewer == "human"), None)
    return hashlib.sha256(json.dumps(scope, sort_keys=True).encode()).hexdigest()


def _reviews(project, key, snapshot, digest):
    """Separate chronological history from judgments on this exact goal and its inputs."""
    last = rejection = None
    current = {}
    for entry in project.decisions:
        request = entry.request
        if request.goal != key:
            continue
        last = entry
        if (entry.goal_revision != project.goals[key].revision or entry.artifacts != snapshot
                or entry.approval_digest != digest):
            # Restoring an older proposal must not revive a superseded approval.
            if digest and request.reviewer == "human":
                current.pop("human", None)
            continue
        current[request.reviewer] = entry
        if request.reviewer == "human":
            if request.decision == "reject":
                rejection = entry
            elif request.decision == "keep":
                rejection = None
    return last, current, rejection


def _inspect(root, project, key):
    goal = _goal(project, key)
    snapshot = _dependencies(project, goal)
    issues, local = _verify_artifacts(root, project, snapshot)

    digest = _approval_digest(root, project, key, snapshot, issues)
    return _goal_status(project, key, snapshot, issues, local, digest)


def _verify_artifacts(root, project, snapshot):
    """Check selected IDs and their dependencies in input order."""
    issues = {}
    local = {r.source for r in project.references.values() if r.sharing == "local"}
    for name in project.order():
        if name not in snapshot:
            continue
        asset = project.artifacts[name]
        problem = _check_file(root, name, asset)
        if problem:
            issues[name] = problem
        elif any(project.artifacts[k].revision != rev or k in issues for k, rev in asset.inputs.items()):
            issues[name] = "stale"
        # A replacement input's permissions cannot clear an older derivative.
        if name in issues or asset.sharing == "local" or local.intersection(asset.inputs):
            local.add(name)
    return issues, local


def _goal_status(project, key, snapshot, issues, local, digest):
    goal = _goal(project, key)
    refs = {}
    for name, use in goal.references.items():
        ref = project.references[name]
        stale = ref.source_revision != snapshot[ref.source]
        if stale:
            issues.setdefault(ref.source, "reference_changed")
        refs[name] = {"source": ref.source, "source_revision": ref.source_revision,
                      "use": use, "crop": None if stale else ref.crop,
                      "sharing": "local" if stale or ref.source in local else ref.sharing}

    attempts = {name: a for name, a in project.attempts.items() if a.goal == key}
    blocked = sorted(k for k, a in attempts.items() if a.state in ("submitted", "unknown"))
    last, current, rejection = _reviews(project, key, snapshot, digest)
    visual = rejection or current.get("human") or current.get("agent")
    changed = set(issues)
    if last:
        changed.update(k for k in snapshot.keys() | last.artifacts.keys()
                       if snapshot.get(k) != last.artifacts.get(k))
    state, action = "needs_review", "inspect-whole"
    if blocked:
        state, action = "blocked", "reconcile-attempt"
    elif issues:
        state, action = "needs_evidence", "check-inputs"
    elif visual:
        state = visual.request.decision
        action = {"keep": "review-context", "revise": "revise", "reject": "revisit-choice",
                  "uncertain": "seek-evidence"}[state]

    return Status.model_validate({
        "revision": project.revision, "goal": key, "scope": goal.scope,
        "goal_revision": goal.revision, "effect": goal.effect, "check": goal.check,
        "reopen_if": goal.reopen_if, "parts": goal.parts,
        "state": state, "next": action, "issues": issues, "changed": sorted(changed),
        "artifacts": {k: {"revision": rev, "path": project.artifacts[k].path,
                          "sharing": "local" if k in local else "public"}
                      for k, rev in snapshot.items()},
        "references": refs, "attempts": attempts, "blocked": blocked,
        "last_decision": last, "current_decisions": current, "approval_digest": digest,
        "unresolved_human_rejection": rejection,
    })


def status(root, goal):
    """Read one goal and verify only the files that support it."""
    info = _inspect(Path(root).resolve(), load(root), goal)
    return info.model_dump(mode="json")


def _require_scope(project):
    production = project.production
    if not production or "direction" not in project.goals:
        raise StateError("missing_brief", "direction", "Register production and the direction goal.")
    if production.open_questions:
        raise StateError("open_questions", "direction", "Resolve the blocking choices with the user.")
    return production


def _require_human(root, project, key):
    info = _inspect(root, project, key)
    human = info.current_decisions.get("human")
    if info.state != "keep" or not human or human.request.decision != "keep" or human.request.question:
        raise StateError("approval_required", key,
                         "Check status and obtain explicit user agreement on the current version.")
    if key == "direction":
        _require_concept(project.production, human.request.evidence)
    return human


def _require_concept(production, evidence):
    if production.concept and production.concept not in evidence:
        raise StateError("concept_required", "direction",
                         "Cite the selected concept in the direction decision.")


def _require_render(project, evidence):
    render = project.production.render
    goal = project.goals.get("layout-approval")
    if not goal or not render or render not in goal.parts or render not in evidence:
        raise StateError("render_required", "layout-approval",
                         "Show the selected camera render and cite it in the user's decision.")


def gate(root, stage):
    """Read only. Return the approval identities for this stage or stop production."""
    if stage not in STAGES:
        raise StateError("unknown_stage", stage, "Choose a production stage.")
    root = Path(root).resolve()
    project = load(root)
    production = _require_scope(project)
    if production.exploration_only:
        allowed = "layout" if production.use_3d else "concepts"
        if stage != allowed:
            raise StateError("exploration_only", stage, "Agree on the production brief first.")
    elif stage == "concepts":
        raise StateError("wrong_route", stage, "Agree on a limited 2D exploration first.")
    if stage in ("layout", "preview") and not production.use_3d:
        raise StateError("wrong_route", stage, "Agree on a 3D route first.")
    direction = _require_human(root, project, "direction")
    approvals = {"direction": direction.revision, "brief_digest": direction.approval_digest}
    if production.concept:
        approvals["concept"] = production.concept
    if production.use_3d and stage in ("preview", "rough", "cleanup"):
        if "layout-approval" not in project.goals:
            raise StateError("approval_required", "layout-approval", "Show the chosen 3D render.")
        layout = _require_human(root, project, "layout-approval")
        _require_render(project, layout.request.evidence)
        approvals.update(layout=layout.revision, layout_digest=layout.approval_digest)
    return {"stage": stage, "approvals": approvals, "external_requests": 0}


def plan(root, artifact, revision):
    """Preview the impact of changing an artifact at the supplied revision."""
    project = load(root)
    if artifact not in project.artifacts:
        raise StateError("unknown_artifact", artifact, "Choose an artifact in the manifest.")
    if type(revision) is not int or project.artifacts[artifact].revision != revision:
        raise StateError("stale_revision", artifact, "Read the current artifact revision.")
    impacted = {artifact}
    rebuild = []
    for key in project.order():
        if impacted.intersection(project.artifacts[key].inputs):
            rebuild.append(key)
            impacted.add(key)
    recheck = []
    for key, goal in project.goals.items():
        sources = {project.references[name].source for name in goal.references}
        if impacted.intersection(sources.union(goal.parts)):
            recheck.append(key)
    return Impact(revision=project.revision, change=artifact, input_revision=revision,
                  rebuild=rebuild, recheck=sorted(recheck),
                  unaffected=sorted(project.artifacts.keys() - impacted)).model_dump()


def _save(root, project):
    path = None
    try:
        with NamedTemporaryFile(dir=root, prefix=".state-", delete=False) as stream:
            path = Path(stream.name)
            stream.write((project.model_dump_json(indent=2) + "\n").encode())
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(path, root / MANIFEST)
    finally:
        if path is not None:
            path.unlink(missing_ok=True)


def record(root, request: RecordRequest):
    from .production_log import after_write

    receipt = _record(root, request)
    after_write(root)
    return receipt


def _record(root, request: RecordRequest):
    """Return the original receipt for a replay, otherwise append under a directory lock."""
    root = Path(root).resolve()
    request = RecordRequest.model_validate(request.model_dump())
    try:
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            project = load(root)
            for entry in project.decisions:
                if entry.request.request_id == request.request_id:
                    if entry.request != request:
                        raise StateError("request_conflict", request.request_id,
                                         "Use a new ID for a different decision.")
                    return entry.model_dump()
            if request.expected_revision != project.revision:
                raise StateError("stale_revision", request.goal, "Read status before deciding again.")
            info = _inspect(root, project, request.goal)
            if info.blocked:
                raise StateError("blocked_attempt", info.blocked[0], "Reconcile the existing case.")
            if info.issues:
                raise StateError("unverified_artifact", next(iter(info.issues)),
                                 "Read status and restore or update the evidence.")
            snapshot = {k: a.revision for k, a in info.artifacts.items()}
            if (set(request.evidence) - snapshot.keys()
                    or not request.evidence and (snapshot or not project.production)):
                raise StateError("invalid_evidence", request.goal, "Cite artifacts in this goal.")
            if (project.production and request.goal in ("direction", "layout-approval")
                    and request.reviewer == "human" and request.decision == "keep"):
                if request.question:
                    raise StateError("open_questions", request.goal, "Resolve the question first.")
                production = _require_scope(project)
                if request.expected_approval_digest != info.approval_digest:
                    raise StateError("stale_approval", request.goal,
                                     "Use the digest of the exact proposal shown to the user.")
                if request.goal == "direction":
                    _require_concept(production, request.evidence)
                if request.goal == "layout-approval":
                    if not production.use_3d or production.exploration_only:
                        raise StateError("wrong_route", request.goal, "Agree on a production layout first.")
                    _require_human(root, project, "direction")
                    _require_render(project, request.evidence)
            project.revision += 1
            entry = Decision(request=request, goal_revision=info.goal_revision,
                             artifacts=snapshot, revision=project.revision,
                             approval_digest=info.approval_digest)
            project.decisions.append(entry)
            _save(root, project)
            return entry.model_dump()
        finally:
            os.close(fd)
    except OSError as exc:
        raise StateError("write_failed", request.request_id,
                         "Check project access and retry the identical request.") from exc
