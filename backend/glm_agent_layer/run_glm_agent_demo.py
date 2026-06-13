from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


ROOT = Path(__file__).resolve().parents[2]
CURRENT_DEMO_DIR = ROOT / "demo" / "current"
GLM_DEMO_DIR = ROOT / "demo" / "glm_agent_demo"
DOCS_DIR = ROOT / "docs"
BACKEND_DIR = ROOT / "backend"

sys.path.insert(0, str(BACKEND_DIR.resolve()))

from glm_agent_layer.glm51_client import call_glm51, get_glm_config, get_last_call_info  # noqa: E402
from glm_agent_layer.glm_prompts import (  # noqa: E402
    build_agent_trace_prompt,
    build_planner_prompt,
    build_self_review_prompt,
)


def read_json_if_exists(path: Path) -> Optional[Dict[str, Any]]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def read_text_if_exists(path: Path) -> Optional[str]:
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


def write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def extract_json_object(text: str) -> Dict[str, Any]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            candidate = text[start : end + 1]
            try:
                return json.loads(candidate)
            except json.JSONDecodeError:
                pass
    return {
        "parse_status": "raw_text_fallback",
        "raw_output": text,
    }


def ensure_excerpt(text: Optional[str], max_chars: int = 5000) -> str:
    if not text:
        return "unavailable"
    trimmed = text.strip()
    if len(trimmed) <= max_chars:
        return trimmed
    return trimmed[:max_chars] + "\n\n[truncated_for_prompt]"


def build_fallback_outputs(
    task_input: Dict[str, Any],
    project_data: Dict[str, Any],
    evidence_bundle: Dict[str, Any],
    proof_payload: Dict[str, Any],
    verify_result: Dict[str, Any],
) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    status = "skipped_missing_token"
    note = "Fallback deterministic output generated because no remote GLM backend token is available."
    research_target = task_input.get("research_target") or proof_payload.get("researchTarget") or project_data.get("project_name", "unknown")
    task_id = task_input.get("task_id") or proof_payload.get("taskId") or evidence_bundle.get("task_id", "unknown_task")

    planner = {
        "glm_backend": "fallback",
        "glm_api_status": status,
        "note": note,
        "task_id": task_id,
        "research_target": research_target,
        "objective": task_input.get("research_goal", "Support a DAO research due-diligence workflow with verifiable delivery awareness."),
        "plan_steps": [
            "Load task_input, project_data, final_report, evidence_bundle, and proof payload.",
            "Summarize the target protocol and research goal.",
            "Map evidence coverage, risk points, and expected report artifacts.",
            "Plan a self-review against payment and proof constraints.",
            "Explain how CAW payment and Sepolia proof fit the workflow without mutating final artifacts.",
        ],
        "expected_artifacts": [
            "glm_research_plan.json",
            "glm_self_review.json",
            "glm_agent_trace.json",
            "glm_demo_summary.md",
        ],
        "tool_usage_plan": [
            "Read final demo artifacts from demo/current.",
            "Use GLM-5.1 when configured, otherwise deterministic fallback.",
            "Write all GLM outputs to demo/glm_agent_demo only.",
        ],
        "verification_plan": [
            "Do not replace or edit demo/current artifacts.",
            "Respect existing reportHash, evidenceBundleHash, and paymentAmountHash bindings.",
            "Treat demo/current as the only source of truth for proof verification.",
        ],
        "caw_payment_awareness": "CAW payment has already been completed in the main demo line and is referenced for planning context only.",
        "onchain_proof_awareness": "Sepolia submitProof has already been completed in the main demo line and must not be mutated by this GLM demo layer.",
    }

    self_review = {
        "glm_backend": "fallback",
        "glm_api_status": status,
        "note": note,
        "report_completeness": "The final report already exists in demo/current and covers due-diligence structure for the main demo line.",
        "evidence_quality": "The evidence bundle records task context, tool calls, payment log, self-review, and final output metadata.",
        "hash_verification_awareness": "This GLM layer is aware that reportHash, evidenceBundleHash, and paymentAmountHash are already bound to the Sepolia proof flow.",
        "payment_proof_awareness": "The CAW payment record is already linked to the proof payload and should remain unchanged.",
        "missing_items": [
            "No live GLM-5.1 API output was produced because the API key is unavailable.",
        ],
        "risks_for_demo": [
            "Judges without API keys will only see fallback deterministic outputs.",
            "The optional GLM layer must be clearly presented as non-mutating relative to demo/current.",
        ],
        "recommendation": "Use these outputs to explain the intended GLM-5.1 planner, reviewer, and trace generator roles without replacing the on-chain-verified artifacts.",
    }

    agent_trace = {
        "glm_backend": "fallback",
        "glm_api_status": status,
        "note": note,
        "task_understanding": "The task is to show how a GLM-5.1-driven agent can read research inputs, plan work, self-review delivery quality, and describe an execution trace without altering the final proof artifacts.",
        "decomposition": [
            "Read final verified artifacts.",
            "Understand the DAO research objective.",
            "Generate planning metadata.",
            "Generate self-review metadata.",
            "Generate execution trace metadata.",
            "Keep all outputs in demo/glm_agent_demo only.",
        ],
        "execution_steps": [
            "Loaded current demo artifacts and optional backend examples.",
            "Prepared prompts or fallback structures.",
            "Generated plan, review, and trace outputs as GLM demo artifacts.",
            "Preserved the existing Cobo and Sepolia proof flow as the source of truth.",
        ],
        "self_correction_points": [
            "Do not overwrite the final report.",
            "Do not regenerate any proof hash for demo/current.",
            "Do not mutate CAW payment or Sepolia receipts.",
        ],
        "final_delivery_artifacts": [
            "demo/glm_agent_demo/glm_research_plan.json",
            "demo/glm_agent_demo/glm_self_review.json",
            "demo/glm_agent_demo/glm_agent_trace.json",
            "demo/glm_agent_demo/glm_demo_summary.md",
        ],
        "why_this_is_long_horizon": "The workflow shows planning, review, execution tracing, payment awareness, and proof awareness across multiple linked artifacts rather than a single one-shot answer.",
        "why_this_fits_zai_track": "It demonstrates the intended GLM-5.1 agent roles in long-horizon planning, self-review, trace generation, and verifiable delivery awareness.",
    }
    return planner, self_review, agent_trace


def generate_json_artifact(
    system_prompt: str,
    user_prompt: str,
    fallback_payload: Dict[str, Any],
) -> Dict[str, Any]:
    response = call_glm51(system_prompt, user_prompt, temperature=0.2)
    call_info = get_last_call_info()

    if response is None:
        payload = dict(fallback_payload)
        status = call_info.get("status", "skipped_missing_api_key")
        message = call_info.get("message", "GLM-5.1 call not executed.")
        payload["glm_backend"] = call_info.get("backend", "fallback")
        payload["glm_api_status"] = status
        payload["glm_api_message"] = message
        payload["glm_model"] = call_info.get("model")
        payload["glm_base_url"] = call_info.get("base_url")
        payload["zai_api_attempted"] = call_info.get("zai_api_attempted", False)
        payload["huggingface_attempted"] = call_info.get("huggingface_attempted", False)
        payload["fallback_used"] = call_info.get("fallback_used", True)
        payload["error_summary"] = call_info.get("error_summary", "")
        if status == "skipped_missing_token":
            payload["note"] = "Fallback deterministic output generated because the required token for the selected backend is not set."
        elif status == "error_fallback":
            payload["note"] = f"Fallback deterministic output generated because the GLM-5.1 API call failed: {message}"
        return payload

    parsed = extract_json_object(response)
    parsed["glm_backend"] = call_info.get("backend", "zai_api")
    parsed["glm_api_status"] = call_info.get("status", "called")
    parsed["glm_api_message"] = call_info.get("message", "GLM-5.1 call succeeded.")
    parsed["glm_model"] = call_info.get("model")
    parsed["glm_base_url"] = call_info.get("base_url")
    parsed["zai_api_attempted"] = call_info.get("zai_api_attempted", False)
    parsed["huggingface_attempted"] = call_info.get("huggingface_attempted", False)
    parsed["fallback_used"] = call_info.get("fallback_used", False)
    parsed["error_summary"] = call_info.get("error_summary", "")
    return parsed


def build_summary(
    glm_backend: str,
    glm_api_status: str,
    glm_api_message: str,
    glm_model: str,
    zai_api_attempted: bool,
    huggingface_attempted: bool,
    fallback_used: bool,
    error_summary: str,
    planner: Dict[str, Any],
    self_review: Dict[str, Any],
    agent_trace: Dict[str, Any],
) -> str:
    return f"""# Optional GLM-5.1 Agent Demo Summary

## Status

- `glm_backend`: `{glm_backend}`
- `glm_api_status`: `{glm_api_status}`
- `message`: `{glm_api_message}`
- `model`: `{glm_model}`
- `zai_api_attempted`: `{zai_api_attempted}`
- `huggingface_attempted`: `{huggingface_attempted}`
- `fallback_used`: `{fallback_used}`
- `demo_current_mutated = false`
- `error_summary`: `{error_summary or "none"}`

## Purpose

This optional GLM agent layer demonstrates how GLM-5.1 can act as:

- a long-horizon Planner
- a Self-Reviewer
- an Agent Trace Generator

## Important Boundary

- This layer does **not** modify the on-chain-verified final report.
- This layer does **not** modify `demo/current/`.
- This layer does **not** regenerate proof hashes for `demo/current/`.
- This layer does **not** perform new CAW payment execution or new Sepolia submission.
- The Cobo / Sepolia proof source of truth remains `demo/current/`.

## Generated GLM Demo Artifacts

- `demo/glm_agent_demo/glm_research_plan.json`
- `demo/glm_agent_demo/glm_self_review.json`
- `demo/glm_agent_demo/glm_agent_trace.json`

## Artifact Highlights

- Planner objective: `{planner.get("objective", "n/a")}`
- Self-review recommendation: `{self_review.get("recommendation", "n/a")}`
- Trace long-horizon note: `{agent_trace.get("why_this_is_long_horizon", "n/a")}`

## Demo Interpretation

If `glm_api_status = "called"`, the output came from a real GLM-5.1 API call.

If `glm_backend = "zai_api"` and `glm_api_status = "called"`, the output came from the Z.AI API.

If `glm_backend = "huggingface_glm51"` and `glm_api_status = "called"`, the output came from Hugging Face hosted inference using the open-source GLM model.

If `glm_backend = "fallback"`, the output is deterministic fallback content because no remote backend succeeded or a required token was missing.

## Relationship To Final Proof

The final demo line for Cobo payment, Sepolia proof, `reportHash`, `evidenceBundleHash`, `paymentAmountHash`, and verification results remains the already accepted `demo/current/` folder.
""".rstrip()


def main() -> None:
    GLM_DEMO_DIR.mkdir(parents=True, exist_ok=True)

    task_input = read_json_if_exists(BACKEND_DIR / "examples" / "task_input.json") or {}
    project_data = read_json_if_exists(BACKEND_DIR / "examples" / "project_data.json") or {}
    evidence_bundle = read_json_if_exists(CURRENT_DEMO_DIR / "evidence_bundle.json") or {}
    proof_payload = read_json_if_exists(CURRENT_DEMO_DIR / "final_demo_proof_payload.json") or {}
    verify_result = read_json_if_exists(CURRENT_DEMO_DIR / "verify_result.json") or {}
    final_report = read_text_if_exists(CURRENT_DEMO_DIR / "final_report.md") or ""

    fallback_planner, fallback_self_review, fallback_trace = build_fallback_outputs(
        task_input=task_input,
        project_data=project_data,
        evidence_bundle=evidence_bundle,
        proof_payload=proof_payload,
        verify_result=verify_result,
    )

    planner_prompt = build_planner_prompt(task_input, project_data, proof_payload)
    self_review_prompt = build_self_review_prompt(ensure_excerpt(final_report), evidence_bundle, proof_payload)
    trace_prompt = build_agent_trace_prompt(task_input, evidence_bundle, verify_result)

    system_prompt = (
        "You are GLM-5.1 acting as an optional ProofDesk demo layer. "
        "Return JSON only. Do not mutate the existing on-chain-verified final artifacts."
    )

    planner = generate_json_artifact(system_prompt, planner_prompt, fallback_planner)
    self_review = generate_json_artifact(system_prompt, self_review_prompt, fallback_self_review)
    agent_trace = generate_json_artifact(system_prompt, trace_prompt, fallback_trace)

    write_json(GLM_DEMO_DIR / "glm_research_plan.json", planner)
    write_json(GLM_DEMO_DIR / "glm_self_review.json", self_review)
    write_json(GLM_DEMO_DIR / "glm_agent_trace.json", agent_trace)

    final_call_info = get_last_call_info()
    summary = build_summary(
        glm_backend=planner.get("glm_backend", final_call_info.get("backend", "fallback")),
        glm_api_status=planner.get("glm_api_status", final_call_info.get("status", "unknown")),
        glm_api_message=planner.get("glm_api_message", final_call_info.get("message", "No message available.")),
        glm_model=planner.get("glm_model", final_call_info.get("model", "unknown")),
        zai_api_attempted=planner.get("zai_api_attempted", final_call_info.get("zai_api_attempted", False)),
        huggingface_attempted=planner.get("huggingface_attempted", final_call_info.get("huggingface_attempted", False)),
        fallback_used=planner.get("fallback_used", final_call_info.get("fallback_used", True)),
        error_summary=planner.get("error_summary", final_call_info.get("error_summary", "")),
        planner=planner,
        self_review=self_review,
        agent_trace=agent_trace,
    )
    write_text(GLM_DEMO_DIR / "glm_demo_summary.md", summary)

    print("glm_research_plan generated")
    print("glm_self_review generated")
    print("glm_agent_trace generated")
    print("glm_demo_summary generated")
    print(f"glm_backend: {planner.get('glm_backend')}")
    print(f"glm_api_status: {planner.get('glm_api_status')}")
    print(f"glm_api_message: {planner.get('glm_api_message')}")
    print(f"glm_model: {planner.get('glm_model')}")
    print(f"glm_base_url: {planner.get('glm_base_url')}")


if __name__ == "__main__":
    main()
