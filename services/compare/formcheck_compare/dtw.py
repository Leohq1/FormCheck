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


def mapped_reference(path: list[tuple[int, int]], user_position: int) -> int:
    """Reference position matched to a user position (median of its matches)."""
    matches = [j for i, j in path if i == user_position]
    if not matches:
        raise ValueError("User position is not on the warping path.")
    return int(np.median(matches))
