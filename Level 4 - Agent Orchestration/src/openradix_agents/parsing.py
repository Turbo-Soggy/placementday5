"""
parsing.py
==========
Converts raw LLM output (markdown tables, JSON wrapped in prose) into clean
Python data structures.

This module is the automation of "paste into Excel and clean it up."
Most real agent bugs live here, not in the model.

Every function is designed to be forgiving: LLMs wrap JSON in code fences,
add commentary before/after, or return partial data. These parsers handle
all of that gracefully.
"""

import json
import re
from typing import Any


# --------------------------------------------------------------------------- #
# Core extractors
# --------------------------------------------------------------------------- #

def extract_json(text: str) -> Any:
    """Extract the first JSON object or array from LLM output.

    Handles:
    - JSON inside ```json ... ``` fences
    - JSON inside ``` ... ``` fences (no language tag)
    - Raw JSON with surrounding prose
    - Nested braces / brackets
    """
    # Strategy 1: look for fenced JSON blocks
    fenced = re.findall(r"```(?:json)?\s*\n?([\s\S]*?)\n?```", text)
    for block in fenced:
        block = block.strip()
        if block and (block[0] in "{["):
            try:
                return json.loads(block)
            except json.JSONDecodeError:
                continue

    # Strategy 2: find the first { or [ and try to parse from there
    for start_char, end_char in [("{", "}"), ("[", "]")]:
        idx = text.find(start_char)
        if idx == -1:
            continue
        # Find the matching closing bracket by counting depth
        depth = 0
        in_string = False
        escape = False
        for i in range(idx, len(text)):
            ch = text[i]
            if escape:
                escape = False
                continue
            if ch == "\\":
                escape = True
                continue
            if ch == '"':
                in_string = not in_string
                continue
            if in_string:
                continue
            if ch == start_char:
                depth += 1
            elif ch == end_char:
                depth -= 1
                if depth == 0:
                    candidate = text[idx:i + 1]
                    try:
                        return json.loads(candidate)
                    except json.JSONDecodeError:
                        break

    raise ValueError("No valid JSON found in LLM output")


def extract_markdown_table(text: str) -> list[dict]:
    """Parse the first markdown table in the text into a list of dicts.

    Handles tables with ``|``-delimited rows and a ``|---|``-style separator.
    """
    lines = text.strip().split("\n")
    table_lines = []
    in_table = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            # Skip separator rows
            if re.match(r"^\|[\s\-:|]+\|$", stripped):
                in_table = True  # separator confirms we're in a table
                continue
            table_lines.append(stripped)
        elif in_table and table_lines:
            break  # end of table

    if len(table_lines) < 2:
        raise ValueError("No markdown table found in LLM output")

    # First line is the header
    headers = [h.strip() for h in table_lines[0].split("|")[1:-1]]
    rows = []
    for line in table_lines[1:]:
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) == len(headers):
            rows.append(dict(zip(headers, cells)))

    return rows


# --------------------------------------------------------------------------- #
# Domain-specific parsers
# --------------------------------------------------------------------------- #

def parse_research_response(text: str) -> list[dict]:
    """Parse a research agent's response into a list of 163 parameter dicts.

    Expected shape per item::

        {"id": 1, "column_name": "name", "value": "...", ...}
    """
    data = extract_json(text)
    if isinstance(data, dict):
        # Sometimes LLMs wrap the array in a dict
        for key in ("parameters", "results", "data", "research"):
            if key in data and isinstance(data[key], list):
                data = data[key]
                break
        else:
            raise ValueError(f"Expected a JSON array, got dict with keys: {list(data.keys())}")

    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON array, got {type(data).__name__}")

    return data


def parse_golden_record(text: str) -> dict:
    """Parse the consolidation agent's response into a 163-key dict.

    Expected shape::

        {"name": "...", "short_name": "...", ...}
    """
    data = extract_json(text)
    if isinstance(data, list) and len(data) == 1:
        data = data[0]  # sometimes wrapped in a single-element array

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object, got {type(data).__name__}")

    # If nested under a wrapper key, unwrap
    if len(data) < 10:
        for key in ("golden_record", "record", "data", "result"):
            if key in data and isinstance(data[key], dict):
                return data[key]

    return data


def parse_skill_matrix(text: str) -> list[dict]:
    """Parse the skill matrix agent's response into a 12-item list.

    Expected shape per item::

        {"skill_id": 1, "skill_name": "...", "bloom_code": "4-AN", ...}
    """
    data = extract_json(text)
    if isinstance(data, dict):
        for key in ("skills", "matrix", "skill_matrix", "data"):
            if key in data and isinstance(data[key], list):
                data = data[key]
                break
        else:
            # Single skill object (e.g. from a one-element array) -- wrap it
            if "skill_id" in data or "bloom_code" in data:
                data = [data]
            else:
                raise ValueError(f"Expected a JSON array, got dict with keys: {list(data.keys())}")

    if not isinstance(data, list):
        raise ValueError(f"Expected a JSON array, got {type(data).__name__}")

    return data


def parse_hiring_response(text: str) -> dict:
    """Parse the hiring agent's response into a structured dict.

    Expected shape::

        {"company": "...", "recommended_roles": [...], ...}
    """
    data = extract_json(text)
    if isinstance(data, list) and len(data) == 1:
        data = data[0]

    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object, got {type(data).__name__}")

    return data
