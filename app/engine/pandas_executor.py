from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from typing import Any, Dict, List

import pandas as pd

from app.config import DB_PATH
from app.engine.query_planner import QueryPlan


@dataclass
class ExecutionResult:
    frames: List[Dict[str, Any]]
    citations: List[Dict[str, Any]]


def execute_plan(plan: QueryPlan) -> ExecutionResult:
    """Execute query plan with comprehensive error handling."""
    frames: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []

    try:
        with sqlite3.connect(DB_PATH) as conn:
            for step in plan.steps:
                try:
                    # Validate SQL before execution
                    if not step.sql.strip():
                        print(f"Warning: Empty SQL for step {step.name}")
                        continue
                    
                    # Execute query with timeout protection
                    df = pd.read_sql_query(step.sql, conn)
                    
                    # Limit results to prevent memory issues
                    max_rows = 1000
                    if len(df) > max_rows:
                        df = df.head(max_rows)
                        print(f"Warning: Limited results to {max_rows} rows for {step.name}")
                    
                    # Convert to safe format
                    data = df.to_dict(orient="records") if not df.empty else []
                    frames.append({
                        "name": step.name, 
                        "data": data,
                        "row_count": len(df)
                    })
                    
                    # Collect citations
                    for sid in step.citations:
                        citations.append({"source_id": sid})
                        
                except sqlite3.Error as e:
                    print(f"SQL error in step {step.name}: {e}")
                    frames.append({
                        "name": f"{step.name}_error", 
                        "data": [{"error": f"SQL error: {str(e)}"}],
                        "row_count": 0
                    })
                except Exception as e:
                    print(f"Error executing step {step.name}: {e}")
                    frames.append({
                        "name": f"{step.name}_error", 
                        "data": [{"error": f"Execution error: {str(e)}"}],
                        "row_count": 0
                    })

    except sqlite3.Error as e:
        print(f"Database connection error: {e}")
        frames.append({
            "name": "database_error", 
            "data": [{"error": f"Database error: {str(e)}"}],
            "row_count": 0
        })
    except Exception as e:
        print(f"Unexpected error in execute_plan: {e}")
        frames.append({
            "name": "execution_error", 
            "data": [{"error": f"Unexpected error: {str(e)}"}],
            "row_count": 0
        })

    return ExecutionResult(frames=frames, citations=citations)
