"""
research_agent.py
=================
The first real agent.  One research prompt, three independent answers.

**Shape**: prompt -> provider -> parser -> sink

Asking several models the same thing and comparing is a cheap, powerful way to
raise confidence -- "multi-LLM consensus."

Usage::

    python -m openradix_agents run --company "Blinkit" --only research
"""

import json
from pathlib import Path

from openradix_agents import config, providers, prompts, parsing


def run_research(company: str, provider_list: list[str] | None = None) -> list[dict]:
    """Fan out the research prompt to N providers and save each result.

    Parameters
    ----------
    company : str
        The company name to research.
    provider_list : list[str] | None
        Provider short names (default: ``config.RESEARCH_PROVIDERS``).

    Returns
    -------
    list[dict]
        A list of dicts, each with keys ``source``, ``data`` (the parsed
        research array), and ``raw`` (the raw LLM output).
    """
    provider_list = provider_list or config.RESEARCH_PROVIDERS
    out_dir = config.OUTPUTS_DIR / company
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. PROMPT -- render the research template
    prompt_text = prompts.render("research", COMPANY=company)

    results = []

    for prov_name in provider_list:
        print(f"  ...  Researching {company} via {prov_name}...")
        try:
            # 2. PROVIDER -- invoke the LLM
            llm = providers.get_llm(prov_name)
            response = llm.invoke(prompt_text)
            raw_text = response.content if hasattr(response, "content") else str(response)

            # 3. PARSER -- extract structured data
            data = parsing.parse_research_response(raw_text)

            # Tag each row with its source
            for row in data:
                row["source"] = prov_name

            result = {
                "source": prov_name,
                "company": company,
                "data": data,
                "raw": raw_text,
                "status": "ok",
            }
            print(f"  [OK]  {prov_name}: got {len(data)} parameters")

        except Exception as exc:
            result = {
                "source": prov_name,
                "company": company,
                "data": [],
                "raw": "",
                "status": f"error: {exc}",
            }
            print(f"  [FAIL]  {prov_name}: {exc}")

        # 4. SINK -- save to disk
        out_path = out_dir / f"research_{prov_name}.json"
        out_path.write_text(
            json.dumps(result, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        results.append(result)

    print(f"\n  Research complete: {len(results)} provider(s), "
          f"saved to {out_dir}/")
    return results
