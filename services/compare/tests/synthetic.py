"""Synthetic side-on overhead swings for tests (no video or model needed).

A stick figure is posed in pixel space and converted to the schema-1 pose format.
Parameters let tests inject specific technique differences.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from formcheck_compare.schemas import Landmark, PoseData, PoseFrame

NAMES = (
    "nose left_eye_inner left_eye left_eye_outer right_eye_inner right_eye right_eye_outer "
    "left_ear right_ear mouth_left mouth_right left_shoulder right_shoulder left_elbow "
    "right_elbow left_wrist right_wrist left_pinky right_pinky left_index right_index "
    "left_thumb right_thumb left_hip right_hip left_knee right_knee left_ankle right_ankle "
    "left_heel right_heel left_foot_index right_foot_index"
).split()

WIDTH, HEIGHT = 1280, 720


@dataclass
class Swing:
    fps: float = 30.0
    swing_seconds: float = 1.2
    idle_before: int = 10
    idle_after: int = 10
    contact_elbow: float = 170.0  # elbow angle at contact (180 = straight)
    contact_elevation: float = 172.0  # arm elevation at contact (180 = straight up)
    prep_elevation: float = 115.0
    prep_knee: float = 135.0
    rotation: float = 30.0  # shoulder half-width change (px) racket-up -> contact
    follow_elevation: float = 40.0
    scale: float = 1.0  # body size / distance from camera
    left_handed: bool = False
    dropout: tuple[int, int] | None = None  # frames with low hitting-arm visibility
    off_arm_raise: float = 35.0  # non-racket arm elevation at racket-up (raised to sight)
    # What the dropout hides: "side" (every joint on the racket side), "wrist", "elbow",
    # "both", or "body" (nobody found, so no positions at all, as the real extractor says).
    lost: str = "side"


LOST_JOINTS = {
    "wrist": ("right_wrist",),
    "elbow": ("right_elbow",),
    "both": ("right_wrist", "right_elbow"),
    "body": NAMES,
}


def _is_lost(s: Swing, frame: int, source: str) -> bool:
    if not s.dropout or not s.dropout[0] <= frame < s.dropout[1]:
        return False
    return "right_" in source if s.lost == "side" else source in LOST_JOINTS[s.lost]


# Key poses: (phase t, elevation, elbow, knee, shoulder half-width)
def _keys(s: Swing) -> list[tuple[float, float, float, float, float]]:
    return [
        (0.0, 20.0, 160.0, 170.0, 25.0),
        (0.55, s.prep_elevation, 70.0, s.prep_knee, 8.0),
        (0.8, s.contact_elevation, s.contact_elbow, 168.0, 8.0 + s.rotation),
        (1.0, s.follow_elevation, 150.0, 170.0, 25.0),
    ]


def _interp(t: float, keys: list[tuple[float, ...]], column: int) -> float:
    for a, b in zip(keys, keys[1:], strict=False):
        if a[0] <= t <= b[0]:
            u = (t - a[0]) / (b[0] - a[0])
            u = 0.5 - 0.5 * math.cos(math.pi * u)  # ease in/out
            return a[column] + (b[column] - a[column]) * u
    return keys[-1][column] if t > keys[-1][0] else keys[0][column]


def _limb(origin: tuple[float, float], elevation: float, length: float) -> tuple[float, float]:
    rad = math.radians(elevation)
    return origin[0] + length * math.sin(rad), origin[1] + length * math.cos(rad)


def make_pose(video_id: str, swing: Swing | None = None) -> PoseData:
    s = swing or Swing()
    keys = _keys(s)
    swing_frames = int(round(s.swing_seconds * s.fps))
    total = s.idle_before + swing_frames + s.idle_after
    k = s.scale
    frames: list[PoseFrame] = []
    for f in range(total):
        t = min(max((f - s.idle_before) / max(swing_frames - 1, 1), 0.0), 1.0)
        elevation = _interp(t, keys, 1)
        elbow_angle = _interp(t, keys, 2)
        off_keys = [(0.0, 35.0), (0.55, s.off_arm_raise), (0.8, 35.0), (1.0, 35.0)]
        off_elevation = _interp(t, off_keys, 1)
        knee = _interp(t, keys, 3)
        half = _interp(t, keys, 4) * k
        hip_mid = (640.0, 500.0)
        shoulder_mid = (640.0, 500.0 - 120.0 * k)
        pts: dict[str, tuple[float, float]] = {}
        pts["right_shoulder"] = (shoulder_mid[0] + half, shoulder_mid[1])
        pts["left_shoulder"] = (shoulder_mid[0] - half, shoulder_mid[1])
        pts["right_hip"] = (hip_mid[0] + 12 * k, hip_mid[1])
        pts["left_hip"] = (hip_mid[0] - 12 * k, hip_mid[1])
        # Hitting arm (right): upper arm then forearm bent by (180 - elbow).
        shoulder = pts["right_shoulder"]
        elbow = _limb(shoulder, elevation, 60 * k)
        wrist = _limb(elbow, elevation + (180.0 - elbow_angle), 55 * k)
        pts["right_elbow"], pts["right_wrist"] = elbow, wrist
        # Non-hitting arm hangs low.
        l_elbow = _limb(pts["left_shoulder"], -off_elevation, 60 * k)
        pts["left_elbow"], pts["left_wrist"] = (
            l_elbow,
            _limb(l_elbow, -off_elevation + 15.0, 55 * k),
        )
        bend = (180.0 - knee) / 2.0  # thigh forward, shin back: hip-knee-ankle = knee
        for side in ("left", "right"):
            hip = pts[f"{side}_hip"]
            knee_pt = _limb(hip, bend, 110 * k)
            ankle = _limb(knee_pt, -bend, 110 * k)
            pts[f"{side}_knee"], pts[f"{side}_ankle"] = knee_pt, ankle
            pts[f"{side}_heel"] = (ankle[0] - 8, ankle[1] + 5)
            pts[f"{side}_foot_index"] = (ankle[0] + 15, ankle[1] + 8)
        head = (shoulder_mid[0] + 8 * k, shoulder_mid[1] - 45 * k)
        landmarks: list[Landmark] = []
        for name in NAMES:
            source = name
            if s.left_handed:
                source = name.replace("left", "@").replace("right", "left").replace("@", "right")
            x, y = pts.get(source, head)
            if source.endswith(("pinky", "index", "thumb")) and "foot" not in source:
                x, y = pts[f"{source.split('_')[0]}_wrist"]
            lost = _is_lost(s, f, source)
            if lost and s.lost == "body":
                landmarks.append(Landmark(name=name, x=None, y=None, z=None, visibility=0.0))
                continue
            visibility = 0.1 if lost else 0.95
            if s.left_handed:
                x = WIDTH - x
            landmarks.append(
                Landmark(name=name, x=x / WIDTH, y=y / HEIGHT, z=0.0, visibility=visibility)
            )
        frames.append(
            PoseFrame(frame_index=f, timestamp_ms=int(round(f * 1000 / s.fps)), landmarks=landmarks)
        )
    return PoseData(
        video_id=video_id,
        fps=s.fps,
        frame_count=len(frames),
        width=WIDTH,
        height=HEIGHT,
        frames=frames,
    )
