from __future__ import annotations

from typing import Any, Dict, List


REQUIRED_REPORT_HEADINGS = [
    "## 1. Executive Summary",
    "## 6. Risk Scoring",
    "## 7. Key Risk Points",
    "## 8. Evidence Summary",
    "## 10. Payment and Proof Placeholder",
    "## 11. Final Recommendation",
]


def _safe_get(mapping: Dict[str, Any], key: str, default: Any) -> Any:
    value = mapping.get(key, default)
    return default if value in (None, "") else value


def build_self_review(report_text: str, project_data: Dict[str, Any]) -> Dict[str, Any]:
    risk_points = _safe_get(project_data, "risk_points", [])
    evidence_summary = _safe_get(project_data, "evidence_summary", [])

    checks: List[Dict[str, Any]] = [
        {
            "item": "report_contains_executive_summary",
            "passed": "## 1. Executive Summary" in report_text,
        },
        {
            "item": "report_contains_risk_scoring",
            "passed": "## 6. Risk Scoring" in report_text,
        },
        {
            "item": "report_contains_key_risk_points",
            "passed": "## 7. Key Risk Points" in report_text,
        },
        {
            "item": "report_contains_evidence_summary",
            "passed": "## 8. Evidence Summary" in report_text,
        },
        {
            "item": "report_contains_payment_and_proof_placeholder",
            "passed": "## 10. Payment and Proof Placeholder" in report_text,
        },
        {
            "item": "report_contains_final_recommendation",
            "passed": "## 11. Final Recommendation" in report_text,
        },
        {
            "item": "risk_points_count_at_least_6",
            "passed": len(risk_points) >= 6,
        },
        {
            "item": "evidence_summary_count_at_least_8",
            "passed": len(evidence_summary) >= 8,
        },
    ]

    missing_items = [check["item"] for check in checks if not check["passed"]]
    revision_required = bool(missing_items)
    final_check = (
        "All required demo report sections and minimum evidence thresholds are present."
        if not revision_required
        else "Some required demo checks failed; review missing_items before presenting the artifact."
    )

    return {
        "checks": checks,
        "missing_items": missing_items,
        "revision_required": revision_required,
        "final_check": final_check,
    }


def build_evidence_bundle(
    task_input: Dict[str, Any],
    project_data: Dict[str, Any],
    research_plan: Dict[str, Any],
    risk_scoring_result: Dict[str, Any],
    report_text: str,
) -> Dict[str, Any]:
    payment_log = {
        "status": "placeholder",
        "agent_wallet": "0xAgentWalletPlaceholder",
        "receiver": "0xDataProviderPlaceholder",
        "amount": "0.5",
        "token": "testUSDC",
        "chain": "Sepolia",
        "tx_hash": "pending_caw_integration",
    }

    evidence = _safe_get(project_data, "onchain_and_public_evidence", {})
    self_review = build_self_review(report_text, project_data)

    return {
        "task_id": _safe_get(task_input, "task_id", "unknown_task"),
        "user_task": task_input,
        "agent_plan": research_plan,
        "tool_calls": [
            {
                "tool": "local_project_data_reader",
                "status": "success",
                "output_summary": "Loaded structured Aave project data.",
            },
            {
                "tool": "local_planner",
                "status": "success",
                "output_summary": "Generated six-step research plan.",
            },
            {
                "tool": "risk_scoring_module",
                "status": "success",
                "output_summary": "Generated weighted risk score and rating.",
            },
            {
                "tool": "report_generator",
                "status": "success",
                "output_summary": "Generated final due-diligence report.",
            },
        ],
        "payment_log": payment_log,
        "data_summary": {
            "project_name": _safe_get(project_data, "project_name", "unknown"),
            "source_count": len(evidence.get("data_sources", [])) if isinstance(evidence, dict) else 0,
            "key_metric_count": len(evidence.get("key_metrics", [])) if isinstance(evidence, dict) else 0,
            "risk_point_count": len(_safe_get(project_data, "risk_points", [])),
            "evidence_summary_count": len(_safe_get(project_data, "evidence_summary", [])),
        },
        "self_review": self_review,
        "final_output": {
            "report_file": "backend/outputs/final_report.md",
            "risk_rating": _safe_get(risk_scoring_result, "rating", "unknown"),
            "total_weighted_score": _safe_get(risk_scoring_result, "total_weighted_score", "unknown"),
        },
    }
