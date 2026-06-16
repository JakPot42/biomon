"""
Baseline deviation detection.

For each (pathogen, region) cluster:
- Count reports per 7-day bucket over past N weeks
- Compute rolling mean and std of those weekly counts
- Z-score = (current_week_count - mean) / max(std, 0.5)
- Classify into ALERT / WARNING / WATCH / NORMAL / NOVEL_SIGNAL

NOVEL_SIGNAL: < MIN_WEEKS_FOR_BASELINE weeks of data → no baseline to compare against.
"""

import math
from config import BASELINE_WEEKS, MIN_WEEKS_FOR_BASELINE, ALERT_THRESHOLDS


def compute_alert(weekly_counts: list[int]) -> dict:
    """
    weekly_counts: list of ints (reports per week), oldest first.
    At least one entry = current week (last element).
    Returns: {deviation_score, alert_level, novel_signal, baseline_mean, baseline_std}
    """
    if not weekly_counts:
        return _result(None, "NOVEL_SIGNAL", True, None, None)

    current = weekly_counts[-1]
    history = weekly_counts[:-1]  # all weeks except current

    if len(history) < MIN_WEEKS_FOR_BASELINE:
        return _result(None, "NOVEL_SIGNAL", True, None, None)

    mean = sum(history) / len(history)
    variance = sum((x - mean) ** 2 for x in history) / len(history)
    std = math.sqrt(variance)

    # Floor std at 0.5 to avoid division-by-zero when all past weeks were quiet
    effective_std = max(std, 0.5)
    z = (current - mean) / effective_std

    if z >= ALERT_THRESHOLDS["ALERT"]:
        level = "ALERT"
    elif z >= ALERT_THRESHOLDS["WARNING"]:
        level = "WARNING"
    elif z >= ALERT_THRESHOLDS["WATCH"]:
        level = "WATCH"
    else:
        level = "NORMAL"

    return _result(round(z, 2), level, False, round(mean, 2), round(std, 2))


def _result(score, level, novel, mean, std) -> dict:
    return {
        "deviation_score": score,
        "alert_level":     level,
        "novel_signal":    novel,
        "baseline_mean":   mean,
        "baseline_std":    std,
    }
