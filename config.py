"""All configuration in one place."""

DEMO_MODE = True
CLAUDE_MODEL = "claude-haiku-4-5-20251001"

# Public surveillance feeds (no auth required)
WHO_DON_RSS   = "https://www.who.int/feeds/entity/csr/don/en/rss.xml"
PROMED_RSS    = "https://promedmail.org/promed-posts.rss"

HTTP_TIMEOUT = 15.0   # seconds

# Baseline rolling window
BASELINE_WEEKS = 8    # weeks of history used to compute mean/std
MIN_WEEKS_FOR_BASELINE = 2   # < this → NOVEL_SIGNAL flag

# Alert thresholds (z-score of current-week report count vs baseline)
ALERT_THRESHOLDS = {
    "ALERT":   3.0,
    "WARNING": 2.0,
    "WATCH":   1.0,
}

# Severity labels → numeric weight (for sorting / scoring)
SEVERITY_WEIGHT = {"critical": 4, "high": 3, "medium": 2, "low": 1, "unknown": 0}

# Risk-tier display colors (consistent with rest of portfolio)
ALERT_COLORS = {
    "ALERT":        "#dc2626",
    "WARNING":      "#d97706",
    "WATCH":        "#ca8a04",
    "NORMAL":       "#16a34a",
    "NOVEL_SIGNAL": "#7c3aed",
}

# Map marker sizes by alert level
ALERT_MARKER_SIZE = {
    "ALERT": 20, "WARNING": 14, "WATCH": 10, "NORMAL": 6, "NOVEL_SIGNAL": 12,
}
