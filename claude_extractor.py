"""
Claude extracts structured fields from raw outbreak report text.
Returns: pathogen, region, country, case_count, death_count, severity, summary.

Exception handling: catch Exception (not anthropic.APIError) — SDK raises TypeError
for missing API key, per portfolio-wide standard.
"""

import json
import anthropic
from config import CLAUDE_MODEL


class ExtractionError(Exception):
    pass


_PROMPT = """You are processing a public health outbreak report. Extract the following fields
as JSON. Use null for fields you cannot confidently determine.

Return ONLY valid JSON, no explanation, no markdown:
{
  "pathogen": "canonical disease/pathogen name (e.g. 'H5N1 Avian Influenza', 'Mpox', 'Cholera')",
  "region": "standardized geographic region (e.g. 'Southeast Asia', 'Central Africa', 'East Africa', 'Middle East', 'South America', 'North America', 'Europe', 'South Asia')",
  "country": "primary country (full name, e.g. 'Cambodia', 'Democratic Republic of the Congo')",
  "case_count": <integer or null>,
  "death_count": <integer or null>,
  "severity": "one of: low, medium, high, critical",
  "summary": "1-sentence factual summary of the event"
}

Severity guidelines:
- critical: mass casualties, rapid spread, novel pathogen, or declared PHEIC
- high: significant human cases, concerning transmission, or major outbreak
- medium: localized outbreak, controlled situation, or endemic with elevation
- low: isolated cases, well-contained, or routine seasonal event

Report text:
"""


def extract_report(raw_text: str, demo_mode: bool = True) -> dict:
    """
    Extract structured fields from a raw outbreak report.
    In demo_mode: raises ExtractionError so callers can use seed extraction.
    """
    if demo_mode:
        raise ExtractionError("Demo mode — use seed data extraction instead of Claude")

    client = anthropic.Anthropic()
    try:
        msg = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=512,
            messages=[{"role": "user", "content": _PROMPT + raw_text[:2000]}],
        )
        text = msg.content[0].text.strip()
        data = json.loads(text)
        return {
            "pathogen":    str(data.get("pathogen") or "Unknown"),
            "region":      str(data.get("region") or "Unknown"),
            "country":     str(data.get("country") or "Unknown"),
            "case_count":  _int_or_none(data.get("case_count")),
            "death_count": _int_or_none(data.get("death_count")),
            "severity":    _valid_severity(data.get("severity")),
            "summary":     str(data.get("summary") or ""),
        }
    except ExtractionError:
        raise
    except Exception as exc:
        raise ExtractionError(f"Claude extraction error: {exc}") from exc


def _int_or_none(val) -> int | None:
    if val is None:
        return None
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


def _valid_severity(val) -> str:
    return val if val in ("low", "medium", "high", "critical") else "medium"
