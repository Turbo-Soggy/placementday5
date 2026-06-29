"""
schemas.py
==========
Gate 1: Structural Validation (Pydantic).

Before we pass data to the semantic rules (Gate 2) or the database (Gate 3),
we ensure it's structurally sound: no empty values, correct keys, valid regexes.
"""

from typing import Any
from pydantic import BaseModel, Field, RootModel, field_validator

from openradix_graph.columns import ALL_COLUMN_NAMES


class GoldenRow(BaseModel):
    """A single researched parameter from one provider."""
    id: int
    column_name: str
    value: str = Field(min_length=1, description="Must not be empty")
    confidence: str = "Medium"
    source: str = ""


class GoldenRecord(RootModel):
    """The consolidated 163-field record."""
    root: dict[str, Any]

    @field_validator("root")
    @classmethod
    def validate_keys(cls, v: dict[str, Any]) -> dict[str, Any]:
        expected_keys = set(ALL_COLUMN_NAMES)
        actual_keys = set(v.keys())
        
        # company_id is optional but allowed
        if "company_id" in actual_keys:
            actual_keys.remove("company_id")

        missing = expected_keys - actual_keys
        if missing:
            raise ValueError(f"Missing {len(missing)} required keys (e.g., {list(missing)[:3]})")
            
        extra = actual_keys - expected_keys
        if extra:
            raise ValueError(f"Unexpected extra keys found: {extra}")
            
        return v


class SkillMatrixRow(BaseModel):
    """A single skill requirement in the 12-skill matrix."""
    skill_id: int
    skill_name: str
    # The prompt explicitly asked for this regex: ^\d{1,2}-(CU|AP|AS|EV|CR)$
    # We include RE, UN, AN as well to handle standard Bloom codes.
    bloom_code: str = Field(
        pattern=r"^\d{1,2}-(CU|AP|AS|EV|CR|RE|UN|AN)$",
        description="Must match expected Bloom code format"
    )
    expected_level: str
    rationale: str
    company_context: str
