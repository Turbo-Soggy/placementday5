"""
db.py
=====
Gate 3: The Database (Referential Integrity).

The strictest gate isn't Python code -- it's the Postgres database.
When we insert a record into ``staging_company``, the Level 2 triggers fire
synchronously, validating foreign keys (like checking if the city exists in
the master table).

We insert the row, and immediately read back ``processing_status`` and 
``error_message``. If the database rejected it, we return the error to the graph
so it can surgically retry.
"""

import json
import os
from typing import Tuple

import psycopg2
from psycopg2.extras import Json


def write_to_db(record: dict) -> Tuple[str, str | None]:
    """Insert into staging_company and read back the trigger status.
    
    Parameters
    ----------
    record : dict
        The 163-field Golden Record.
        
    Returns
    -------
    Tuple[str, str | None]
        (processing_status, error_message)
    """
    db_url = os.getenv("SUPABASE_DB_URL")
    if not db_url:
        return "ERROR", "SUPABASE_DB_URL is not set in environment."
        
    company_name = record.get("name", "Unknown")
    
    try:
        conn = psycopg2.connect(db_url)
        # Use an autocommit transaction if needed, but standard commit/rollback is fine
    except psycopg2.Error as e:
        return "ERROR", f"Database connection failed: {e}"
        
    try:
        with conn.cursor() as cur:
            # We parameterize everything to prevent SQL injection.
            # The trigger will process the JSON, normalize it, and update 
            # processing_status and error_message in the same transaction.
            cur.execute(
                """
                INSERT INTO staging_company (company_name, company_json)
                VALUES (%s, %s)
                RETURNING processing_status, error_message;
                """,
                (company_name, Json(record))
            )
            result = cur.fetchone()
            
            if result:
                status, error = result
            else:
                status, error = "ERROR", "No return value from database insert."
            
            # If the database trigger flagged an error, rollback so we don't 
            # leave bad data or a failed staging row in place. 
            if status == "ERROR":
                conn.rollback()
            else:
                conn.commit()
                
            return status, error
            
    except Exception as e:
        conn.rollback()
        return "ERROR", f"Database exception: {e}"
    finally:
        conn.close()
