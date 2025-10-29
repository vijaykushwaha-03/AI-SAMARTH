from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Tuple

from rapidfuzz import fuzz, process


@dataclass
class MatchResult:
    raw_name: str
    canonical: str
    score: float


def build_matcher(canonical_names: Iterable[str]):
    names = list(canonical_names)
    def match_one(raw: str) -> MatchResult:
        best = process.extractOne(raw, names, scorer=fuzz.WRatio)
        if best is None:
            return MatchResult(raw, "", 0.0)
        return MatchResult(raw, best[0], float(best[1]) / 100.0)
    return match_one
