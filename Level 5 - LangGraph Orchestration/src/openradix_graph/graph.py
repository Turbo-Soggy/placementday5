"""
graph.py
========
The LangGraph orchestrator.

Here we wire the nodes together and define the conditional edges (the loops)
that provide our surgical retry capabilities.
"""

from langgraph.graph import StateGraph, END

from openradix_graph import config
from openradix_graph.state import GraphState
from openradix_graph.agents import (
    research_node,
    validate_research_node,
    consolidate_node,
    gate_node,
    db_write_node,
    skills_node,
    hiring_node
)

MAX_RETRIES = 2


def should_retry_research(state: GraphState) -> str:
    """Conditional edge after validate_research."""
    valid_count = len(state.get("valid_providers", []))
    total_expected = len(config.RESEARCH_PROVIDERS)
    attempts = state.get("attempts", {}).get("research", 0)
    
    if valid_count < total_expected and attempts < MAX_RETRIES:
        # We have invalid/missing providers and haven't hit the retry limit
        return "research"
    
    if valid_count > 0:
        # We have at least one valid provider, move forward
        return "consolidate"
        
    # We completely failed to get any valid research
    state.get("log", []).append("[graph] FATAL: No valid research acquired.")
    return "end"


def should_retry_gate(state: GraphState) -> str:
    """Conditional edge after gate_node (Rules)."""
    failures = state.get("validation_failures", [])
    attempts = state.get("attempts", {}).get("consolidation", 0)
    
    if failures and attempts < MAX_RETRIES:
        return "consolidate"
        
    # Proceed to DB even if there are failures, or if we have no failures
    return "db_write"


def should_retry_db(state: GraphState) -> str:
    """Conditional edge after db_write_node."""
    status = state.get("db_status")
    attempts = state.get("attempts", {}).get("db_write", 0)
    
    if status == "ERROR" and attempts < MAX_RETRIES:
        return "consolidate"
        
    return "skills"


def build_graph():
    """Construct and compile the state graph."""
    workflow = StateGraph(GraphState)
    
    # Add nodes
    workflow.add_node("research", research_node)
    workflow.add_node("validate_research", validate_research_node)
    workflow.add_node("consolidate", consolidate_node)
    workflow.add_node("gate", gate_node)
    workflow.add_node("db_write", db_write_node)
    workflow.add_node("skills", skills_node)
    workflow.add_node("hiring", hiring_node)
    
    # Build edges
    workflow.set_entry_point("research")
    workflow.add_edge("research", "validate_research")
    
    workflow.add_conditional_edges(
        "validate_research",
        should_retry_research,
        {
            "research": "research",
            "consolidate": "consolidate",
            "end": END
        }
    )
    
    workflow.add_edge("consolidate", "gate")
    
    workflow.add_conditional_edges(
        "gate",
        should_retry_gate,
        {
            "consolidate": "consolidate",
            "db_write": "db_write"
        }
    )
    
    workflow.add_conditional_edges(
        "db_write",
        should_retry_db,
        {
            "consolidate": "consolidate",
            "skills": "skills"
        }
    )
    
    workflow.add_edge("skills", "hiring")
    workflow.add_edge("hiring", END)
    
    return workflow.compile()
