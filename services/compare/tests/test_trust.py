"""The comparison must stay honest: stable alignment, no false "all good", usable references."""

import dataclasses
import functools

import numpy as np
import pytest
from formcheck_compare.diff import ComparisonError, compare_poses
from formcheck_compare.features import extract_features
from formcheck_compare.key_moments import KEY_MOMENT_NAMES, detect_moments, has_overhead_swing
from synthetic import Swing, make_pose

STILL = Swing(
    contact_elevation=20,
    contact_elbow=160,
    prep_elevation=20,
    prep_knee=170,
    follow_elevation=20,
    rotation=0,
)


def _contact(result):
    return next(item for item in result.key_moments if item.name == "contact_point")


def _status(result):
    return {check.fault_id: check.status for check in result.checks}


@pytest.mark.parametrize("elevation", [172, 150, 130, 110, 90])
def test_bad_form_does_not_move_the_reference_contact(elevation):
    reference = make_pose("r")
    expected = extract_features(reference)
    contact = detect_moments(expected).contact_point
    result = compare_poses(make_pose("u", Swing(contact_elevation=elevation)), reference)
    assert _contact(result).reference_frame == contact
    for item in result.differences:
        if item.fault_id == "arm_not_raised_at_contact":
            assert item.reference_value == pytest.approx(
                expected.at("arm_elevation", contact), abs=0.01
            )


@pytest.mark.parametrize("seconds", [0.6, 0.9, 1.8, 2.6])
def test_swing_speed_does_not_move_the_reference_contact(seconds):
    reference = make_pose("r")
    contact = detect_moments(extract_features(reference)).contact_point
    result = compare_poses(make_pose("u", Swing(swing_seconds=seconds)), reference)
    assert _contact(result).reference_frame == contact
    pairs = [(m.user_frame, m.reference_frame) for m in result.frame_mapping]
    assert (_contact(result).user_frame, contact) in pairs
    assert pairs == sorted(set(pairs))  # monotonic, no repeated boundary frames


def test_every_check_reports_a_status():
    clean = compare_poses(make_pose("u"), make_pose("r"))
    assert set(_status(clean).values()) == {"ok"}
    bent = _status(compare_poses(make_pose("u", Swing(contact_elbow=140)), make_pose("r")))
    assert bent["late_elbow_extension"] == "fault"


def test_untracked_contact_is_not_assessed_rather_than_ok():
    contact = detect_moments(extract_features(make_pose("r"))).contact_point
    swing = Swing(contact_elbow=130, dropout=(contact - 3, contact + 4))
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    check = next(c for c in result.checks if c.fault_id == "late_elbow_extension")
    assert check.status == "not_assessed"
    assert check.reason


def test_clip_without_an_overhead_swing_is_rejected():
    with pytest.raises(ComparisonError, match="overhead swing"):
        compare_poses(make_pose("u", STILL), make_pose("r"))


def test_a_poor_but_real_swing_is_not_rejected():
    result = compare_poses(
        make_pose("u", Swing(contact_elevation=95, contact_elbow=120)), make_pose("r")
    )
    assert result.differences


def test_short_follow_through_is_a_fault_for_clears_only():
    # The smash source describes a short follow-through, so it must not be flagged there.
    user, reference = make_pose("u", Swing(follow_elevation=120)), make_pose("r")
    assert "abbreviated_follow_through" not in _status(compare_poses(user, reference, "smash"))
    clear = _status(compare_poses(user, reference, "clear"))
    assert clear["abbreviated_follow_through"] == "fault"


def test_joints_are_named_by_the_users_own_side():
    for left, name in ((False, "right_elbow"), (True, "left_elbow")):
        swing = Swing(contact_elbow=140, left_handed=left)
        result = compare_poses(make_pose("u", swing), make_pose("r"))
        assert result.differences[0].joint_or_segment == name


def test_tracker_start_up_wobble_is_not_a_swing():
    # Seen with real MediaPipe output: a motionless player whose first frames jump about.
    features = extract_features(make_pose("u", STILL))
    height = np.full(len(features), 0.70)
    height[2:8] = 0.10
    height[8::3] += 0.01
    still = dataclasses.replace(features, values={**features.values, "wrist_height": height})
    assert not has_overhead_swing(still)
    assert has_overhead_swing(extract_features(make_pose("u")))


# ---- tracking gaps ----------------------------------------------------------------
# A gap is a run of frames where the wrist, elbow, both or the whole body was not tracked.
# Over 100 ms (3 frames at 30 fps, 6 at 60) near the swing it must not be judged.

LOST = ("wrist", "elbow", "both", "body")
ALL_MOMENTS = set(KEY_MOMENT_NAMES)
LATE, ARM = "late_elbow_extension", "arm_not_raised_at_contact"


@functools.lru_cache(maxsize=None)
def _clip(fps, seconds, lost=None):
    dropout = (0, 10_000) if lost else None
    swing = Swing(fps=fps, swing_seconds=seconds, dropout=dropout, lost=lost or "side")
    return make_pose("clip", swing)


def _with_gap(fps, seconds, lost, start, length):
    """The clean clip with some frames swapped for ones where tracking was lost."""
    clean, gone = _clip(fps, seconds).frames, _clip(fps, seconds, lost).frames
    stop = start + length
    frames = clean[:start] + gone[start:stop] + clean[stop:]
    return _clip(fps, seconds).model_copy(update={"frames": frames})


def _faults(result):
    return {check.fault_id for check in result.checks if check.status == "fault"}


def _not_assessed(result):
    return {check.fault_id for check in result.checks if check.status == "not_assessed"}


def _false_faults(fps, seconds, lost, length):
    """Slide a gap through every position: {(shot, start): faults}, and how many compared."""
    clean = _clip(fps, seconds)
    # A clear runs every smash check and one more, so smashes are only repeated for one kind.
    shots = ("smash", "clear") if lost == "wrist" else ("clear",)
    for shot in shots:
        assert set(_status(compare_poses(clean, clean, shot)).values()) == {"ok"}
    found, compared = {}, 0
    for start in range(len(clean.frames) - length + 1):
        user = _with_gap(fps, seconds, lost, start, length)
        try:
            results = {shot: compare_poses(user, clean, shot) for shot in shots}
        except ComparisonError as error:
            assert "overhead swing" in str(error)  # too little left to see a swing
            continue
        compared += 1
        for shot, result in results.items():
            assert result.user_side == "right", (shot, start)  # never the wrong arm
            if _faults(result):
                found[shot, start] = _faults(result)
    return found, compared


@pytest.fixture
def features_once(monkeypatch):
    """Measure each clip once, so that the sweeps stay quick."""
    known = {}

    def cached(pose):
        if id(pose) not in known:
            known[id(pose)] = (pose, extract_features(pose))  # keeps the pose, so ids stay unique
        return known[id(pose)][1]

    monkeypatch.setattr("formcheck_compare.diff.extract_features", cached)


@pytest.mark.parametrize("lost", LOST)
@pytest.mark.parametrize("seconds", [1.2, 0.6])
@pytest.mark.parametrize(("fps", "lengths"), [(30.0, (4, 5, 15)), (60.0, (7, 30))])
def test_long_gaps_never_cause_a_false_fault(features_once, fps, lengths, seconds, lost):
    found, compared, positions = {}, 0, 0
    for length in lengths:
        faults, count = _false_faults(fps, seconds, lost, length)
        found.update({(length, *case): ids for case, ids in faults.items()})
        compared += count
        positions += len(_clip(fps, seconds).frames) - length + 1
    assert compared >= 0.85 * positions
    assert found == {}


# The only false faults that 100 ms gaps still cause: {start of the gap: faults}. Losing
# just the elbow causes none, because it is judged only on frames where it was seen.
KNOWN_SHORT_GAP_FAULTS = {
    (30.0, 0.6, "wrist"): {24: {LATE, ARM}},
    (30.0, 0.6, "both"): {24: {LATE, ARM}},
    (30.0, 0.6, "body"): {24: {LATE, ARM}},
    (60.0, 0.6, "wrist"): {37: {LATE}},
    (60.0, 0.6, "both"): {37: {LATE}},
    (60.0, 0.6, "body"): {37: {LATE}},
}


@pytest.mark.parametrize("lost", LOST)
@pytest.mark.parametrize("seconds", [1.2, 0.6])
@pytest.mark.parametrize(("fps", "length"), [(30.0, 3), (60.0, 6)])
def test_short_gaps_cause_no_new_false_faults(features_once, fps, length, seconds, lost):
    found, compared = _false_faults(fps, seconds, lost, length)
    assert compared == len(_clip(fps, seconds).frames) - length + 1
    known = KNOWN_SHORT_GAP_FAULTS.get((fps, seconds, lost), {})
    new = {case: ids for case, ids in found.items() if not ids <= known.get(case[1], set())}
    assert new == {}


@pytest.mark.parametrize(
    ("user", "reference", "moments", "cost", "differences"),
    [
        (Swing(), Swing(), [(29, 29), (38, 38), (46, 46)], 0.0, []),
        (
            Swing(fps=60, swing_seconds=0.6),
            Swing(fps=60, swing_seconds=0.6),
            [(29, 29), (38, 38), (46, 46)],
            0.0,
            [],
        ),
        (
            Swing(contact_elevation=135, rotation=5, left_handed=True, swing_seconds=1.8),
            Swing(),
            [(39, 29), (48, 38), (63, 46)],
            1.0125174732905613,
            [
                (ARM, 129.92, 175.77, 3.06),
                ("limited_trunk_rotation", 0.06, 0.5, 1.75),
                (LATE, 145.17, 170.0, 1.66),
            ],
        ),
        (
            Swing(follow_elevation=120, prep_elevation=85),
            Swing(fps=60),
            [(29, 49), (38, 66), (46, 82)],
            1.288637027849912,
            [
                ("abbreviated_follow_through", 0.31, 1.49, 2.37),
                ("low_elbow_in_preparation", 83.07, 113.09, 1.5),
            ],
        ),
    ],
)
def test_swings_without_gaps_give_the_same_result_as_before(
    user, reference, moments, cost, differences
):
    result = compare_poses(make_pose("u", user), make_pose("r", reference), "clear")
    assert [(m.user_frame, m.reference_frame) for m in result.key_moments] == moments
    assert result.alignment_cost == pytest.approx(cost)
    found = [
        (d.fault_id, d.user_value, d.reference_value, d.severity) for d in result.differences
    ]
    assert found == differences
    assert _faults(result) == {item[0] for item in differences}
    assert _not_assessed(result) == set()


@pytest.mark.parametrize(
    ("gap", "lost"),
    [(None, "side"), *((gap, lost) for gap in ((0, 45), (125, 156)) for lost in LOST)],
)
def test_a_real_fault_is_still_reported_when_the_gap_is_far_from_the_swing(gap, lost):
    # Contact is at frame 88, so these gaps are more than a second away from it.
    swing = Swing(
        idle_before=60, idle_after=60, contact_elbow=140, prep_knee=165, dropout=gap, lost=lost
    )
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    assert _faults(result) == {LATE, "limited_leg_loading"}
    assert _not_assessed(result) == set()


@pytest.mark.parametrize("lost", ["wrist", "both", "body"])
def test_a_gap_in_the_reference_does_not_hide_a_real_fault_as_ok(lost):
    # The true contact is frame 38; frame 36 is the highest one still seen.
    user = make_pose("u", Swing(contact_elbow=140))
    result = compare_poses(user, make_pose("r", Swing(dropout=(37, 42), lost=lost)))
    assert set(_status(result).values()) == {"not_assessed"}


@pytest.mark.parametrize(
    "swing",
    [
        Swing(idle_before=0, swing_seconds=0.6, dropout=(0, 5), lost="body"),  # contact 13
        Swing(idle_after=2, dropout=(44, 48), lost="body"),  # contact 38, last frame 47
    ],
)
def test_clips_that_start_or_end_in_a_gap_near_contact_are_not_judged(swing):
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    assert set(_status(result).values()) == {"not_assessed"}


def _unreliable_with_gap(features, name, start, stop):
    """Mark frames as not measured but keep the values, so that the moments cannot move."""
    mask = features.measured[name].copy()
    mask[start:stop] = False
    gapped = dataclasses.replace(features, measured={**features.measured, name: mask})
    return detect_moments(gapped).unreliable


@pytest.mark.parametrize(
    ("name", "distrusted"), [("wrist_height", ALL_MOMENTS), ("elbow_angle", {"racket_up"})]
)
@pytest.mark.parametrize(
    ("fps", "allowed"),
    [(25.0, 2), (28.0, 2), (29.0, 2), (29.97, 3), (30.0, 3), (59.94, 6), (60.0, 6), (120.0, 12)],
)
def test_a_gap_is_allowed_up_to_100_ms_and_not_one_frame_more(fps, allowed, name, distrusted):
    features = extract_features(make_pose("u", Swing(fps=fps)))
    start = detect_moments(features).racket_up + 2  # clear of the frames beside each moment
    assert start + allowed + 1 < detect_moments(features).contact_point
    assert _unreliable_with_gap(features, name, start, start + allowed) == set()
    assert _unreliable_with_gap(features, name, start, start + allowed + 1) == distrusted


@pytest.mark.parametrize(
    ("name", "start", "stop", "distrusted"),
    [
        # Within half a second of contact is frames 73 to 103.
        ("wrist_height", 0, 74, ALL_MOMENTS),
        ("wrist_height", 0, 73, set()),
        ("wrist_height", 103, 156, ALL_MOMENTS),
        ("wrist_height", 104, 156, set()),
        # The second before contact is frames 58 to 87.
        ("elbow_angle", 0, 59, {"racket_up"}),
        ("elbow_angle", 0, 58, set()),
        ("elbow_angle", 87, 156, {"racket_up"}),
        ("elbow_angle", 88, 156, set()),
    ],
)
def test_a_long_gap_counts_if_even_one_frame_of_it_is_inside(name, start, stop, distrusted):
    features = extract_features(make_pose("u", Swing(idle_before=60, idle_after=60)))
    assert (detect_moments(features).contact_point, len(features)) == (88, 156)
    assert _unreliable_with_gap(features, name, start, stop) == distrusted


def test_an_elbow_gap_before_contact_only_stops_the_racket_up_checks():
    # Racket-up is frame 29 and contact 38; both were seen.
    swing = Swing(dropout=(31, 35), lost="elbow")
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    assert _not_assessed(result) == {
        "low_elbow_in_preparation",
        "limited_trunk_rotation",
        "limited_leg_loading",
    }
    assert _faults(result) == set()


@pytest.mark.parametrize("gapped", ["user", "reference"])
@pytest.mark.parametrize(("frame", "skipped"), [(37, set()), (38, {LATE, ARM}), (39, set())])
def test_the_elbow_is_judged_only_if_seen_on_the_contact_frame(frame, skipped, gapped):
    clean = make_pose("r")
    lost = make_pose("u", Swing(dropout=(frame, frame + 1), lost="elbow"))
    pair = (lost, clean) if gapped == "user" else (clean, lost)
    result = compare_poses(*pair)
    assert _not_assessed(result) == skipped
    assert _faults(result) == set()


def test_trunk_rotation_is_judged_only_if_seen_on_the_racket_up_frame():
    user = make_pose("u")
    for mark in user.frames[29].landmarks:  # racket-up
        if mark.name == "left_shoulder":
            mark.visibility = 0.0
    assert _not_assessed(compare_poses(user, make_pose("r"))) == {"limited_trunk_rotation"}


def test_measured_at_looks_at_that_frame_only():
    features = extract_features(make_pose("u", Swing(dropout=(20, 21), lost="elbow")))
    assert [features.measured_at("elbow_angle", at) for at in (19, 20, 21)] == [True, False, True]
    assert features.measured_at("wrist_height", 20) is True


# ---- uneven timing ----------------------------------------------------------------
# Phones record uneven steps and drop frames, so a gap is timed by the clock: from the last
# seen frame to the next one, less one normal (median) step.


def _without_frames(pose, dropped):
    """The clip as if the camera had never recorded these frames."""
    kept = [frame for at, frame in enumerate(pose.frames) if at not in dropped]
    frames = [frame.model_copy(update={"frame_index": at}) for at, frame in enumerate(kept)]
    return pose.model_copy(update={"frames": frames, "frame_count": len(frames)})


def _slow_swing_clip(idle_before=60, idle_after=60, **changes):
    """Steps of 16.7 ms while idle but 33.4 ms in the swing, which starts at idle_before."""
    timing = {"fps": 1000 / 16.7, "swing_seconds": 0.6}
    swing = Swing(idle_before=idle_before, idle_after=idle_after, **timing, **changes)
    return _without_frames(make_pose("u", swing), range(idle_before + 1, idle_before + 37, 2))


def test_a_long_gap_in_an_unevenly_timed_clip_is_not_judged():
    reference = make_pose("r", Swing(fps=60))
    clean = compare_poses(_slow_swing_clip(), reference, "clear")
    assert set(_status(clean).values()) == {"ok"}
    # Hides contact by losing frames 71 to 75 (82 to 90 before every other one was removed).
    # At the average frame rate they last 94 ms, but the seen frames beside them are 200 ms
    # apart.
    user = _slow_swing_clip(dropout=(82, 91), lost="both")
    assert user.frames[76].timestamp_ms - user.frames[70].timestamp_ms == 200
    result = compare_poses(user, reference, "clear")
    assert _faults(result) == set()
    assert set(_status(result).values()) == {"not_assessed"}


@pytest.mark.parametrize(
    ("dropped", "start", "lost", "distrusted"),
    [
        # Racket-up is frame 29 and contact 38, at 30 fps, before any frames are dropped.
        ({5}, 31, 3, set()),  # a dropped idle frame must not stretch a 100 ms gap
        ({5}, 31, 4, ALL_MOMENTS),
        ({32}, 32, 2, set()),  # dropped just before the lost frames: 3 missing, 100 ms
        ({32, 33}, 32, 2, ALL_MOMENTS),  # 4 missing
        ({34, 35}, 32, 2, ALL_MOMENTS),  # dropped just after them
    ],
)
def test_dropped_video_counts_only_where_it_is_part_of_the_gap(dropped, start, lost, distrusted):
    features = extract_features(_without_frames(make_pose("u"), dropped))
    assert _unreliable_with_gap(features, "wrist_height", start, start + lost) == distrusted


@pytest.mark.parametrize(("lost", "distrusted"), [(3, set()), (4, ALL_MOMENTS)])
def test_a_long_pause_in_the_recording_does_not_change_the_limit(lost, distrusted):
    # Two seconds of idle video are missing, which more than doubles the average step.
    clip = _without_frames(make_pose("u", Swing(idle_before=70)), range(5, 65))
    features = extract_features(clip)
    assert detect_moments(features).contact_point == 38
    assert _unreliable_with_gap(features, "wrist_height", 32, 32 + lost) == distrusted


@pytest.mark.parametrize(
    ("dropped", "status"), [(range(37, 40), "ok"), (range(37, 41), "not_assessed")]
)
def test_dropped_video_that_hides_contact_for_over_100_ms_is_not_judged(dropped, status):
    # Contact is frame 38. Every frame that was recorded is tracked.
    clean = make_pose("r")
    result = compare_poses(_without_frames(clean, dropped), clean, "clear")
    assert set(_status(result).values()) == {status}


@pytest.mark.parametrize(
    ("edge", "lost", "distrusted"),
    [
        ("start", 3, set()),
        ("start", 4, ALL_MOMENTS),
        # Contact is the fourth frame from the end, so losing three only spoils what is beside it.
        ("end", 3, {"contact_point", "follow_through"}),
        ("end", 4, ALL_MOMENTS),
    ],
)
def test_a_gap_at_the_edge_of_an_unevenly_timed_clip_uses_the_clock(edge, lost, distrusted):
    # The lost frames are 33.4 ms apart, in a clip that averages under 25 ms a frame.
    clip = _slow_swing_clip(**{"idle_before" if edge == "start" else "idle_after": 0})
    features = extract_features(clip)
    assert features.fps > 40
    start = 0 if edge == "start" else len(features) - lost
    assert _unreliable_with_gap(features, "wrist_height", start, start + lost) == distrusted


@pytest.mark.parametrize(("fps", "allowed"), [(30.0, 3), (60.0, 6)])
def test_the_100_ms_limit_is_the_same_wherever_the_gap_starts(fps, allowed):
    # Whole-millisecond timestamps make the steps 33 or 34 ms, or 16 or 17.
    features = extract_features(make_pose("u", Swing(fps=fps)))
    moments = detect_moments(features)
    for start in range(moments.racket_up + 2, moments.racket_up + 5):
        stop = start + allowed
        assert stop + 1 < moments.contact_point
        assert _unreliable_with_gap(features, "wrist_height", start, stop) == set()
        assert _unreliable_with_gap(features, "wrist_height", start, stop + 1) == ALL_MOMENTS


def _slow_idle_clip(idle_steps=2, **changes):
    """Steps of 16.7 ms in the swing, frames 30 to 65, but idle_steps times that while idle."""
    idle = 30 * idle_steps
    timing = {"fps": 1000 / 16.7, "swing_seconds": 0.6}
    clip = make_pose("u", Swing(idle_before=idle, idle_after=idle, **timing, **changes))
    kept = {*range(0, idle, idle_steps), *range(idle, idle + 36)}
    kept.update(range(idle + 35 + idle_steps, 2 * idle + 36, idle_steps))
    return _without_frames(clip, set(range(len(clip.frames))) - kept)


@pytest.mark.parametrize("idle_steps", [2, 3])
def test_a_long_gap_in_a_swing_filmed_faster_than_the_idle_is_not_judged(idle_steps):
    reference = make_pose("r", Swing(fps=60))
    clean = _slow_idle_clip(idle_steps)
    assert set(_status(compare_poses(clean, reference, "clear")).values()) == {"ok"}
    # Hides contact, frame 58, by losing frames 56 to 62: 117 ms of video. Taking off an idle
    # step instead of a swing one would make that 100 ms, or 84.
    idle = 30 * idle_steps
    dropout = (idle + 26, idle + 33)
    user = _slow_idle_clip(idle_steps, dropout=dropout, lost="both")
    times = [frame.timestamp_ms for frame in user.frames]
    assert times[63] - times[55] in (133, 134)
    result = compare_poses(user, reference, "clear")
    assert _faults(result) == set()
    assert set(_status(result).values()) == {"not_assessed"}


@pytest.mark.parametrize(
    ("clip", "name", "before_contact", "last_lost_ms", "distrusted"),
    [
        # At the average frame rate, half a second is only 18 frames (300 ms) of a fast swing.
        (_slow_idle_clip, "wrist_height", 24, 401, ALL_MOMENTS),
        (_slow_idle_clip, "elbow_angle", 41, 902, {"racket_up"}),
        # In a slow swing it is too many frames, and so reaches back over 600 ms.
        (_slow_swing_clip, "wrist_height", 18, 534, set()),
        (_slow_swing_clip, "elbow_angle", 48, 1035, set()),
    ],
)
def test_nearness_to_contact_is_measured_by_the_clock(
    clip, name, before_contact, last_lost_ms, distrusted
):
    # Within 500 ms of contact for the wrist, and in the 1000 ms before it for the elbow.
    features = extract_features(clip())
    contact = detect_moments(features).contact_point
    stop = contact - before_contact + 1
    times = features.times_ms
    assert times[contact] - times[stop - 1] == pytest.approx(last_lost_ms, abs=1)
    assert _unreliable_with_gap(features, name, stop - 10, stop) == distrusted


def test_slightly_jittery_timing_does_not_change_the_limit():
    clip = make_pose("u")
    times = np.cumsum([0, *([33, 34, 35, 32] * len(clip.frames))])
    frames = [
        frame.model_copy(update={"timestamp_ms": int(time)})
        for frame, time in zip(clip.frames, times, strict=False)
    ]
    features = extract_features(clip.model_copy(update={"frames": frames}))
    moments = detect_moments(features)
    for start in range(moments.racket_up + 2, moments.racket_up + 5):
        assert start + 4 < moments.contact_point
        assert _unreliable_with_gap(features, "wrist_height", start, start + 3) == set()
        assert _unreliable_with_gap(features, "wrist_height", start, start + 4) == ALL_MOMENTS
