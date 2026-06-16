"""Integration tests for HTTP routes. Uses a temp DB and triggers ASGI lifespan."""
import os
import tempfile

os.environ["DATABASE_URL"] = tempfile.mktemp(suffix=".db")

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    from main import app
    with TestClient(app, raise_server_exceptions=True) as c:
        yield c


class TestDashboard:
    def test_get_root_ok(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert "BioMon" in r.text

    def test_dashboard_contains_demo_content(self, client):
        r = client.get("/")
        # seed data planted H5N1, Mpox, Cholera
        assert "H5N1" in r.text or "Mpox" in r.text or "Cholera" in r.text

    def test_dashboard_has_alert_levels(self, client):
        r = client.get("/")
        assert "ALERT" in r.text or "WARNING" in r.text or "NOVEL" in r.text

    def test_stats_endpoint(self, client):
        r = client.get("/api/stats")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "ok"
        assert "total_reports" in data
        assert data["total_reports"] > 0

    def test_stats_has_cluster_count(self, client):
        r = client.get("/api/stats")
        data = r.json()
        assert data["total_clusters"] >= 3  # H5N1, Mpox, Cholera

    def test_demo_mode_true_in_stats(self, client):
        r = client.get("/api/stats")
        assert r.json()["demo_mode"] is True


class TestScan:
    def test_post_scan_redirects(self, client):
        r = client.post("/scan", follow_redirects=False)
        assert r.status_code == 303
        assert r.headers["location"] == "/"

    def test_post_scan_follows_redirect(self, client):
        r = client.post("/scan", follow_redirects=True)
        assert r.status_code == 200


class TestClusterRoutes:
    def _get_cluster_id(self, client):
        r = client.get("/api/stats")
        assert r.json()["total_clusters"] > 0
        # get first cluster from dashboard HTML
        from database import list_clusters
        clusters = list_clusters()
        return clusters[0]["id"]

    def test_cluster_detail_ok(self, client):
        from database import list_clusters
        clusters = list_clusters()
        assert clusters, "No clusters seeded"
        r = client.get(f"/cluster/{clusters[0]['id']}")
        assert r.status_code == 200

    def test_cluster_detail_contains_pathogen(self, client):
        from database import list_clusters
        clusters = list_clusters()
        c = clusters[0]
        r = client.get(f"/cluster/{c['id']}")
        assert c["pathogen"] in r.text

    def test_cluster_not_found(self, client):
        r = client.get("/cluster/99999")
        assert r.status_code == 404

    def test_generate_brief_redirects(self, client):
        from database import list_clusters
        clusters = list_clusters()
        r = client.post(f"/cluster/{clusters[0]['id']}/brief", follow_redirects=False)
        assert r.status_code == 303
        assert "/brief/" in r.headers["location"]

    def test_brief_page_loads(self, client):
        from database import list_clusters
        clusters = list_clusters()
        r = client.post(f"/cluster/{clusters[0]['id']}/brief", follow_redirects=True)
        assert r.status_code == 200
        assert "Early Warning Brief" in r.text

    def test_brief_not_found(self, client):
        r = client.get("/brief/99999")
        assert r.status_code == 404

    def test_pdf_download(self, client):
        from database import list_clusters
        clusters = list_clusters()
        # Generate brief first
        r = client.post(f"/cluster/{clusters[0]['id']}/brief", follow_redirects=True)
        assert r.status_code == 200
        # Extract brief id from URL
        from database import get_latest_brief_for_cluster
        brief = get_latest_brief_for_cluster(clusters[0]["id"])
        assert brief is not None
        r2 = client.post(f"/brief/{brief['id']}/pdf")
        assert r2.status_code == 200
        assert r2.headers["content-type"] == "application/pdf"
        assert r2.content[:4] == b"%PDF"

    def test_pdf_not_found(self, client):
        r = client.post("/brief/99999/pdf")
        assert r.status_code == 404
