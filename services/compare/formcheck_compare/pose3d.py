"""3D figure of the player around the hit (docs/3d-view-plan.md). Shown only, never judged.

This module finds the swing, picks about a second of frames and the player's box in each,
and turns the model's joints into a smooth, hip-centred figure. The model itself needs
PyTorch and over a gigabyte of memory, so it runs in ``pose3d_worker.py``, a process that
lives for one clip. A crash there cannot hurt the service, and the memory is given back.
"""

from __future__ import annotations

import importlib.util
import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Protocol

import numpy as np

from formcheck_compare.features import (
    FeatureError,
    FloatArray,
    SwingFeatures,
    extract_features,
)
from formcheck_compare.key_moments import (
    KEY_MOMENT_NAMES,
    SwingMoments,
    detect_moments,
    has_overhead_swing,
)
from formcheck_compare.schemas import POSE_3D_JOINT_IDS, Pose3D, Pose3DFrame, PoseData

log = logging.getLogger(__name__)

BEFORE_MS = 600.0
AFTER_MS = 400.0
SECTION_FPS = 30.0
MIN_STEP_MS = 0.9 * 1000.0 / SECTION_FPS  # tolerate timestamp jitter
ROUNDING_MS = 1.0  # timestamps are whole milliseconds
BOX_MARGIN = 0.15  # of the box height, on every side
MIN_BOX_POINTS = 10
LEFT_HIP, RIGHT_HIP = POSE_3D_JOINT_IDS.index(23), POSE_3D_JOINT_IDS.index(24)

MODEL_FILES = (
    "ckpt.pt",
    "config.yaml",
    "joint_info.npz",
    "joint_transform_matrix.npy",
    "skeleton_infos.pkl",
)
MODEL_PACKAGES = ("torch", "torchvision", "yaml")
WORKER = Path(__file__).with_name("pose3d_worker.py")
# All the worker is told about its surroundings. API keys and settings stay here.
# Keep SYSTEMDRIVE: without it Windows writes a "%SystemDrive%" folder where the app runs.
WORKER_ENVIRONMENT = (
    "PATH SYSTEMROOT SYSTEMDRIVE WINDIR TEMP TMP TMPDIR HOME USERPROFILE APPDATA LOCALAPPDATA "
    "LD_LIBRARY_PATH LANG LC_ALL"
).split()
GIVE_UP_EXTRA_SECONDS = 10.0
LOGGED_ERROR_CHARS = 2000


class NoSwing(Exception):
    """The clip has no overhead swing, or the moment of the hit cannot be trusted."""


class Pose3DError(Exception):
    """The 3D figure could not be made."""


class Pose3DMaker(Protocol):
    def make(self, video_path: Path, pose: PoseData) -> Pose3D: ...


def pose3d_available(model_dir: Path | None) -> bool:
    """The model's files and packages are there. Nothing is loaded."""
    if model_dir is None or not all((model_dir / name).is_file() for name in MODEL_FILES):
        return False
    return all(importlib.util.find_spec(name) is not None for name in MODEL_PACKAGES)


class SubprocessPose3DMaker:
    def __init__(
        self, model_dir: Path, *, timeout_seconds: float = 180.0, worker: Path = WORKER
    ) -> None:
        self._model_dir = model_dir
        self._timeout = timeout_seconds
        self._worker = worker

    def make(self, video_path: Path, pose: PoseData) -> Pose3D:
        features, moments = find_swing(pose)
        section = choose_section(features.times_ms, moments.contact_point)
        boxes = player_boxes(pose, features.times_ms, section)
        frames = [pose.frames[position].frame_index for position in section]
        camera = self._run(video_path, pose, frames, boxes)
        joints = np.round(smooth(finish(camera)), 1) + 0.0  # + 0.0 turns -0.0 into 0.0
        return Pose3D(
            video_id=pose.video_id,
            racket_side=features.hitting_side,
            contact_frame=pose.frames[moments.contact_point].frame_index,
            key_moments=section_moments(pose, features.times_ms, moments, section),
            frames=[
                Pose3DFrame(
                    frame_index=pose.frames[position].frame_index,
                    timestamp_ms=pose.frames[position].timestamp_ms,
                    joints=joints[row].tolist(),
                )
                for row, position in enumerate(section)
            ],
        )

    def _run(
        self, video_path: Path, pose: PoseData, frames: list[int], boxes: FloatArray
    ) -> FloatArray:
        """Raw joints from the worker, (frames, 12, 3) in cm from the camera."""
        job = {
            "video": str(video_path.resolve()),
            "model_dir": str(self._model_dir.resolve()),
            "width": pose.width,
            "height": pose.height,
            "give_up_seconds": self._timeout + GIVE_UP_EXTRA_SECONDS,
            "frames": [
                {"frame_index": frame, "box": box}
                for frame, box in zip(frames, boxes.tolist(), strict=True)
            ],
        }
        python, environment = _worker_python()
        try:
            # On a timeout, or any other exception, run() kills the process and waits for
            # it to end, so the video is no longer open when this returns.
            done = subprocess.run(
                [python, "-P", str(self._worker)],
                input=json.dumps(job).encode(),
                capture_output=True,
                timeout=self._timeout,
                env=environment,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        except subprocess.TimeoutExpired as exc:
            raise Pose3DError(f"the 3D worker took over {self._timeout:g} seconds") from exc
        except OSError as exc:
            raise Pose3DError("the 3D worker could not be started") from exc
        if done.returncode != 0:
            detail = done.stderr.decode("utf-8", "replace")[-LOGGED_ERROR_CHARS:]
            log.warning("the 3D worker stopped with code %s: %s", done.returncode, detail)
            raise Pose3DError("the 3D worker stopped with an error")
        return _parse(done.stdout, frames)


def _worker_python() -> tuple[str, dict[str, str]]:
    """This Python as one single process, and the bare environment to give it.

    In a Windows virtual environment ``python.exe`` only starts the real Python as a second
    process. Killing it could leave the real one holding the video for a moment, so that
    Windows refuses to delete it. Start the real one, the way ``multiprocessing`` does.
    """
    environment = {name: os.environ[name] for name in WORKER_ENVIRONMENT if name in os.environ}
    environment["PYTHONUTF8"] = "1"
    base = getattr(sys, "_base_executable", None)
    if sys.platform == "win32" and base and base != sys.executable:
        environment["__PYVENV_LAUNCHER__"] = sys.executable
        return base, environment
    return sys.executable, environment


def _parse(output: bytes, frames: list[int]) -> FloatArray:
    try:
        rows = json.loads(output)["frames"]
        returned = [row["frame_index"] for row in rows]
        joints = np.array([row["joints"] for row in rows], dtype=np.float64)
    except (ValueError, KeyError, TypeError) as exc:
        raise Pose3DError("the 3D worker gave an unreadable result") from exc
    if returned != frames or joints.shape != (len(frames), len(POSE_3D_JOINT_IDS), 3):
        raise Pose3DError("the 3D worker gave the wrong frames or joints")
    if not np.isfinite(joints).all():
        raise Pose3DError("the 3D worker gave numbers that are not usable")
    if (_hips(joints)[:, 2] <= 0).any():
        raise Pose3DError("the 3D worker put the player behind the camera")
    return joints


def find_swing(pose: PoseData) -> tuple[SwingFeatures, SwingMoments]:
    try:
        features = extract_features(pose)
    except FeatureError as exc:
        raise NoSwing(str(exc)) from exc
    if not has_overhead_swing(features):
        raise NoSwing("no overhead swing was found")
    moments = detect_moments(features)
    if "contact_point" in moments.unreliable:
        raise NoSwing("the moment of the hit is not reliable")
    return features, moments


def choose_section(times_ms: FloatArray, contact: int) -> list[int]:
    """Positions from 0.6 s before contact to 0.4 s after it, at up to 30 a second.

    Chosen outward from contact, so contact itself is always in.
    """
    now = float(times_ms[contact])

    def walk(positions: range, reach: float) -> list[int]:
        chosen: list[int] = []
        last = 0.0
        for position in positions:
            distance = abs(float(times_ms[position]) - now)
            if distance > reach + ROUNDING_MS:
                break
            if distance - last >= MIN_STEP_MS:
                chosen.append(position)
                last = distance
        return chosen

    before = walk(range(contact - 1, -1, -1), BEFORE_MS)
    after = walk(range(contact + 1, len(times_ms)), AFTER_MS)
    return [*reversed(before), contact, *after]


def player_boxes(pose: PoseData, times_ms: FloatArray, section: list[int]) -> FloatArray:
    """x, y, width, height in pixels for each frame of the section.

    Every joint with a position counts, however unsure: a guessed foot is still near the
    player. The box may reach outside the picture. A frame with too few joints borrows the
    box of the nearest frame in time, the earlier one if two are as near.
    """
    found: dict[int, FloatArray] = {}
    for position, frame in enumerate(pose.frames):
        points = np.array(
            [
                (mark.x * pose.width, mark.y * pose.height)
                for mark in frame.landmarks
                if mark.x is not None and mark.y is not None
            ],
            dtype=np.float64,
        ).reshape(-1, 2)
        points = points[np.isfinite(points).all(axis=1)]
        if len(points) >= MIN_BOX_POINTS:
            found[position] = _box(points)
    if not found:
        raise Pose3DError("the player's position is not known in any frame")
    return np.array(
        [found[min(found, key=lambda p: abs(times_ms[p] - times_ms[want]))] for want in section]
    )


def _box(points: FloatArray) -> FloatArray:
    low, high = points.min(axis=0), points.max(axis=0)
    margin = BOX_MARGIN * (high[1] - low[1])
    return np.concatenate([low - margin, high - low + 2 * margin])


def section_moments(
    pose: PoseData, times_ms: FloatArray, moments: SwingMoments, section: list[int]
) -> dict[str, int]:
    """Trusted key moments inside the section, each as the nearest frame that is in it."""
    result: dict[str, int] = {}
    for name in KEY_MOMENT_NAMES:
        position = moments.position(name)
        if name in moments.unreliable or not section[0] <= position <= section[-1]:
            continue
        nearest = min(section, key=lambda p: abs(times_ms[p] - times_ms[position]))
        result[name] = pose.frames[nearest].frame_index
    return result


def _hips(joints: FloatArray) -> FloatArray:
    return (joints[:, LEFT_HIP] + joints[:, RIGHT_HIP]) / 2.0


def finish(camera: FloatArray) -> FloatArray:
    """Camera joints (x right, y down, z away) -> hip-centred, y up, z towards the camera.

    Each frame is also turned so that the line from the camera to the hips becomes the z
    axis. Otherwise a player at the edge of the picture would look turned to one side.
    """
    hips = _hips(camera)
    turned = np.stack(
        [
            (joints - hip) @ _rotation_to_z(hip).T
            for joints, hip in zip(camera, hips, strict=True)
        ]
    )
    return turned * np.array([1.0, -1.0, -1.0])


def _rotation_to_z(direction: FloatArray) -> FloatArray:
    """The smallest rotation that takes a direction in front of the camera to +z."""
    unit = direction / np.linalg.norm(direction)
    x, y, _ = np.cross(unit, [0.0, 0.0, 1.0])
    cross = np.array([[0.0, 0.0, y], [0.0, 0.0, -x], [-y, x, 0.0]])
    return np.eye(3) + cross + cross @ cross / (1.0 + unit[2])


def smooth(joints: FloatArray) -> FloatArray:
    """A 3-frame median, then a Gaussian one frame wide. The ends repeat the edge frame.

    The same numbers as scipy's ``median_filter`` and ``gaussian_filter1d``, which the
    method was tested with, without adding scipy to the app.
    """
    padded = _pad(joints, 1)
    median = np.median(np.stack([padded[:-2], padded[1:-1], padded[2:]]), axis=0)
    radius = 4
    offsets = np.arange(-radius, radius + 1)
    weights = np.exp(-0.5 * offsets**2)
    weights /= weights.sum()
    padded = _pad(median, radius)
    result: Any = sum(
        weight * padded[i : i + len(joints)] for i, weight in enumerate(weights)
    )
    return np.asarray(result, dtype=np.float64)


def _pad(joints: FloatArray, count: int) -> FloatArray:
    return np.pad(joints, ((count, count), (0, 0), (0, 0)), mode="edge")
