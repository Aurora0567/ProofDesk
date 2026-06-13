from __future__ import annotations

from typing import Any, Dict, List, Tuple


WEIGHTS: List[Tuple[str, float]] = [
    ("protocol_fundamentals", 0.20),
    ("onchain_activity", 0.20),
    ("smart_contract_and_technical_risk", 0.20),
    ("token_and_liquidity_risk", 0.15),
    ("governance_risk", 0.15),
    ("transparency_and_evidence_quality", 0.10),
]


def _safe_get(mapping: Dict[str, Any], key: str, default: Any) -> Any:
    value = mapping.get(key, default)
    return default if value in (None, "") else value


def parse_score_suggestion(raw_score: Any) -> float:
    if isinstance(raw_score, (int, float)):
        return float(raw_score)

    if isinstance(raw_score, str):
        candidate = raw_score.strip()
        if "/" in candidate:
            candidate = candidate.split("/", 1)[0].strip()
        try:
            return float(candidate)
        except ValueError:
            return 0.0

    return 0.0


def determine_rating(total_weighted_score: float) -> str:
    if total_weighted_score >= 4.2:
        return "A"
    if total_weighted_score >= 3.5:
        return "B"
    if total_weighted_score >= 2.8:
        return "C"
    return "D"


def rating_explanation(rating: str) -> str:
    explanations = {
        "A": "The project shows strong fundamentals and strong risk control quality for priority tracking.",
        "B": "The project is suitable for a strategic watchlist with continued monitoring before deeper treasury action.",
        "C": "The project should remain watch-only until more evidence or stronger risk controls are confirmed.",
        "D": "The project is not recommended for treasury exposure under the current evidence set.",
    }
    return explanations.get(rating, "Rating explanation unavailable.")


def build_risk_scoring_result(task_input: Dict[str, Any], project_data: Dict[str, Any]) -> Dict[str, Any]:
    scoring_inputs = _safe_get(project_data, "suggested_risk_scoring_inputs", {})
    dimensions: List[Dict[str, Any]] = []
    total_weighted_score = 0.0

    for dimension_name, weight in WEIGHTS:
        dimension_input = scoring_inputs.get(dimension_name, {}) if isinstance(scoring_inputs, dict) else {}
        score = parse_score_suggestion(dimension_input.get("score_suggestion"))
        reason = _safe_get(dimension_input, "reason", "No reason provided.")
        weighted_score = round(score * weight, 4)
        total_weighted_score += weighted_score
        dimensions.append(
            {
                "dimension": dimension_name,
                "weight": weight,
                "score": score if not score.is_integer() else int(score),
                "weighted_score": weighted_score,
                "reason": reason,
            }
        )

    total_weighted_score = round(total_weighted_score, 4)
    rating = determine_rating(total_weighted_score)

    return {
        "task_id": _safe_get(task_input, "task_id", "unknown_task"),
        "research_target": _safe_get(task_input, "research_target", _safe_get(project_data, "project_name", "unknown")),
        "scoring_scale": "1-5, higher means stronger fundamentals or better risk control",
        "dimensions": dimensions,
        "total_weighted_score": total_weighted_score,
        "rating": rating,
        "rating_explanation": rating_explanation(rating),
    }
