# Level 4 — Agent Orchestration

> **One command → Golden Record + Skill Matrix + Hiring JSON + Quality Report**

```bash
python -m openradix_agents run --company "Blinkit"
```

## The mental model

**An agent = prompt + provider + parser + sink.**

Every agent in this system follows the same four-step shape with a different
prompt and a different output format.

## Architecture

```
┌─────────────────────────────────────────────────┐
│                  CLI (__main__.py)               │
├────────┬────────┬──────────┬──────────┬──────────┤
│Research│Consol- │  Skill   │  Hiring  │ Testing  │
│ Agent  │idation │  Matrix  │  Agent   │  Agent   │
│ (×3)   │ Agent  │  Agent   │          │ (no LLM) │
├────────┴────────┴──────────┴──────────┴──────────┤
│            providers.py  (one interface)          │
├──────────┬──────────┬────────────────────────────┤
│OpenRouter│   Groq   │         Gemini             │
└──────────┴──────────┴────────────────────────────┘
```

## Commands
```bash
python -m openradix_agents run --company "Blinkit"                  # full pipeline
python -m openradix_agents run --company "Blinkit" --only research  # research only
python -m openradix_agents run --company "Blinkit" --only test      # quality checks only
python -m openradix_agents doctor                                   # check API keys
```

## Directory layout
```
prompts/           Prompt templates (the recipes)
data/              Vendored Level-3 metadata + test cases
src/openradix_agents/   The agents and support code
outputs/           Where results land (per company)
```

## Setup
See `PREWORK.md`.
