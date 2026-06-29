"""
hiring_agent.py
===============
Generates structured hiring recommendations from the Golden Record.

**Shape**: prompt -> provider -> parser -> sink

Same four-step pattern. Once you have the shape, new agents are cheap.

Usage::

    python -m openradix_agents run --company "Blinkit" --only hiring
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
        ("Hiring Velocity", golden.get("hiring_velocity", "")),
        ("Employee Turnover", golden.get("employee_turnover", "")),
        ("Offerings", golden.get("offerings_description", "")),
        ("Tech Stack", golden.get("tech_stack", "")),
        ("Focus Sectors", golden.get("focus_sectors", "")),
        ("Key Challenges", golden.get("key_challenges_needs", "")),
        ("Competitive Advantages", golden.get("competitive_advantages", "")),
        ("AI/ML Adoption", golden.get("ai_ml_adoption_level", "")),
        ("Work Culture", golden.get("work_culture_summary", "")),
        ("Remote Policy", golden.get("remote_policy_details", "")),
        ("Compensation", golden.get("fixed_vs_variable_pay", "")),
        ("Benefits", golden.get("lifestyle_benefits", "")),
    ]
    return "\n".join(f"- **{k}**: {v}" for k, v in fields if v)


def run_hiring(
    company: str,
    provider_name: str | None = None,
) -> dict:
    """Generate hiring recommendations for a company.

    Parameters
    ----------
    company : str
        The company name.
    provider_name : str | None
        Which provider to use (default: ``config.CONSOLIDATION_PROVIDER``).

    Returns
    -------
    dict
        Structured hiring recommendations.
    """
    provider_name = provider_name or config.CONSOLIDATION_PROVIDER
    out_dir = config.OUTPUTS_DIR / company
    out_dir.mkdir(parents=True, exist_ok=True)

    # Load the Golden Record for context
    golden = _load_golden_record(company)
    profile = _profile_summary(golden)

    print(f"  ...  Generating hiring recommendations for {company}...")

    # 1. PROMPT
    prompt_text = prompts.render(
        "hiring",
        COMPANY=company,
        COMPANY_PROFILE=profile,
    )

    # 2. PROVIDER
    llm = providers.get_llm(provider_name)
    response = llm.invoke(prompt_text)
    raw_text = response.content if hasattr(response, "content") else str(response)

    # 3. PARSER
    hiring = parsing.parse_hiring_response(raw_text)

    # 4. SINK
    out_path = out_dir / "hiring.json"
    out_path.write_text(
        json.dumps(hiring, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"  [OK]  Hiring recommendations -> {out_path}")
    return hiring
