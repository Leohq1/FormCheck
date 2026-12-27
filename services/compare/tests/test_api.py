import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from formcheck_compare import preprocess_reference
from formcheck_compare.api import create_app
from formcheck_compare.schemas import PoseData
from formcheck_compare.service import ReferenceRejected
from formcheck_compare.settings import Settings
from formcheck_compare.store import JsonStore
from formcheck_compare.tips import TemplateTipGenerator
from synthetic import Swing, make_pose

MANIFEST = Path(__file__).resolve().parents[3] / "corpus" / "manifests" / "sources.json"


class FakeExtractor:
    """Returns a synthetic swing chosen by the uploaded file's content."""

    SWINGS = {
        b"good": Swing(),
        b"bent": Swing(contact_elbow=140),
        b"blurred": Swing(dropout=(33, 44)),  # hitting arm lost around contact
        b"slow": Swing(swing_seconds=1.8, idle_before=40),
    }

    def __init__(self) -> None:
        self.seen: list[Path] = []

    def extract(self, video_path: Path, video_id: str) -> PoseData:
        self.seen.append(video_path)
        content = video_path.read_bytes()
        if content == b"broken":
            from formcheck_compare.pose import PoseExtractionError

            raise PoseExtractionError("The video has no readable frames.")
        return make_pose(video_id, self.SWINGS.get(content, Swing()))


@pytest.fixture
def setup(tmp_path):
    settings = Settings(data_dir=tmp_path / "data", corpus_manifest=MANIFEST, max_upload_bytes=64)
    extractor = FakeExtractor()
    app = create_app(settings, extractor=extractor, tips=TemplateTipGenerator())
    footage = tmp_path / "reference.mov"
    footage.write_bytes(b"good")
    ref_id = app.state.pipeline.register_reference(
        footage, label="Club smash (side-on)", shot_type="smash", video_id="ref_smash"
    )
    return TestClient(app), extractor, ref_id, settings


def _upload(client, content: bytes, name="swing.mov", shot_type="smash", ctype="video/quicktime"):
    return client.post(
        "/api/upload",
        files={"video": (name, content, ctype)},
        data={"shot_type": shot_type},
    )


def _poll(client, url, attempts=50):
    for _ in range(attempts):
        body = client.get(url).json()
        if body["status"] != "processing":
            return body
        time.sleep(0.02)
    raise AssertionError(f"{url} never finished")


def test_full_flow_returns_mapping_differences_and_tips(setup):
    client, extractor, ref_id, settings = setup
    refs = client.get("/api/reference-videos").json()["references"]
    assert refs == [
        {
            "video_id": ref_id,
            "shot_type": "smash",
            "label": "Club smash (side-on)",
            "video_url": f"/api/reference-videos/{ref_id}/video",
            "private_use": False,
        }
    ]
    assert client.get(refs[0]["video_url"]).content == b"good"

    upload = _upload(client, b"bent")
    assert upload.status_code == 200
    video_id = upload.json()["video_id"]
    assert upload.json()["status"] == "processing"

    pose = _poll(client, f"/api/pose/{video_id}")
    assert pose["status"] == "done"
    assert pose["pose_data"]["frames"][0]["landmarks"][0].keys() == {
        "name",
        "x",
        "y",
        "z",
        "visibility",
    }
    # Uploaded video is ephemeral: deleted once pose detection finishes.
    assert not extractor.seen[-1].exists()

    started = client.post(
        "/api/compare", json={"user_video_id": video_id, "reference_video_id": ref_id}
    )
    assert started.status_code == 200
    result = _poll(client, f"/api/comparison/{started.json()['comparison_id']}")
    assert result["status"] == "done"
    assert result["key_moment"] == "contact_point"
    assert result["frame_mapping"][0].keys() == {"user_frame", "reference_frame"}
    assert [d["fault_id"] for d in result["differences"]] == ["late_elbow_extension"]
    assert {c["status"] for c in result["checks"]} == {"fault", "ok"}
    assert result["tips"][0]["fault"] == "late elbow extension at contact"
    assert result["tips"][0]["source_citations"]

    # Reference pose is pollable through the same endpoint.
    assert client.get(f"/api/pose/{ref_id}").json()["status"] == "done"


def test_good_swing_gets_no_tips(setup):
    client, _, ref_id, _ = setup
    video_id = _upload(client, b"slow").json()["video_id"]
    _poll(client, f"/api/pose/{video_id}")
    cid = client.post(
        "/api/compare", json={"user_video_id": video_id, "reference_video_id": ref_id}
    ).json()["comparison_id"]
    result = _poll(client, f"/api/comparison/{cid}")
    assert result["status"] == "done"
    assert result["differences"] == [] and result["tips"] == []


@pytest.mark.parametrize(
    ("kwargs", "detail"),
    [
        ({"name": "swing.avi"}, "Invalid file type"),
        ({"ctype": "image/png"}, "Invalid file type"),
        ({"shot_type": "drop"}, "Unsupported shot_type"),
    ],
)
def test_upload_rejects_invalid_input(setup, kwargs, detail):
    client = setup[0]
    response = _upload(client, b"good", **kwargs)
    assert response.status_code == 400
    assert detail in response.json()["detail"]


def test_upload_rejects_oversized_and_empty_files(setup):
    client, _, _, settings = setup
    assert _upload(client, b"x" * (settings.max_upload_bytes + 1)).status_code == 400
    assert _upload(client, b"").status_code == 400
    assert list((settings.data_dir / "uploads").iterdir()) == []


def test_failed_pose_detection_is_reported(setup):
    client = setup[0]
    video_id = _upload(client, b"broken").json()["video_id"]
    pose = _poll(client, f"/api/pose/{video_id}")
    assert pose["status"] == "failed"
    assert pose["error"] == "The video has no readable frames."


def test_unknown_ids_return_404(setup):
    client, _, ref_id, _ = setup
    assert client.get("/api/pose/nope").status_code == 404
    assert client.get("/api/comparison/nope").status_code == 404
    assert client.get("/api/pose/..%2Fsecret").status_code == 404
    response = client.post(
        "/api/compare", json={"user_video_id": "nope", "reference_video_id": ref_id}
    )
    assert response.status_code == 404


def test_compare_rejects_unprocessed_or_mismatched_videos(setup):
    client, _, ref_id, _ = setup
    pipeline = client.app.state.pipeline
    pipeline.store.put_video(
        {"video_id": "vid_pending", "kind": "user", "shot_type": "smash", "status": "processing"}
    )
    body = {"user_video_id": "vid_pending", "reference_video_id": ref_id}
    response = client.post("/api/compare", json=body)
    assert response.status_code == 400
    assert response.json()["detail"] == "Video(s) not yet pose-processed."

    clear_id = _upload(client, b"good", shot_type="clear").json()["video_id"]
    _poll(client, f"/api/pose/{clear_id}")
    body = {"user_video_id": clear_id, "reference_video_id": ref_id}
    assert client.post("/api/compare", json=body).status_code == 400


def test_expired_user_data_is_swept(setup):
    client, _, _, _ = setup
    store = client.app.state.pipeline.store
    video_id = _upload(client, b"good").json()["video_id"]
    _poll(client, f"/api/pose/{video_id}")
    store.sweep(now=time.time() + store.ttl_seconds + 1)
    assert client.get(f"/api/pose/{video_id}").status_code == 404
    # References never expire.
    assert client.get("/api/reference-videos").json()["references"]


def test_upload_without_pose_model_is_a_500(tmp_path):
    app = create_app(Settings(data_dir=tmp_path, corpus_manifest=MANIFEST))
    response = _upload(TestClient(app), b"good")
    assert response.status_code == 500
    assert TestClient(app).get("/api/health").json()["pose_detection"] is False


def test_reference_without_a_tracked_contact_is_refused(setup, tmp_path):
    client = setup[0]
    pipeline = client.app.state.pipeline
    footage = tmp_path / "blurred.mov"
    footage.write_bytes(b"blurred")
    details = {"label": "Blurred", "shot_type": "smash", "video_id": "ref_blurred"}
    with pytest.raises(ReferenceRejected, match="elbow extension"):
        pipeline.register_reference(footage, **details)
    # Nothing is left behind, including the footage of an identifiable person.
    assert pipeline.store.get_video("ref_blurred") is None
    assert not (pipeline.store.root / "references" / "ref_blurred").exists()
    assert pipeline.register_reference(footage, **details, allow_partial=True) == "ref_blurred"


def _visitor(app, address: str, base_url: str = "http://localhost:8001"):
    """A client that connects from ``address``."""

    async def from_address(scope, receive, send):
        await app({**scope, "client": (address, 5000)}, receive, send)

    return TestClient(from_address, base_url=base_url)


def test_private_reference_is_only_offered_on_this_computer(setup, tmp_path):
    app = setup[0].app
    footage = tmp_path / "pro.mp4"
    footage.write_bytes(b"good")
    app.state.pipeline.register_reference(
        footage, label="Pro smash", shot_type="smash", video_id="ref_pro", private_use=True
    )

    def visits(client, headers=None):
        listed = client.get("/api/reference-videos", headers=headers).json()["references"]
        return {item["video_id"]: item["private_use"] for item in listed}, [
            client.get(url, headers=headers).status_code
            for url in ("/api/reference-videos/ref_pro/video", "/api/pose/ref_pro")
        ]

    here = _visitor(app, "127.0.0.1")
    assert visits(here) == ({"ref_smash": False, "ref_pro": True}, [200, 200])
    user_id = _upload(here, b"good").json()["video_id"]
    body = {"user_video_id": user_id, "reference_video_id": "ref_pro"}
    assert here.post("/api/compare", json=body).status_code == 200

    hidden = ({"ref_smash": False}, [404, 404])
    other = _visitor(app, "192.168.1.9")
    tunnel = _visitor(app, "127.0.0.1", "https://coach.example.com")
    assert visits(other) == visits(tunnel) == hidden
    assert visits(here, {"X-Forwarded-For": "203.0.113.5"}) == hidden
    assert other.post("/api/compare", json=body).status_code == 404


@pytest.mark.parametrize(
    "flags, code, private",
    [([], 2, None), (["--consent-confirmed"], 0, False), (["--private-use-only"], 0, True)],
)
def test_registering_needs_consent_or_private_use(tmp_path, monkeypatch, flags, code, private):
    settings = Settings(
        data_dir=tmp_path / "data", corpus_manifest=MANIFEST, model_path=tmp_path / "model"
    )
    monkeypatch.setattr(preprocess_reference, "settings_from_env", lambda: settings)
    monkeypatch.setattr(preprocess_reference, "MediaPipeExtractor", lambda _: FakeExtractor())
    footage = tmp_path / "pro.mp4"
    footage.write_bytes(b"good")
    args = [str(footage), "--label", "Pro", "--video-id", "ref_pro", *flags]
    assert preprocess_reference.main(args) == code
    record = JsonStore(settings.data_dir, settings.ttl_seconds).get_video("ref_pro")
    assert (record and record["private_use"]) == private


def test_a_clip_cannot_be_both_consented_and_private(tmp_path):
    flags = ["--consent-confirmed", "--private-use-only"]
    with pytest.raises(SystemExit):
        preprocess_reference.main([str(tmp_path / "pro.mp4"), "--label", "Pro", *flags])
