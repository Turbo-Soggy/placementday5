"""
state.py
========
The central state of the LangGraph state machine.

Every node in our graph reads and writes to this one typed dictionary.
It replaces the implicit variables and manual passing of Level 4.
"""

import operator
from typing import Annotated, Any, Sequence, TypedDict


def add_messages(left: list, right: list) -> list:
    """Append messages to the log rather than overwriting them."""
    return left + right


class GraphState(TypedDict):
    """The single state threaded through the entire pipeline."""
    
    # Input
    company: str
    
    # Provider data (list of raw responses, populated by research_node)
    research_results: list[dict[str, Any]]
    
    # Which providers are currently deemed "valid" (ready for consolidation)
    valid_providers: set[str]
    
    # The consolidated single record (populated by consolidate_node)
    golden_record: dict[str, Any]
    
    # Gate 2 failures (used by consolidation agent for surgical retry)
    validation_failures: list[dict[str, Any]]
    
    # Downstream generation products
    skill_matrix: list[dict[str, Any]]
    hiring_recommendations: dict[str, Any]
    
    # Error tracking & Retries
    # "attempts" tracks how many times we've tried a node
    attempts: dict[str, int]
    
    # Execution log (uses Annotated with an adder so we append, not overwrite)
    log: Annotated[list[str], add_messages]
    
    # Database integration status
    db_status: str
    db_error: str | None
