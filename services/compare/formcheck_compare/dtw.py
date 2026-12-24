"""Aligner component: Dynamic Time Warping between two feature sequences.

Implemented directly in NumPy (no extra dependency) with a Sakoe-Chiba band.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


def standardize_pair(user: FloatArray, reference: FloatArray) -> tuple[FloatArray, FloatArray]:
    """Z-score each feature column using both sequences' pooled statistics.

    Pooling keeps real level differences (e.g. a lower contact) visible to the
    cost while making features with different units comparable. Columns that are
    entirely NaN (e.g. legs out of frame) are dropped.
    """
    combined = np.vstack([user, reference])
    keep = np.isfinite(combined).all(axis=0)
    if not keep.any():
        raise ValueError("No shared features are available for alignment.")
    combined = combined[:, keep]
    mean = combined.mean(axis=0)
    std = combined.std(axis=0)
    std[std < 1e-9] = 1.0
    return (user[:, keep] - mean) / std, (reference[:, keep] - mean) / std


def dtw_path(
    user: FloatArray, reference: FloatArray, band_fraction: float = 0.3
) -> tuple[list[tuple[int, int]], float]:
    """Return the optimal warping path [(user_i, ref_j), ...] and its mean step cost."""
    n, m = len(user), len(reference)
    if n == 0 or m == 0:
        raise ValueError("Both sequences need at least one frame.")
    radius = max(abs(n - m), int(np.ceil(band_fraction * max(n, m))), 1)
    cost = np.sqrt(((user[:, None, :] - reference[None, :, :]) ** 2).sum(axis=2))
    acc = np.full((n + 1, m + 1), np.inf)
    acc[0, 0] = 0.0
    for i in range(1, n + 1):
        # Band is defined on the diagonal scaled to the two lengths.
        centre = int(round((i - 1) * (m - 1) / max(n - 1, 1)))
        lo = max(1, centre + 1 - radius)
        hi = min(m, centre + 1 + radius)
        for j in range(lo, hi + 1):
            best = min(acc[i - 1, j - 1], acc[i - 1, j], acc[i, j - 1])
            acc[i, j] = cost[i - 1, j - 1] + best
    if not np.isfinite(acc[n, m]):
        raise ValueError("The alignment band was too narrow.")
    path: list[tuple[int, int]] = []
    i, j = n, m
    while i > 0 and j > 0:
        path.append((i - 1, j - 1))
        options = (acc[i - 1, j - 1], acc[i - 1, j], acc[i, j - 1])
        step = int(np.argmin(options))
        if step == 0:
            i, j = i - 1, j - 1
        elif step == 1:
            i -= 1
        else:
            j -= 1
    path.reverse()
    return path, float(acc[n, m] / len(path))


def anchored_path(
    user: FloatArray, reference: FloatArray, anchors: list[tuple[int, int]]
) -> tuple[list[tuple[int, int]], float]:
    """DTW that is forced through known matching positions, e.g. contact to contact.

    Plain DTW matches frames by posture, so a user with a low contact would be paired
    with a reference frame from before its own contact. Aligning each stretch between
    anchors separately keeps the named moments matched whatever the user's form.
    """
    last = (len(user) - 1, len(reference) - 1)
    stops = [(0, 0)]
    for anchor in [*anchors, last]:
        previous = stops[-1]
        if anchor != previous and anchor[0] >= previous[0] and anchor[1] >= previous[1]:
            stops.append(anchor)
    if len(stops) == 1:
        return dtw_path(user, reference)
    path: list[tuple[int, int]] = []
    total = 0.0
    for (i0, j0), (i1, j1) in zip(stops, stops[1:], strict=False):
        part, cost = dtw_path(user[i0 : i1 + 1], reference[j0 : j1 + 1])
        total += cost * len(part)
        shifted = [(i0 + i, j0 + j) for i, j in part]
        path.extend(shifted[1:] if path else shifted)  # the boundary is shared
    return path, total / len(path)


def mapped_reference(path: list[tuple[int, int]], user_position: int) -> int:
    """Reference position matched to a user position (median of its matches)."""
    matches = [j for i, j in path if i == user_position]
    if not matches:
        raise ValueError("User position is not on the warping path.")
    return int(np.median(matches))
