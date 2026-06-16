"""
Fetch outbreak reports from WHO Disease Outbreak News and ProMED RSS feeds.
All data sources are public, unclassified, and freely accessible.

WHO DON RSS:  https://www.who.int/feeds/entity/csr/don/en/rss.xml
ProMED RSS:   https://promedmail.org/promed-posts.rss
"""

import feedparser
import httpx
from datetime import datetime
from config import WHO_DON_RSS, PROMED_RSS, HTTP_TIMEOUT


class FeedError(Exception):
    pass


def fetch_who_don(max_entries: int = 30) -> list[dict]:
    """
    Returns list of dicts with: source, title, url, published_at, raw_text.
    raw_text = title + description (passed to Claude for structured extraction).
    """
    try:
        resp = httpx.get(WHO_DON_RSS, timeout=HTTP_TIMEOUT, follow_redirects=True)
        resp.raise_for_status()
    except Exception as exc:
        raise FeedError(f"WHO DON fetch failed: {exc}") from exc

    feed = feedparser.parse(resp.text)
    entries = []
    for entry in feed.entries[:max_entries]:
        title = getattr(entry, "title", "").strip()
        summary = getattr(entry, "summary", "").strip()
        link = getattr(entry, "link", None)
        pub = _parse_date(entry)
        entries.append({
            "source": "who_don",
            "title": title,
            "url": link,
            "published_at": pub,
            "raw_text": f"{title}\n\n{summary}",
        })
    return entries


def fetch_promed(max_entries: int = 30) -> list[dict]:
    """
    Returns list of dicts with: source, title, url, published_at, raw_text.
    ProMED subject lines carry the pathogen/country — they're already semi-structured.
    """
    try:
        resp = httpx.get(PROMED_RSS, timeout=HTTP_TIMEOUT, follow_redirects=True)
        resp.raise_for_status()
    except Exception as exc:
        raise FeedError(f"ProMED fetch failed: {exc}") from exc

    feed = feedparser.parse(resp.text)
    entries = []
    for entry in feed.entries[:max_entries]:
        title = getattr(entry, "title", "").strip()
        summary = getattr(entry, "summary", "").strip()
        link = getattr(entry, "link", None)
        pub = _parse_date(entry)
        entries.append({
            "source": "promed",
            "title": title,
            "url": link,
            "published_at": pub,
            "raw_text": f"Subject: {title}\n\n{summary}",
        })
    return entries


def _parse_date(entry) -> str | None:
    """Extract published date as ISO string, or None."""
    for attr in ("published_parsed", "updated_parsed", "created_parsed"):
        t = getattr(entry, attr, None)
        if t:
            try:
                return datetime(*t[:6]).isoformat()
            except Exception:
                pass
    return None
