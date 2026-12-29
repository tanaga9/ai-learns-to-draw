"""Check an agent's observations against saved pictures. Never infer a human decision."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
from typing import Annotated, Literal

from pydantic import Field, model_validator

from library.project_state import StateError, gate, load
from library.project_state.models import Digest, EarlyUse, ID, Model, Revision, Text
from library.project_state.state import EARLY, artifact_closure, parse
from . import _source


class Finding(Model):
    verdict: Literal["pass", "fail", "uncertain"]
    evidence: Text


class Picture(Model):
    artifact: ID
    revision: Revision
    sha256: Digest
    picture: Finding
    brief: Finding
    structure: Finding
    style: Finding | None
    editability: Finding | None
    musts: dict[ID, Finding] = Field(min_length=1)

    def findings(self):
        checks = {key: getattr(self, key) for key in AXES if getattr(self, key) is not None}
        return checks | {"must." + key: item for key, item in self.musts.items()}

    def problems(self):
        return {key: item.verdict for key, item in self.findings().items() if item.verdict != "pass"}


AXES = ("picture", "brief", "structure", "style", "editability")


class Difference(Model):
    effect: Literal["better", "same", "worse", "uncertain"]
    evidence: Text
    protected: Finding

    def advice(self):
        if self.effect in ("same", "worse") or self.protected.verdict == "fail":
            return "restore"
        if self.effect == "uncertain" or self.protected.verdict == "uncertain":
            return "compare"
        return "try"


class RedrawApproval(Model):
    """Exact early-redraw gate receipt, including the human selection and its scope."""
    stage: Literal["early-txt2img"]
    direction: Revision
    brief_digest: Digest
    selection: Revision
    candidate: ID
    revision: Revision
    sha256: Digest
    use: EarlyUse


# Match drawing.checks.identifier for FinishPanel switches and sliders.
ControlID = Annotated[str, Field(pattern=r"^[a-zA-Z_][a-zA-Z0-9_.-]*$")]


class Review(Model):
    candidate: Picture
    original: Picture | None = None
    redraw: RedrawApproval | None = None
    changes: dict[ControlID, Difference] = Field(default_factory=dict)
    whole: Difference | None = None
    user_preference: Text | None = None

    @model_validator(mode="after")
    def same_tests(self):
        if self.original is None:
            if self.changes or self.whole:
                raise ValueError("A comparison needs its original")
        else:
            if not self.changes or not self.whole:
                raise ValueError("Compare the whole and each changed control")
            if self.original.artifact == self.candidate.artifact:
                raise ValueError("Preserve the original under its own ID")
            if self.original.findings().keys() != self.candidate.findings().keys():
                raise ValueError("Apply the same axes and Musts to both pictures")
        return self


def _verify(root, project, picture):
    raw, _, frame, _ = _source(root, project, picture.artifact, picture.revision)
    if sha256(raw).hexdigest() != picture.sha256:
        raise ValueError("Review digest differs from the registered picture")
    return frame


def _redraw_approval(root, project, candidate, original) -> RedrawApproval | None:
    lineage = artifact_closure(project, {candidate})
    if original is not None and (original == candidate or original not in lineage):
        raise ValueError("Pin the original in the redraw inputs")
    early = {key for key in lineage if project.artifacts[key].operation == EARLY}
    # An unedited 00a original must be reviewable before the user chooses one.
    if not early or (original is None and early == {candidate}):
        return None
    receipt = RedrawApproval.model_validate(gate(root, "early-redraw")["approvals"])
    selected = receipt.candidate
    if early != {selected} or (
        original is not None and selected not in artifact_closure(project, {original})
    ):
        raise ValueError("Compare only the selected 00a source and its derivatives")
    return receipt


def assess(root, review: Review):
    """Return blockers and reversible trials. A trial always needs a new whole review."""
    root = Path(root).resolve()
    project = load(root)
    candidate = review.candidate
    frame = _verify(root, project, candidate)
    source = review.original
    receipt = _redraw_approval(root, project, candidate.artifact, source.artifact if source else None)
    if receipt != review.redraw:
        raise ValueError("Redraw approval changed or missing. Prepare a fresh review for the current scope.")
    problems = candidate.problems()
    result = dict(review=review.model_dump(), blockers=problems, approval=False, external_requests=0)
    if source is None:
        return dict(result, next_step="revisit" if problems else "consider")

    if _verify(root, project, source) != frame:
        raise ValueError("Compare matching frames")

    parts = {key: change.advice() for key, change in review.changes.items()}
    regressions = sorted(set(problems) - source.problems().keys())
    whole = review.whole.advice()
    trials = [key for key, advice in parts.items() if advice == "try"]
    if not problems and whole == "try" and len(trials) == len(parts):
        action = "consider"
    elif trials and len(trials) < len(parts):
        action = "test-mix"
    elif whole == "compare" or "compare" in parts.values():
        action = "compare"
    else:
        action = "restore" if not source.problems() else "revisit"
    return dict(result, original_blockers=source.problems(), regressions=regressions,
                parts=parts, whole=whole, next_step=action)


def trial_selection(root, review, panel, original, candidate):
    """Replay the better controls from two registered FinishPanel SVG renders."""
    result = assess(root, review)
    if result["next_step"] != "test-mix":
        raise ValueError("No partial trial recommended")
    for picture, selection in ((review.original, original), (review.candidate, candidate)):
        if sha256(panel.render(selection).encode()).hexdigest() != picture.sha256:
            raise ValueError("Selection does not reproduce the reviewed SVG")
    changed = {k for k, v in candidate["values"].items() if original["values"][k] != v}
    if changed != result["parts"].keys():
        raise ValueError("Review exactly the changed controls")
    return panel.revise(original, **{k: candidate["values"][k] for k in changed
                                    if result["parts"][k] == "try"})


COMPOSITE_CHECKS = ("lead-preservation", "focus", "anatomy", "contact", "depth",
                    "lighting", "edges", "reversibility")


def template(root, candidate, original=None, *, composite=False):
    """Pin current files before the agent records observations."""
    project = load(root)

    def picture(key):
        if key not in project.artifacts:
            raise ValueError("Unknown artifact")
        asset = project.artifacts[key]
        cues = COMPOSITE_CHECKS if composite else ("required-cue",)
        return dict(artifact=key, revision=asset.revision, sha256=asset.sha256,
                    **{axis: finding.copy() for axis in AXES}, musts={k: finding.copy() for k in cues})

    finding = dict(verdict="uncertain", evidence="")
    result = dict(candidate=picture(candidate), user_preference=None)
    if original:
        result.update(original=picture(original), changes={"control": dict(
            effect="uncertain", evidence="", protected=finding.copy())},
            whole=dict(effect="uncertain", evidence="", protected=finding.copy()))
    receipt = _redraw_approval(root, project, candidate, original)
    if receipt is not None:
        result["redraw"] = receipt.model_dump()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--template", metavar="CANDIDATE")
    parser.add_argument("--against", metavar="ORIGINAL")
    parser.add_argument("--composite", action="store_true", help="Start with the RAC review questions")
    args = parser.parse_args()
    if (args.against or args.composite) and not args.template:
        parser.error("--against and --composite require --template")
    try:
        if args.template:
            report = template(args.root, args.template, args.against, composite=args.composite)
        else:
            report = assess(args.root, parse(Review, sys.stdin.buffer.read()))
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (StateError, ValueError, OSError) as error:
        sys.exit(str(error))
