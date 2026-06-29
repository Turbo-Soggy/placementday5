"""
Project-root conftest.py  (Level 4)
====================================
Adapted from Level 3's conftest.py.  Provides the same metadata-driven test
matrix for pytest-based validation of any company record.

Usage::

    pytest --data outputs/Blinkit/golden_record.json -q
"""

import json
import re

import pytest
from pathlib import Path

# We add Level 3's src/ to the path so we can import openradix_tests
import sys

ROOT = Path(__file__).resolve().parent
L3_ROOT = ROOT.parent / "Level 3 - Test Automation"
L3_SRC = L3_ROOT / "src"

if L3_SRC.exists() and str(L3_SRC) not in sys.path:
    sys.path.insert(0, str(L3_SRC))

# Try to import from Level 3; if not available, we still work via
# the vendored data in our own data/ directory.
try:
    from openradix_tests import registry
    _HAS_L3 = True
except ImportError:
    _HAS_L3 = False


DATA_DIR = ROOT / "data"
DEFAULT_DATA = ROOT / "data" / "sample_company_valid.json"  # fallback
_CASE_ID_RE = re.compile(r"\[(.+?)::([A-Z]{2}-\d+)\]")


# --------------------------------------------------------------------------- #
# Metadata loading (works with or without Level 3)
# --------------------------------------------------------------------------- #
def _load_metadata():
    return json.loads((DATA_DIR / "parameter_metadata.json").read_text(encoding="utf-8"))


def _load_master_cases():
    return json.loads((DATA_DIR / "master_test_cases.json").read_text(encoding="utf-8"))


def _matches(expr: str, meta: dict) -> bool:
    try:
        return bool(eval(expr, {"__builtins__": {"True": True, "False": False, "None": None}}, dict(meta)))
    except Exception:
        return False


# --------------------------------------------------------------------------- #
# CLI option + fixtures
# --------------------------------------------------------------------------- #
def pytest_addoption(parser):
    parser.addoption(
        "--data",
        action="store",
        default=str(DEFAULT_DATA) if DEFAULT_DATA.exists() else None,
        help="Path to the company record JSON to validate.",
    )


@pytest.fixture(scope="session")
def record(request):
    data_path = request.config.getoption("--data")
    if data_path is None:
        pytest.skip("No --data file specified")
    return json.loads(Path(data_path).read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def all_metadata():
    return _load_metadata()


# --------------------------------------------------------------------------- #
# The matrix
# --------------------------------------------------------------------------- #
def _matrix():
    metas = _load_metadata()
    by_name = {m["column_name"]: m for m in metas}
    cases = _load_master_cases()
    items, ids = [], []
    for case in cases:
        scope = case.get("applicable_to", "Per-Parameter")
        if scope == "Global":
            items.append((None, case))
            ids.append(f"GLOBAL::{case['id']}")
        elif scope == "Specific-Parameters":
            for p in case.get("parameters", []):
                if p in by_name:
                    items.append((by_name[p], case))
                    ids.append(f"{p}::{case['id']}")
        else:  # Per-Parameter
            for m in metas:
                if _matches(case.get("applies_when", "False"), m):
                    items.append((m, case))
                    ids.append(f"{m['column_name']}::{case['id']}")
    return items, ids


def pytest_generate_tests(metafunc):
    if "case" in metafunc.fixturenames:
        items, ids = _matrix()
        metafunc.parametrize("case", items, ids=ids)


# --------------------------------------------------------------------------- #
# Reporting hook -> data_quality_report.md
# --------------------------------------------------------------------------- #
def pytest_terminal_summary(terminalreporter, exitstatus, config):
    case_by_id = {c["id"]: c for c in _load_master_cases()}

    passed = len(terminalreporter.stats.get("passed", []))
    failed = terminalreporter.stats.get("failed", [])

    lines = [
        "# OpenRADIX Data Quality Report (pytest)",
        "",
        f"- Data file: `{config.getoption('--data')}`",
        f"- Checks passed: **{passed}**",
        f"- Checks failed: **{len(failed)}**",
        "",
    ]

    if failed:
        by_priority, by_category, by_scope = {}, {}, {}
        rows = []
        for rep in failed:
            m = _CASE_ID_RE.search(rep.nodeid)
            if not m:
                rows.append(("(other)", "", "", "", rep.nodeid))
                continue
            target, case_id = m.group(1), m.group(2)
            case = case_by_id.get(case_id, {})
            pri = case.get("priority", "")
            cat = case.get("test_case_category", "")
            scope = case.get("applicable_to", "")
            by_priority[pri] = by_priority.get(pri, 0) + 1
            by_category[cat] = by_category.get(cat, 0) + 1
            by_scope[scope] = by_scope.get(scope, 0) + 1
            rows.append((target, scope, case_id, pri, case.get("test_case_type", "")))

        def _section(title, d):
            lines.append(f"## Failures by {title}")
            for k, n in sorted(d.items()):
                lines.append(f"- {k or '(none)'}: {n}")
            lines.append("")

        _section("priority", by_priority)
        _section("scope", by_scope)
        _section("category", by_category)

        lines.append("## Failure detail")
        lines.append("")
        lines.append("| Target | Scope | Case | Priority | Type |")
        lines.append("|---|---|---|---|---|")
        for target, scope, case_id, pri, ttype in rows:
            lines.append(f"| {target} | {scope} | {case_id} | {pri} | {ttype} |")

    report_dir = ROOT / "reports"
    report_dir.mkdir(exist_ok=True)
    report_path = report_dir / "data_quality_report.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    terminalreporter.write_line(f"data-quality report -> {report_path}")



