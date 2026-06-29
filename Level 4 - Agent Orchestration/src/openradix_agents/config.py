"""
config.py
=========
Loads environment variables from ``.env`` and exposes every knob the pipeline
needs: API keys, model identifiers, and provider lists.

All values fall back to sensible defaults so the testing agent (which needs no
key) always works.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# --------------------------------------------------------------------------- #
# Locate .env relative to the project root (two levels up from this file)
# --------------------------------------------------------------------------- #
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
PROMPTS_DIR = PROJECT_ROOT / "prompts"

load_dotenv(PROJECT_ROOT / ".env")

# --------------------------------------------------------------------------- #
# API keys
# --------------------------------------------------------------------------- #
OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")

# --------------------------------------------------------------------------- #
# Model IDs (override via .env)
# --------------------------------------------------------------------------- #
OPENROUTER_MODEL: str = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-4-maverick")
OPENROUTER_ALT_MODEL: str = os.getenv("OPENROUTER_ALT_MODEL", "meta-llama/llama-4-scout")
GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

# --------------------------------------------------------------------------- #
# Provider lists
# --------------------------------------------------------------------------- #
_default_research = "openrouter,groq,gemini"
RESEARCH_PROVIDERS: list[str] = [
    p.strip()
    for p in os.getenv("RESEARCH_PROVIDERS", _default_research).split(",")
    if p.strip()
]

CONSOLIDATION_PROVIDER: str = os.getenv("CONSOLIDATION_PROVIDER", "gemini")
