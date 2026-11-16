"""Diff Engine: aligned sequences -> joint/angle differences -> semantic descriptions.

Steps:
1. Extract features for both swings and detect key moments.
2. DTW-align the two analysis windows.
3. At each user key moment, read the DTW-matched reference frame and compare.
4. Translate differences that exceed a threshold into coaching language.

Thresholds are starting values for human review (design doc section 6.1). They are
deliberately conservative: a missed tip is safer than a wrong one.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

from formcheck_compare.dtw import dtw_path, mapped_reference, standardize_pair
from formcheck_compare.features import (
    FEATURE_NAMES,
    FeatureError,
    SwingFeatures,
    extract_features,
)
from formcheck_compare.key_moments import KEY_MOMENT_NAMES, detect_moments
from formcheck_compare.schemas import Difference, FrameMatch, KeyMoment, PoseData

MAX_DIFFERENCES = 3
MIN_FEATURE_COVERAGE = 0.4


@dataclass(frozen=True)
class FaultRule:
    fault_id: str
    key_moment: str
    metric: str
    joint_or_segment: str
    # A fault fires when direction * delta >= threshold.
    direction: Literal[-1, 1]
    threshold: float
    description: str
    fault_tags: tuple[str, ...]
    phase: str
    unit: str


# Semantic translation table: numeric difference -> recognizable coaching concept.
FAULT_RULES: tuple[FaultRule, ...] = (
    FaultRule(
        fault_id="late_elbow_extension",
        key_moment="contact_point",
        metric="elbow_angle",
        joint_or_segment="hitting_elbow",
        direction=-1,
        threshold=15.0,
        description="late elbow extension at contact",
        fault_tags=("arm_extension",),
        phase="estimated_contact",
        unit="deg",
    ),
    FaultRule(
        fault_id="low_contact_point",
        key_moment="contact_point",
        metric="wrist_height",
        joint_or_segment="hitting_wrist",
        direction=-1,
        threshold=0.3,
        description="contact point lower than the reference",
        fault_tags=("arm_extension", "contact_reach"),
        phase="estimated_contact",
        unit="torso_lengths",
    ),
    FaultRule(
        fault_id="arm_not_raised_at_contact",
        key_moment="contact_point",
        metric="arm_elevation",
        joint_or_segment="hitting_shoulder",
        direction=-1,
        threshold=15.0,
        description="hitting arm not raised fully overhead at contact",
        fault_tags=("arm_extension", "contact_reach"),
        phase="estimated_contact",
        unit="deg",
    ),
    FaultRule(
        fault_id="low_elbow_in_preparation",
        key_moment="racket_up",
        metric="arm_elevation",
        joint_or_segment="hitting_shoulder",
        direction=-1,
        threshold=20.0,
        description="elbow held too low in the racket-up position",
        fault_tags=("preparation",),
        phase="backswing",
        unit="deg",
    ),
    FaultRule(
        fault_id="limited_trunk_rotation",
        key_moment="contact_point",
        metric="trunk_rotation",
        joint_or_segment="trunk",
        direction=-1,
        threshold=0.25,
        description="limited trunk rotation from racket-up to contact",
        fault_tags=("preparation",),
        phase="backswing",
        unit="shoulder_width_change",
    ),
    FaultRule(
        fault_id="limited_leg_loading",
        key_moment="racket_up",
        metric="knee_angle",
        joint_or_segment="knees",
        direction=1,
        threshold=15.0,
        description="limited knee bend while loading",
        fault_tags=("preparation",),
        phase="backswing",
        unit="deg",
    ),
    FaultRule(
        fault_id="abbreviated_follow_through",
        key_moment="follow_through",
        metric="wrist_drop",
        joint_or_segment="hitting_wrist",
        direction=-1,
        threshold=0.5,
        description="racket arm stops short after contact",
        fault_tags=("follow_through", "recovery"),
        phase="recovery",
        unit="torso_lengths",
    ),
)


class ComparisonError(Exception):
    """Safe-to-show reason the two swings could not be compared."""


@dataclass(frozen=True)
class DiffResult:
    frame_mapping: list[FrameMatch]
    key_moments: list[KeyMoment]
    differences: list[Difference]
    alignment_cost: float
    user_side: str
    reference_side: str


def compare_poses(user: PoseData, reference: PoseData) -> DiffResult:
    try:
        user_features = extract_features(user)
        reference_features = extract_features(reference)
    except FeatureError as exc:
        raise ComparisonError(str(exc)) from exc
    user_moments = detect_moments(user_features)
    reference_moments = detect_moments(reference_features)

    user_window = user_features.matrix(
        FEATURE_NAMES, user_moments.window_start, user_moments.window_stop
    )
    reference_window = reference_features.matrix(
        FEATURE_NAMES, reference_moments.window_start, reference_moments.window_stop
    )
    try:
        user_std, reference_std = standardize_pair(user_window, reference_window)
        path, cost = dtw_path(user_std, reference_std)
    except ValueError as exc:
        raise ComparisonError(f"The swings could not be aligned: {exc}") from exc

    # Convert window positions back to original frame indexes.
    frame_mapping = [
        FrameMatch(
            user_frame=int(user_features.frame_indexes[user_moments.window_start + i]),
            reference_frame=int(
                reference_features.frame_indexes[reference_moments.window_start + j]
            ),
        )
        for i, j in path
    ]

    matched: dict[str, tuple[int, int]] = {}
    key_moments: list[KeyMoment] = []
    for name in KEY_MOMENT_NAMES:
        user_pos = user_moments.position(name)
        ref_pos = reference_moments.window_start + mapped_reference(
            path, user_pos - user_moments.window_start
        )
        matched[name] = (user_pos, ref_pos)
        key_moments.append(
            KeyMoment(
                name=name,
                user_frame=int(user_features.frame_indexes[user_pos]),
                reference_frame=int(reference_features.frame_indexes[ref_pos]),
            )
        )

    unreliable = set(user_moments.unreliable) | set(reference_moments.unreliable)
    differences = _differences(user_features, reference_features, matched, unreliable)
    return DiffResult(
        frame_mapping=frame_mapping,
        key_moments=key_moments,
        differences=differences,
        alignment_cost=cost,
        user_side=user_features.hitting_side,
        reference_side=reference_features.hitting_side,
    )


def _metric(
    features: SwingFeatures,
    metric: str,
    position: int,
    racket_up: int,
    contact: int,
) -> float:
    if metric == "trunk_rotation":
        # How much the apparent shoulder width changes between racket-up and contact.
        width = features.values["shoulder_width"]
        return float(abs(width[position] - width[racket_up]))
    if metric == "wrist_drop":
        height = features.values["wrist_height"]
        return float(height[contact] - height[position])
    return features.at(metric, position)


def _coverage_ok(features: SwingFeatures, metric: str) -> bool:
    source = {
        "trunk_rotation": "shoulder_width",
        "wrist_drop": "wrist_height",
    }.get(metric, metric)
    return features.coverage.get(source, 0.0) >= MIN_FEATURE_COVERAGE


def _measured_ok(
    features: SwingFeatures, metric: str, position: int, racket_up: int, contact: int
) -> bool:
    """Only judge values that were tracked at the moment, not filled by interpolation."""
    if metric == "trunk_rotation":
        needed = [("shoulder_width", position), ("shoulder_width", racket_up)]
    elif metric == "wrist_drop":
        needed = [("wrist_height", contact), ("wrist_height", position)]
    else:
        needed = [(metric, position)]
    return all(features.measured_near(name, at) for name, at in needed)


def _differences(
    user: SwingFeatures,
    reference: SwingFeatures,
    matched: dict[str, tuple[int, int]],
    unreliable: set[str],
) -> list[Difference]:
    found: list[Difference] = []
    for rule in FAULT_RULES:
        moments_used = {rule.key_moment}
        if rule.metric == "trunk_rotation":
            moments_used.add("racket_up")
        if rule.metric == "wrist_drop":
            moments_used.add("contact_point")
        if moments_used & unreliable:
            continue  # The moment itself could not be located with confidence.
        if not (_coverage_ok(user, rule.metric) and _coverage_ok(reference, rule.metric)):
            continue  # Too little reliable tracking to judge this metric.
        user_pos, ref_pos = matched[rule.key_moment]
        user_up, ref_up = matched["racket_up"]
        user_contact, ref_contact = matched["contact_point"]
        if not (
            _measured_ok(user, rule.metric, user_pos, user_up, user_contact)
            and _measured_ok(reference, rule.metric, ref_pos, ref_up, ref_contact)
        ):
            continue  # Landmarks dropped out at this moment (e.g. motion blur at contact).
        user_value = _metric(
            user, rule.metric, user_pos, matched["racket_up"][0], matched["contact_point"][0]
        )
        reference_value = _metric(
            reference, rule.metric, ref_pos, matched["racket_up"][1], matched["contact_point"][1]
        )
        if not (np.isfinite(user_value) and np.isfinite(reference_value)):
            continue
        delta = user_value - reference_value
        severity = rule.direction * delta / rule.threshold
        if severity < 1.0:
            continue
        found.append(
            Difference(
                joint_or_segment=rule.joint_or_segment,
                metric=_metric_label(rule),
                key_moment=rule.key_moment,
                user_value=round(user_value, 2),
                reference_value=round(reference_value, 2),
                delta=round(delta, 2),
                semantic_description=rule.description,
                fault_id=rule.fault_id,
                fault_tags=list(rule.fault_tags),
                phase=rule.phase,
                severity=round(float(severity), 2),
            )
        )
    found.sort(key=lambda item: item.severity, reverse=True)
    return found[:MAX_DIFFERENCES]


def _metric_label(rule: FaultRule) -> str:
    return f"{rule.metric}_{rule.unit}" if rule.unit != "deg" else "angle_deg"


RULES_BY_ID = {rule.fault_id: rule for rule in FAULT_RULES}
