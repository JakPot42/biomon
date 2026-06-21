# BioMon — DURC Biosurveillance Intelligence Monitor

AI-powered biosurveillance tool — ingests WHO and ProMED outbreak reports, clusters by pathogen and region, detects statistical anomalies against an 8-week rolling baseline, maps active clusters on a world map, and generates structured early warning briefs.

Built for biosecurity analysts and defense planners who need to distinguish routine endemic disease activity from signals worth escalating.

**Live demo:** https://biomon.onrender.com

---

## What It Does

Public health surveillance is public — WHO Disease Outbreak News, ProMED, and ECDC threat reports are freely accessible. The challenge is volume and signal extraction. BioMon automates the detection workflow:

1. **Ingest** — feedparser pulls RSS from WHO DON and ProMED; Claude extracts pathogen, region, country, severity, and case counts from unstructured report text
2. **Cluster** — reports grouped by (pathogen, region) key; weekly case counts aggregated per cluster
3. **Baseline** — 8-week rolling mean and standard deviation per cluster (std floored at 0.5 to avoid division by zero on sparse data)
4. **Detect** — Z-score alert levels: ALERT ≥ 3σ, WARNING ≥ 2σ, WATCH ≥ 1σ, NOVEL_SIGNAL (< 2 weeks history)
5. **Map** — Folium world map with CircleMarkers sized and colored by alert level
6. **Brief** — Claude generates a 4-section early warning brief: SITUATION / EPIDEMIOLOGICAL ASSESSMENT / DEFENSE & OPERATIONAL EXPOSURE / WATCH ITEMS
7. **Export** — ReportLab PDF with DEMO watermark

---

## Alert Levels

| Level | Z-score threshold | Meaning |
|-------|-------------------|---------|
| ALERT | ≥ 3σ | Significant deviation from baseline — requires immediate review |
| WARNING | ≥ 2σ | Elevated above baseline — monitor closely |
| WATCH | ≥ 1σ | Mild elevation — track for trend |
| NOVEL_SIGNAL | < 2 weeks data | Insufficient baseline — cannot score, flag for monitoring |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | FastAPI + Python |
| Feed ingestion | feedparser (WHO DON + ProMED RSS) |
| AI | Claude Haiku (field extraction from report text; early warning brief generation) |
| Baseline engine | Rolling Z-score (8-week window, floored std) |
| World map | Folium (CircleMarkers, embedded via iframe) |
| PDF export | ReportLab (DEMO watermark) |
| Database | SQLite + SQLAlchemy 2.0 |
| Frontend | Jinja2 templates + vanilla CSS |
| Deploy | Render (free tier) |

---

## Quick Start

```bash
git clone https://github.com/JakPot42/biomon.git
cd biomon
cp .env.example .env          # add ANTHROPIC_API_KEY=sk-ant-...
python -m venv venv
venv\Scripts\pip install -r requirements.txt
venv\Scripts\uvicorn main:app --reload
```

Open http://localhost:8000

---

## Pre-Seeded Demo Clusters

Three clusters load automatically on startup:

| Cluster | Alert Level | Z-score | Context |
|---------|-------------|---------|---------|
| H5N1 / Southeast Asia | ALERT | ~8.5 | Unusually elevated avian influenza detections across Vietnam and Cambodia |
| Mpox / Central Africa | WARNING | ~2.6 | Above-baseline Mpox activity in DRC and surrounding countries |
| Cholera / East Africa | WATCH | ~1.9 | Seasonal cholera elevation in Ethiopia and Somalia |

Click any cluster to see the trend chart and generate a brief.

---

## Architecture

```
feed_client.py       feedparser RSS ingestion (WHO DON + ProMED), URL deduplication
claude_extractor.py  Claude Haiku: unstructured report text → {pathogen, region, country, severity, cases}
cluster_engine.py    (pathogen, region) clustering, weekly aggregation
baseline_engine.py   8-week rolling mean/std, Z-score computation, alert level assignment
claude_analyst.py    Claude Haiku: cluster data → 4-section early warning brief
pdf_export.py        ReportLab export with DEMO watermark
seed_data.py         3 pre-built demo clusters with 8-week baseline history
main.py              FastAPI routes, Folium map generation, Jinja rendering
```

---

## DURC Framing

DURC — Dual-Use Research of Concern — refers to life science research that could be misused. BioMon monitors **public health reporting data only**: WHO Disease Outbreak News, ProMED alerts, and ECDC reports. It does not involve pathogen research, laboratory data, or any information not already in the public domain.

The "Defense & Operational Exposure" section of each brief addresses force health protection — relevant to defense planners assessing whether an outbreak in a region of operations requires protective measures. This is a standard function of military public health surveillance.

---

## Honest Limitations

- Real-world WHO and ProMED feeds have inconsistent structure; Claude extraction quality varies with report format and language.
- Z-score baseline requires at least 2 weeks of data — NOVEL_SIGNAL clusters cannot be scored and require human judgment.
- The tool detects anomalies in public reporting data, not in actual disease transmission — reporting gaps are not distinguished from true absence.
- DEMO_MODE=True on Render; live ingestion and Claude extraction are available locally with an API key.

---

## Tests

```bash
venv\Scripts\python.exe -m pytest tests/ -v
# 52 passed
```

Covers: Z-score computation (including edge cases), alert level classification, cluster key generation, Claude extraction parsing, feed client URL deduplication, PDF export structure.

---

*DEMONSTRATION ONLY — monitoring public health reporting data from WHO and ProMED. Not for operational clinical or public health decision-making.*
