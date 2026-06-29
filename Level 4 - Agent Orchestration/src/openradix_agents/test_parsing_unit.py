"""
test_parsing_unit.py
====================
Offline unit tests for the parsing module.  No API keys needed.

Run::

    pytest src/openradix_agents/test_parsing_unit.py -q
"""

import pytest

from openradix_agents.parsing import (
    extract_json,
    extract_markdown_table,
    parse_research_response,
    parse_golden_record,
    parse_skill_matrix,
    parse_hiring_response,
)


# -- extract_json ------------------------------------------------------------ #

class TestExtractJson:
    def test_fenced_json_object(self):
        text = 'Here is the result:\n```json\n{"a": 1}\n```\nDone.'
        assert extract_json(text) == {"a": 1}

    def test_fenced_json_array(self):
        text = '```json\n[{"id": 1}, {"id": 2}]\n```'
        assert extract_json(text) == [{"id": 1}, {"id": 2}]

    def test_fenced_no_language_tag(self):
        text = 'Result:\n```\n{"key": "val"}\n```'
        assert extract_json(text) == {"key": "val"}

    def test_raw_json_with_prose(self):
        text = 'The answer is {"name": "Acme"} and that is all.'
        assert extract_json(text) == {"name": "Acme"}

    def test_raw_json_array(self):
        text = 'Here: [1, 2, 3] done'
        assert extract_json(text) == [1, 2, 3]

    def test_nested_braces(self):
        text = '{"outer": {"inner": [1, 2]}}'
        result = extract_json(text)
        assert result == {"outer": {"inner": [1, 2]}}

    def test_no_json_raises(self):
        with pytest.raises(ValueError, match="No valid JSON"):
            extract_json("Just plain text with no JSON.")

    def test_multiline_fenced(self):
        text = """Some intro text.
```json
{
  "name": "Test Corp",
  "value": 42
}
```
Some outro text."""
        result = extract_json(text)
        assert result == {"name": "Test Corp", "value": 42}


# -- extract_markdown_table -------------------------------------------------- #

class TestExtractMarkdownTable:
    def test_simple_table(self):
        text = """
| Name | Value |
|------|-------|
| Alice | 10 |
| Bob | 20 |
"""
        rows = extract_markdown_table(text)
        assert len(rows) == 2
        assert rows[0] == {"Name": "Alice", "Value": "10"}
        assert rows[1] == {"Name": "Bob", "Value": "20"}

    def test_table_with_surrounding_text(self):
        text = """Here is the data:

| ID | Parameter |
|----|-----------|
| 1 | name |
| 2 | short_name |

That's all."""
        rows = extract_markdown_table(text)
        assert len(rows) == 2
        assert rows[0]["ID"] == "1"

    def test_no_table_raises(self):
        with pytest.raises(ValueError, match="No markdown table"):
            extract_markdown_table("No table here.")


# -- parse_research_response ------------------------------------------------- #

class TestParseResearchResponse:
    def test_direct_array(self):
        text = '```json\n[{"id": 1, "column_name": "name", "value": "Acme"}]\n```'
        result = parse_research_response(text)
        assert isinstance(result, list)
        assert result[0]["column_name"] == "name"

    def test_wrapped_in_dict(self):
        text = '```json\n{"parameters": [{"id": 1, "value": "Acme"}]}\n```'
        result = parse_research_response(text)
        assert isinstance(result, list)
        assert result[0]["id"] == 1

    def test_wrapped_in_results_key(self):
        text = '{"results": [{"id": 1}]}'
        result = parse_research_response(text)
        assert result == [{"id": 1}]


# -- parse_golden_record ----------------------------------------------------- #

class TestParseGoldenRecord:
    def test_direct_dict(self):
        text = '```json\n{"name": "Acme", "short_name": "AC"}\n```'
        result = parse_golden_record(text)
        assert result["name"] == "Acme"

    def test_single_element_array(self):
        text = '[{"name": "Acme"}]'
        result = parse_golden_record(text)
        assert result["name"] == "Acme"

    def test_nested_wrapper(self):
        text = '{"golden_record": {"name": "Acme", "category": "Tech"}}'
        result = parse_golden_record(text)
        assert result["name"] == "Acme"
        assert result["category"] == "Tech"


# -- parse_skill_matrix ------------------------------------------------------ #

class TestParseSkillMatrix:
    def test_direct_array(self):
        text = '[{"skill_id": 1, "bloom_code": "4-AN"}]'
        result = parse_skill_matrix(text)
        assert result[0]["bloom_code"] == "4-AN"

    def test_wrapped_in_dict(self):
        text = '{"skills": [{"skill_id": 1, "bloom_code": "3-AP"}]}'
        result = parse_skill_matrix(text)
        assert result[0]["bloom_code"] == "3-AP"


# -- parse_hiring_response --------------------------------------------------- #

class TestParseHiringResponse:
    def test_direct_dict(self):
        text = '{"company": "Acme", "recommended_roles": []}'
        result = parse_hiring_response(text)
        assert result["company"] == "Acme"

    def test_single_element_array(self):
        text = '[{"company": "Acme", "recommended_roles": []}]'
        result = parse_hiring_response(text)
        assert result["company"] == "Acme"
