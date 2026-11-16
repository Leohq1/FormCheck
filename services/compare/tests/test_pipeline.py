import numpy as np
import pytest
from formcheck_compare.diff import ComparisonError, compare_poses
from formcheck_compare.dtw import dtw_path, mapped_reference, standardize_pair
from formcheck_compare.features import extract_features
from formcheck_compare.key_moments import detect_moments
from formcheck_compare.schemas import PoseData
from synthetic import Swing, make_pose


def _ids(result):
    return [item.fault_id for item in result.differences]


def _moments(result):
    return {item.name: (item.user_frame, item.reference_frame) for item in result.key_moments}


# ---- DTW ------------------------------------------------------------------------


def test_dtw_identical_sequences_follow_the_diagonal():
    series = np.sin(np.linspace(0, 3, 20))[:, None]
    path, cost = dtw_path(series, series)
    assert path == [(i, i) for i in range(20)]
    assert cost == pytest.approx(0.0)


def test_dtw_recovers_a_time_stretch():
    reference = np.sin(np.linspace(0, np.pi, 20))[:, None]
    user = np.sin(np.linspace(0, np.pi, 40))[:, None]  # same motion, half speed
    path, _ = dtw_path(user, reference)
    assert path[0] == (0, 0) and path[-1] == (39, 19)
    peak_user = int(np.argmax(user[:, 0]))
    assert abs(mapped_reference(path, peak_user) - int(np.argmax(reference[:, 0]))) <= 1


def test_standardize_drops_columns_missing_in_either_video():
    user = np.array([[1.0, np.nan], [2.0, np.nan]])
    reference = np.array([[1.0, 5.0], [3.0, 6.0]])
    u, r = standardize_pair(user, reference)
    assert u.shape == (2, 1) and r.shape == (2, 1)


# ---- features & key moments -----------------------------------------------------


def test_features_measure_the_injected_angles():
    features = extract_features(make_pose("u", Swing(contact_elbow=140, prep_knee=150)))
    moments = detect_moments(features)
    assert features.hitting_side == "right"
    assert features.at("elbow_angle", moments.contact_point) == pytest.approx(140, abs=1)
    assert features.at("knee_angle", moments.racket_up) == pytest.approx(150, abs=1)
    assert moments.racket_up < moments.contact_point < moments.follow_through


def test_left_handed_player_is_detected_and_mirror_invariant():
    right = extract_features(make_pose("r", Swing()))
    left = extract_features(make_pose("l", Swing(left_handed=True)))
    assert left.hitting_side == "left"
    for name in ("elbow_angle", "arm_elevation", "wrist_height"):
        np.testing.assert_allclose(left.values[name], right.values[name], atol=1e-6)


def test_low_visibility_frames_are_interpolated():
    features = extract_features(make_pose("u", Swing(dropout=(30, 33))))
    assert np.isfinite(features.values["elbow_angle"]).all()
    assert features.coverage["elbow_angle"] < 1.0


# ---- diff engine -----------------------------------------------------------------


def test_identical_swing_has_no_differences():
    result = compare_poses(make_pose("u"), make_pose("r"))
    assert result.differences == []
    assert all(user == ref for user, ref in _moments(result).values())


@pytest.mark.parametrize(
    "swing",
    [
        Swing(swing_seconds=1.8, idle_before=40, idle_after=30),  # slower, idle padding
        Swing(scale=0.6),  # smaller in frame / different proportions
        Swing(left_handed=True),
    ],
)
def test_benign_variation_produces_no_faults(swing):
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    assert result.differences == []


def test_alignment_maps_contact_to_contact_despite_timing():
    user = make_pose("u", Swing(swing_seconds=1.8, idle_before=40))
    reference = make_pose("r")
    result = compare_poses(user, reference)
    user_contact = detect_moments(extract_features(user)).contact_point
    ref_contact = detect_moments(extract_features(reference)).contact_point
    assert _moments(result)["contact_point"] == (user_contact, ref_contact)
    # frame_mapping uses original frame indexes and covers the analysis window.
    assert any(m.user_frame == user_contact for m in result.frame_mapping)
    assert result.frame_mapping[0].user_frame > 0


@pytest.mark.parametrize(
    ("swing", "fault", "description"),
    [
        (Swing(contact_elbow=140), "late_elbow_extension", "late elbow extension at contact"),
        (Swing(prep_knee=165), "limited_leg_loading", "limited knee bend while loading"),
        (Swing(prep_elevation=85), "low_elbow_in_preparation", None),
        (Swing(rotation=5), "limited_trunk_rotation", None),
        (Swing(contact_elevation=135, contact_elbow=170), "arm_not_raised_at_contact", None),
    ],
)
def test_injected_faults_are_detected_and_described(swing, fault, description):
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    assert fault in _ids(result)
    found = next(item for item in result.differences if item.fault_id == fault)
    assert found.semantic_description
    if description:
        assert found.semantic_description == description
    assert found.delta == pytest.approx(found.user_value - found.reference_value, abs=0.02)


def test_at_most_three_differences_sorted_by_severity():
    swing = Swing(contact_elbow=130, prep_knee=170, prep_elevation=80, rotation=2)
    result = compare_poses(make_pose("u", swing), make_pose("r"))
    severities = [item.severity for item in result.differences]
    assert len(severities) == 3
    assert severities == sorted(severities, reverse=True)


def test_missing_body_raises_a_safe_error():
    pose = make_pose("u")
    blank = PoseData.model_validate(
        {
            **pose.model_dump(),
            "frames": [
                {
                    **frame.model_dump(),
                    "landmarks": [
                        {**mark.model_dump(), "x": None, "y": None, "z": None, "visibility": 0.0}
                        for mark in frame.landmarks
                    ],
                }
                for frame in pose.frames
            ],
        }
    )
    with pytest.raises(ComparisonError):
        compare_poses(blank, make_pose("r"))


def test_raised_sighting_arm_and_contact_dropout_keep_the_racket_arm():
    # Non-racket arm raised high during preparation; racket wrist lost around contact.
    swing = Swing(off_arm_raise=170.0, dropout=(36, 41))
    features = extract_features(make_pose("u", swing))
    assert features.hitting_side == "right"


def test_metrics_lost_at_the_key_moment_are_not_judged():
    # A bent elbow that is never actually tracked at contact must not become a fault.
    reference = make_pose("r")
    contact = detect_moments(extract_features(reference)).contact_point
    swing = Swing(contact_elbow=140, dropout=(contact - 3, contact + 4))
    result = compare_poses(make_pose("u", swing), reference)
    assert "late_elbow_extension" not in _ids(result)
