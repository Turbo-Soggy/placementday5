# Level 5 — LangGraph Orchestration

Transforms Level 4's straight-line agents into a self-healing state machine.
This level adds three independent validation gates:
1.  **Shape (Pydantic)**: Ensures data matches expected schemas (163 fields, correct Bloom codes).
2.  **Rules (Level 3)**: Embeds the Level 3 quality rules as an execution gate.
3.  **Database (PostgreSQL)**: Validates referential integrity against the Level 2 database triggers.

When a gate fails, the pipeline uses LangGraph's conditional edges to surgically retry only the failed component (e.g., re-running a bad provider, or asking the consolidation agent to fix a specific data-quality error).
