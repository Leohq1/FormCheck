"""MediaPipeExtractor decoding path, with MediaPipe replaced by a fake backend."""

from pathlib import Path

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2")

from formcheck_compare import pose as pose_module  # noqa: E402
from formcheck_compare.pose import MediaPipeExtractor, PoseExtractionError  # noqa: E402
from formcheck_pose.landmarks import BackendLandmark  # noqa: E402
from formcheck_pose.mediapipe_estimator import BackendPose, BackendResult  # noqa: E402


class FakeBackend:
    def __init__(self, log: list[tuple[int, tuple[int, ...]]]) -> None:
        self.log = log

    def detect(self, image, timestamp_ms):
        self.log.append((timestamp_ms, image.shape))
        mark = BackendLandmark(x=0.5, y=0.5, z=0.0, visibility=0.9, presence=0.9)
        return BackendResult([BackendPose([mark] * 33)])

    def close(self):
        pass


def _clip(path: Path, width: int, height: int, fps: float, frames: int) -> Path:
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    assert writer.isOpened()
    for index in range(frames):
        image = np.full((height, width, 3), index % 255, dtype=np.uint8)
        writer.write(image)
    writer.release()
    return path


@pytest.fixture
def model(tmp_path: Path) -> Path:
    path = tmp_path / "model.task"
    path.write_bytes(b"not a real model")
    return path


def test_high_res_high_fps_clip_is_downsampled_and_batched(tmp_path, model, monkeypatch):
    monkeypatch.setattr(pose_module, "BATCH_FRAMES", 10)
    log: list = []
    builds: list = []

    def factory(build):
        builds.append(build)
        return FakeBackend(log)

    clip = _clip(tmp_path / "clip.mp4", 1920, 1080, 120.0, 50)
    data = MediaPipeExtractor(model, backend_factory=factory).extract(clip, "vid_x")

    assert (data.width, data.height) == (1920, 1080)
    assert data.fps == pytest.approx(120.0)
    # Every second source frame is sampled; indexes refer to the source video.
    assert [f.frame_index for f in data.frames] == list(range(0, 50, 2))
    assert data.frames[1].timestamp_ms == 17
    # Frames reach MediaPipe at most 640 px on the long edge, in batches.
    assert all(max(shape[:2]) <= 640 for _, shape in log)
    assert len(builds) == 3
    first = data.frames[0].landmarks[0]
    assert (first.x, first.y, first.visibility) == (0.5, 0.5, pytest.approx(0.9))


def test_overlong_clip_is_rejected(tmp_path, model):
    clip = _clip(tmp_path / "long.mp4", 320, 240, 30.0, 40)  # 1.33 s
    extractor = MediaPipeExtractor(
        model, backend_factory=lambda build: FakeBackend([]), max_seconds=1.0
    )
    with pytest.raises(PoseExtractionError, match="too long"):
        extractor.extract(clip, "vid_y")


def test_unreadable_file_is_rejected(tmp_path, model):
    bad = tmp_path / "bad.mp4"
    bad.write_bytes(b"not a video")
    extractor = MediaPipeExtractor(model, backend_factory=lambda build: FakeBackend([]))
    with pytest.raises(PoseExtractionError):
        extractor.extract(bad, "vid_z")


def test_60_fps_footage_keeps_every_frame(tmp_path, model):
    clip = _clip(tmp_path / "clip.mp4", 320, 240, 60.0, 30)
    data = MediaPipeExtractor(model, backend_factory=lambda b: FakeBackend([])).extract(clip, "v")
    assert [f.frame_index for f in data.frames] == list(range(30))


def test_real_timestamps_are_used_with_a_fallback():
    # Variable frame rate: the container's own time wins over index / fps.
    assert pose_module._next_stamp(50.0, 16.7, 60.0) == 50.0
    # Missing or repeated timestamps still advance, because MediaPipe needs that.
    assert pose_module._next_stamp(0.0, 50.0, 50.0) == pytest.approx(70.0)
    assert pose_module._next_stamp(0.0, -20.0, 50.0) == 0.0
