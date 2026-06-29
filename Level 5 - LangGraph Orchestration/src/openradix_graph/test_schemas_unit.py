"""
test_schemas_unit.py
====================
Offline unit tests for Gate 1 (Pydantic structural validation).
"""

import pytest
from pydantic import ValidationError

from openradix_graph.schemas import GoldenRow, GoldenRecord, SkillMatrixRow
from openradix_graph.columns import ALL_COLUMN_NAMES


def test_golden_row_valid():
    row = GoldenRow(id=1, column_name="name", value="Acme Corp")
    assert row.value == "Acme Corp"


def test_golden_row_empty_value_fails():
    with pytest.raises(ValidationError):
        GoldenRow(id=1, column_name="name", value="")


def test_golden_record_valid():
    # Build a dict with exactly the 163 required keys
    data = {col: "test" for col in ALL_COLUMN_NAMES}
    record = GoldenRecord(data)
    assert len(record.root) == len(ALL_COLUMN_NAMES)


def test_golden_record_missing_keys_fails():
    data = {"name": "Acme Corp"}  # Missing 162 keys
    with pytest.raises(ValidationError) as exc:
        GoldenRecord(data)
    assert "Missing 162 required keys" in str(exc.value)


def test_golden_record_extra_keys_fails():
    data = {col: "test" for col in ALL_COLUMN_NAMES}
    data["unexpected_key"] = "whoops"
    with pytest.raises(ValidationError) as exc:
        GoldenRecord(data)
    assert "Unexpected extra keys" in str(exc.value)


def test_skill_matrix_row_valid():
    row = SkillMatrixRow(
        skill_id=1,
        skill_name="Test",
        bloom_code="4-AN",
        expected_level="Analyze",
        rationale="...",
        company_context="..."
    )
    assert row.bloom_code == "4-AN"


def test_skill_matrix_row_invalid_bloom_fails():
    with pytest.raises(ValidationError):
        SkillMatrixRow(
            skill_id=1,
            skill_name="Test",
            bloom_code="INVALID",
            expected_level="Analyze",
            rationale="...",
            company_context="..."
        )
