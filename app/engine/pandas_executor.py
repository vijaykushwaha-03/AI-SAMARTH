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
    frames: List[Dict[str, Any]] = []
    citations: List[Dict[str, Any]] = []

    with sqlite3.connect(DB_PATH) as conn:
        for step in plan.steps:
            df = pd.read_sql_query(step.sql, conn)
            frames.append({"name": step.name, "data": df.head(500).to_dict(orient="records")})
            # Placeholder: in future, collect source rows per step
            for sid in step.citations:
                citations.append({"source_id": sid})

    return ExecutionResult(frames=frames, citations=citations)
