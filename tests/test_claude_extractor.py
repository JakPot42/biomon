"""Tests for claude_extractor.py — all Claude calls are mocked."""
import json
import pytest
from unittest.mock import patch, MagicMock
from claude_extractor import extract_report, ExtractionError


VALID_RESPONSE = {
    "pathogen":    "H5N1 Avian Influenza",
    "region":      "Southeast Asia",
    "country":     "Cambodia",
    "case_count":  3,
    "death_count": 1,
    "severity":    "high",
    "summary":     "H5N1 confirmed in Cambodia.",
}


def _mock_client(response_dict):
    mock_msg = MagicMock()
    mock_msg.content = [MagicMock(text=json.dumps(response_dict))]
    mock_client = MagicMock()
    mock_client.messages.create.return_value = mock_msg
    return mock_client


class TestExtractReportDemoMode:
    def test_demo_mode_raises_extraction_error(self):
        with pytest.raises(ExtractionError):
            extract_report("any text", demo_mode=True)

    def test_demo_mode_does_not_call_claude(self):
        with patch("claude_extractor.anthropic.Anthropic") as mock_cls:
            with pytest.raises(ExtractionError):
                extract_report("text", demo_mode=True)
        mock_cls.assert_not_called()


class TestExtractReportLiveMode:
    def test_valid_extraction_returns_dict(self):
        with patch("claude_extractor.anthropic.Anthropic", return_value=_mock_client(VALID_RESPONSE)):
            result = extract_report("Raw report text", demo_mode=False)
        assert result["pathogen"] == "H5N1 Avian Influenza"
        assert result["region"] == "Southeast Asia"
        assert result["case_count"] == 3
        assert result["death_count"] == 1

    def test_all_valid_severity_values(self):
        for sev in ("critical", "high", "medium", "low"):
            resp = {**VALID_RESPONSE, "severity": sev}
            with patch("claude_extractor.anthropic.Anthropic", return_value=_mock_client(resp)):
                result = extract_report("text", demo_mode=False)
            assert result["severity"] == sev

    def test_invalid_severity_defaults_to_medium(self):
        resp = {**VALID_RESPONSE, "severity": "banana"}
        with patch("claude_extractor.anthropic.Anthropic", return_value=_mock_client(resp)):
            result = extract_report("text", demo_mode=False)
        assert result["severity"] == "medium"

    def test_null_case_count_allowed(self):
        resp = {**VALID_RESPONSE, "case_count": None, "death_count": None}
        with patch("claude_extractor.anthropic.Anthropic", return_value=_mock_client(resp)):
            result = extract_report("text", demo_mode=False)
        assert result["case_count"] is None
        assert result["death_count"] is None

    def test_missing_pathogen_defaults_to_unknown(self):
        resp = {k: v for k, v in VALID_RESPONSE.items() if k != "pathogen"}
        with patch("claude_extractor.anthropic.Anthropic", return_value=_mock_client(resp)):
            result = extract_report("text", demo_mode=False)
        assert result["pathogen"] == "Unknown"

    def test_api_exception_raises_extraction_error(self):
        mock_client = MagicMock()
        mock_client.messages.create.side_effect = Exception("network error")
        with patch("claude_extractor.anthropic.Anthropic", return_value=mock_client):
            with pytest.raises(ExtractionError):
                extract_report("text", demo_mode=False)

    def test_invalid_json_raises_extraction_error(self):
        mock_msg = MagicMock()
        mock_msg.content = [MagicMock(text="not json at all")]
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_msg
        with patch("claude_extractor.anthropic.Anthropic", return_value=mock_client):
            with pytest.raises(ExtractionError):
                extract_report("text", demo_mode=False)

    def test_result_has_all_required_fields(self):
        with patch("claude_extractor.anthropic.Anthropic", return_value=_mock_client(VALID_RESPONSE)):
            result = extract_report("text", demo_mode=False)
        for field in ("pathogen", "region", "country", "case_count", "death_count", "severity", "summary"):
            assert field in result
