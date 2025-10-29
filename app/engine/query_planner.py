from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class PlanStep:
    name: str
    sql: str
    citations: List[int]


@dataclass
class QueryPlan:
    steps: List[PlanStep]


def plan_from_intent(intent: Dict) -> QueryPlan:
    level = intent["location"]["level"]
    metrics = intent.get("metrics", [])
    ops = intent.get("ops", [])
    crops = intent.get("crops", [])
    time = intent.get("time", {})

    steps: List[PlanStep] = []

    if "rainfall" in metrics:
        sql = "SELECT year, month, admin_id, rainfall_mm FROM rainfall"
        steps.append(PlanStep("rainfall_base", sql, []))

    if "production" in metrics or "yield" in metrics:
        where = ""
        if crops:
            crop_list = ",".join([f"'{c}'" for c in crops])
            where = f" WHERE crop IN ({crop_list})"
        sql = f"SELECT year, admin_id, crop, production_tonnes, yield_kg_per_ha FROM crop_production{where}"
        steps.append(PlanStep("crop_base", sql, []))

    return QueryPlan(steps)
