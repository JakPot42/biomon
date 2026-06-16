"""Tests for cluster_engine.py — uses a real temp DB."""
import os
import tempfile
import pytest

os.environ["DATABASE_URL"] = tempfile.mktemp(suffix=".db")

from database import init_db, upsert_report, get_cluster_by_key, list_clusters
from cluster_engine import make_cluster_key, rebuild_all_clusters


@pytest.fixture(autouse=True)
def fresh_db(tmp_path, monkeypatch):
    db_file = str(tmp_path / "test.db")
    monkeypatch.setenv("DATABASE_URL", db_file)
    import database
    monkeypatch.setattr(database, "DB_PATH", db_file)
    init_db()
    yield


def _add_report(pathogen, region, country, case_count=1, death_count=0, severity="medium", n=1):
    key = make_cluster_key(pathogen, region)
    for i in range(n):
        upsert_report(
            source="who_don",
            title=f"Test {pathogen} report {i}",
            url=f"https://example.com/{pathogen}/{region}/{i}",
            published_at=None,
            raw_text="Test report text.",
            pathogen=pathogen, region=region, country=country,
            case_count=case_count, death_count=death_count,
            severity=severity, cluster_key=key,
        )
    return key


class TestMakeClusterKey:
    def test_lowercases_both(self):
        assert make_cluster_key("H5N1", "Southeast Asia") == "h5n1::southeast asia"

    def test_strips_whitespace(self):
        assert make_cluster_key("  Mpox  ", "  Central Africa  ") == "mpox::central africa"

    def test_same_inputs_same_key(self):
        k1 = make_cluster_key("Cholera", "East Africa")
        k2 = make_cluster_key("Cholera", "East Africa")
        assert k1 == k2

    def test_different_inputs_different_keys(self):
        k1 = make_cluster_key("H5N1", "Southeast Asia")
        k2 = make_cluster_key("H5N1", "South Asia")
        assert k1 != k2


class TestRebuildAllClusters:
    def test_creates_cluster_from_reports(self):
        _add_report("H5N1", "Southeast Asia", "Cambodia", n=3)
        rebuild_all_clusters()
        cluster = get_cluster_by_key(make_cluster_key("H5N1", "Southeast Asia"))
        assert cluster is not None
        assert cluster["report_count"] == 3
        assert cluster["pathogen"] == "H5N1"
        assert cluster["region"] == "Southeast Asia"

    def test_totals_cases_and_deaths(self):
        _add_report("Mpox", "Central Africa", "DRC", case_count=10, death_count=2, n=4)
        rebuild_all_clusters()
        cluster = get_cluster_by_key(make_cluster_key("Mpox", "Central Africa"))
        assert cluster["total_cases"] == 40
        assert cluster["total_deaths"] == 8

    def test_null_case_count_ignored_in_total(self):
        key = make_cluster_key("Cholera", "East Africa")
        upsert_report(
            source="who_don", title="Test", url="https://example.com/1",
            published_at=None, raw_text="text",
            pathogen="Cholera", region="East Africa", country="Kenya",
            case_count=None, death_count=None, severity="medium", cluster_key=key,
        )
        upsert_report(
            source="promed", title="Test2", url="https://example.com/2",
            published_at=None, raw_text="text",
            pathogen="Cholera", region="East Africa", country="Somalia",
            case_count=50, death_count=1, severity="medium", cluster_key=key,
        )
        rebuild_all_clusters()
        cluster = get_cluster_by_key(key)
        assert cluster["total_cases"] == 50
        assert cluster["total_deaths"] == 1

    def test_all_null_gives_none_total(self):
        key = make_cluster_key("Unknown", "Somewhere")
        upsert_report(
            source="promed", title="T", url="https://example.com/null",
            published_at=None, raw_text="t",
            pathogen="Unknown", region="Somewhere", country="X",
            case_count=None, death_count=None, severity="unknown", cluster_key=key,
        )
        rebuild_all_clusters()
        cluster = get_cluster_by_key(key)
        assert cluster["total_cases"] is None

    def test_alert_level_set(self):
        _add_report("H5N1", "Southeast Asia", "Cambodia", n=1)
        rebuild_all_clusters()
        cluster = get_cluster_by_key(make_cluster_key("H5N1", "Southeast Asia"))
        assert cluster["alert_level"] in ("ALERT", "WARNING", "WATCH", "NORMAL", "NOVEL_SIGNAL")

    def test_multiple_clusters_created(self):
        _add_report("H5N1", "Southeast Asia", "Cambodia", n=2)
        _add_report("Mpox", "Central Africa", "DRC", n=2)
        rebuild_all_clusters()
        clusters = list_clusters()
        keys = {c["cluster_key"] for c in clusters}
        assert make_cluster_key("H5N1", "Southeast Asia") in keys
        assert make_cluster_key("Mpox", "Central Africa") in keys

    def test_rebuild_is_idempotent(self):
        _add_report("Cholera", "East Africa", "Kenya", n=3)
        rebuild_all_clusters()
        rebuild_all_clusters()
        cluster = get_cluster_by_key(make_cluster_key("Cholera", "East Africa"))
        assert cluster["report_count"] == 3

    def test_novel_signal_with_one_report(self):
        _add_report("Ebola", "Central Africa", "DRC", n=1)
        rebuild_all_clusters()
        cluster = get_cluster_by_key(make_cluster_key("Ebola", "Central Africa"))
        assert cluster["alert_level"] == "NOVEL_SIGNAL"
        assert cluster["novel_signal"] == 1
