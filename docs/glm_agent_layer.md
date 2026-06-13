# Optional Model Sidecar / GLM-5.1 Experiment

## What This Module Is

This module is an optional experimental sidecar for the ProofDesk Agent layer.

It is not the main demo path, and it is not the proof source of truth. The accepted hackathon MVP remains the deterministic and model-agnostic workflow backed by CAW payment and Sepolia proof anchoring.

## Relationship To The Main Demo

The canonical final demo directory is:

`demo/current/`

This sidecar writes only to:

`demo/glm_agent_demo/`

It does not replace or overwrite:

- `demo/current/final_report.md`
- `demo/current/evidence_bundle.json`
- `demo/current/final_demo_proof_payload.json`
- `demo/current/final_demo_onchain_receipt.json`
- `demo/current/payment_summary_caw.json`
- `demo/current/sepolia_deployment.json`

## Safety Boundary

This sidecar does **not**:

- modify the on-chain-verified proof artifacts
- regenerate `demo/current/` hashes
- resubmit proof on Sepolia
- deploy contracts
- change CAW payment records

## Why Keep This Sidecar

The sidecar exists so the project can demonstrate a future model-pluggable Agent layer without destabilizing the current hackathon MVP.

In production, the deterministic local workflow can be replaced by:

- GLM-5.1
- Claude
- other LLM backends

The important architectural point is that the Agent layer is model-agnostic, while the proof source of truth remains the CAW plus Sepolia delivery line under `demo/current/`.

## Supported Backends

The current implementation supports:

- `zai_api`
- `huggingface_glm51`
- `fallback`

### Z.AI API mode

Environment variables:

- `ZAI_API_KEY`
- `ZAI_BASE_URL`
- `ZAI_MODEL`

Current local status:

- Z.AI API attempts returned `401 Unauthorized`

### Hugging Face open-source GLM-5.1 mode

Environment variables:

- `GLM_BACKEND="huggingface_glm51"`
- `HF_TOKEN`
- `HF_MODEL`

Supported models:

- `zai-org/GLM-5.1`
- `zai-org/GLM-5.1-FP8`

Current local status:

- Hugging Face GLM attempts failed in this environment with SSL and network errors

### Fallback mode

If the required token is missing, or if remote calls fail, the sidecar safely falls back to deterministic outputs and records that state in:

- `glm_research_plan.json`
- `glm_self_review.json`
- `glm_agent_trace.json`
- `glm_demo_summary.md`

Typical status values:

- `glm_backend = "fallback"`
- `glm_api_status = "skipped_missing_token"`
- `glm_api_status = "error_fallback"`

## Output Files

Running the sidecar writes:

- `demo/glm_agent_demo/glm_research_plan.json`
- `demo/glm_agent_demo/glm_self_review.json`
- `demo/glm_agent_demo/glm_agent_trace.json`
- `demo/glm_agent_demo/glm_demo_summary.md`

## Run Examples

Z.AI API mode:

```powershell
$env:ZAI_API_KEY="your_zai_api_key"
$env:ZAI_BASE_URL="https://api.z.ai/api/paas/v4"
$env:ZAI_MODEL="glm-5.1"
python backend/glm_agent_layer/run_glm_agent_demo.py
```

Hugging Face mode:

```powershell
$env:GLM_BACKEND="huggingface_glm51"
$env:HF_TOKEN="your_huggingface_token"
$env:HF_MODEL="zai-org/GLM-5.1"
python backend/glm_agent_layer/run_glm_agent_demo.py
```

Optional Hugging Face variant:

```powershell
$env:HF_MODEL="zai-org/GLM-5.1-FP8"
python backend/glm_agent_layer/run_glm_agent_demo.py
```

## Security Notes

- Do not write tokens into code, JSON, Markdown, or `.env` files.
- Do not treat this sidecar as the final proof source of truth.
- Do not claim a successful live model call unless `glm_demo_summary.md` explicitly shows `glm_api_status = "called"`.

## Demo Positioning

For the current hackathon demo, this module should be described as:

- optional
- experimental
- fallback-capable
- non-mutating relative to `demo/current/`

If API permissions or network conditions improve later, this sidecar can be switched from fallback to real model calls without changing the accepted CAW and Sepolia proof flow.
