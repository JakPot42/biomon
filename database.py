"""SQLite — reports, clusters, briefs. Plain sqlite3, no ORM."""

import json
import sqlite3
import os
from datetime import datetime, timezone

DB_PATH = os.environ.get("DATABASE_URL", "biomon.db")


def init_db():
    with _conn() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS reports (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                source       TEXT    NOT NULL,
                title        TEXT    NOT NULL,
                url          TEXT    UNIQUE,
                published_at TEXT,
                raw_text     TEXT,
                pathogen     TEXT,
                region       TEXT,
                country      TEXT,
                case_count   INTEGER,
                death_count  INTEGER,
                severity     TEXT    DEFAULT 'unknown',
                cluster_key  TEXT,
                ingested_at  TEXT    NOT NULL DEFAULT (datetime('now'))
            );
            CREATE INDEX IF NOT EXISTS idx_reports_cluster ON reports(cluster_key);
            CREATE INDEX IF NOT EXISTS idx_reports_published ON reports(published_at);

            CREATE TABLE IF NOT EXISTS clusters (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                pathogen       TEXT    NOT NULL,
                region         TEXT    NOT NULL,
                cluster_key    TEXT    UNIQUE NOT NULL,
                report_count   INTEGER NOT NULL DEFAULT 0,
                total_cases    INTEGER,
                total_deaths   INTEGER,
                first_seen     TEXT,
                last_seen      TEXT,
                deviation_score REAL,
                alert_level    TEXT    NOT NULL DEFAULT 'NORMAL',
                novel_signal   INTEGER NOT NULL DEFAULT 0,
                last_updated   TEXT    NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS briefs (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                cluster_id INTEGER NOT NULL REFERENCES clusters(id),
                content    TEXT    NOT NULL,
                demo_mode  INTEGER NOT NULL DEFAULT 1,
                created_at TEXT    NOT NULL DEFAULT (datetime('now'))
            );
        """)


# ── reports ───────────────────────────────────────────────────────────────────

def upsert_report(
    source: str, title: str, url: str | None, published_at: str | None,
    raw_text: str, pathogen: str, region: str, country: str,
    case_count: int | None, death_count: int | None,
    severity: str, cluster_key: str,
) -> int:
    with _conn() as db:
        cur = db.execute(
            """INSERT INTO reports
               (source,title,url,published_at,raw_text,pathogen,region,country,
                case_count,death_count,severity,cluster_key)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
               ON CONFLICT(url) DO UPDATE SET
                 pathogen=excluded.pathogen, region=excluded.region,
                 severity=excluded.severity, cluster_key=excluded.cluster_key""",
            (source, title, url, published_at, raw_text, pathogen, region, country,
             case_count, death_count, severity, cluster_key),
        )
        return cur.lastrowid


def get_reports_for_cluster(cluster_key: str) -> list[dict]:
    with _conn() as db:
        rows = db.execute(
            "SELECT * FROM reports WHERE cluster_key=? ORDER BY published_at DESC",
            (cluster_key,),
        ).fetchall()
    return [dict(r) for r in rows]


def get_weekly_counts(cluster_key: str, weeks: int) -> list[int]:
    """Return list of report counts per 7-day bucket, oldest first, for past N weeks."""
    with _conn() as db:
        rows = db.execute(
            """SELECT strftime('%Y-%W', ingested_at) AS wk, COUNT(*) AS cnt
               FROM reports WHERE cluster_key=?
               GROUP BY wk ORDER BY wk""",
            (cluster_key,),
        ).fetchall()
    return [r["cnt"] for r in rows[-weeks:]]


# ── clusters ──────────────────────────────────────────────────────────────────

def upsert_cluster(
    pathogen: str, region: str, cluster_key: str,
    report_count: int, total_cases: int | None, total_deaths: int | None,
    first_seen: str, last_seen: str,
    deviation_score: float | None, alert_level: str, novel_signal: bool,
) -> int:
    with _conn() as db:
        cur = db.execute(
            """INSERT INTO clusters
               (pathogen,region,cluster_key,report_count,total_cases,total_deaths,
                first_seen,last_seen,deviation_score,alert_level,novel_signal,last_updated)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,datetime('now'))
               ON CONFLICT(cluster_key) DO UPDATE SET
                 report_count=excluded.report_count,
                 total_cases=excluded.total_cases,
                 total_deaths=excluded.total_deaths,
                 first_seen=excluded.first_seen,
                 last_seen=excluded.last_seen,
                 deviation_score=excluded.deviation_score,
                 alert_level=excluded.alert_level,
                 novel_signal=excluded.novel_signal,
                 last_updated=datetime('now')""",
            (pathogen, region, cluster_key, report_count, total_cases, total_deaths,
             first_seen, last_seen, deviation_score, alert_level, 1 if novel_signal else 0),
        )
        # Return the existing id if conflict
        row = db.execute("SELECT id FROM clusters WHERE cluster_key=?", (cluster_key,)).fetchone()
        return row["id"]


def get_cluster(cluster_id: int) -> dict | None:
    with _conn() as db:
        row = db.execute("SELECT * FROM clusters WHERE id=?", (cluster_id,)).fetchone()
    return dict(row) if row else None


def get_cluster_by_key(cluster_key: str) -> dict | None:
    with _conn() as db:
        row = db.execute("SELECT * FROM clusters WHERE cluster_key=?", (cluster_key,)).fetchone()
    return dict(row) if row else None


def list_clusters(order_by: str = "alert_level") -> list[dict]:
    """Return all clusters, most severe first."""
    with _conn() as db:
        rows = db.execute(
            """SELECT * FROM clusters ORDER BY
               CASE alert_level
                 WHEN 'ALERT' THEN 1 WHEN 'WARNING' THEN 2
                 WHEN 'NOVEL_SIGNAL' THEN 3 WHEN 'WATCH' THEN 4 ELSE 5
               END, last_seen DESC"""
        ).fetchall()
    return [dict(r) for r in rows]


# ── briefs ────────────────────────────────────────────────────────────────────

def save_brief(cluster_id: int, content: str, demo_mode: bool) -> int:
    with _conn() as db:
        cur = db.execute(
            "INSERT INTO briefs (cluster_id,content,demo_mode) VALUES (?,?,?)",
            (cluster_id, content, 1 if demo_mode else 0),
        )
        return cur.lastrowid


def get_brief(brief_id: int) -> dict | None:
    with _conn() as db:
        row = db.execute("SELECT * FROM briefs WHERE id=?", (brief_id,)).fetchone()
    return dict(row) if row else None


def get_latest_brief_for_cluster(cluster_id: int) -> dict | None:
    with _conn() as db:
        row = db.execute(
            "SELECT * FROM briefs WHERE cluster_id=? ORDER BY id DESC LIMIT 1",
            (cluster_id,),
        ).fetchone()
    return dict(row) if row else None


def count_reports() -> int:
    with _conn() as db:
        return db.execute("SELECT COUNT(*) FROM reports").fetchone()[0]


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn
