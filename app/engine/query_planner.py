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
    """Create query plan from intent with comprehensive error handling."""
    try:
        level = intent.get("location", {}).get("level", "state")
        metrics = intent.get("metrics", [])
        ops = intent.get("ops", [])
        crops = intent.get("crops", [])
        time = intent.get("time", {})

        steps: List[PlanStep] = []

        # Validate metrics
        if not metrics:
            print("Warning: No metrics specified, using default")
            metrics = ["production"]

        # Build rainfall query if requested
        if "rainfall" in metrics:
            try:
                sql = "SELECT year, month, admin_id, rainfall_mm FROM rainfall"
                steps.append(PlanStep("rainfall_base", sql, []))
            except Exception as e:
                print(f"Error building rainfall query: {e}")

        # Build crop production query if requested
        if "production" in metrics or "yield" in metrics:
            try:
                where = ""
                if crops:
                    # Sanitize crop names to prevent SQL injection
                    safe_crops = [crop.replace("'", "''") for crop in crops if crop.strip()]
                    if safe_crops:
                        crop_list = ",".join([f"'{c}'" for c in safe_crops])
                        where = f" WHERE crop IN ({crop_list})"
                
                sql = f"SELECT year, admin_id, crop, production_tonnes, yield_kg_per_ha FROM crop_production{where}"
                steps.append(PlanStep("crop_base", sql, []))
            except Exception as e:
                print(f"Error building crop query: {e}")

        # Fallback if no steps created
        if not steps:
            print("Warning: No valid queries created, using fallback")
            sql = "SELECT year, admin_id, crop, production_tonnes FROM crop_production LIMIT 10"
            steps.append(PlanStep("fallback", sql, []))

        return QueryPlan(steps)
    
    except Exception as e:
        print(f"Error in plan_from_intent: {e}")
        # Return minimal safe plan
        sql = "SELECT year, admin_id, crop, production_tonnes FROM crop_production LIMIT 10"
        return QueryPlan([PlanStep("error_fallback", sql, [])])
