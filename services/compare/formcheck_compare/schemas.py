"""Data shapes from design doc section 5.4.

Field names follow the doc. Two additions are marked: ``width``/``height`` on pose
output (needed to measure angles without aspect-ratio distortion) and
``key_moments`` on the comparison (the doc names one ``key_moment``; the diff
engine checks three).
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat

ShotType = Literal["smash", "clear"]
JobStatus = Literal["processing", "done", "failed"]
CheckStatus = Literal["ok", "fault", "not_assessed"]


class Landmark(BaseModel):
    """One MediaPipe landmark. ``x``/``y`` are normalized [0, 1]; ``z`` is relative depth.

    Undetected landmarks carry ``null`` coordinates and ``visibility`` 0.
    """

    model_config = ConfigDict(extra="forbid")

    name: str
    x: float | None
    y: float | None
    z: float | None
    visibility: float = Field(ge=0.0, le=1.0)


class PoseFrame(BaseModel):
    model_config = ConfigDict(extra="forbid")

    frame_index: int = Field(ge=0)
    timestamp_ms: int = Field(ge=0)
    landmarks: list[Landmark]


class PoseData(BaseModel):
    """Schema 1: raw pose output, per video."""

    model_config = ConfigDict(extra="forbid")

    video_id: str
    fps: float = Field(gt=0)
    frame_count: int = Field(ge=0)
    # Addition to the doc: pixel size, so angles can be measured in square units.
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    frames: list[PoseFrame]


class FrameMatch(BaseModel):
    user_frame: int = Field(ge=0)
    reference_frame: int = Field(ge=0)


class AlignmentOutput(BaseModel):
    """Schema 2: alignment output."""

    user_video_id: str
    reference_video_id: str
    frame_mapping: list[FrameMatch]


class KeyMoment(BaseModel):
    name: str
    user_frame: int
    reference_frame: int


class Difference(BaseModel):
    joint_or_segment: str
    metric: str
    key_moment: str
    user_value: float
    reference_value: float
    delta: float
    semantic_description: str
    # Fields used by retrieval; not in the doc's example, kept for traceability.
    fault_id: str
    fault_tags: list[str]
    phase: str
    severity: float = Field(ge=0.0)


class Check(BaseModel):
    """Outcome of one technique check, so "not judged" is never mistaken for "fine"."""

    fault_id: str
    label: str
    key_moment: str
    status: CheckStatus
    reason: str | None = None


class DiffOutput(BaseModel):
    """Schema 3: pose difference / semantic description."""

    comparison_id: str
    shot_type: ShotType
    key_moment: str
    key_moments: list[KeyMoment]
    differences: list[Difference]


class Tip(BaseModel):
    fault: str
    tip_text: str
    source_citations: list[str]
    grounded: bool


class TipOutput(BaseModel):
    """Schema 4: RAG/tip output."""

    comparison_id: str
    tips: list[Tip]


# ---- 3D view (docs/3d-view-plan.md) ---------------------------------------------

Pose3DStatus = Literal["processing", "done", "failed", "unavailable"]
Pose3DReason = Literal["off", "no_swing", "no_pose"]
# MediaPipe numbers of the joints in the 3D figure: shoulders, elbows, wrists, hips,
# knees, ankles, left before right.
POSE_3D_JOINT_IDS = (11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28)
Point3D = Annotated[list[FiniteFloat], Field(min_length=3, max_length=3)]


class Pose3DFrame(BaseModel):
    """Joints as [x, y, z] in cm from the hips: x right in the picture, y up, z to the camera."""

    model_config = ConfigDict(extra="forbid")

    frame_index: int = Field(ge=0)  # source video frame, numbered as in PoseFrame
    timestamp_ms: int = Field(ge=0)
    joints: list[Point3D] = Field(min_length=12, max_length=12)  # in joint_ids order


class Pose3D(BaseModel):
    """The 3D figure for the part of a clip around the hit. Shown only, never judged."""

    model_config = ConfigDict(extra="forbid")

    video_id: str
    racket_side: Literal["left", "right"]
    contact_frame: int = Field(ge=0)
    joint_ids: list[int] = Field(default_factory=lambda: list(POSE_3D_JOINT_IDS))
    # Trusted moments inside the section only; each value is a frame_index in ``frames``.
    key_moments: dict[str, int]
    frames: list[Pose3DFrame]


# ---- API payloads (section 5.3) -------------------------------------------------


class UploadResponse(BaseModel):
    video_id: str
    status: JobStatus


class PoseResponse(BaseModel):
    video_id: str
    status: JobStatus
    pose_data: PoseData | None = None
    error: str | None = None


class Pose3DResponse(BaseModel):
    video_id: str
    status: Pose3DStatus
    reason: Pose3DReason | None = None  # set only when unavailable
    pose_3d: Pose3D | None = None
    error: str | None = None


class CompareRequest(BaseModel):
    user_video_id: str
    reference_video_id: str


class CompareResponse(BaseModel):
    comparison_id: str
    status: JobStatus


class ComparisonResponse(BaseModel):
    comparison_id: str
    status: JobStatus
    user_video_id: str
    reference_video_id: str
    shot_type: ShotType
    key_moment: str | None = None
    key_moments: list[KeyMoment] = Field(default_factory=list)
    frame_mapping: list[FrameMatch] = Field(default_factory=list)
    differences: list[Difference] = Field(default_factory=list)
    checks: list[Check] = Field(default_factory=list)
    tips: list[Tip] = Field(default_factory=list)
    error: str | None = None


class ReferenceVideo(BaseModel):
    video_id: str
    shot_type: ShotType
    label: str
    # Addition to the doc: where the frontend can stream the reference footage.
    video_url: str
    # True when the person has not given consent, so only this computer may see it.
    private_use: bool = False


class ReferenceList(BaseModel):
    references: list[ReferenceVideo]


class AskRequest(BaseModel):
    question: str


class SessionSource(BaseModel):
    title: str
    source: str
    license: str
    url: str | None = None


class SessionPart(BaseModel):
    kind: Literal["warmup", "drill", "game", "cooldown"]
    name: str
    minutes: int
    steps: list[str]
    watch: str | None = None
    players: int = 1  # fewest people it needs
    kit: list[str] = Field(default_factory=list)
    sources: list[SessionSource] = Field(default_factory=list)


SessionPlayers = Literal["alone", "partner", "group"]
SessionLevel = Literal["beginner", "intermediate", "experienced"]


class PracticeSession(BaseModel):
    title: str
    summary: str
    minutes: int
    players: SessionPlayers
    level: SessionLevel | None = None
    note: str | None = None  # set when few drills fit the request
    picked_by: Literal["ai", "rules"]
    parts: list[SessionPart]


class PracticeRequest(BaseModel):
    """Options left out are read from the text, then fall back to 60 minutes with a partner."""

    request: str
    minutes: Literal[30, 60, 90] | None = None
    players: SessionPlayers | None = None
    level: SessionLevel | None = None


class PracticeResponse(BaseModel):
    kind: Literal["session", "injury", "none"]
    message: str | None = None
    urgent: str | None = None
    session: PracticeSession | None = None


class AskPassage(BaseModel):
    source_id: str
    title: str
    text: str
    source: str
    evidence_type: str | None = None
    license: str
    url: str | None = None


class AskResponse(BaseModel):
    kind: Literal["answer", "injury", "no_answer"]
    answer: str | None = None
    steps: list[str] = Field(default_factory=list)
    written_by: Literal["prepared", "ai"] | None = None
    message: str | None = None
    urgent: str | None = None
    note: str | None = None  # set when the sources disagree
    passages: list[AskPassage] = Field(default_factory=list)
    suggestion: str | None = None
    related: list[str] = Field(default_factory=list)  # other prepared questions that came close
    session: PracticeSession | None = None  # a practice session on the same subject
