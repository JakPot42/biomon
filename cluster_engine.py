"""
Build and update outbreak clusters from ingested reports.
A cluster = unique (pathogen, region) pair.
"""

from database import (
    get_reports_for_cluster, get_weekly_counts, upsert_cluster, list_clusters
)
from baseline_engine import compute_alert


def make_cluster_key(pathogen: str, region: str) -> str:
    return f"{pathogen.lower().strip()}::{region.lower().strip()}"


def rebuild_all_clusters():
    """Recompute all cluster stats from the reports table. Call after ingestion."""
    clusters = list_clusters()
    seen_keys = {c["cluster_key"] for c in clusters}

    # Also collect any keys that exist in reports but not yet in clusters
    from database import _conn
    with _conn() as db:
        rows = db.execute(
            "SELECT DISTINCT cluster_key, pathogen, region FROM reports WHERE cluster_key IS NOT NULL"
        ).fetchall()

    for row in rows:
        key = row["cluster_key"]
        _rebuild_one(key, row["pathogen"], row["region"])


def _rebuild_one(cluster_key: str, pathogen: str, region: str):
    reports = get_reports_for_cluster(cluster_key)
    if not reports:
        return

    report_count = len(reports)
    total_cases  = _sum_or_none([r["case_count"]  for r in reports])
    total_deaths = _sum_or_none([r["death_count"] for r in reports])

    dates = [r["published_at"] or r["ingested_at"] for r in reports if (r["published_at"] or r["ingested_at"])]
    first_seen = min(dates) if dates else None
    last_seen  = max(dates) if dates else None

    weekly = get_weekly_counts(cluster_key, weeks=9)  # 8 history + 1 current
    alert_data = compute_alert(weekly)

    upsert_cluster(
        pathogen=pathogen,
        region=region,
        cluster_key=cluster_key,
        report_count=report_count,
        total_cases=total_cases,
        total_deaths=total_deaths,
        first_seen=first_seen,
        last_seen=last_seen,
        deviation_score=alert_data["deviation_score"],
        alert_level=alert_data["alert_level"],
        novel_signal=alert_data["novel_signal"],
    )


def _sum_or_none(values: list) -> int | None:
    filtered = [v for v in values if v is not None]
    return sum(filtered) if filtered else None
