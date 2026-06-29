"""
consolidation_agent.py
======================
Three partial, sometimes-conflicting tables -> one trustworthy 163-field record.
We call it the **Golden Record**.

**Shape**: prompt -> provider -> parser -> sink

The consolidation agent stacks the three research results into a combined
dataset (tagging each row with its source), asks one LLM to choose the best
value per parameter, and saves ``golden_record.json`` keyed by column name.

Usage::

    python -m openradix_agents run --company "Blinkit"
    # (runs research first, then consolidation automatically)
"""

import json
from pathlib import Path

from openradix_agents import config, providers, prompts, parsing
from openradix_agents.columns import ALL_COLUMN_NAMES


def _load_research_results(company: str) -> list[dict]:
    """Load all research_*.json files for a company."""
    out_dir = config.OUTPUTS_DIR / company
    results = []
    for path in sorted(out_dir.glob("research_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("status") == "ok" and data.get("data"):
            results.append(data)
    return results


def _stack_results(research_results: list[dict]) -> list[dict]:
    """Combine all research rows into one flat list, each tagged with source."""
    stacked = []
    for result in research_results:
        source = result["source"]
        for row in result["data"]:
            stacked.append({
                "source": source,
                "id": row.get("id"),
                "column_name": row.get("column_name", ""),
                "value": row.get("value", ""),
                "confidence": row.get("confidence", "Medium"),
            })
    return stacked


def run_consolidation(
    company: str,
    research_results: list[dict] | None = None,
    provider_name: str | None = None,
) -> dict:
    """Consolidate multi-source research into a Golden Record.

    Parameters
    ----------
    company : str
        The company name.
    research_results : list[dict] | None
        Pre-loaded research results. If ``None``, loads from disk.
    provider_name : str | None
        Which provider to use for consolidation (default:
        ``config.CONSOLIDATION_PROVIDER``).

    Returns
    -------
    dict
        The 163-key Golden Record.
    """
    provider_name = provider_name or config.CONSOLIDATION_PROVIDER
    out_dir = config.OUTPUTS_DIR / company
    out_dir.mkdir(parents=True, exist_ok=True)

    # Load research results if not provided
    if research_results is None:
        research_results = _load_research_results(company)

    if not research_results:
        raise RuntimeError(
            f"No research results found for {company}. Run research first."
        )

    # 1. Stack all rows into a combined dataset
    stacked = _stack_results(research_results)
    n_sources = len(research_results)

    print(f"  ...  Consolidating {len(stacked)} rows from "
          f"{n_sources} source(s) for {company}...")

    # 2. PROMPT -- render the consolidation template
    prompt_text = prompts.render(
        "consolidation",
        COMPANY=company,
        N_SOURCES=str(n_sources),
        N_ROWS=str(len(stacked)),
        DATASET=json.dumps(stacked, indent=2, ensure_ascii=False),
    )

    # 3. PROVIDER -- invoke one LLM
    llm = providers.get_llm(provider_name)
    response = llm.invoke(prompt_text)
    raw_text = response.content if hasattr(response, "content") else str(response)

    # 4. PARSER -- extract the golden record
    golden = parsing.parse_golden_record(raw_text)

    # Ensure all 163 columns exist (fill missing with empty string)
    for col in ALL_COLUMN_NAMES:
        if col not in golden:
            golden[col] = ""

    # Remove any unexpected keys (keep only the 163 + company_id)
    allowed = set(ALL_COLUMN_NAMES) | {"company_id"}
    golden = {k: v for k, v in golden.items() if k in allowed}

    # 5. SINK -- save to disk
    out_path = out_dir / "golden_record.json"
    out_path.write_text(
        json.dumps(golden, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"  [OK]  Golden Record: {len(golden)} fields -> {out_path}")
    return golden
