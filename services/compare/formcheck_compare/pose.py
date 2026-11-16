"""Pose Detector component: video file -> landmark sequence (schema 1).

Frames are decoded one at a time, sampled down to about ``TARGET_FPS``, shrunk so
the long edge is at most ``MAX_EDGE`` pixels, and sent to MediaPipe in small
batches. A long high-resolution phone clip therefore never sits in memory all at
once. Normalized landmark coordinates are unaffected by the resize.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

import numpy as np

from formcheck_compare.schemas import Landmark, PoseData, PoseFrame

if TYPE_CHECKING:
    from numpy.typing import NDArray

TARGET_FPS = 30.0
MAX_EDGE = 640
BATCH_FRAMES = 120
MAX_FRAMES = 900  # 30 s at the sampled rate


class PoseExtractionError(Exception):
    """Raised with a message that is safe to show to the user."""


class PoseExtractor(Protocol):
    def extract(self, video_path: Path, video_id: str) -> PoseData: ...


class MediaPipeExtractor:
    """Runs MediaPipe Pose Landmarker via ``formcheck_pose``."""

    def __init__(
        self,
        model_path: Path,
        *,
        backend_factory: Callable[[Any], Any] | None = None,
        max_frames: int = MAX_FRAMES,
    ) -> None:
        from formcheck_pose.mediapipe_estimator import MediaPipePoseEstimator

        self._estimator = MediaPipePoseEstimator(model_path, backend_factory=backend_factory)
        self._max_frames = max_frames

    def extract(self, video_path: Path, video_id: str) -> PoseData:
        import cv2
        from formcheck_pose.mediapipe_estimator import PoseEstimationError

        capture = cv2.VideoCapture(str(video_path))
        if not capture.isOpened():
            raise PoseExtractionError("The video could not be opened.")
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0.0)
        if fps <= 0:
            capture.release()
            raise PoseExtractionError("The video frame rate could not be read.")
        step = max(1, int(round(fps / TARGET_FPS)))
        frames: list[PoseFrame] = []
        batch_images: list[NDArray[np.uint8]] = []
        batch_sources: list[int] = []
        size: tuple[int, int] | None = None

        def flush() -> None:
            if not batch_images:
                return
            stamps = [_timestamp(index, fps) for index in batch_sources]
            try:
                sequence = self._estimator.infer(video_path, stamps, frames=batch_images)
            except PoseEstimationError as exc:
                raise PoseExtractionError(exc.safe_message) from exc
            for source, frame in zip(batch_sources, sequence.frames, strict=True):
                frames.append(_convert(source, frame))
            batch_images.clear()
            batch_sources.clear()

        source = 0
        try:
            while True:
                ok, bgr = capture.read()
                if not ok or bgr is None:
                    break
                if source % step == 0:
                    if size is None:
                        size = (int(bgr.shape[1]), int(bgr.shape[0]))
                    if len(frames) + len(batch_images) >= self._max_frames:
                        raise PoseExtractionError(
                            "The clip is too long; trim it to a single swing (under 30 s)."
                        )
                    batch_images.append(_prepare(bgr))
                    batch_sources.append(source)
                    if len(batch_images) >= BATCH_FRAMES:
                        flush()
                source += 1
            flush()
        finally:
            capture.release()
        if not frames or size is None:
            raise PoseExtractionError("The video has no readable frames.")
        return PoseData(
            video_id=video_id,
            fps=fps,
            frame_count=len(frames),
            width=size[0],
            height=size[1],
            frames=frames,
        )


def _timestamp(source_index: int, fps: float) -> int:
    return int(round(source_index * 1000.0 / fps))


def _prepare(bgr: Any) -> NDArray[np.uint8]:
    import cv2

    height, width = bgr.shape[:2]
    scale = MAX_EDGE / max(height, width)
    if scale < 1.0:
        bgr = cv2.resize(
            bgr,
            (int(round(width * scale)), int(round(height * scale))),
            interpolation=cv2.INTER_AREA,
        )
    return np.asarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB), dtype=np.uint8)


def _convert(source_index: int, frame: Any) -> PoseFrame:
    """formcheck_pose frame -> schema-1 frame indexed by the source video frame."""
    return PoseFrame(
        frame_index=source_index,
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
