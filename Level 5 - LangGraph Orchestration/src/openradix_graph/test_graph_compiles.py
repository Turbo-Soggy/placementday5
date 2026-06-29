"""
test_graph_compiles.py
======================
Unit test to verify the LangGraph compiles and has the correct shape.
"""

from openradix_graph.graph import build_graph

def test_graph_compiles_successfully():
    """The graph should compile without cycle or missing node errors."""
    app = build_graph()
    assert app is not None
    
    # Check that all our expected nodes are present
    nodes = app.get_graph().nodes
    expected_nodes = [
        "research", 
        "validate_research", 
        "consolidate", 
        "gate", 
        "db_write", 
        "skills", 
        "hiring"
    ]
    for n in expected_nodes:
        assert n in nodes, f"Missing node {n} in graph"
