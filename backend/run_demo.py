from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from agents import build_research_plan
from evidence import build_evidence_bundle, hash_dict, hash_json_file, hash_text_file
from reports import build_risk_scoring_result, generate_final_report


BASE_DIR = Path(__file__).resolve().parent
EXAMPLES_DIR = BASE_DIR / "examples"
OUTPUTS_DIR = BASE_DIR / "outputs"


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path: Path, data: Dict[str, Any]) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _record_step(steps: List[Dict[str, str]], step: str, message: str, status: str = "success") -> None:
    steps.append({"step": step, "status": status, "message": message})


def main() -> None:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    run_steps: List[Dict[str, str]] = []
    generated_files = [
        "backend/outputs/research_plan.json",
        "backend/outputs/risk_scoring_result.json",
        "backend/outputs/final_report.md",
        "backend/outputs/evidence_bundle.json",
        "backend/outputs/proof_payload.json",
    ]

    task_input = load_json(EXAMPLES_DIR / "task_input.json")
    project_data = load_json(EXAMPLES_DIR / "project_data.json")
    _record_step(run_steps, "load_input", "Loaded task_input.json and project_data.json")

    research_plan = build_research_plan(task_input, project_data)
    research_plan_path = OUTPUTS_DIR / "research_plan.json"
    write_json(research_plan_path, research_plan)
    _record_step(run_steps, "planner", "Generated research_plan.json")
    print("research_plan generated")

    risk_scoring_result = build_risk_scoring_result(task_input, project_data)
    risk_scoring_path = OUTPUTS_DIR / "risk_scoring_result.json"
    write_json(risk_scoring_path, risk_scoring_result)
    _record_step(run_steps, "risk_scoring", "Generated risk_scoring_result.json")
    print("risk_scoring_result generated")

    final_report = generate_final_report(task_input, project_data, research_plan, risk_scoring_result)
    final_report_path = OUTPUTS_DIR / "final_report.md"
    write_text(final_report_path, final_report)
    _record_step(run_steps, "report_generation", "Generated final_report.md")
    print("final_report generated")

    evidence_bundle = build_evidence_bundle(
        task_input=task_input,
        project_data=project_data,
        research_plan=research_plan,
        risk_scoring_result=risk_scoring_result,
        report_text=final_report,
    )
    evidence_bundle_path = OUTPUTS_DIR / "evidence_bundle.json"
    write_json(evidence_bundle_path, evidence_bundle)
    _record_step(run_steps, "evidence_packaging", "Generated evidence_bundle.json")
    print("evidence_bundle generated")

    payment_amount_hash = hash_dict(evidence_bundle["payment_log"])
    report_hash = hash_text_file(str(final_report_path))
    evidence_bundle_hash = hash_json_file(str(evidence_bundle_path))

    proof_payload = {
        "taskId": task_input.get("task_id", "unknown_task"),
        "agentWallet": evidence_bundle["payment_log"].get("agent_wallet", "0xAgentWalletPlaceholder"),
        "reportHash": report_hash,
        "evidenceBundleHash": evidence_bundle_hash,
        "paymentAmountHash": payment_amount_hash,
        "riskScore": risk_scoring_result.get("rating", "unknown"),
        "researchTarget": task_input.get("research_target", project_data.get("project_name", "unknown")),
        "chain": "Sepolia",
        "proofStatus": "ready_for_onchain_submission",
    }
    proof_payload_path = OUTPUTS_DIR / "proof_payload.json"
    write_json(proof_payload_path, proof_payload)
    _record_step(run_steps, "proof_payload", "Generated proof_payload.json")
    print("proof_payload generated")

    run_log = {
        "task_id": task_input.get("task_id", "unknown_task"),
        "status": "success",
        "steps": run_steps,
        "generated_files": generated_files,
    }
    run_log_path = OUTPUTS_DIR / "run_log.json"
    write_json(run_log_path, run_log)
    print("run_log generated")

    print(f"reportHash: {report_hash}")
    print(f"evidenceBundleHash: {evidence_bundle_hash}")
    print(f"paymentAmountHash: {payment_amount_hash}")
    print(f"final rating: {risk_scoring_result.get('rating', 'unknown')}")


if __name__ == "__main__":
    main()
