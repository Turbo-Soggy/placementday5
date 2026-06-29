"""
testing_agent.py
================
The 5th agent -- and the only one that calls **no LLM**.

Runs the Level-3 metadata-driven quality checks against the Golden Record,
producing a ``data_quality_report.md`` with the same three-scope matrix
(~1,500 checks) you built in Level 3.

**Shape**: load data -> run rules -> format report -> sink

Usage::

    python -m openradix_agents run --company "Blinkit" --only test
"""

import json
import sys
from pathlib import Path

from openradix_agents import config


def _load_rules():
    """Import the Level-3 rules module.

    The rules and registries are vendored into data/ alongside the metadata.
    We re-implement the registry/rules logic inline so we don't require
    Level 3 to be on the Python path.
    """
    # We inline the rule functions from Level 3 here to avoid cross-project
    # imports. This keeps Level 4 self-contained.
    import re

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
    """Evaluate an ``applies_when`` predicate against a parameter's metadata."""
    try:
        return bool(eval(expr, {"__builtins__": {"True": True, "False": False, "None": None}}, dict(meta)))
    except Exception:
        return False


def run_testing(company: str) -> dict:
    """Run the Level-3 quality checks against the Golden Record.

    Returns a summary dict and writes ``data_quality_report.md``.
    """
    out_dir = config.OUTPUTS_DIR / company
    gr_path = out_dir / "golden_record.json"

    if not gr_path.exists():
        raise RuntimeError(
            f"No golden_record.json found for {company}. "
            f"Run the full pipeline first."
        )

    record = json.loads(gr_path.read_text(encoding="utf-8"))
    metadata = json.loads(
        (config.DATA_DIR / "parameter_metadata.json").read_text(encoding="utf-8")
    )
    cases = json.loads(
        (config.DATA_DIR / "master_test_cases.json").read_text(encoding="utf-8")
    )

    REGISTRY, GLOBAL_REGISTRY = _load_rules()
    by_name = {m["column_name"]: m for m in metadata}

    passed = 0
    failures = []  # (target, scope, case_id, priority, category, type, reason)

    print(f"  ...  Running quality checks on {company}...")

    for case in cases:
        scope = case.get("applicable_to", "Per-Parameter")
        rule_id = case["rule_id"]

        if scope == "Global":
            rule_fn = GLOBAL_REGISTRY.get(rule_id)
            if rule_fn is None:
                continue
            reason = rule_fn(record, metadata)
            if reason is None:
                passed += 1
            else:
                failures.append((
                    "GLOBAL", scope, case["id"],
                    case.get("priority", ""),
                    case.get("test_case_category", ""),
                    case.get("test_case_type", ""),
                    reason,
                ))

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
                if reason is None:
                    passed += 1
                else:
                    failures.append((
                        param, scope, case["id"],
                        case.get("priority", ""),
                        case.get("test_case_category", ""),
                        case.get("test_case_type", ""),
                        reason,
                    ))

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
                if reason is None:
                    passed += 1
                else:
                    failures.append((
                        col, scope, case["id"],
                        case.get("priority", ""),
                        case.get("test_case_category", ""),
                        case.get("test_case_type", ""),
                        reason,
                    ))

    # -- Build the report --------------------------------------------------- #
    total = passed + len(failures)

    lines = [
        "# OpenRADIX Data Quality Report",
        "",
        f"- Company: **{company}**",
        f"- Data file: `{gr_path}`",
        f"- Checks passed: **{passed}** / {total}",
        f"- Checks failed: **{len(failures)}**",
        f"- Pass rate: **{passed / total * 100:.1f}%**" if total else "",
        "",
    ]

    if failures:
        by_priority: dict[str, int] = {}
        by_scope: dict[str, int] = {}
        by_category: dict[str, int] = {}

        for target, scope, case_id, pri, cat, ttype, reason in failures:
            by_priority[pri] = by_priority.get(pri, 0) + 1
            by_scope[scope] = by_scope.get(scope, 0) + 1
            by_category[cat] = by_category.get(cat, 0) + 1

        def _section(title: str, d: dict):
            lines.append(f"## Failures by {title}")
            for k, n in sorted(d.items()):
                lines.append(f"- {k or '(none)'}: {n}")
            lines.append("")

        _section("priority", by_priority)
        _section("scope", by_scope)
        _section("category", by_category)

        lines.append("## Failure detail")
        lines.append("")
        lines.append("| Target | Scope | Case | Priority | Type | Reason |")
        lines.append("|--------|-------|------|----------|------|--------|")
        for target, scope, case_id, pri, cat, ttype, reason in failures:
            # Truncate reason to keep table readable
            short_reason = reason[:80] + "..." if len(reason) > 80 else reason
            lines.append(f"| {target} | {scope} | {case_id} | {pri} | {ttype} | {short_reason} |")

    report_text = "\n".join(lines) + "\n"
    report_path = out_dir / "data_quality_report.md"
    report_path.write_text(report_text, encoding="utf-8")

    print(f"  [OK]  Quality report: {passed} passed, {len(failures)} failed "
          f"-> {report_path}")

    return {
        "company": company,
        "passed": passed,
        "failed": len(failures),
        "total": total,
        "report_path": str(report_path),
    }
