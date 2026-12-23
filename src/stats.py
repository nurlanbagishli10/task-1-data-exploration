"""Small statistics helpers used by the notebook."""

from __future__ import annotations

import numpy as np
import pandas as pd


def wilson_interval(successes, n, z: float = 1.96):
    """95% Wilson score interval for a proportion; behaves well for small n and rates near 0 or 1."""
    successes = np.asarray(successes, dtype=float)
    n = np.asarray(n, dtype=float)
    p = successes / n
    denominator = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denominator
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denominator
    return centre - half, centre + half


def cancel_rate(df: pd.DataFrame, by) -> pd.DataFrame:
    """Booking count, cancellation rate and its interval for each group."""
    table = df.groupby(by, observed=True)["is_canceled"].agg(n="size", canceled="sum", rate="mean")
    table["low"], table["high"] = wilson_interval(table["canceled"], table["n"])
    return table.drop(columns="canceled")


LEAD_BINS = [-1, 7, 30, 90, 180, 365, np.inf]
LEAD_LABELS = ["0-7", "8-30", "31-90", "91-180", "181-365", "366+"]


def lead_band(lead_time: pd.Series) -> pd.Series:
    return pd.cut(lead_time, bins=LEAD_BINS, labels=LEAD_LABELS)
