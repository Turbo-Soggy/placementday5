"""
doctor.py
=========
Health-check: ping each configured provider with a trivial prompt and report
``[ OK ]`` or ``[FAIL]``.

Usage::

    python -m openradix_agents doctor
"""

from openradix_agents import config, providers


def _check(name: str) -> tuple[str, bool, str]:
    """Try to invoke a provider. Returns (name, success, detail)."""
    try:
        llm = providers.get_llm(name)
        resp = llm.invoke("Say OK")
        text = resp.content if hasattr(resp, "content") else str(resp)
        return name, True, text.strip()[:80]
    except Exception as exc:
        return name, False, str(exc)[:120]


def run_doctor() -> bool:
    """Check all configured research providers plus the consolidation provider.

    Returns True if ALL checks pass.
    """
    # Deduplicate while preserving order
    names: list[str] = []
    seen: set[str] = set()
    for p in config.RESEARCH_PROVIDERS + [config.CONSOLIDATION_PROVIDER]:
        if p not in seen:
            names.append(p)
            seen.add(p)

    all_ok = True
    for name in names:
        name, ok, detail = _check(name)
        tag = "[ OK ]" if ok else "[FAIL]"
        print(f"  {tag}  {name:20s}  {detail}")
        if not ok:
            all_ok = False

    return all_ok
