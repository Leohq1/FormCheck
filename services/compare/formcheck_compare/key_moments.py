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

A moment is unreliable when tracking was lost right beside it. A long loss of the elbow in
the second before contact also makes ``racket_up`` unreliable. A long loss of the wrist near
contact makes all three unreliable, because the other two are found from contact.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from formcheck_compare.features import SwingFeatures, smooth

PREPARATION_SECONDS = 1.0
FOLLOW_SECONDS = 0.5
LEAD_IN_SECONDS = 0.2
# Longer gaps in tracking may hide the true moment. The 100 ms comes from made-up
# swings, not real video, so review it once there are real clips with gaps.
MAX_GAP_MS = 100.0
# Timestamps are whole milliseconds, so a gap of exactly 100 ms can measure 101: three
# frames lost at 30 fps can give 134 - 33.
GAP_TOLERANCE_MS = 1.0
# A clip counts as an overhead swing only if the racket wrist gets above the shoulders,
# having risen at least MIN_WRIST_RISE and then dropped at least MIN_WRIST_DROP (torso
# lengths). Kept loose so poor technique still passes.
MIN_WRIST_RISE = 0.5
MIN_WRIST_DROP = 0.3
SWING_SECONDS = 2.0  # searched each side of the highest point; generous for slow swings

KEY_MOMENT_NAMES = ("racket_up", "contact_point", "follow_through")


@dataclass(frozen=True)
class SwingMoments:
    """Positions (indexes into the feature arrays, not frame numbers)."""

    racket_up: int
    contact_point: int
    follow_through: int
    window_start: int
    window_stop: int  # exclusive
    # Moments that a tracking gap may have hidden (see the module docstring). The true peak
    # may have been inside the gap, so measurements there are not trusted.
    unreliable: frozenset[str] = frozenset()

    def position(self, name: str) -> int:
        return int(getattr(self, name))


def has_overhead_swing(features: SwingFeatures) -> bool:
    """The wrist must go up *and* come back down around its highest point.

    Total travel is not enough: MediaPipe takes a few frames to settle at the start of a
    clip, and that wobble alone can look like half a torso length of movement.
    """
    height = smooth(features.values["wrist_height"], 3)
    peak = int(np.argmax(height))
    reach = int(round(SWING_SECONDS * features.fps))
    before = height[max(0, peak - reach) : peak + 1]
    after = height[peak : peak + 1 + reach]
    top = height[peak]
    return bool(
        top > 0.0
        and top - before.min() >= MIN_WRIST_RISE
        and top - after.min() >= MIN_WRIST_DROP
    )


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
    # Gaps are looked for by the clock, because frames may be unevenly spaced. The median
    # step, because a few long steps skew the average.
    times = features.times_ms
    normal = float(np.median(np.diff(times))) if count > 1 else 1000.0 / fps
    now = float(times[contact])
    prep_start = now - 1000.0 * PREPARATION_SECONDS - normal / 2
    # Stops halfway to the frame before, so that contact itself is left out.
    prep_stop = float(times[max(0, contact - 1) : contact + 1].mean())
    if _has_long_gap(features, "elbow_angle", normal, prep_start, prep_stop):
        unreliable.add("racket_up")
    # The true contact may be in the gap, and the other two moments are found from contact.
    reach = 1000.0 * FOLLOW_SECONDS + normal / 2
    if _has_long_gap(features, "wrist_height", normal, now - reach, now + reach):
        unreliable.update(KEY_MOMENT_NAMES)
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


def _has_long_gap(
    features: SwingFeatures, feature: str, normal: float, start_ms: float, stop_ms: float
) -> bool:
    """A gap over the limit is partly between the two times, counted at full length.

    A gap is the time between two consecutive seen frames, less one normal frame interval.
    That covers both frames without the feature and frames the video never had.
    """
    times = features.times_ms
    # The clip's edges act as seen frames one interval outside it.
    padded = np.concatenate(([times[0] - normal], times, [times[-1] + normal]))
    seen = np.flatnonzero(np.concatenate(([True], features.measured[feature], [True])))
    limit = MAX_GAP_MS + GAP_TOLERANCE_MS
    for i in np.flatnonzero(np.diff(padded[seen]) > limit):
        rows = padded[seen[i] : seen[i + 1] + 1]
        # The swing may be filmed faster than the rest of the clip. The clip's own interval
        # still matters where video was dropped, as the only step there is the hole itself.
        step = min(normal, float(np.median(np.diff(rows))))
        # When the missing part starts and ends, whether or not the video has frames there.
        first, last = min(rows[1], rows[0] + step), max(rows[-2], rows[-1] - step)
        if rows[-1] - rows[0] - step > limit and first < stop_ms and last > start_ms:
            return True
    return False
