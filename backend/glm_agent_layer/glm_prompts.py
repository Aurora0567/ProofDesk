from __future__ import annotations

import json
from typing import Any, Dict


def _compact_json(data: Dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def build_planner_prompt(task_input: Dict[str, Any], project_data: Dict[str, Any], proof_payload: Dict[str, Any]) -> str:
    return f"""
You are GLM-5.1 acting as a long-horizon Web3 research planner for ProofDesk.

Return strictly valid JSON only.

Required keys:
- task_id
- research_target
- objective
- plan_steps
- expected_artifacts
- tool_usage_plan
- verification_plan
- caw_payment_awareness
- onchain_proof_awareness

Constraints:
- The output is only a demo planning artifact.
- Do not overwrite or mutate the on-chain-verified final report.
- Mention that Cobo Agentic Wallet and Sepolia proof already exist in the main demo line.
- Keep the plan realistic for a DAO due-diligence workflow.

Task input:
{_compact_json(task_input)}

Project data summary:
{_compact_json({
    "project_name": project_data.get("project_name"),
    "category": project_data.get("category"),
    "short_description": project_data.get("short_description"),
    "main_products": project_data.get("main_products", []),
    "risk_points_count": len(project_data.get("risk_points", [])),
    "evidence_summary_count": len(project_data.get("evidence_summary", [])),
})}

Current final proof payload:
{_compact_json(proof_payload)}
""".strip()


def build_self_review_prompt(
    final_report_excerpt: str,
    evidence_bundle: Dict[str, Any],
    proof_payload: Dict[str, Any],
) -> str:
    return f"""
You are GLM-5.1 acting as a self-review agent for ProofDesk.

Return strictly valid JSON only.

Required keys:
- report_completeness
- evidence_quality
- hash_verification_awareness
- payment_proof_awareness
- missing_items
- risks_for_demo
- recommendation

Constraints:
- Review the final artifacts, but do not propose overwriting the on-chain-verified report.
- Acknowledge that the proof demo uses reportHash, evidenceBundleHash, and paymentAmountHash.
- Focus on demo readiness and traceability.

Final report excerpt:
{final_report_excerpt}

Evidence bundle summary:
{_compact_json({
    "task_id": evidence_bundle.get("task_id"),
    "data_summary": evidence_bundle.get("data_summary", {}),
    "self_review": evidence_bundle.get("self_review", {}),
    "tool_calls": evidence_bundle.get("tool_calls", []),
})}

Final proof payload:
{_compact_json(proof_payload)}
""".strip()


def build_agent_trace_prompt(
    task_input: Dict[str, Any],
    evidence_bundle: Dict[str, Any],
    verify_result: Dict[str, Any],
) -> str:
    return f"""
You are GLM-5.1 acting as a trace generator for a long-horizon ProofDesk agent workflow.

Return strictly valid JSON only.

Required keys:
- task_understanding
- decomposition
- execution_steps
- self_correction_points
- final_delivery_artifacts
- why_this_is_long_horizon
- why_this_fits_zai_track

Constraints:
- This is a demo trace layer only.
- It must explicitly state that the final on-chain proof remains governed by demo/current artifacts.
- It should mention payment execution awareness and proof verification awareness.

Task input:
{_compact_json(task_input)}

Evidence bundle summary:
{_compact_json({
    "task_id": evidence_bundle.get("task_id"),
    "tool_calls": evidence_bundle.get("tool_calls", []),
    "final_output": evidence_bundle.get("final_output", {}),
    "self_review": evidence_bundle.get("self_review", {}),
})}

Verification result:
{_compact_json(verify_result)}
""".strip()
