"""Key-moment detection within one swing (design doc open item, resolved here).

Heuristics, chosen because MediaPipe does not track the racket or shuttle:

* ``contact_point``: the frame where the hitting wrist is highest relative to the
  shoulders. In an overhead smash/clear the shuttle is met at full reach.
* ``racket_up``: the frame with the most flexed hitting elbow in the second
  before contact (the loaded "racket-up" position).
* ``follow_through``: the frame where the hitting wrist is lowest in the half
  second after contact.

The analysis window spans just before ``racket_up`` to the end of the follow-through
search, so idle time at the start or end of a clip does not distort DTW.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from formcheck_compare.features import SwingFeatures, smooth

PREPARATION_SECONDS = 1.0
FOLLOW_SECONDS = 0.5
LEAD_IN_SECONDS = 0.2

KEY_MOMENT_NAMES = ("racket_up", "contact_point", "follow_through")


@dataclass(frozen=True)
class SwingMoments:
    """Positions (indexes into the feature arrays, not frame numbers)."""

    racket_up: int
    contact_point: int
    follow_through: int
    window_start: int
    window_stop: int  # exclusive
    # Moments whose defining extreme fell next to a tracking gap. The true peak may
    # have been inside the gap, so measurements there are not trusted.
    unreliable: frozenset[str] = frozenset()

    def position(self, name: str) -> int:
        return int(getattr(self, name))


def detect_moments(features: SwingFeatures) -> SwingMoments:
    count = len(features)
    fps = features.fps
    height = smooth(features.values["wrist_height"], 3)
    contact = int(np.argmax(height))

    prep_from = max(0, contact - int(round(PREPARATION_SECONDS * fps)))
    if prep_from < contact:
        elbow = features.values["elbow_angle"][prep_from:contact]
        racket_up = prep_from + int(np.argmin(elbow))
    else:
        racket_up = contact

    follow_to = min(count, contact + 1 + int(round(FOLLOW_SECONDS * fps)))
    if contact + 1 < follow_to:
        follow = contact + 1 + int(np.argmin(height[contact + 1 : follow_to]))
    else:
        follow = contact

    start = max(0, racket_up - int(round(LEAD_IN_SECONDS * fps)))
    stop = max(follow + 1, min(count, follow_to))
    unreliable = {
        name
        for name, feature, position in (
            ("racket_up", "elbow_angle", racket_up),
            ("contact_point", "wrist_height", contact),
            ("follow_through", "wrist_height", follow),
        )
        if not _tracked_around(features, feature, position)
    }
    return SwingMoments(
        racket_up=racket_up,
        contact_point=contact,
        follow_through=follow,
        window_start=start,
        window_stop=stop,
        unreliable=frozenset(unreliable),
    )


def _tracked_around(features: SwingFeatures, feature: str, position: int) -> bool:
    """The feature was measured at the moment and on both neighbouring frames."""
    mask = features.measured[feature]
    lo, hi = max(0, position - 1), min(len(mask), position + 2)
    return bool(mask[lo:hi].all())
