"""
skill_matrix_agent.py
=====================
Generates a 12-skill expectation matrix with Bloom taxonomy codes.

**Shape**: prompt -> provider -> parser -> sink

This is the Level-2 Expectation Matrix, automated. Same four-step pattern
as every other agent -- once you have the shape, new agents are cheap.

Usage::

    python -m openradix_agents run --company "Blinkit" --only skills
"""

import json

from openradix_agents import config, providers, prompts, parsing


def _load_golden_record(company: str) -> dict:
    """Load the Golden Record for a company."""
    path = config.OUTPUTS_DIR / company / "golden_record.json"
    if not path.exists():
        raise RuntimeError(
            f"No golden_record.json found for {company}. "
            f"Run the full pipeline or consolidation first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def _profile_summary(golden: dict) -> str:
    """Build a concise company profile string from the Golden Record."""
    fields = [
        ("Company", golden.get("name", "")),
        ("Category", golden.get("category", "")),
        ("Overview", golden.get("overview_text", "")),
        ("Headquarters", golden.get("headquarters_address", "")),
        ("Employee Size", golden.get("employee_size", "")),
        ("Offerings", golden.get("offerings_description", "")),
        ("Tech Stack", golden.get("tech_stack", "")),
        ("Values", golden.get("core_values", "")),
        ("Competitive Advantages", golden.get("competitive_advantages", "")),
        ("Key Challenges", golden.get("key_challenges_needs", "")),
        ("AI/ML Adoption", golden.get("ai_ml_adoption_level", "")),
        ("Work Culture", golden.get("work_culture_summary", "")),
    ]
    return "\n".join(f"- **{k}**: {v}" for k, v in fields if v)


def run_skill_matrix(
    company: str,
    provider_name: str | None = None,
) -> list[dict]:
    """Generate the 12-skill Bloom-coded expectation matrix.

    Parameters
    ----------
    company : str
        The company name.
    provider_name : str | None
        Which provider to use (default: ``config.CONSOLIDATION_PROVIDER``).

    Returns
    -------
    list[dict]
        12-item skill matrix.
    """
    provider_name = provider_name or config.CONSOLIDATION_PROVIDER
    out_dir = config.OUTPUTS_DIR / company
    out_dir.mkdir(parents=True, exist_ok=True)

    # Load the Golden Record for context
    golden = _load_golden_record(company)
    profile = _profile_summary(golden)

    print(f"  ...  Generating skill matrix for {company}...")

    # 1. PROMPT
    prompt_text = prompts.render(
        "skill_matrix",
        COMPANY=company,
        COMPANY_PROFILE=profile,
    )

    # 2. PROVIDER
    llm = providers.get_llm(provider_name)
    response = llm.invoke(prompt_text)
    raw_text = response.content if hasattr(response, "content") else str(response)

    # 3. PARSER
    matrix = parsing.parse_skill_matrix(raw_text)

    # 4. SINK
    out_path = out_dir / "skill_matrix.json"
    out_path.write_text(
        json.dumps(matrix, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"  [OK]  Skill matrix: {len(matrix)} skills -> {out_path}")
    return matrix
