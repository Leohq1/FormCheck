"""The 3D figure: frame choice, boxes, coordinates, and a worker process that may misbehave.

No model or PyTorch is needed. Small stand-in scripts play the worker, started the same
way as the real one.
"""

import json
import math
import subprocess
from pathlib import Path

import numpy as np
import pytest
from formcheck_compare import pose3d
from formcheck_compare.features import extract_features
from formcheck_compare.pose3d import (
    MODEL_FILES,
    NoSwing,
    Pose3DError,
    SubprocessPose3DMaker,
    choose_section,
    find_swing,
    finish,
    player_boxes,
    pose3d_available,
    section_moments,
    smooth,
)
from formcheck_compare.schemas import POSE_3D_JOINT_IDS
from synthetic import NAMES, Swing, make_pose

STILL = Swing(
    contact_elevation=20,
    contact_elbow=160,
    prep_elevation=20,
    prep_knee=170,
    follow_elevation=20,
    rotation=0,
)
COLUMN = {joint: i for i, joint in enumerate(POSE_3D_JOINT_IDS)}


def _long(fps, **changes):
    """A swing with well over a second of video on both sides."""
    idle = int(round(1.5 * fps))
    return make_pose("u", Swing(fps=fps, idle_before=idle, idle_after=idle, **changes))


def _section(pose):
    features, moments = find_swing(pose)
    return features, moments, choose_section(features.times_ms, moments.contact_point)


# ---- Which frames ---------------------------------------------------------------


@pytest.mark.parametrize(("fps", "step"), [(30, 1), (60, 2), (59.94, 2), (25, 1), (120, 4)])
def test_section_is_one_second_at_up_to_30_fps(fps, step):
    features, moments, section = _section(_long(fps))
    contact = moments.contact_point
    offsets = features.times_ms[section] - features.times_ms[contact]
    assert contact in section
    assert set(np.diff(section)) == {step}
    assert -601 <= offsets[0] < -600 + step * 1000 / fps
    assert 401 >= offsets[-1] > 400 - step * 1000 / fps
    if fps in (30, 60):
        assert len(section) == 31


@pytest.mark.parametrize("seed", range(5))
def test_section_with_uneven_timestamps(seed):
    rng = np.random.default_rng(seed)
    times = np.cumsum(rng.choice([16, 17, 33, 34, 50, 120], size=200)).astype(float)
    for contact in range(0, 200, 7):
        section = choose_section(times, contact)
        chosen = times[section]
        assert contact in section
        assert section == sorted(set(section))
        assert (np.diff(chosen) >= 30).all()
        assert chosen[0] >= times[contact] - 601
        assert chosen[-1] <= times[contact] + 401
        # Nothing usable is left out: every unchosen frame sits close to a chosen one.
        inside = (times >= times[contact] - 600) & (times <= times[contact] + 400)
        gaps = np.abs(times[inside][:, None] - chosen[None]).min(axis=1)
        assert gaps.max() < 30


def test_section_stops_at_the_ends_of_the_clip():
    times = np.arange(10) * 100.0 / 3
    assert choose_section(times, 0) == list(range(10))
    assert choose_section(times, 9) == list(range(10))
    assert choose_section(times[:1], 0) == [0]


# ---- Where the player is --------------------------------------------------------


def _drop_points(pose, position, keep):
    frame = pose.frames[position]
    for mark in frame.landmarks[keep:]:
        mark.x = mark.y = mark.z = None
        mark.visibility = 0.0


def _tight(pose, position):
    points = np.array(
        [(m.x * pose.width, m.y * pose.height) for m in pose.frames[position].landmarks if m.x]
    )
    return points.min(axis=0), points.max(axis=0)


def test_box_has_a_margin_of_15_percent_of_its_height_on_every_side():
    pose = _long(30)
    features, _, section = _section(pose)
    boxes = player_boxes(pose, features.times_ms, section)
    assert boxes.shape == (31, 4)
    for box, position in zip(boxes, section, strict=True):
        low, high = _tight(pose, position)
        margin = 0.15 * (high[1] - low[1])
        assert box == pytest.approx([*(low - margin), *(high - low + 2 * margin)])


def test_box_counts_unsure_joints_and_may_leave_the_picture():
    pose = _long(30)
    features, _, section = _section(pose)
    ankle = pose.frames[section[0]].landmarks[NAMES.index("left_ankle")]
    ankle.y, ankle.visibility = 1.0, 0.01
    x, y, width, height = player_boxes(pose, features.times_ms, section)[0]
    assert y + height > pose.height


def test_box_comes_from_the_nearest_frame_when_joints_are_missing():
    pose = _long(30)
    times = extract_features(pose).times_ms
    full = player_boxes(pose, times, list(range(len(times))))
    _drop_points(pose, 40, 10)  # just enough
    _drop_points(pose, 50, 9)
    _drop_points(pose, 51, 0)
    _drop_points(pose, 60, 0)
    boxes = player_boxes(pose, times, [40, 50, 51, 60])
    low, high = _tight(pose, 40)
    assert boxes[0][3] == pytest.approx(1.3 * (high[1] - low[1]))
    assert boxes[1] == pytest.approx(full[49])
    assert boxes[2] == pytest.approx(full[52])
    assert boxes[3] == pytest.approx(full[59])  # both are as near, so the earlier one
    times[61:] -= 10  # nearest is by the clock, not by counting frames
    assert player_boxes(pose, times, [60])[0] == pytest.approx(full[61])


def test_no_box_at_all_is_an_error():
    pose = _long(30)
    times = extract_features(pose).times_ms
    for position in range(len(times)):
        _drop_points(pose, position, 9)
    with pytest.raises(Pose3DError):
        player_boxes(pose, times, [0])


# ---- Key moments ----------------------------------------------------------------


def test_key_moments_use_the_nearest_frame_in_the_section():
    pose = _long(60)
    features, moments, section = _section(pose)
    result = section_moments(pose, features.times_ms, moments, section)
    frames = {pose.frames[p].frame_index for p in section}
    assert result["contact_point"] == pose.frames[moments.contact_point].frame_index
    assert set(result) == {"racket_up", "contact_point", "follow_through"}
    for name, frame in result.items():
        assert frame in frames
        assert abs(frame - pose.frames[moments.position(name)].frame_index) <= 1


def test_untrusted_and_outside_moments_are_left_out():
    slow = _long(30, swing_seconds=4.0)  # racket-up is a second before contact
    features, moments, section = _section(slow)
    assert moments.racket_up < section[0]
    assert "racket_up" not in section_moments(slow, features.times_ms, moments, section)

    clean = _long(30)
    _, seen, _ = _section(clean)
    up = seen.racket_up
    gap = _long(30, dropout=(up - 1, up + 1), lost="elbow")
    features, moments, section = _section(gap)
    assert "racket_up" in moments.unreliable
    assert section[0] <= moments.racket_up <= section[-1]
    assert "racket_up" not in section_moments(gap, features.times_ms, moments, section)


# ---- Coordinates and smoothing --------------------------------------------------


def test_finish_centres_on_the_hips_and_flips_up_and_depth():
    camera = np.tile([0.0, 0.0, 400.0], (1, 12, 1))
    camera[0, COLUMN[23]] = [-10, 0, 400]
    camera[0, COLUMN[24]] = [10, 0, 400]
    camera[0, COLUMN[16]] = [30, -50, 380]  # right in the picture, higher, nearer
    joints = finish(camera)
    assert joints[0, COLUMN[16]] == pytest.approx([30, 50, 20])
    assert joints[0, COLUMN[23]] == pytest.approx([-10, 0, 0])


def test_finish_turns_the_line_of_sight_onto_the_depth_axis():
    """The same body, seen the same way, gives the same figure anywhere in the picture."""
    rng = np.random.default_rng(0)
    body = rng.normal(scale=40, size=(1, 12, 3))
    hips = (body[:, COLUMN[23]] + body[:, COLUMN[24]]) / 2
    body -= hips[:, None]
    middle = body + [0, 0, 500]
    for angle, axis in ((0.4, 1), (-0.3, 0)):
        c, s = math.cos(angle), math.sin(angle)
        sideways = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
        turn = np.array(sideways if axis == 1 else [[1, 0, 0], [0, c, -s], [0, s, c]])
        assert finish(middle @ turn.T) == pytest.approx(finish(middle))
    assert finish(middle) == pytest.approx(body * [1, -1, -1])


@pytest.mark.parametrize("count", [1, 2, 3, 5, 9, 31])
def test_smoothing_matches_scipy(count):
    ndimage = pytest.importorskip("scipy.ndimage")
    joints = np.random.default_rng(count).normal(scale=50, size=(count, 12, 3))
    median = ndimage.median_filter(joints, (3, 1, 1), mode="nearest")
    expected = ndimage.gaussian_filter1d(median, 1, axis=0, mode="nearest")
    assert np.abs(smooth(joints) - expected).max() < 1e-9


def test_smoothing_removes_a_one_frame_jump_and_keeps_a_steady_figure():
    joints = np.full((11, 12, 3), 7.0)
    joints[5, 3] = 90.0
    assert smooth(joints) == pytest.approx(np.full((11, 12, 3), 7.0))


# ---- The worker process ---------------------------------------------------------

GOOD_WORKER = """
import json, sys
job = json.load(sys.stdin)
frames = []
for i, item in enumerate(job["frames"]):
    joints = [[j + i / 7, -2.0 * j, 400.0 + j] for j in range(12)]
    frames.append({"frame_index": item["frame_index"], "joints": joints})
json.dump({"frames": frames}, sys.stdout)
"""
# Opens the video, tells the test it has done so, then never ends.
HUNG_WORKER = """
import json, os, pathlib, sys, time
job = json.load(sys.stdin)
video = open(job["video"], "rb")
pathlib.Path(job["video"] + ".open").write_text(str(os.getpid()))
time.sleep(60)
"""
CRASHED_WORKER = """
import json, os, sys
job = json.load(sys.stdin)
video = open(job["video"], "rb")
sys.stderr.write("out of memory")
sys.stderr.flush()
os._exit(3)
"""
ANSWER = """
import json, sys
job = json.load(sys.stdin)
video = open(job["video"], "rb")
joints = [[1.0, 2.0, 400.0]] * 12
rows = [{"frame_index": item["frame_index"], "joints": joints} for item in job["frames"]]


def answer():
    print(json.dumps({"frames": rows}))


"""
BAD_ANSWERS = {
    "nothing": "",
    "not json": "print('Segmentation fault')",
    "not an object": "print('[1, 2]')",
    "no frames": "print('{}')",
    "text for joints": "rows[0]['joints'] = 'x'; answer()",
    "a frame short": "del rows[0]; answer()",
    "wrong frame": "rows[0]['frame_index'] += 1; answer()",
    "a joint short": "rows[0]['joints'] = rows[0]['joints'][1:]; answer()",
    "nan": "rows[0]['joints'][3] = [float('nan')] * 3; answer()",
    "infinity": "rows[0]['joints'][3] = [float('inf')] * 3; answer()",
    "behind the camera": "rows[0]['joints'] = [[1.0, 2.0, -400.0]] * 12; answer()",
}


@pytest.fixture
def video(tmp_path):
    path = tmp_path / "clip.mov"
    path.write_bytes(b"not really a video")
    return path


@pytest.fixture
def maker_for(tmp_path):
    def build(script, **options):
        worker = tmp_path / "worker.py"
        worker.write_text(script)
        return SubprocessPose3DMaker(tmp_path, worker=worker, **options)

    return build


def test_a_good_worker_gives_a_complete_figure(video, maker_for):
    pose = _long(60)
    _, moments, section = _section(pose)
    figure = maker_for(GOOD_WORKER).make(video, pose)
    assert figure.video_id == "u"
    assert figure.racket_side == "right"
    assert figure.joint_ids == list(POSE_3D_JOINT_IDS)
    assert figure.contact_frame == pose.frames[moments.contact_point].frame_index
    assert [f.frame_index for f in figure.frames] == [pose.frames[p].frame_index for p in section]
    assert [f.timestamp_ms for f in figure.frames] == [pose.frames[p].timestamp_ms for p in section]
    joints = np.array([f.joints for f in figure.frames])
    assert joints.shape == (31, 12, 3)
    assert (joints == np.round(joints, 1)).all()
    hips = (joints[:, COLUMN[23]] + joints[:, COLUMN[24]]) / 2
    assert np.abs(hips).max() <= 0.1
    assert not np.signbit(joints[joints == 0]).any()  # no "-0.0" in the answer


def test_left_handed_player(video, maker_for):
    figure = maker_for(GOOD_WORKER).make(video, _long(30, left_handed=True))
    assert figure.racket_side == "left"


def test_the_worker_is_told_nothing_secret(video, maker_for, tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "secret-value")
    monkeypatch.setenv("FORMCHECK_3D_MODEL_DIR", "secret-value")
    record = tmp_path / "seen.json"
    script = f"import os\nopen({str(record)!r}, 'w').write(repr(dict(os.environ)))\n"
    maker_for(script + GOOD_WORKER).make(video, _long(30))
    seen = record.read_text()
    assert "secret-value" not in seen
    assert "ANTHROPIC" not in seen and "FORMCHECK" not in seen


def test_the_job_names_the_frames_and_boxes(video, maker_for, tmp_path):
    record = tmp_path / "job.json"
    script = GOOD_WORKER + f"\nopen({str(record)!r}, 'w').write(json.dumps(job))\n"
    pose = _long(60)
    features, _, section = _section(pose)
    maker_for(script).make(video, pose)
    job = json.loads(record.read_text())
    assert (job["width"], job["height"]) == (pose.width, pose.height)
    assert Path(job["video"]) == video.resolve()
    boxes = np.array([item["box"] for item in job["frames"]])
    assert boxes == pytest.approx(player_boxes(pose, features.times_ms, section))


def test_a_slow_worker_is_stopped_and_the_video_can_be_deleted_at_once(video, maker_for):
    with pytest.raises(Pose3DError):
        maker_for(HUNG_WORKER, timeout_seconds=3).make(video, _long(30))
    video.unlink()  # Windows refuses while any process still has it open
    assert Path(f"{video}.open").exists()  # the worker really was holding it


def test_a_crashed_worker_is_an_error_and_the_video_can_be_deleted(video, maker_for, caplog):
    with pytest.raises(Pose3DError) as caught:
        maker_for(CRASHED_WORKER).make(video, _long(30))
    video.unlink()
    assert "out of memory" in caplog.text
    assert "out of memory" not in str(caught.value)


@pytest.mark.parametrize("answer", BAD_ANSWERS.values(), ids=BAD_ANSWERS.keys())
def test_a_worker_that_talks_nonsense_is_an_error(video, maker_for, answer):
    with pytest.raises(Pose3DError):
        maker_for(ANSWER + answer).make(video, _long(30))
    video.unlink()


def test_a_process_that_cannot_start_is_an_error(video, maker_for, monkeypatch):
    def refuse(*args, **kwargs):
        raise OSError("not enough memory")

    monkeypatch.setattr(subprocess, "run", refuse)
    with pytest.raises(Pose3DError):
        maker_for(GOOD_WORKER).make(video, _long(30))


def _lost_contact():
    contact = _section(_long(30))[1].contact_point
    return _long(30, dropout=(contact - 2, contact + 2), lost="wrist")


@pytest.mark.parametrize(
    "pose",
    [
        make_pose("u", STILL),
        _lost_contact(),
        _long(30, dropout=(0, 1000), lost="body"),
        make_pose("u").model_copy(update={"frames": []}),
    ],
    ids=["no swing", "contact not trusted", "nobody there", "no frames"],
)
def test_no_swing_is_said_before_any_process_starts(video, maker_for, monkeypatch, pose):
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail("a process was started"))
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: pytest.fail("a process was started"))
    with pytest.raises(NoSwing):
        maker_for(GOOD_WORKER).make(video, pose)


# ---- Is 3D available ------------------------------------------------------------


def test_available_needs_every_file_and_package(tmp_path, monkeypatch):
    asked = []
    monkeypatch.setattr(
        pose3d.importlib.util, "find_spec", lambda name: asked.append(name) or object()
    )
    assert not pose3d_available(None)
    assert not pose3d_available(tmp_path / "missing")
    for name in MODEL_FILES:
        assert not pose3d_available(tmp_path)
        (tmp_path / name).write_bytes(b"")
    assert pose3d_available(tmp_path)
    assert {"torch", "torchvision"} <= set(asked)
    monkeypatch.setattr(
        pose3d.importlib.util, "find_spec", lambda name: None if name == "torch" else object()
    )
    assert not pose3d_available(tmp_path)
