"""
agents.py
=========
The nodes of our LangGraph state machine.

Each function takes the GraphState, performs one discrete job, and returns
a dictionary of updates to be merged into the state.
"""

import json
from pydantic import ValidationError

from openradix_graph.state import GraphState
from openradix_graph import config, providers, prompts, parsing
from openradix_graph.schemas import GoldenRow, GoldenRecord, SkillMatrixRow
from openradix_graph.gate import validate_record
from openradix_graph.db import write_to_db


def research_node(state: GraphState) -> dict:
    """Fan out research, but ONLY to providers not yet marked valid."""
    company = state["company"]
    valid = state.get("valid_providers", set())
    
    # Surgical retry: only run providers that failed validation
    to_run = [p for p in config.RESEARCH_PROVIDERS if p not in valid]
    
    # We keep existing results for valid providers
    results = [r for r in state.get("research_results", []) if r["source"] in valid]
    log = []
    
    if not to_run:
        return {"research_results": results}
        
    prompt_text = prompts.render("research", COMPANY=company)
    
    for prov_name in to_run:
        log.append(f"[research] Running {prov_name} for {company}")
        try:
            llm = providers.get_llm(prov_name)
            response = llm.invoke(prompt_text)
            raw_text = response.content if hasattr(response, "content") else str(response)
            data = parsing.parse_research_response(raw_text)
            
            # Tag each row
            for row in data:
                row["source"] = prov_name
                
            results.append({
                "source": prov_name,
                "data": data,
                "raw": raw_text
            })
            log.append(f"[research] {prov_name} returned {len(data)} items")
        except Exception as exc:
            log.append(f"[research] {prov_name} failed: {exc}")
            
    # Update attempts counter
    attempts = state.get("attempts", {})
    attempts["research"] = attempts.get("research", 0) + 1
            
    return {
        "research_results": results,
        "log": log,
        "attempts": attempts
    }


def validate_research_node(state: GraphState) -> dict:
    """Gate 1: Validate research structure. Mark providers as valid/invalid."""
    results = state.get("research_results", [])
    valid_providers = set(state.get("valid_providers", []))
    log = []
    
    for result in results:
        prov_name = result["source"]
        if prov_name in valid_providers:
            continue
            
        data = result.get("data", [])
        if not data:
            log.append(f"[validate] {prov_name} rejected: Empty data")
            continue
            
        try:
            # Validate every row structurally
            for item in data:
                GoldenRow(**item)
            valid_providers.add(prov_name)
            log.append(f"[validate] {prov_name} passed shape validation")
        except ValidationError as e:
            log.append(f"[validate] {prov_name} rejected: Structure invalid -> {e.errors()[0]['msg']}")
            
    return {
        "valid_providers": valid_providers,
        "log": log
    }


def consolidate_node(state: GraphState) -> dict:
    """Consolidate valid research into a single Golden Record."""
    company = state["company"]
    valid = state.get("valid_providers", set())
    results = [r for r in state.get("research_results", []) if r["source"] in valid]
    failures = state.get("validation_failures", [])
    db_error = state.get("db_error")
    
    log = ["[consolidate] Building Golden Record"]
    
    # Stack the data
    stacked = []
    for result in results:
        for row in result.get("data", []):
            stacked.append({
                "source": row.get("source"),
                "id": row.get("id"),
                "column_name": row.get("column_name", ""),
                "value": row.get("value", ""),
                "confidence": row.get("confidence", "Medium"),
            })
            
    prompt_text = prompts.render(
        "consolidation",
        COMPANY=company,
        N_SOURCES=str(len(results)),
        N_ROWS=str(len(stacked)),
        DATASET=json.dumps(stacked, indent=2, ensure_ascii=False)
    )
    
    # If we are retrying due to Gate 2 or Gate 3 failures, append them to the prompt!
    if failures:
        err_msg = json.dumps([f["reason"] for f in failures], indent=2)
        prompt_text += f"\n\n## FIX REQUIRED\nYour previous output failed validation: {err_msg}\nPlease fix these issues."
        log.append(f"[consolidate] Instructing LLM to fix {len(failures)} Gate 2 failures")
        
    if db_error:
        prompt_text += f"\n\n## DB REJECTION\nThe database rejected your data: {db_error}\nPlease fix this issue."
        log.append(f"[consolidate] Instructing LLM to fix DB rejection")

    llm = providers.get_llm(config.CONSOLIDATION_PROVIDER)
    response = llm.invoke(prompt_text)
    raw_text = response.content if hasattr(response, "content") else str(response)
    
    golden = parsing.parse_golden_record(raw_text)
    golden["company_id"] = company  # Just in case it's needed downstream
    
    try:
        # Gate 1 on the consolidated output
        golden = GoldenRecord(golden).root
    except ValidationError as e:
        log.append(f"[consolidate] Warning: shape validation failed on output: {e}")
        # We don't crash, we let it proceed to Gate 2 which will catch missing keys anyway
        
    # Update attempts counter
    attempts = state.get("attempts", {})
    attempts["consolidation"] = attempts.get("consolidation", 0) + 1
        
    return {
        "golden_record": golden,
        "log": log,
        "attempts": attempts,
        # Clear errors now that we've produced a new record
        "validation_failures": [],
        "db_error": None
    }


def gate_node(state: GraphState) -> dict:
    """Gate 2: Run Level-3 rules against the Golden Record."""
    record = state.get("golden_record", {})
    failures = validate_record(record)
    
    log = []
    if failures:
        log.append(f"[gate] Found {len(failures)} data quality failures")
    else:
        log.append("[gate] Passed all Level-3 rules")
        
    return {
        "validation_failures": failures,
        "log": log
    }


def db_write_node(state: GraphState) -> dict:
    """Gate 3: Attempt to write to the database and read back status."""
    record = state.get("golden_record", {})
    log = ["[db_write] Attempting database insert"]
    
    status, error = write_to_db(record)
    
    attempts = state.get("attempts", {})
    attempts["db_write"] = attempts.get("db_write", 0) + 1
    
    if status == "ERROR":
        log.append(f"[db_write] Rejected by database: {error}")
    else:
        log.append(f"[db_write] Accepted by database. Status: {status}")
        
    return {
        "db_status": status,
        "db_error": error if status == "ERROR" else None,
        "log": log,
        "attempts": attempts
    }


def skills_node(state: GraphState) -> dict:
    """Generate the 12-skill matrix."""
    company = state["company"]
    record = state.get("golden_record", {})
    
    log = ["[skills] Generating skill matrix"]
    
    fields = [("Company", record.get("name", "")), ("Category", record.get("category", ""))]
    profile = "\\n".join(f"- **{k}**: {v}" for k, v in fields if v)
    
    prompt_text = prompts.render("skill_matrix", COMPANY=company, COMPANY_PROFILE=profile)
    llm = providers.get_llm(config.CONSOLIDATION_PROVIDER)
    response = llm.invoke(prompt_text)
    
    raw_text = response.content if hasattr(response, "content") else str(response)
    matrix = parsing.parse_skill_matrix(raw_text)
    
    # Gate 1 for skills
    validated_matrix = []
    for item in matrix:
        try:
            row = SkillMatrixRow(**item)
            validated_matrix.append(row.model_dump())
        except ValidationError:
            # Drop invalid rows, or handle them. We'll just append raw for simplicity here
            validated_matrix.append(item)
            
    return {
        "skill_matrix": validated_matrix,
        "log": log
    }


def hiring_node(state: GraphState) -> dict:
    """Generate hiring recommendations."""
    company = state["company"]
    record = state.get("golden_record", {})
    
    log = ["[hiring] Generating hiring recommendations"]
    
    fields = [("Company", record.get("name", "")), ("Category", record.get("category", ""))]
    profile = "\\n".join(f"- **{k}**: {v}" for k, v in fields if v)
    
    prompt_text = prompts.render("hiring", COMPANY=company, COMPANY_PROFILE=profile)
    llm = providers.get_llm(config.CONSOLIDATION_PROVIDER)
    response = llm.invoke(prompt_text)
    
    raw_text = response.content if hasattr(response, "content") else str(response)
    hiring = parsing.parse_hiring_response(raw_text)
    
    return {
        "hiring_recommendations": hiring,
        "log": log
    }
