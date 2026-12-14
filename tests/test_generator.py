"""Tests for generator utilities (no LLM calls)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from generator import (
    load_all_evidence,
    assemble_statement,
    _extract_json,
    _to_roman,
    EVALUATION_THRESHOLDS,
    evaluate_statement_fallback,
)


CASES_DIR = Path(__file__).parent.parent / "cases"


class TestExtractJson:
    def test_clean_json(self):
        assert _extract_json('{"key": "value"}') == '{"key": "value"}'

    def test_json_with_leading_text(self):
        result = _extract_json('Here is the JSON: {"key": "value"}')
        assert result == '{"key": "value"}'

    def test_json_with_trailing_text(self):
        result = _extract_json('{"key": "value"} and some more text')
        assert '{"key"' in result

    def test_json_with_markdown_wrapper(self):
        result = _extract_json('```json\n{"key": "value"}\n```')
        assert '{"key"' in result

    def test_no_json_returns_original(self):
        result = _extract_json("no json here")
        assert result == "no json here"


class TestToRoman:
    def test_basic_numerals(self):
        assert _to_roman(1) == "I"
        assert _to_roman(2) == "II"
        assert _to_roman(3) == "III"
        assert _to_roman(4) == "IV"
        assert _to_roman(5) == "V"
        assert _to_roman(9) == "IX"
        assert _to_roman(10) == "X"


class TestLoadEvidence:
    def test_loads_case_a(self):
        case_dir = CASES_DIR / "case-a-marwah"
        if not case_dir.exists():
            pytest.skip("Case A not found")
        evidence = load_all_evidence(case_dir)
        assert evidence["file_count"] > 0
        assert len(evidence["files"]) > 0
        assert len(evidence["content"]) > 0

    def test_exhibit_ids_are_sequential(self):
        case_dir = CASES_DIR / "case-a-marwah"
        if not case_dir.exists():
            pytest.skip("Case A not found")
        evidence = load_all_evidence(case_dir)
        exhibits = [f["exhibit"] for f in evidence["files"]]
        expected = [chr(65 + i) for i in range(len(exhibits))]
        assert exhibits == expected

    def test_missing_case_raises(self):
        with pytest.raises(ValueError):
            load_all_evidence(CASES_DIR / "nonexistent-case")


class TestAssemble:
    def test_assembles_sections_in_order(self):
        framing = {
            "introduction": "# Introduction",
            "framework": "# Framework",
            "merits": "# Merits",
            "conclusion": "# Conclusion",
        }
        criteria = ["## I. Awards section", "## II. Publications section"]
        result = assemble_statement(framing, criteria, [])
        intro_pos = result.index("Introduction")
        framework_pos = result.index("Framework")
        awards_pos = result.index("Awards")
        pubs_pos = result.index("Publications")
        merits_pos = result.index("Merits")
        conclusion_pos = result.index("Conclusion")
        assert intro_pos < framework_pos < awards_pos < pubs_pos < merits_pos < conclusion_pos

    def test_skips_empty_sections(self):
        framing = {
            "introduction": "# Intro",
            "framework": "",
            "merits": "# Merits",
            "conclusion": "# Conclusion",
        }
        result = assemble_statement(framing, ["## Criterion"], [])
        assert "Intro" in result
        assert "Merits" in result


class TestEvaluationThresholds:
    def test_has_seven_dimensions(self):
        assert len(EVALUATION_THRESHOLDS) == 7

    def test_includes_retrieval_quality(self):
        assert "retrieval_quality" in EVALUATION_THRESHOLDS

    def test_all_thresholds_are_reasonable(self):
        for key, val in EVALUATION_THRESHOLDS.items():
            assert 0 < val <= 100, f"{key} threshold {val} out of range"


class TestFallbackEvaluation:
    def test_returns_seven_scores(self):
        statement = "## Section\nSome text about 8 CFR (Exhibit A)"
        evidence = {"content": "evidence", "files": [], "file_count": 0}
        result = evaluate_statement_fallback(statement, evidence)
        assert len(result["scores"]) == 7
        assert "retrieval_quality" in result["scores"]
        assert "composite_score" in result
        assert "thresholds" in result

    def test_detects_regulatory_citations(self):
        statement = "Under 8 CFR § 204.5(h)(3), the beneficiary..."
        evidence = {"content": "", "files": [], "file_count": 0}
        result = evaluate_statement_fallback(statement, evidence)
        assert result["scores"]["regulatory_compliance"] > 50
