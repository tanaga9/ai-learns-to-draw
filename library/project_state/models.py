"""Strict records for a single drawing project. IDs are keys in the manifest."""
from graphlib import CycleError, TopologicalSorter
from pathlib import PurePosixPath, PureWindowsPath
from typing import Annotated, Literal

from pydantic import (
    BaseModel, ConfigDict, Field, JsonValue, PositiveInt, StringConstraints,
    field_validator, model_validator,
)

ID = Annotated[str, StringConstraints(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$")]
Text = Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]
Revision = PositiveInt
Digest = Annotated[str, StringConstraints(pattern=r"^[0-9a-f]{64}$")]
Sharing = Literal["local", "public"]
Reviewer = Literal["agent", "human", "automated"]
Verdict = Literal["keep", "revise", "reject", "uncertain"]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Frame(Model):
    width: PositiveInt
    height: PositiveInt


class Crop(Frame):
    x: int = Field(ge=0)
    y: int = Field(ge=0)


class Artifact(Model):
    revision: Revision
    path: Text
    sha256: Digest
    inputs: dict[ID, Revision]
    operation: Text
    settings: dict[str, JsonValue]
    tool_version: Text
    frame: Frame
    sharing: Sharing = "local"

    @field_validator("path")
    @classmethod
    def relative_path(cls, value):
        path = PurePosixPath(value)
        if (not path.parts or path.is_absolute() or PureWindowsPath(value).drive
                or "\\" in value or ".." in path.parts or "\x00" in value
                or path.as_posix() != value or value == "project-state.json"):
            raise ValueError("Use a project-relative asset path")
        return value


class Reference(Model):
    source: ID
    source_revision: Revision
    crop: Crop | None = None
    permitted: list[ID]
    excluded: list[ID]
    sharing: Sharing = "local"
    reviewer: Reviewer | None = None
    feedback: Text | None = None
    subject: list[Text] = Field(default_factory=list)
    angle: list[Text] = Field(default_factory=list)
    feature: list[Text] = Field(default_factory=list)

    @model_validator(mode="after")
    def feedback_source(self):
        if self.feedback and not self.reviewer:
            raise ValueError("Feedback needs a reviewer")
        return self


class Goal(Model):
    revision: Revision
    scope: Literal["local", "relational", "global"]
    effect: Text
    parts: list[ID]
    references: dict[ID, ID] = Field(default_factory=dict)  # reference ID -> intended use
    check: Text
    reopen_if: Text


class Attempt(Model):
    goal: ID
    backend: ID
    guide: ID | None = None
    guide_revision: Revision | None = None
    state: Literal["prepared", "submitted", "unknown", "completed", "failed"]
    output: ID | None = None

    @model_validator(mode="after")
    def completed_output(self):
        if self.goal == "early-txt2img":
            if self.guide is not None or self.guide_revision is not None:
                raise ValueError("Text-only attempts have no image guide")
        elif self.guide is None or self.guide_revision is None:
            raise ValueError("Record the guide and its revision")
        if (self.state == "completed") != (self.output is not None):
            raise ValueError("Only a completed attempt has a result and it must have one")
        return self


class EarlyUse(Model):
    route: Literal["deliver", "redraw"]
    change: Text | None = None
    preserve: Text | None = None

    @model_validator(mode="after")
    def check_scope(self):
        if self.route == "redraw" and not (self.change and self.preserve):
            raise ValueError("Describe the correction and protected features")
        if self.route == "deliver" and (self.change or self.preserve):
            raise ValueError("Delivery covers the unchanged original only")
        return self


class RecordRequest(Model):
    request_id: ID
    expected_revision: Revision
    expected_approval_digest: Digest | None = None
    goal: ID
    evidence: list[ID]
    reviewer: Reviewer
    observation: Text
    decision: Verdict
    reason: Text
    question: Text | None = None
    early: EarlyUse | None = None

    @model_validator(mode="after")
    def check_request(self):
        if self.goal == "early-txt2img" and self.decision == "keep":
            if not self.early or len(self.evidence) != 1 or self.question or self.reviewer == "automated":
                raise ValueError("Specify one reviewed original and its intended use")
        elif self.early:
            raise ValueError("Early use belongs to a 00a keep decision")
        if not self.evidence and self.goal != "direction":
            raise ValueError("Cite evidence for this goal")
        if len(set(self.evidence)) != len(self.evidence):
            raise ValueError("Duplicate evidence ID")
        if self.decision == "uncertain" and not self.question:
            raise ValueError("An uncertain decision needs an open question")
        return self


class Decision(Model):
    request: RecordRequest
    goal_revision: Revision
    artifacts: dict[ID, Revision]
    revision: Revision
    approval_digest: Digest | None = None


class Production(Model):
    use_3d: bool
    early_txt2img: bool = False
    exploration_only: bool = False
    open_questions: list[Text]
    render: ID | None = None
    concept: ID | None = None


class Project(Model):
    version: int = Field(ge=1, le=1)
    revision: Revision
    goals: dict[ID, Goal] = Field(min_length=1)
    artifacts: dict[ID, Artifact]
    production: Production | None = None
    references: dict[ID, Reference] = Field(default_factory=dict)
    attempts: dict[ID, Attempt] = Field(default_factory=dict)
    decisions: list[Decision] = Field(default_factory=list)

    def order(self):
        graph = {key: asset.inputs.keys() for key, asset in self.artifacts.items()}
        return list(TopologicalSorter(graph).static_order())

    @model_validator(mode="after")
    def validate_links(self):
        def check_revision(key, revision):
            if key not in self.artifacts or revision > self.artifacts[key].revision:
                raise ValueError("Unknown artifact revision")

        paths = set()
        for asset in self.artifacts.values():
            if asset.path in paths:
                raise ValueError("Use one artifact ID per path")
            paths.add(asset.path)
            for key, rev in asset.inputs.items():
                check_revision(key, rev)
        try:
            self.order()
        except CycleError as exc:
            raise ValueError("Cyclic artifact inputs") from exc
        for ref in self.references.values():
            check_revision(ref.source, ref.source_revision)
            source = self.artifacts[ref.source]
            # Only the current frame is available. A stale pin is handled per goal.
            if ref.source_revision != source.revision:
                continue
            frame, crop = source.frame, ref.crop
            if crop and (crop.x + crop.width > frame.width or crop.y + crop.height > frame.height):
                raise ValueError("Crop exceeds source frame")
        for key, goal in self.goals.items():
            if not goal.parts and not (self.production and (
                    key == "direction" or (key == "early-txt2img" and goal.scope == "global"))):
                raise ValueError("Only direction and a pending 00a round can start without images")
            if len(goal.parts) != len(set(goal.parts)):
                raise ValueError("Duplicate goal part")
            if set(goal.parts) - self.artifacts.keys() or goal.references.keys() - self.references.keys():
                raise ValueError("Unknown goal part or reference")
        if self.production and self.production.concept:
            direction = self.goals.get("direction")
            if self.production.exploration_only:
                raise ValueError("Select a concept in the production brief after exploration")
            if not direction or self.production.concept not in direction.parts:
                raise ValueError("The selected concept must be a part of the direction goal")
        for attempt in self.attempts.values():
            if attempt.guide is not None:
                check_revision(attempt.guide, attempt.guide_revision)
            if attempt.goal not in self.goals or (attempt.output and attempt.output not in self.artifacts):
                raise ValueError("Unknown attempt goal or output")
        previous, seen = 0, set()
        for entry in self.decisions:
            req = entry.request
            if (req.request_id in seen or entry.revision != req.expected_revision + 1
                    or not previous < entry.revision <= self.revision):
                raise ValueError("Duplicate request or inconsistent decision revision")
            if req.goal not in self.goals or entry.goal_revision > self.goals[req.goal].revision:
                raise ValueError("Unknown goal revision")
            if set(req.evidence) - entry.artifacts.keys():
                raise ValueError("Evidence absent from decision snapshot")
            for key, rev in entry.artifacts.items():
                check_revision(key, rev)
            previous = entry.revision
            seen.add(req.request_id)
        return self


class ArtifactView(Model):
    revision: Revision
    path: Text
    sharing: Sharing


class ReferenceView(Model):
    source: ID
    source_revision: Revision
    use: ID
    crop: Crop | None
    sharing: Sharing


class Status(Model):
    revision: Revision
    goal: ID
    scope: Literal["local", "relational", "global"]
    goal_revision: Revision
    effect: Text
    check: Text
    reopen_if: Text
    parts: list[ID]
    state: Verdict | Literal["needs_review", "needs_evidence", "blocked"]
    next: Text
    issues: dict[ID, Text]
    changed: list[ID]
    artifacts: dict[ID, ArtifactView]
    references: dict[ID, ReferenceView]
    attempts: dict[ID, Attempt]
    blocked: list[ID]
    last_decision: Decision | None
    current_decisions: dict[Reviewer, Decision]
    approval_digest: Digest | None = None
    unresolved_human_rejection: Decision | None
    external_requests: Literal[0] = 0


class Impact(Model):
    revision: Revision
    change: ID
    input_revision: Revision
    rebuild: list[ID]
    recheck: list[ID]
    unaffected: list[ID]
    external_requests: Literal[0] = 0
