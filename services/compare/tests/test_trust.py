"""The comparison must stay honest: stable alignment, no false "all good", usable references."""

import dataclasses

import numpy as np
import pytest
from formcheck_compare.diff import ComparisonError, compare_poses
from formcheck_compare.features import extract_features
from formcheck_compare.key_moments import detect_moments, has_overhead_swing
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
