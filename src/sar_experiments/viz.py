"""Visualization helpers: dB conversion and percentile contrast stretch."""
import numpy as np


def to_db(data: np.ndarray, floor: float = 1e-10) -> np.ndarray:
    """Convert linear amplitude/intensity to dB, clamping small values."""
    return 10.0 * np.log10(np.maximum(data, floor))


def percentile_limits(
    arr: np.ndarray, lo: float = 2, hi: float = 98, valid_only: bool = True
) -> tuple[float, float]:
    """Return (vmin, vmax) for contrast stretching via percentile clipping."""
    if valid_only:
        arr = arr[np.isfinite(arr)]
    vmin, vmax = np.percentile(arr, [lo, hi])
    return float(vmin), float(vmax)
