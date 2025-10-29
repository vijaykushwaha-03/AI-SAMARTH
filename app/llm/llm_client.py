from __future__ import annotations

import json
from typing import Any, Dict

import google.generativeai as genai
from pydantic import BaseModel, ValidationError

from app.config import GEMINI_API_KEY, GEMINI_MODEL


class IntentModel(BaseModel):
    time: Dict[str, Any]
    location: Dict[str, Any]
    metrics: list
    crops: list | None = None
    ops: list
    confidence: float | None = None


def _ensure_model() -> None:
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY not set")
    genai.configure(api_key=GEMINI_API_KEY)


def parse_intent(user_prompt: str) -> Dict[str, Any]:
    """Parse user prompt into structured intent with comprehensive error handling."""
    try:
        _ensure_model()
        system = (
            "Convert agricultural data questions into strict JSON intent with keys: "
            "time, location, metrics, crops, ops, confidence. "
            "No prose, only JSON."
        )
        model = genai.GenerativeModel(GEMINI_MODEL)
        resp = model.generate_content(f"{system}\n\nQuestion:\n{user_prompt}")
        text = (resp.text or "").strip().strip("` ")
        obj = json.loads(text)
        IntentModel.model_validate(obj)
        return obj
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        return _get_fallback_intent()
    except ValidationError as e:
        print(f"Validation error: {e}")
        return _get_fallback_intent()
    except Exception as e:
        print(f"Unexpected error in parse_intent: {e}")
        return _get_fallback_intent()


def _get_fallback_intent() -> Dict[str, Any]:
    """Return a safe fallback intent when parsing fails."""
    return {
        "time": {"grain": "year"},
        "location": {"level": "state", "names": []},
        "metrics": ["production"],
        "ops": ["trend"],
        "confidence": 0.0,
    }


def synthesize_answer(frames: list[dict], citations: list[dict], question: str) -> str:
    """Synthesize answer with comprehensive error handling."""
    try:
        _ensure_model()
        model = genai.GenerativeModel(GEMINI_MODEL)
        prompt = (
            "Summarize key findings succinctly. Include inline citations like "
            "[dataset_id/resource_id] when available."
        )
        parts = (
            f"{prompt}\n\nQuestion:\n{question}\n\n"
            f"Frames (JSON):\n{json.dumps(frames)}\n\n"
            f"Citations (JSON):\n{json.dumps(citations)}\n"
        )
        resp = model.generate_content(parts)
        return (resp.text or "").strip()
    except Exception as e:
        print(f"Error in synthesize_answer: {e}")
        return _get_fallback_answer(frames, citations)


def _get_fallback_answer(frames: list[dict], citations: list[dict]) -> str:
    """Generate a basic summary when LLM fails."""
    if not frames:
        return "No data available for this query. Please try a different question."
    
    summary = "Data Summary:\n"
    for i, frame in enumerate(frames, 1):
        data = frame.get("data", [])
        if data:
            summary += f"\n{i}. {frame.get('name', 'Data')}: {len(data)} records\n"
    
    if citations:
        summary += f"\nCitations: {len(citations)} sources referenced"
    
    return summary
