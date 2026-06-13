# Optional GLM-5.1 Agent Demo Summary

## Status

- `glm_backend`: `fallback`
- `glm_api_status`: `error_fallback`
- `message`: `Network error while calling Hugging Face GLM backend: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl.c:1017)`
- `model`: `zai-org/GLM-5.1-FP8`
- `zai_api_attempted`: `False`
- `huggingface_attempted`: `True`
- `fallback_used`: `True`
- `demo_current_mutated = false`
- `error_summary`: `Hugging Face network error: [SSL: UNEXPECTED_EOF_WHILE_READING] EOF occurred in violation of protocol (_ssl.c:1017)`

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

- Planner objective: `Evaluate whether Aave is suitable for DAO treasury exposure or strategic watchlist.`
- Self-review recommendation: `Use these outputs to explain the intended GLM-5.1 planner, reviewer, and trace generator roles without replacing the on-chain-verified artifacts.`
- Trace long-horizon note: `The workflow shows planning, review, execution tracing, payment awareness, and proof awareness across multiple linked artifacts rather than a single one-shot answer.`

## Demo Interpretation

If `glm_api_status = "called"`, the output came from a real GLM-5.1 API call.

If `glm_backend = "zai_api"` and `glm_api_status = "called"`, the output came from the Z.AI API.

If `glm_backend = "huggingface_glm51"` and `glm_api_status = "called"`, the output came from Hugging Face hosted inference using the open-source GLM model.

If `glm_backend = "fallback"`, the output is deterministic fallback content because no remote backend succeeded or a required token was missing.

## Relationship To Final Proof

The final demo line for Cobo payment, Sepolia proof, `reportHash`, `evidenceBundleHash`, `paymentAmountHash`, and verification results remains the already accepted `demo/current/` folder.
