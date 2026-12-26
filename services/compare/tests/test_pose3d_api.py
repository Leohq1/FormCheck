"""The 3D view through the API, with a fake maker so no model is needed."""

import json
import logging
import os
import threading
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from formcheck_compare import service
from formcheck_compare.api import create_app
from formcheck_compare.pose import PoseExtractionError
from formcheck_compare.pose3d import NoSwing, Pose3DError
from formcheck_compare.schemas import Pose3D, Pose3DFrame, Pose3DResponse, PoseData
from formcheck_compare.settings import Settings, settings_from_env
from formcheck_compare.tips import TemplateTipGenerator
from pydantic import ValidationError
from synthetic import Swing, make_pose

MANIFEST = Path(__file__).resolve().parents[3] / "corpus" / "manifests" / "sources.json"
FAILED = "We couldn't make a 3D view for this clip."
WAIT = 10  # seconds before a stuck test gives up


def figure(video_id: str) -> Pose3D:
    frames = [
        Pose3DFrame(frame_index=index, timestamp_ms=index * 33, joints=[[1.0, 2.5, -3.0]] * 12)
        for index in (10, 11, 12)
    ]
    return Pose3D(
        video_id=video_id,
        racket_side="right",
        contact_frame=11,
        key_moments={"contact_point": 11},
        frames=frames,
    )


class FakeExtractor:
    def extract(self, video_path: Path, video_id: str) -> PoseData:
        if video_path.read_bytes() == b"broken":
            raise PoseExtractionError("The video has no readable frames.")
        return make_pose(video_id, Swing())


class FakeMaker:
    """Follows the maker contract, and notes what it saw while running."""

    def __init__(self, error: Exception | None = None, hold: bool = False) -> None:
        self.error = error
        self.uploads: list[Path] = []
        self.file_was_there: list[bool] = []
        self.most_at_once = 0
        self.started = threading.Semaphore(0)
        self.finish = threading.Semaphore(0)
        self._hold = hold
        self._running = 0

    def make(self, video_path: Path, pose: PoseData) -> Pose3D:
        self._running += 1
        self.most_at_once = max(self.most_at_once, self._running)
        self.uploads.append(video_path)
        self.started.release()
        try:
            if self._hold:
                assert self.finish.acquire(timeout=WAIT)
            self.file_was_there.append(video_path.read_bytes() == b"swing")
            if self.error is not None:
                raise self.error
            return figure(pose.video_id)
        finally:
            self._running -= 1


def make_client(tmp_path: Path, maker: FakeMaker | None = None, **options) -> TestClient:
    settings = Settings(data_dir=tmp_path / "data", corpus_manifest=MANIFEST, **options)
    return TestClient(
        create_app(settings, extractor=FakeExtractor(), tips=TemplateTipGenerator(), maker=maker)
    )


def upload(client: TestClient, content: bytes = b"swing") -> str:
    response = client.post(
        "/api/upload",
        files={"video": ("swing.mov", content, "video/quicktime")},
        data={"shot_type": "smash"},
    )
    assert response.status_code == 200
    return response.json()["video_id"]


class Uploads:
    """Uploads from other threads, since the test client waits for the background work."""

    def __init__(self, client: TestClient) -> None:
        self.client = client
        self.threads: list[threading.Thread] = []

    def start(self) -> None:
        thread = threading.Thread(target=upload, args=(self.client,), daemon=True)
        self.threads.append(thread)
        thread.start()

    def join(self) -> None:
        for thread in self.threads:
            thread.join(WAIT)
            assert not thread.is_alive()


def wait_for(condition) -> None:
    deadline = time.monotonic() + WAIT
    while not condition():
        assert time.monotonic() < deadline, "timed out"
        time.sleep(0.01)


def store_of(client: TestClient):
    return client.app.state.pipeline.store


def uploads_left(client: TestClient) -> list[Path]:
    return list((store_of(client).root / "uploads").iterdir())


def pose3d_files(client: TestClient) -> list[str]:
    return sorted(path.stem for path in (store_of(client).root / "pose3d").iterdir())


def get_3d(client: TestClient, video_id: str) -> dict:
    response = client.get(f"/api/pose3d/{video_id}")
    assert response.status_code == 200
    return response.json()


def state(status: str, reason: str | None = None, error: str | None = None) -> dict:
    return {"status": status, "reason": reason, "pose_3d": None, "error": error}


def test_3d_view_is_made_after_the_pose(tmp_path):
    maker = FakeMaker()
    client = make_client(tmp_path, maker)
    video_id = upload(client)
    body = get_3d(client, video_id)
    assert (body["status"], body["reason"], body["error"]) == ("done", None, None)
    assert body["pose_3d"] == figure(video_id).model_dump()
    assert body["pose_3d"]["joint_ids"] == [11, 12, 13, 14, 15, 16, 23, 24, 25, 26, 27, 28]
    assert maker.file_was_there == [True]
    assert uploads_left(client) == []
    assert client.get("/api/health").json()["pose_3d"] is True


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (NoSwing("no overhead swing"), state("unavailable", reason="no_swing")),
        (Pose3DError(r"C:\models\metrabs is broken"), state("failed", error=FAILED)),
        (RuntimeError(r"FORMCHECK_3D_MODEL_DIR C:\models"), state("failed", error=FAILED)),
    ],
)
def test_3d_problems_leave_the_pose_result_alone(tmp_path, caplog, error, expected):
    maker = FakeMaker(error)
    client = make_client(tmp_path, maker)
    video_id = upload(client)
    # The exact body, so no path, model name or setting name can slip in.
    assert get_3d(client, video_id) == {"video_id": video_id, **expected}
    pose = client.get(f"/api/pose/{video_id}").json()
    assert pose["status"] == "done" and pose["pose_data"] and pose["error"] is None
    assert maker.file_was_there == [True]
    assert uploads_left(client) == []
    if expected["status"] == "failed":
        assert "3D view failed" in caplog.text


@pytest.mark.parametrize("maker", [None, FakeMaker()])
def test_no_3d_view_when_the_pose_fails(tmp_path, maker):
    client = make_client(tmp_path, maker)
    video_id = upload(client, b"broken")
    assert get_3d(client, video_id) == {
        "video_id": video_id,
        **state("unavailable", reason="no_pose"),
    }
    assert client.get(f"/api/pose/{video_id}").json()["status"] == "failed"
    assert uploads_left(client) == [] and pose3d_files(client) == []
    assert maker is None or maker.uploads == []


def test_3d_off_works_as_before(tmp_path):
    client = make_client(tmp_path)
    video_id = upload(client)
    assert client.get(f"/api/pose/{video_id}").json()["status"] == "done"
    assert get_3d(client, video_id) == {"video_id": video_id, **state("unavailable", reason="off")}
    assert uploads_left(client) == [] and pose3d_files(client) == []
    assert client.get("/api/health").json()["pose_3d"] is False


@pytest.mark.parametrize(
    ("maker", "expected"),
    [(None, state("unavailable", reason="off")), (FakeMaker(), state("processing"))],
)
def test_3d_status_while_the_pose_is_running(tmp_path, maker, expected):
    client = make_client(tmp_path, maker)
    store_of(client).put_video({"video_id": "vid_1", "kind": "user", "status": "processing"})
    assert get_3d(client, "vid_1") == {"video_id": "vid_1", **expected}


def test_unknown_id_is_a_404(tmp_path):
    client = make_client(tmp_path, FakeMaker())
    assert client.get("/api/pose3d/nope").status_code == 404
    assert client.get("/api/pose3d/..%2Fsecret").status_code == 404


def test_only_processing_is_seen_between_the_pose_and_the_3d_view(tmp_path, monkeypatch):
    client = make_client(tmp_path, FakeMaker())
    store, pipeline = store_of(client), client.app.state.pipeline
    seen: list[tuple[str, str]] = []

    def watch(name):
        original = getattr(store, name)

        def watched(*args, **kwargs):
            result = original(*args, **kwargs)
            for record in store.list_videos("user"):
                video_id = record["video_id"]
                seen.append((record["status"], pipeline.pose3d_status(video_id).status))
            return result

        monkeypatch.setattr(store, name, watched)

    for name in ("put_pose", "put_pose3d", "update_video"):
        watch(name)
    video_id = upload(client)
    # Pose stored, 3D marked, pose done, 3D stored.
    assert seen == [
        ("processing", "processing"),
        ("processing", "processing"),
        ("done", "processing"),
        ("done", "processing"),
    ]
    assert get_3d(client, video_id)["status"] == "done"


def test_work_that_ends_during_a_status_read_is_not_reported_as_failed(tmp_path, monkeypatch):
    client = make_client(tmp_path, FakeMaker())
    store, pipeline = store_of(client), client.app.state.pipeline
    video_id = upload(client)
    finished = store.get_pose3d(video_id)
    store.put_pose3d(Pose3DResponse(video_id=video_id, status="processing"))

    def ends_now(_):
        store.put_pose3d(finished)
        return False

    monkeypatch.setattr(store, "is_in_use", ends_now)
    assert pipeline.pose3d_status(video_id).status == "done"


def test_two_uploads_take_turns_and_both_finish(tmp_path):
    maker = FakeMaker(hold=True)
    client = make_client(tmp_path, maker)
    store = store_of(client)
    uploads = Uploads(client)
    uploads.start()
    uploads.start()
    assert maker.started.acquire(timeout=WAIT)
    wait_for(lambda: [v["status"] for v in store.list_videos("user")] == ["done", "done"])
    ids = [video["video_id"] for video in store.list_videos("user")]

    # One is being made and one is waiting: the pose is readable, the videos are kept.
    for video_id in ids:
        pose = client.get(f"/api/pose/{video_id}").json()
        assert pose["status"] == "done" and pose["pose_data"]
        assert get_3d(client, video_id) == {"video_id": video_id, **state("processing")}
    assert len(uploads_left(client)) == 2
    # Even an early clean-up does not take the files from under the work.
    assert store.sweep(now=time.time() + store.ttl_seconds + 1) == 0
    assert len(uploads_left(client)) == 2

    assert not maker.started.acquire(timeout=0.2)  # the second one waits
    maker.finish.release()
    assert maker.started.acquire(timeout=WAIT)
    wait_for(lambda: len(uploads_left(client)) == 1)
    assert uploads_left(client) == [maker.uploads[1]]
    maker.finish.release()
    uploads.join()

    assert maker.most_at_once == 1
    assert maker.file_was_there == [True, True]
    assert uploads_left(client) == []
    assert [get_3d(client, video_id)["status"] for video_id in ids] == ["done", "done"]
    # The work is over, so the next clean-up may take everything.
    store.sweep(now=time.time() + store.ttl_seconds + 1)
    assert store.list_videos("user") == [] and pose3d_files(client) == []


def test_unfinished_work_from_before_a_restart_reads_as_failed(tmp_path):
    first = make_client(tmp_path, FakeMaker())
    video_id = upload(first)
    store_of(first).put_pose3d(Pose3DResponse(video_id=video_id, status="processing"))
    for maker in (FakeMaker(), None):
        restarted = make_client(tmp_path, maker)
        assert get_3d(restarted, video_id) == {
            "video_id": video_id,
            **state("failed", error=FAILED),
        }
        assert restarted.get(f"/api/pose/{video_id}").json()["status"] == "done"


def test_sweep_removes_expired_and_orphaned_3d_but_keeps_references(tmp_path):
    client = make_client(tmp_path, FakeMaker())
    store = store_of(client)
    expired = upload(client)
    leftover = store.upload_path(expired, ".mov")  # as after a crash
    leftover.write_bytes(b"swing")
    store.update_video(expired, created_at=time.time() - store.ttl_seconds - 1)
    fresh = upload(client)  # an upload sweeps first
    assert not leftover.exists()
    assert client.get(f"/api/pose3d/{expired}").status_code == 404

    store.put_video({"video_id": "ref_1", "kind": "reference", "status": "done", "created_at": 0})
    for video_id in ("ref_1", "vid_gone"):
        store.put_pose3d(Pose3DResponse(video_id=video_id, status="done"))
    store.sweep()
    assert pose3d_files(client) == ["ref_1", fresh]


def test_sweep_retries_a_video_file_another_program_has_open(tmp_path, monkeypatch):
    client = make_client(tmp_path, FakeMaker())
    store = store_of(client)
    video_id = upload(client)
    leftover = store.upload_path(video_id, ".mov")
    leftover.write_bytes(b"swing")
    later = time.time() + store.ttl_seconds + 1
    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", _refuse)
        assert store.sweep(now=later) == 0
    assert leftover.exists() and store.get_video(video_id)
    store.sweep(now=later)
    assert not leftover.exists() and store.get_video(video_id) is None


def _age(path: Path, seconds: float) -> None:
    when = time.time() - seconds
    os.utime(path, (when, when))


def test_sweep_removes_old_crash_leftovers_and_keeps_fresh_ones(tmp_path):
    client = make_client(tmp_path, FakeMaker())
    store = store_of(client)
    old, fresh = [], []
    for name, group in (("old", old), ("fresh", fresh)):
        group.append(store.upload_path(f"vid_{name}", ".mov"))
        for folder in ("videos", "poses", "pose3d", "comparisons"):
            group.append(store.root / folder / f"vid_{name}.json.0a1b.tmp")
    # Old files that still belong to a video: one with a record, one being worked on.
    store.put_video({"video_id": "vid_known", "kind": "user", "status": "processing"})
    known, busy = store.upload_path("vid_known", ".mov"), store.upload_path("vid_busy", ".mov")
    for path in [*old, *fresh, known, busy]:
        path.write_bytes(b"part")
    for path in [*old, known, busy]:
        _age(path, store.ttl_seconds + 60)

    with store.in_use("vid_busy"):
        assert store.sweep() == len(old)
    assert not any(path.exists() for path in old)
    assert all(path.exists() for path in [*fresh, known, busy])


def test_locked_old_files_do_not_break_an_upload(tmp_path, monkeypatch, caplog):
    client = make_client(tmp_path, FakeMaker())
    store = store_of(client)
    orphan = store.upload_path("vid_gone", ".mov")
    half_written = store.root / "poses" / "vid_gone.json.0a1b.tmp"
    for path in (orphan, half_written):
        path.write_bytes(b"part")
        _age(path, store.ttl_seconds + 60)
    store.put_pose3d(Pose3DResponse(video_id="vid_gone", status="done"))
    store.put_comparison({"comparison_id": "cmp_old", "created_at": 0})
    locked = [
        orphan,
        half_written,
        store.root / "pose3d" / "vid_gone.json",
        store.root / "comparisons" / "cmp_old.json",
    ]
    unlink = Path.unlink

    def refuse_locked(self, missing_ok=False):
        if self in locked:
            raise PermissionError("in use by another program")
        unlink(self, missing_ok=missing_ok)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", refuse_locked)
        video_id = upload(client)  # an upload sweeps first
    assert get_3d(client, video_id)["status"] == "done"
    assert all(path.exists() for path in locked)
    assert all(path.name in caplog.text for path in locked)
    assert store.sweep() == len(locked)
    assert not any(path.exists() for path in locked)


def _refuse(self, missing_ok=False):
    raise PermissionError("in use by another program")


def test_a_video_file_that_cannot_be_deleted_does_not_lose_the_result(
    tmp_path, monkeypatch, caplog
):
    monkeypatch.setattr(service, "DELETE_WAIT_SECONDS", 0)
    client = make_client(tmp_path, FakeMaker())
    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", _refuse)
        video_id = upload(client)
    assert get_3d(client, video_id)["status"] == "done"
    assert client.get(f"/api/pose/{video_id}").json()["status"] == "done"
    assert "could not delete the upload" in caplog.text


def test_a_3d_view_that_cannot_be_stored_leaves_the_pose_done(tmp_path, monkeypatch):
    client = make_client(tmp_path, FakeMaker())
    store = store_of(client)
    original = store.put_pose3d

    def full_disk(result):
        if result.status == "done":
            raise OSError("no space left")
        original(result)

    monkeypatch.setattr(store, "put_pose3d", full_disk)
    video_id = upload(client)
    assert get_3d(client, video_id)["status"] == "failed"
    assert client.get(f"/api/pose/{video_id}").json()["status"] == "done"
    assert uploads_left(client) == []


def test_status_can_be_read_while_it_is_written(tmp_path):
    # Windows refuses to replace a file that another thread is reading.
    store = store_of(make_client(tmp_path))
    store.put_video({"video_id": "vid_1", "kind": "user", "status": "processing"})
    stop = threading.Event()
    problems: list[Exception] = []

    def read():
        while not stop.is_set():
            try:
                assert store.get_video("vid_1")
            except Exception as exc:
                problems.append(exc)

    readers = [threading.Thread(target=read) for _ in range(2)]
    for reader in readers:
        reader.start()
    try:
        for _ in range(200):
            store.update_video("vid_1", status="done")
    finally:
        stop.set()
        for reader in readers:
            reader.join(WAIT)
    assert problems == []


def test_missing_model_folder_turns_3d_off_with_a_warning(tmp_path, caplog):
    with caplog.at_level(logging.WARNING):
        client = make_client(tmp_path, pose3d_model_dir=tmp_path / "missing")
    assert "3D view is off" in caplog.text
    video_id = upload(client)
    assert client.get("/api/health").json()["pose_3d"] is False
    assert client.get(f"/api/pose/{video_id}").json()["status"] == "done"
    assert get_3d(client, video_id)["reason"] == "off"
    assert uploads_left(client) == []


def test_model_folder_setting(monkeypatch, tmp_path):
    monkeypatch.delenv("FORMCHECK_3D_MODEL_DIR", raising=False)
    assert settings_from_env().pose3d_model_dir is None
    monkeypatch.setenv("FORMCHECK_3D_MODEL_DIR", " ")
    assert settings_from_env().pose3d_model_dir is None
    monkeypatch.setenv("FORMCHECK_3D_MODEL_DIR", str(tmp_path))
    assert settings_from_env().pose3d_model_dir == tmp_path


def test_3d_points_must_be_real_numbers():
    with pytest.raises(ValidationError):
        Pose3DFrame(frame_index=0, timestamp_ms=0, joints=[[float("nan"), 0, 0]] * 12)
    with pytest.raises(ValidationError):
        Pose3DFrame(frame_index=0, timestamp_ms=0, joints=[[0, 0, 0]] * 11)
    assert "NaN" not in json.dumps(figure("vid_1").model_dump())
