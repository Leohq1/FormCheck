import json
import shutil

import cv2
import numpy as np
import pytest
from formcheck_compare import add_pro_clips, preprocess_reference
from formcheck_compare.settings import Settings
from formcheck_compare.store import JsonStore
from synthetic import Swing, make_pose
from test_api import MANIFEST

CLIP = {
    "video_id": "ref_pro",
    "label": "Pro",
    "shot_type": "clear",
    "youtube_id": "abc-DEF_123",
    "source_size": [320, 240],
    "start": 0.5,
    "seconds": 1,
    "crop": [20, 0, 200, 240],
    "output_size": [100, 120],
}


class FakeExtractor:
    sizes: list = []

    def extract(self, video_path, video_id):
        video = cv2.VideoCapture(str(video_path))
        self.sizes.append((int(video.get(3)), int(video.get(4)), int(video.get(7))))
        video.release()
        return make_pose(video_id, Swing())


def _video(path, seconds=2, size=(160, 120)):
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30, size)
    for _ in range(int(seconds * 30)):
        writer.write(np.zeros((size[1], size[0], 3), np.uint8))
    writer.release()


@pytest.fixture
def run(tmp_path, monkeypatch):
    settings = Settings(data_dir=tmp_path / "data", corpus_manifest=MANIFEST, model_path=tmp_path)
    recipe = tmp_path / "recipe.json"
    recipe.write_text(json.dumps([CLIP]))
    downloads = tmp_path / "downloads"
    downloads.mkdir()
    for module in (add_pro_clips, preprocess_reference):
        monkeypatch.setattr(module, "settings_from_env", lambda: settings)
    monkeypatch.setattr(preprocess_reference, "MediaPipeExtractor", lambda _: FakeExtractor())
    monkeypatch.setattr(add_pro_clips, "RECIPE", recipe)
    monkeypatch.setattr(FakeExtractor, "sizes", [])
    store = JsonStore(settings.data_dir, settings.ttl_seconds)
    return downloads, lambda: (add_pro_clips.main([str(downloads)]), store.get_video("ref_pro"))


def test_the_recipe_is_complete_and_holds_no_footage():
    clips = json.loads(add_pro_clips.RECIPE.read_text(encoding="utf-8"))
    assert len({clip["video_id"] for clip in clips}) == len(clips) == 4
    for clip in clips:
        assert CLIP.keys() <= clip.keys()
        x, y, w, h = clip["crop"]
        width, height = clip["source_size"]
        assert x + w <= width and y + h <= height
        assert clip["shot_type"] in ("smash", "clear")
        assert add_pro_clips.cut_filter(clip, width, height).startswith(f"crop={w}:{h}:{x}:{y},")


def test_the_crop_follows_the_downloaded_size_and_slow_motion_is_undone():
    slow = {**CLIP, "slowed_by": 4, "gamma": 1.5}
    assert add_pro_clips.cut_filter(slow, 640, 480) == (
        "crop=400:480:40:0,scale=100:120:flags=lanczos,eq=gamma=1.5,setpts=PTS/4,fps=60"
    )


def test_a_missing_video_is_named_with_its_link(run, capsys, monkeypatch):
    downloads, go = run
    monkeypatch.setattr(shutil, "which", lambda _: "ffmpeg")
    (downloads / "abc-DEF_123.mp4.part").write_bytes(b"half")
    assert go() == (1, None)
    assert "https://www.youtube.com/watch?v=abc-DEF_123" in capsys.readouterr().err


@pytest.mark.parametrize(
    "seconds, size, reason", [(1, (160, 120), "too short"), (2, (160, 90), "different shape")]
)
def test_a_video_that_does_not_fit_the_recipe_is_not_used(
    run, capsys, monkeypatch, seconds, size, reason
):
    downloads, go = run
    monkeypatch.setattr(shutil, "which", lambda _: "ffmpeg")
    _video(downloads / "match_abc-DEF_123_720p.mp4", seconds, size)
    assert go() == (1, None)
    assert reason in capsys.readouterr().err


def test_ffmpeg_is_required(run, capsys, monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda _: None)
    assert run[1]() == (2, None)
    assert "ffmpeg" in capsys.readouterr().err


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_the_swing_is_cut_and_added_once_for_private_use(run, capsys):
    downloads, go = run
    _video(downloads / "match_abc-DEF_123_720p.mp4")
    code, record = go()
    assert code == 0
    assert (record["label"], record["shot_type"], record["private_use"]) == ("Pro", "clear", True)
    assert FakeExtractor.sizes == [(100, 120, 30)]
    assert go()[0] == 0
    assert "already added" in capsys.readouterr().out
    assert len(FakeExtractor.sizes) == 1
