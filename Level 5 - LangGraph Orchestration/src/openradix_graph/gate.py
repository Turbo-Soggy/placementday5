"""
gate.py
=======
Gate 2: Semantic Rules (The Level-3 Framework).

Re-uses the same validation logic from Level 3, but exposed as a callable
function that returns a list of failures instead of a pytest suite.
"""

import json
import re
from pathlib import Path

from openradix_graph import config


def _load_rules():
    """Import the Level-3 rules (inlined here to be self-contained)."""
    PLACEHOLDERS = {"not found", "n/a", "na", "unknown", "none", "tbd", "-"}
    _URL = re.compile(r"^https?://[^\s]+$", re.IGNORECASE)
    _EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    _BULLET = re.compile(r"(^|\s)[•\-\*]\s|\d+\.\s")

    def _is_blank(value) -> bool:
        return not str(value).strip()

    def _split(value, meta) -> list[str]:
        delim = (meta.get("delimiter") or ";")
        return [p.strip() for p in str(value).split(delim) if p.strip()]

    def _values(value, meta) -> list[str]:
        if meta.get("ac") == "Composite":
            return _split(value, meta)
        return [str(value).strip()]

    # --- Per-value rules ---
    def not_blank(value, meta):
        return None if str(value).strip() else "value is blank"

    def not_placeholder(value, meta):
        if _is_blank(value): return None
        return f"placeholder value: {value!r}" if str(value).strip().lower() in PLACEHOLDERS else None

    def atomic_no_delimiter(value, meta):
        if _is_blank(value): return None
        return "atomic field contains ';'" if ";" in str(value) else None

    def composite_min_count(value, meta):
        if _is_blank(value): return None
        n = len(_split(value, meta))
        lo = meta.get("minimum_element") or 1
        return None if n >= lo else f"composite needs >= {lo} elements, got {n}"

    def composite_max_count(value, meta):
        if _is_blank(value): return None
        hi = meta.get("maximum_element")
        if hi is None: return None
        n = len(_split(value, meta))
        return None if n <= hi else f"composite allows <= {hi} elements, got {n}"

    def composite_elements_nonempty(value, meta):
        if _is_blank(value): return None
        delim = (meta.get("delimiter") or ";")
        parts = str(value).split(delim)
        return "empty element between delimiters" if any(not p.strip() for p in parts) else None

    def composite_no_trailing_delimiter(value, meta):
        if _is_blank(value): return None
        delim = (meta.get("delimiter") or ";")
        return "trailing delimiter" if str(value).rstrip().endswith(delim) else None

    def composite_max_element_length(value, meta, limit=300):
        if _is_blank(value): return None
        for v in _split(value, meta):
            if len(v) > limit:
                return f"composite element exceeds {limit} chars: {v[:40]!r}..."
        return None

    def length_in_range(value, meta):
        if _is_blank(value): return None
        n = len(str(value))
        lo = meta.get("min_length") or 0
        hi = meta.get("max_length")
        if n < lo: return f"value too short ({n} < {lo})"
        if hi is not None and n > hi: return f"value too long ({n} > {hi})"
        return None

    def no_newlines(value, meta):
        if _is_blank(value): return None
        return "contains a newline" if "\n" in str(value) else None

    def no_bullets(value, meta):
        if _is_blank(value): return None
        return "contains a bullet/numbered-list marker" if _BULLET.search(str(value)) else None

    def no_leading_trailing_space(value, meta):
        if _is_blank(value): return None
        s = str(value)
        return "has leading/trailing whitespace" if s != s.strip() else None

    def no_double_space(value, meta):
        if _is_blank(value): return None
        return "contains a double space" if "  " in str(value) else None

    def not_only_punctuation(value, meta):
        if _is_blank(value): return None
        return "value has no alphanumeric content" if not re.search(r"[A-Za-z0-9]", str(value)) else None

    def url_shape(value, meta):
        if _is_blank(value): return None
        for v in _values(value, meta):
            if not _URL.match(v): return f"not a valid URL: {v!r}"
        return None

    def email_shape(value, meta):
        if _is_blank(value): return None
        for v in _values(value, meta):
            if not _EMAIL.match(v): return f"not a valid email: {v!r}"
        return None

    def phone_shape(value, meta):
        if _is_blank(value): return None
        for v in _values(value, meta):
            if len(re.sub(r"\D", "", v)) < 7: return f"not a valid phone: {v!r}"
        return None

    def number_shape(value, meta):
        if _is_blank(value): return None
        for v in _values(value, meta):
            if not re.search(r"\d", v): return f"no numeric content: {v!r}"
        return None

    def rating_range_0_10(value, meta):
        if _is_blank(value): return None
        for v in _values(value, meta):
            m = re.search(r"\d+(\.\d+)?", v)
            if not m: return f"no numeric rating: {v!r}"
            num = float(m.group())
            if not (0 <= num <= 10): return f"rating {num} out of range 0-10"
        return None

    def matches_pattern(value, meta):
        pattern = meta.get("regex_pattern")
        if not pattern or _is_blank(value): return None
        rx = re.compile(pattern)
        for v in _values(value, meta):
            if not rx.match(v): return f"{v!r} does not match pattern {pattern}"
        return None

    def enum_in_allowed(value, meta):
        allowed = [a.lower() for a in (meta.get("allowed_values") or [])]
        if not allowed or _is_blank(value): return None
        for v in _values(value, meta):
            if v.lower() not in allowed: return f"{v!r} not in allowed set {allowed}"
        return None

    # --- Global rules ---
    _RESERVED_KEYS = {"company_id", "_defects"}

    def all_required_present(record, metadata):
        missing = [m["column_name"] for m in metadata
                   if not m["nullable"] and not str(record.get(m["column_name"], "")).strip()]
        return None if not missing else f"missing required values: {missing}"

    def all_163_present(record, metadata):
        missing = [m["column_name"] for m in metadata if m["column_name"] not in record]
        return None if not missing else f"{len(missing)} parameters missing keys: {missing[:5]}..."

    def no_unexpected_keys(record, metadata):
        known = {m["column_name"] for m in metadata} | _RESERVED_KEYS
        extra = [k for k in record if k not in known]
        return None if not extra else f"unexpected keys in record: {extra}"

    REGISTRY = {
        "not_blank": not_blank,
        "not_placeholder": not_placeholder,
        "atomic_no_delimiter": atomic_no_delimiter,
        "composite_min_count": composite_min_count,
        "composite_max_count": composite_max_count,
        "composite_elements_nonempty": composite_elements_nonempty,
        "composite_no_trailing_delimiter": composite_no_trailing_delimiter,
        "composite_max_element_length": composite_max_element_length,
        "length_in_range": length_in_range,
        "no_newlines": no_newlines,
        "no_bullets": no_bullets,
        "no_leading_trailing_space": no_leading_trailing_space,
        "no_double_space": no_double_space,
        "not_only_punctuation": not_only_punctuation,
        "url_shape": url_shape,
        "email_shape": email_shape,
        "phone_shape": phone_shape,
        "number_shape": number_shape,
        "rating_range_0_10": rating_range_0_10,
        "matches_pattern": matches_pattern,
        "enum_in_allowed": enum_in_allowed,
    }

    GLOBAL_REGISTRY = {
        "all_required_present": all_required_present,
        "all_163_present": all_163_present,
        "no_unexpected_keys": no_unexpected_keys,
    }

    return REGISTRY, GLOBAL_REGISTRY


def _matches(expr: str, meta: dict) -> bool:
    try:
        return bool(eval(expr, {"__builtins__": {"True": True, "False": False, "None": None}}, dict(meta)))
    except Exception:
        return False


def validate_record(record: dict) -> list[dict]:
    """Run the Level-3 quality checks against a given record.
    
    Returns
    -------
    list[dict]
        A list of failure dicts containing the target, scope, case_id,
        priority, category, and reason. Empty list means the record is clean.
    """
    metadata_path = config.DATA_DIR / "parameter_metadata.json"
    cases_path = config.DATA_DIR / "master_test_cases.json"
    
    if not metadata_path.exists() or not cases_path.exists():
        raise FileNotFoundError("Vendored metadata files missing from data/")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    cases = json.loads(cases_path.read_text(encoding="utf-8"))

    REGISTRY, GLOBAL_REGISTRY = _load_rules()
    by_name = {m["column_name"]: m for m in metadata}

    failures = []

    for case in cases:
        scope = case.get("applicable_to", "Per-Parameter")
        rule_id = case["rule_id"]

        if scope == "Global":
            rule_fn = GLOBAL_REGISTRY.get(rule_id)
            if rule_fn is None:
                continue
            reason = rule_fn(record, metadata)
            if reason is not None:
                failures.append({
                    "target": "GLOBAL",
                    "scope": scope,
                    "case_id": case["id"],
                    "priority": case.get("priority", ""),
                    "category": case.get("test_case_category", ""),
                    "reason": reason,
                })

        elif scope == "Specific-Parameters":
            rule_fn = REGISTRY.get(rule_id)
            if rule_fn is None:
                continue
            for param in case.get("parameters", []):
                meta = by_name.get(param)
                if meta is None:
                    continue
                value = record.get(param, "")
                reason = rule_fn(value, meta)
                if reason is not None:
                    failures.append({
                        "target": param,
                        "scope": scope,
                        "case_id": case["id"],
                        "priority": case.get("priority", ""),
                        "category": case.get("test_case_category", ""),
                        "reason": reason,
                    })

        else:  # Per-Parameter
            rule_fn = REGISTRY.get(rule_id)
            if rule_fn is None:
                continue
            for meta in metadata:
                if not _matches(case.get("applies_when", "False"), meta):
                    continue
                col = meta["column_name"]
                value = record.get(col, "")
                reason = rule_fn(value, meta)
                if reason is not None:
                    failures.append({
                        "target": col,
                        "scope": scope,
                        "case_id": case["id"],
                        "priority": case.get("priority", ""),
                        "category": case.get("test_case_category", ""),
                        "reason": reason,
                    })

    return failures
