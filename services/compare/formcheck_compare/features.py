"""Per-frame joint-angle features used by the aligner and the diff engine.

All features are measured in pixel space (x scaled by width, y by height) so angles
are not distorted by the frame's aspect ratio. Angles at joints are unsigned, which
makes them mirror-invariant: a left-handed user can be compared with a
right-handed reference. Lengths are divided by torso length so body size and
distance from the camera cancel out.

Low-visibility landmarks (common during the fast, blurred part of the smash) are
dropped and the resulting gaps are linearly interpolated, per design doc 5.4.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from formcheck_compare.schemas import PoseData

Side = Literal["left", "right"]
FloatArray = NDArray[np.float64]

MIN_VISIBILITY = 0.5
ELBOW_RANGE_MARGIN = 30.0  # degrees

FEATURE_NAMES: tuple[str, ...] = (
    "elbow_angle",
    "arm_elevation",
    "wrist_height",
    "trunk_lean",
    "shoulder_width",
    "knee_angle",
)


class FeatureError(Exception):
    """The pose sequence cannot support the comparison (safe to show users)."""


@dataclass(frozen=True)
class SwingFeatures:
    video_id: str
    fps: float
    hitting_side: Side
    frame_indexes: NDArray[np.int64]
    times_ms: FloatArray  # when each frame was filmed; the steps may be uneven
    values: dict[str, FloatArray]
    # Fraction of frames where each feature was measured rather than interpolated.
    coverage: dict[str, float]
    # Per-frame: was the feature measured (True) or filled by interpolation (False)?
    measured: dict[str, NDArray[np.bool_]]

    def measured_at(self, name: str, position: int) -> bool:
        """True if the feature was really measured on that exact frame."""
        return bool(self.measured[name][position])

    def at(self, name: str, position: int) -> float:
        return float(self.values[name][position])

    def matrix(self, names: tuple[str, ...], start: int = 0, stop: int | None = None) -> FloatArray:
        end = len(self.frame_indexes) if stop is None else stop
        return np.stack([self.values[name][start:end] for name in names], axis=1)

    def __len__(self) -> int:
        return len(self.frame_indexes)


def extract_features(pose: PoseData) -> SwingFeatures:
    if not pose.frames:
        raise FeatureError("No frames were found in the video.")
    names = [item.name for item in pose.frames[0].landmarks]
    index = {name: i for i, name in enumerate(names)}
    count = len(pose.frames)
    points = np.full((count, len(names), 2), np.nan)
    for f, frame in enumerate(pose.frames):
        for j, mark in enumerate(frame.landmarks):
            if mark.x is None or mark.y is None or mark.visibility < MIN_VISIBILITY:
                continue
            points[f, j, 0] = mark.x * pose.width
            points[f, j, 1] = mark.y * pose.height

    def p(name: str) -> FloatArray:
        return points[:, index[name], :]

    side = _hitting_side(
        p("left_wrist"),
        p("right_wrist"),
        _angle(p("left_shoulder"), p("left_elbow"), p("left_wrist")),
        _angle(p("right_shoulder"), p("right_elbow"), p("right_wrist")),
    )
    near = side  # landmarks of the hitting side
    shoulder, elbow, wrist = p(f"{near}_shoulder"), p(f"{near}_elbow"), p(f"{near}_wrist")
    hip = p(f"{near}_hip")
    shoulder_mid = (p("left_shoulder") + p("right_shoulder")) / 2.0
    hip_mid = (p("left_hip") + p("right_hip")) / 2.0
    torso = _norm(shoulder_mid - hip_mid)
    torso_length = float(np.nanmedian(torso)) if np.isfinite(torso).any() else float("nan")
    if not np.isfinite(torso_length) or torso_length <= 0:
        raise FeatureError("Shoulders and hips were not visible; film the whole body side-on.")

    knee_left = _angle(p("left_hip"), p("left_knee"), p("left_ankle"))
    knee_right = _angle(p("right_hip"), p("right_knee"), p("right_ankle"))
    raw: dict[str, FloatArray] = {
        "elbow_angle": _angle(shoulder, elbow, wrist),
        "arm_elevation": _angle(hip, shoulder, elbow),
        # Positive when the wrist is above the shoulder line (image y grows downward).
        "wrist_height": (shoulder_mid[:, 1] - wrist[:, 1]) / torso_length,
        "trunk_lean": _lean(hip_mid, shoulder_mid),
        # Apparent shoulder width shrinks/grows as the trunk turns relative to a side-on camera.
        "shoulder_width": _norm(p("left_shoulder") - p("right_shoulder")) / torso_length,
        "knee_angle": np.fmin(knee_left, knee_right),
    }
    values: dict[str, FloatArray] = {}
    coverage: dict[str, float] = {}
    measured: dict[str, NDArray[np.bool_]] = {}
    for name in FEATURE_NAMES:
        series = raw[name]
        valid = np.isfinite(series)
        measured[name] = valid
        coverage[name] = float(valid.mean())
        if not valid.any():
            if name in ("elbow_angle", "wrist_height", "arm_elevation"):
                raise FeatureError("The hitting arm was not visible in any frame.")
            values[name] = np.full(count, np.nan)
            continue
        values[name] = _interpolate(series)
    return SwingFeatures(
        video_id=pose.video_id,
        fps=_sampled_fps(pose),
        hitting_side=side,
        frame_indexes=np.array([frame.frame_index for frame in pose.frames], dtype=np.int64),
        times_ms=_frame_times_ms(pose),
        values=values,
        coverage=coverage,
        measured=measured,
    )


def _sampled_fps(pose: PoseData) -> float:
    """Rate of the pose frames themselves (the extractor may skip source frames)."""
    if len(pose.frames) < 2:
        return pose.fps
    span_ms = pose.frames[-1].timestamp_ms - pose.frames[0].timestamp_ms
    if span_ms <= 0:
        return pose.fps
    return (len(pose.frames) - 1) * 1000.0 / span_ms


def _frame_times_ms(pose: PoseData) -> FloatArray:
    """Timestamps, or evenly spaced times if they never advance (as in _sampled_fps)."""
    times = np.array([frame.timestamp_ms for frame in pose.frames], dtype=np.float64)
    if times[-1] > times[0]:
        return times
    return np.arange(len(times), dtype=np.float64) * 1000.0 / pose.fps


def _hitting_side(
    left_wrist: FloatArray,
    right_wrist: FloatArray,
    left_elbow_angle: FloatArray,
    right_elbow_angle: FloatArray,
) -> Side:
    """Pick the racket arm.

    The primary cue is elbow-flexion range: the racket elbow folds deeply into the
    racket-up position and then extends, while the non-racket arm stays fairly
    straight even when it is raised to sight the shuttle. If the ranges are
    similar, fall back to wrist path length, then to peak wrist height. Those
    cues are weaker because the racket wrist often drops out of tracking at its
    fastest, highest point.
    """
    if not (np.isfinite(left_wrist).any() or np.isfinite(right_wrist).any()):
        raise FeatureError("Neither wrist was visible; film the whole body side-on.")
    left_range, right_range = _range(left_elbow_angle), _range(right_elbow_angle)
    if abs(left_range - right_range) >= ELBOW_RANGE_MARGIN:
        return "left" if left_range > right_range else "right"
    left_path, right_path = _path_length(left_wrist), _path_length(right_wrist)
    if left_path != right_path:
        return "left" if left_path > right_path else "right"
    return "left" if _peak_height(left_wrist) > _peak_height(right_wrist) else "right"


def _path_length(points: FloatArray) -> float:
    return float(np.nansum(_norm(np.diff(points, axis=0))))


def _range(series: FloatArray) -> float:
    valid = series[np.isfinite(series)]
    return float(valid.max() - valid.min()) if valid.size else 0.0


def _peak_height(points: FloatArray) -> float:
    y = points[:, 1]
    valid = y[np.isfinite(y)]
    return float(-valid.min()) if valid.size else -np.inf


def _norm(vector: FloatArray) -> FloatArray:
    return np.sqrt(np.sum(vector * vector, axis=-1))


def _angle(a: FloatArray, b: FloatArray, c: FloatArray) -> FloatArray:
    """Unsigned angle ABC in degrees (180 = straight)."""
    ba = a - b
    bc = c - b
    denom = _norm(ba) * _norm(bc)
    with np.errstate(invalid="ignore", divide="ignore"):
        cosine = np.sum(ba * bc, axis=-1) / denom
    return np.degrees(np.arccos(np.clip(cosine, -1.0, 1.0)))


def _lean(hip_mid: FloatArray, shoulder_mid: FloatArray) -> FloatArray:
    """Unsigned angle of the trunk from vertical, in degrees."""
    d = shoulder_mid - hip_mid
    return np.degrees(np.arctan2(np.abs(d[:, 0]), -d[:, 1]))


def _interpolate(series: FloatArray) -> FloatArray:
    valid = np.isfinite(series)
    positions = np.arange(len(series))
    return np.interp(positions, positions[valid], series[valid]).astype(np.float64)


def smooth(series: FloatArray, width: int = 3) -> FloatArray:
    if width <= 1 or len(series) < width:
        return series
    kernel = np.ones(width) / width
    padded = np.pad(series, (width // 2, width - 1 - width // 2), mode="edge")
    return np.convolve(padded, kernel, mode="valid")
