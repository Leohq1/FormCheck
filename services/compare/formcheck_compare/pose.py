"""Pose Detector component: video file -> landmark sequence (schema 1)."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from formcheck_compare.schemas import Landmark, PoseData, PoseFrame


class PoseExtractionError(Exception):
    """Raised with a message that is safe to show to the user."""


class PoseExtractor(Protocol):
    def extract(self, video_path: Path, video_id: str) -> PoseData: ...


def probe_video(video_path: Path) -> tuple[float, int, int, int]:
    """Return (fps, frame_count, width, height) using OpenCV."""
    import cv2

    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise PoseExtractionError("The video could not be opened.")
    try:
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
        frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
        height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    finally:
        capture.release()
    if fps <= 0 or frames <= 0 or width <= 0 or height <= 0:
        raise PoseExtractionError("The video has no readable frames.")
    return fps, frames, width, height


class MediaPipeExtractor:
    """Runs MediaPipe Pose Landmarker on every frame via ``formcheck_pose``."""

    def __init__(self, model_path: Path, max_frames: int = 1800) -> None:
        from formcheck_pose.mediapipe_estimator import MediaPipePoseEstimator

        self._estimator = MediaPipePoseEstimator(model_path)
        self._max_frames = max_frames

    def extract(self, video_path: Path, video_id: str) -> PoseData:
        from formcheck_pose.mediapipe_estimator import PoseEstimationError

        fps, frame_count, width, height = probe_video(video_path)
        if frame_count > self._max_frames:
            raise PoseExtractionError(
                f"The clip is too long ({frame_count} frames); trim it to one swing."
            )
        timestamps = _timestamps(fps, frame_count)
        try:
            sequence = self._estimator.infer(video_path, timestamps)
        except PoseEstimationError as exc:
            raise PoseExtractionError(exc.safe_message) from exc
        frames: list[PoseFrame] = []
        for frame in sequence.frames:
            frames.append(
                PoseFrame(
                    frame_index=frame.index,
                    timestamp_ms=frame.timestamp_ms,
                    landmarks=[
                        Landmark(
                            name=item.name.value,
                            x=item.x if item.available else None,
                            y=item.y if item.available else None,
                            z=item.relative_z if item.available else None,
                            visibility=(item.visibility or 0.0) if item.available else 0.0,
                        )
                        for item in frame.landmarks
                    ],
                )
            )
        return PoseData(
            video_id=video_id,
            fps=fps,
            frame_count=len(frames),
            width=width,
            height=height,
            frames=frames,
        )


def _timestamps(fps: float, frame_count: int) -> list[int]:
    stamps: list[int] = []
    previous = -1
    for index in range(frame_count):
        stamp = int(round(index * 1000.0 / fps))
        if stamp <= previous:
            stamp = previous + 1
        stamps.append(stamp)
        previous = stamp
    return stamps
