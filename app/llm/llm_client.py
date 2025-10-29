from __future__ import annotations

import json
from typing import Any, Dict

import google.generativeai as genai
from pydantic import BaseModel, ValidationError

from app.config import GEMINI_API_KEY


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
    _ensure_model()
    system = (
        "You convert agricultural data questions into strict JSON intent. "
        "Respond with ONLY a JSON object matching the schema with keys: time, location, metrics, crops, ops, confidence."
    )
    model = genai.GenerativeModel("gemini-1.5-pro")
    resp = model.generate_content([
        {"role": "system", "parts": [system]},
        {"role": "user", "parts": [user_prompt]},
    ])
    text = resp.text.strip().strip("` ")
    try:
        obj = json.loads(text)
        IntentModel.model_validate(obj)
        return obj
    except (json.JSONDecodeError, ValidationError):
        # Fallback: a minimal intent
        return {
            "time": {"grain": "year"},
            "location": {"level": "state", "names": []},
            "metrics": ["production"],
            "ops": ["trend"],
            "confidence": 0.0,
        }


def synthesize_answer(frames: list[dict], citations: list[dict], question: str) -> str:
    _ensure_model()
    model = genai.GenerativeModel("gemini-1.5-pro")
    prompt = (
        "You are a precise analyst. Summarize the key findings succinctly. "
        "Always include inline citations like [dataset_id/resource_id] if available."
    )
    parts = [
        {"role": "system", "parts": [prompt]},
        {"role": "user", "parts": [
            "Question:\n" + question + "\n\n",
            "Frames (JSON):\n" + json.dumps(frames) + "\n\n",
            "Citations (JSON):\n" + json.dumps(citations) + "\n",
        ]},
    ]
    resp = model.generate_content(parts)
    return resp.text.strip()
