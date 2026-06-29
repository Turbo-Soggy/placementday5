"""
test_gate_unit.py
=================
Offline unit tests for Gate 2 (Level-3 Rules validation).
"""

import json
import pytest

from openradix_graph import config
from openradix_graph.gate import validate_record


def test_validate_record_clean():
    """A perfectly clean record should return 0 failures."""
    data_path = config.DATA_DIR / "sample_company_valid.json"
    if not data_path.exists():
        pytest.skip("sample_company_valid.json missing")
        
    record = json.loads(data_path.read_text(encoding="utf-8"))
    failures = validate_record(record)
    
    assert len(failures) == 0, f"Expected 0 failures, got {len(failures)}: {failures}"


def test_validate_record_dirty():
    """A dirty record should return failures matching the injected defects."""
    data_path = config.DATA_DIR / "sample_company_dirty.json"
    if not data_path.exists():
        pytest.skip("sample_company_dirty.json missing")
        
    record = json.loads(data_path.read_text(encoding="utf-8"))
    failures = validate_record(record)
    
    assert len(failures) > 0, "Expected failures but got 0"
    
    # We expect 9 failures based on the Level 3 setup
    # Checking for a specific known failure from the dirty file:
    targets = [f["target"] for f in failures]
    assert "ceo_name" in targets, "ceo_name should have failed validation"
    assert "website_url" in targets, "website_url should have failed validation"
