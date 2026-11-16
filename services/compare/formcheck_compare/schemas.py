"""Data shapes from design doc section 5.4.

Field names follow the doc. Two additions are marked: ``width``/``height`` on pose
output (needed to measure angles without aspect-ratio distortion) and
``key_moments`` on the comparison (the doc names one ``key_moment``; the diff
engine checks three).
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ShotType = Literal["smash", "clear"]
JobStatus = Literal["processing", "done", "failed"]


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


# ---- API payloads (section 5.3) -------------------------------------------------


class UploadResponse(BaseModel):
    video_id: str
    status: JobStatus


class PoseResponse(BaseModel):
    video_id: str
    status: JobStatus
    pose_data: PoseData | None = None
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
    tips: list[Tip] = Field(default_factory=list)
    error: str | None = None


class ReferenceVideo(BaseModel):
    video_id: str
    shot_type: ShotType
    label: str
    # Addition to the doc: where the frontend can stream the reference footage.
    video_url: str


class ReferenceList(BaseModel):
    references: list[ReferenceVideo]
