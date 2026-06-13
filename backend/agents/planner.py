from __future__ import annotations

from typing import Any, Dict, List


def _safe_get(mapping: Dict[str, Any], key: str, default: Any) -> Any:
    value = mapping.get(key, default)
    return default if value in (None, "") else value


def _build_steps() -> List[Dict[str, Any]]:
    return [
        {
            "step": 1,
            "name": "Protocol Overview",
            "goal": "Summarize the target protocol, category, users, and high-level value proposition.",
            "input_fields": ["project_name", "category", "short_description", "target_users"],
            "expected_output": "A concise protocol overview with the target's positioning and intended treasury relevance.",
        },
        {
            "step": 2,
            "name": "Public Evidence Collection",
            "goal": "Collect verifiable public sources, contract references, and time-sensitive metrics.",
            "input_fields": ["onchain_and_public_evidence", "evidence_summary"],
            "expected_output": "A structured evidence inventory with sources, metrics, and reusable facts.",
        },
        {
            "step": 3,
            "name": "Risk Dimension Analysis",
            "goal": "Review protocol, technical, token, governance, market, regulatory, and transparency risks.",
            "input_fields": ["risk_points", "protocol_mechanism", "demo_notes"],
            "expected_output": "A risk-dimension narrative grounded in the provided risk points and evidence.",
        },
        {
            "step": 4,
            "name": "Risk Scoring",
            "goal": "Convert structured scoring inputs into weighted dimensions and a final letter rating.",
            "input_fields": ["suggested_risk_scoring_inputs"],
            "expected_output": "A deterministic weighted scorecard with rating explanation.",
        },
        {
            "step": 5,
            "name": "Report Generation",
            "goal": "Assemble an English due-diligence report using only the approved local inputs and computed score.",
            "input_fields": ["task_input", "project_data", "research_plan", "risk_scoring_result"],
            "expected_output": "A final markdown report suitable for demo review and local hashing.",
        },
        {
            "step": 6,
            "name": "Self Review and Evidence Packaging",
            "goal": "Check report completeness, package tool outputs, and prepare local proof payload fields.",
            "input_fields": ["final_report", "risk_scoring_result", "evidence_summary", "risk_points"],
            "expected_output": "A self-review checklist, evidence bundle, and proof payload ready for later onchain submission.",
        },
    ]


def build_research_plan(task_input: Dict[str, Any], project_data: Dict[str, Any]) -> Dict[str, Any]:
    project_name = _safe_get(project_data, "project_name", _safe_get(task_input, "research_target", "unknown"))
    objective = _safe_get(
        task_input,
        "research_goal",
        f"Evaluate whether {project_name} is suitable for DAO treasury exposure or strategic watchlist treatment.",
    )

    return {
        "task_id": _safe_get(task_input, "task_id", "unknown_task"),
        "research_target": _safe_get(task_input, "research_target", project_name),
        "client_type": _safe_get(task_input, "client_type", "unknown"),
        "objective": objective,
        "plan": _build_steps(),
        "long_horizon_features": [
            "task decomposition",
            "multi-step execution",
            "risk scoring",
            "self-review",
            "evidence bundle generation",
            "hash-verifiable delivery",
        ],
    }
