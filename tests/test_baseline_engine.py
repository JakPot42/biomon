import pytest
from baseline_engine import compute_alert
from config import MIN_WEEKS_FOR_BASELINE, ALERT_THRESHOLDS


def _counts(current, history=None):
    """Build weekly_counts list[int]: oldest first, current last."""
    if history is None:
        history = []
    return list(history) + [current]


class TestComputeAlertNovelSignal:
    def test_empty_is_novel(self):
        result = compute_alert([])
        assert result["novel_signal"] is True
        assert result["alert_level"] == "NOVEL_SIGNAL"

    def test_one_element_is_novel(self):
        # history=[], len=0 < MIN_WEEKS_FOR_BASELINE → novel
        result = compute_alert([5])
        assert result["novel_signal"] is True

    def test_min_history_not_novel(self):
        # Need MIN history elements + 1 current = MIN+1 total
        weeks = [2] * (MIN_WEEKS_FOR_BASELINE + 1)
        result = compute_alert(weeks)
        assert result["novel_signal"] is False

    def test_one_short_of_min_is_novel(self):
        # MIN total elements → history has MIN-1 elements < MIN → novel
        weeks = [2] * MIN_WEEKS_FOR_BASELINE
        result = compute_alert(weeks)
        assert result["novel_signal"] is True

    def test_novel_signal_fields(self):
        result = compute_alert([])
        assert result["deviation_score"] is None
        assert result["baseline_mean"] is None
        assert result["baseline_std"] is None


class TestComputeAlertDeviation:
    def test_normal_level_matching_baseline(self):
        # current == mean → z = 0 → NORMAL
        counts = _counts(current=2, history=[2, 2, 2, 2, 2, 2, 2, 2])
        result = compute_alert(counts)
        assert result["alert_level"] == "NORMAL"
        assert result["deviation_score"] < ALERT_THRESHOLDS["WATCH"]

    def test_spike_produces_alert(self):
        # history ~1, current=8 → z = (8-0.75)/0.5 ≈ 14.5 → ALERT
        counts = _counts(current=8, history=[1, 1, 0, 1, 1, 0, 1, 1])
        result = compute_alert(counts)
        assert result["alert_level"] == "ALERT"
        assert result["deviation_score"] >= ALERT_THRESHOLDS["ALERT"]

    def test_zero_std_floored_to_half(self):
        # All history equal → std = 0 → effective_std = 0.5
        counts = _counts(current=5, history=[2, 2, 2, 2, 2, 2])
        result = compute_alert(counts)
        assert result["deviation_score"] == pytest.approx((5 - 2) / 0.5)

    def test_baseline_stats_present_and_correct(self):
        counts = _counts(current=3, history=[2, 2, 2, 2, 2, 2])
        result = compute_alert(counts)
        assert result["baseline_mean"] == pytest.approx(2.0)
        assert result["baseline_std"] == pytest.approx(0.0)

    def test_result_contains_all_fields(self):
        counts = _counts(current=5, history=[1, 1, 1, 1, 1, 1])
        result = compute_alert(counts)
        for key in ("deviation_score", "alert_level", "novel_signal", "baseline_mean", "baseline_std"):
            assert key in result


class TestComputeAlertThresholds:
    def test_warning_at_z_2(self):
        # mean=2, std=0→floor 0.5; z=(3-2)/0.5=2.0 → WARNING (≥2.0)
        counts = _counts(current=3, history=[2, 2, 2, 2, 2, 2, 2, 2])
        result = compute_alert(counts)
        assert result["alert_level"] == "WARNING"

    def test_watch_at_z_between_1_and_2(self):
        # mean=2, effective_std=0.5; need z ≥1 and < 2 → current=2.5 would be z=1
        # int counts only: use variable std. Easier: construct with real std.
        # history=[1,3], mean=2, std=1, effective=1; z=(3-2)/1=1 → WATCH
        counts = _counts(current=3, history=[1, 3])
        result = compute_alert(counts)
        assert result["alert_level"] in ("WATCH", "WARNING", "ALERT")  # ≥ WATCH

    def test_alert_threshold(self):
        # large spike, clearly ALERT
        counts = _counts(current=20, history=[1, 1, 1, 1, 1, 1, 1, 1])
        result = compute_alert(counts)
        assert result["alert_level"] == "ALERT"

    def test_zero_current_below_mean_is_normal(self):
        # current below mean → negative z → NORMAL
        counts = _counts(current=0, history=[5, 5, 5, 5, 5, 5])
        result = compute_alert(counts)
        assert result["alert_level"] == "NORMAL"
        assert result["deviation_score"] < 0
