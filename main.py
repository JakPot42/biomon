"""
DURC Biosurveillance Intelligence Monitor.
Monitors WHO Disease Outbreak News and ProMED public health feeds.
Detects statistical deviations in outbreak report frequency by pathogen/region.
Generates Claude-powered early warning briefs.

Data sources: WHO DON, ProMED — all PUBLIC, UNCLASSIFIED, freely accessible.
DURC framing: surveillance of public health reporting data only.
"""

import json
from contextlib import asynccontextmanager
from datetime import datetime

import folium
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from config import DEMO_MODE, ALERT_COLORS, ALERT_MARKER_SIZE
from database import (
    init_db, upsert_report, list_clusters, get_cluster, get_cluster_by_key,
    get_reports_for_cluster, save_brief, get_brief, get_latest_brief_for_cluster,
    count_reports,
)
from cluster_engine import make_cluster_key, rebuild_all_clusters
from claude_analyst import generate_brief, BriefError
from pdf_export import generate_pdf
from seed_data import ALL_SEED_REPORTS

# Country → (lat, lon) for map markers
COUNTRY_COORDS = {
    "Cambodia":                                  (12.57, 104.99),
    "Viet Nam":                                  (14.06, 108.28),
    "Vietnam":                                   (14.06, 108.28),
    "Thailand":                                  (15.87, 100.99),
    "Democratic Republic of the Congo":          (-4.04, 21.76),
    "Rwanda":                                    (-1.94, 29.87),
    "Kenya":                                     (-0.02, 37.91),
    "Somalia":                                   (5.15, 46.20),
    "Ethiopia":                                  (9.15, 40.49),
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    if count_reports() == 0:
        _seed_demo()
    yield


app = FastAPI(title="DURC Biosurveillance Intelligence Monitor", lifespan=lifespan)
templates = Jinja2Templates(directory="templates")


# ── seeding ───────────────────────────────────────────────────────────────────

def _seed_demo():
    for r in ALL_SEED_REPORTS:
        cluster_key = make_cluster_key(r["pathogen"], r["region"])
        upsert_report(
            source=r["source"], title=r["title"], url=r.get("url"),
            published_at=r.get("published_at"), raw_text=r["raw_text"],
            pathogen=r["pathogen"], region=r["region"], country=r["country"],
            case_count=r.get("case_count"), death_count=r.get("death_count"),
            severity=r.get("severity", "unknown"), cluster_key=cluster_key,
        )
    rebuild_all_clusters()


# ── map ───────────────────────────────────────────────────────────────────────

def _build_map(clusters: list[dict]) -> str:
    m = folium.Map(location=[10, 20], zoom_start=2, tiles="CartoDB dark_matter")

    for c in clusters:
        reports = get_reports_for_cluster(c["cluster_key"])
        # Find a representative country to get coords
        coords = None
        for r in reports:
            country = r.get("country", "")
            if country in COUNTRY_COORDS:
                coords = COUNTRY_COORDS[country]
                break
        if not coords:
            continue

        color = ALERT_COLORS.get(c["alert_level"], "#94a3b8")
        size  = ALERT_MARKER_SIZE.get(c["alert_level"], 8)
        score_str = f"z={c['deviation_score']:.1f}" if c.get("deviation_score") is not None else "NOVEL"
        popup_html = (
            f"<b style='color:{color}'>{c['alert_level']}</b> ({score_str})<br>"
            f"<b>{c['pathogen']}</b><br>"
            f"{c['region']}<br>"
            f"{c.get('report_count',0)} reports<br>"
            f"<a href='/cluster/{c['id']}'>View cluster →</a>"
        )
        folium.CircleMarker(
            location=coords,
            radius=size,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.7,
            popup=folium.Popup(popup_html, max_width=200),
            tooltip=f"{c['pathogen']} — {c['alert_level']}",
        ).add_to(m)

    return m._repr_html_()


# ── routes ────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    clusters = list_clusters()
    map_html = _build_map(clusters)
    alert_counts = {lvl: 0 for lvl in ("ALERT", "WARNING", "WATCH", "NORMAL", "NOVEL_SIGNAL")}
    for c in clusters:
        alert_counts[c.get("alert_level", "NORMAL")] = alert_counts.get(c.get("alert_level", "NORMAL"), 0) + 1

    return templates.TemplateResponse(request, "index.html", {
        "clusters":     clusters,
        "map_html":     map_html,
        "alert_counts": alert_counts,
        "total_reports": count_reports(),
        "demo_mode":    DEMO_MODE,
        "alert_colors": ALERT_COLORS,
        "last_updated": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
    })


@app.post("/scan")
async def scan(request: Request):
    """
    In live mode: fetch WHO DON + ProMED RSS, extract with Claude, rebuild clusters.
    In demo mode: re-seeds from seed_data and rebuilds clusters.
    Returns redirect to dashboard.
    """
    if DEMO_MODE:
        _seed_demo()
    else:
        from feed_client import fetch_who_don, fetch_promed, FeedError
        from claude_extractor import extract_report, ExtractionError

        errors = []
        for source_fn in (fetch_who_don, fetch_promed):
            try:
                entries = source_fn()
            except FeedError as exc:
                errors.append(str(exc))
                continue

            for entry in entries:
                try:
                    extracted = extract_report(entry["raw_text"], demo_mode=False)
                    cluster_key = make_cluster_key(extracted["pathogen"], extracted["region"])
                    upsert_report(
                        source=entry["source"],
                        title=entry["title"],
                        url=entry.get("url"),
                        published_at=entry.get("published_at"),
                        raw_text=entry["raw_text"],
                        pathogen=extracted["pathogen"],
                        region=extracted["region"],
                        country=extracted["country"],
                        case_count=extracted["case_count"],
                        death_count=extracted["death_count"],
                        severity=extracted["severity"],
                        cluster_key=cluster_key,
                    )
                except ExtractionError:
                    pass  # skip malformed entries silently

        rebuild_all_clusters()

    return RedirectResponse("/", status_code=303)


@app.get("/cluster/{cluster_id}", response_class=HTMLResponse)
async def cluster_detail(request: Request, cluster_id: int):
    cluster = get_cluster(cluster_id)
    if cluster is None:
        raise HTTPException(404, "Cluster not found")

    reports = get_reports_for_cluster(cluster["cluster_key"])
    latest_brief = get_latest_brief_for_cluster(cluster_id)

    return templates.TemplateResponse(request, "cluster.html", {
        "cluster":      cluster,
        "reports":      reports,
        "latest_brief": latest_brief,
        "demo_mode":    DEMO_MODE,
        "alert_colors": ALERT_COLORS,
    })


@app.post("/cluster/{cluster_id}/brief")
async def generate_cluster_brief(request: Request, cluster_id: int):
    cluster = get_cluster(cluster_id)
    if cluster is None:
        raise HTTPException(404, "Cluster not found")

    reports = get_reports_for_cluster(cluster["cluster_key"])

    try:
        content = generate_brief(cluster, reports, demo_mode=DEMO_MODE)
    except BriefError as exc:
        raise HTTPException(500, str(exc))

    brief_id = save_brief(cluster_id, content, demo_mode=DEMO_MODE)
    return RedirectResponse(f"/brief/{brief_id}", status_code=303)


@app.get("/brief/{brief_id}", response_class=HTMLResponse)
async def view_brief(request: Request, brief_id: int):
    brief = get_brief(brief_id)
    if brief is None:
        raise HTTPException(404, "Brief not found")

    cluster = get_cluster(brief["cluster_id"])
    paragraphs = [p.strip() for p in brief["content"].split("\n\n") if p.strip()]

    return templates.TemplateResponse(request, "brief.html", {
        "brief":       brief,
        "cluster":     cluster,
        "paragraphs":  paragraphs,
        "demo_mode":   DEMO_MODE,
        "alert_colors": ALERT_COLORS,
    })


@app.post("/brief/{brief_id}/pdf")
async def download_brief_pdf(brief_id: int):
    brief = get_brief(brief_id)
    if brief is None:
        raise HTTPException(404, "Brief not found")

    cluster = get_cluster(brief["cluster_id"])
    if cluster is None:
        raise HTTPException(400, "Cluster not found")

    reports = get_reports_for_cluster(cluster["cluster_key"])
    pdf_bytes = generate_pdf(cluster, reports, brief["content"])

    filename = f"biomon_{cluster['pathogen'].replace(' ','_')}_{cluster['region'].replace(' ','_')}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/stats")
async def stats():
    clusters = list_clusters()
    return {
        "status": "ok",
        "demo_mode": DEMO_MODE,
        "total_reports": count_reports(),
        "total_clusters": len(clusters),
        "alerts": sum(1 for c in clusters if c["alert_level"] == "ALERT"),
        "warnings": sum(1 for c in clusters if c["alert_level"] == "WARNING"),
    }
