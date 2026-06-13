# ProofDesk: Model-Agnostic Agentic Web3 Research & Payment Workbench

ProofDesk is a working MVP for verifiable Web3 research delivery. It focuses on Cobo Agentic Wallet, Sepolia proof anchoring, and hash-verifiable research delivery.

ProofDesk allows a DAO or project team to assign a Web3 research task with a budget. The Agent turns that task into a report and evidence bundle, CAW executes testnet payment, Sepolia anchors report and payment proofs, and later verification recomputes the same hashes to confirm delivery integrity.

## What Problem ProofDesk Solves

DAO treasuries, project teams, and research contributors often face the same delivery trust gap:

- research delivery is hard to verify after handoff;
- payment and research output are difficult to bind together;
- outsourced research and Grant or Bounty tasks can lead to acceptance disputes;
- report versions and evidence trails are difficult to trace over time.

ProofDesk turns a research task into a verifiable delivery workflow instead of a static document handoff.

## Core Demo Flow

DAO research task  
-> Agent research workflow  
-> `final_report.md`  
-> `evidence_bundle.json`  
-> CAW payment  
-> Sepolia `submitProof`  
-> report verification `true`  
-> tampered report verification `false`

## What The Current MVP Already Demonstrates

- deterministic and model-agnostic Agent workflow
- final report generation
- evidence bundle generation
- self-review and delivery packaging
- CAW Sepolia testnet payment
- Sepolia `ProofRegistry` submission
- `reportHash`, `evidenceBundleHash`, and `paymentAmountHash` alignment
- original report verification `true`
- tampered report verification `false`
- local integration check script

## Technical Architecture

### 1. Agent / Research Layer

- Reads structured task input and project research data.
- Produces a due-diligence report, risk scoring, evidence bundle, and delivery metadata.
- Packages outputs into reusable artifacts for later verification.

The current MVP uses a deterministic local workflow to keep the hackathon demo stable and reproducible. The Agent layer is model-agnostic and can be replaced by GLM-5.1, Claude, or other LLM backends in production.

### 2. Cobo Agentic Wallet / Payment Layer

- Executes the testnet payment through CAW.
- Uses the same Agent Wallet identity throughout payment and proof submission.
- Binds payment to delivery with `paymentAmountHash`.

### 3. Sepolia Proof Registry / Verification Layer

- Stores `reportHash`, `evidenceBundleHash`, `paymentAmountHash`, `taskId`, `agentWallet`, and timestamp.
- Keeps full report content and raw evidence off-chain.
- Enables later verification by recomputing hashes and calling `verifyReport`.

## Why This Fits The Cobo Track

- The Agent can operate within an explicit task budget.
- The CAW Agent Wallet executes the Sepolia testnet payment.
- Payment and delivery are bound together through `paymentAmountHash`, `reportHash`, and `evidenceBundleHash`.
- The same Agent Wallet submits proof on-chain.
- This is a concrete Agentic Commerce workflow rather than a static AI report demo.

## Sepolia Proof Summary

The final accepted demo state is documented in `docs/final_integration_check.md` and `demo/current/`.

- Contract address: `0x0A6224b134B987f10b23dE16CfD49ca9b49D82a1`
- Deploy txHash: `0xeaf5b0788e1d674f018c273e445bd19a0fbdf42074d4d9a4015315718bbe8f9d`
- Agent Wallet: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`
- CAW payment txHash: `0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`
- `submitProof` txHash: `0xf5c2b954d5e0d8ca4809b5ffa938836c1d5a3e90d46279ce3bcd87338e6b5a96`
- taskId: `task_001_caw_wallet_submit`
- `verifyReport` original result: `true`
- `verifyReport` tampered result: `false`

## Final Demo Directory

Final demo artifacts are under:

`demo/current/`

Core files:

- `final_report.md`
- `evidence_bundle.json`
- `final_demo_proof_payload.json`
- `payment_summary_caw.json`
- `final_demo_onchain_receipt.json`
- `sepolia_deployment.json`
- `verify_result.json`
- `integration_check_result.json`

## Optional GLM-5.1 Sidecar

The proof source of truth is still `demo/current/`.

An optional and experimental GLM sidecar is provided separately under:

`demo/glm_agent_demo/`

This sidecar supports:

- Z.AI API mode
- Hugging Face open-source `zai-org/GLM-5.1`
- Hugging Face open-source `zai-org/GLM-5.1-FP8`
- deterministic fallback output when remote backends fail

Current local status:

- Z.AI API attempts returned `401 Unauthorized`
- Hugging Face GLM attempts hit SSL or network errors in this local environment
- the sidecar therefore currently falls back to deterministic outputs

Important boundaries:

- it does not mutate `demo/current/`
- it does not overwrite the verified final report or evidence bundle
- it is not the proof source of truth
- it is not required for the core Cobo and Sepolia demo path

The current MVP therefore remains stable, reproducible, and model-agnostic even when optional remote model calls are unavailable.

## Local Acceptance Check

Run:

```powershell
cd "C:\Users\七木子\Desktop\web3 add AI\proofdesk\ProofDesk CAW wallet(1)"
python scripts/verify_demo_current.py
```

Interpretation:

- `PASS` means all checks passed.
- `PASS_WITH_WARNINGS` means the core proof flow is consistent, but there is an environment or online verification warning.
- In the current final demo state, the remaining warning is that the local project directory does not include Hardhat runtime dependencies, so the final check did not re-run a new online Sepolia call and instead relied on saved on-chain receipts and verification records.

## Security Notes

- No private key is included in the final demo materials.
- No real `.env` file is included in the final demo materials.
- Only `.env.example` is present.
- `.gitignore` should cover `.env`, private keys, PEM files, and similar sensitive files.
- The demo uses Sepolia testnet assets only.

## Repository Map

- `demo/current/`: final demo artifacts for presentation and judging
- `demo/glm_agent_demo/`: optional experimental model sidecar artifacts
- `demo/viewer/`: read-only browser verification viewer for local hash recomputation and tamper demo
- `docs/final_integration_check.md`: final acceptance result
- `docs/demo_script_3min.md`: main presentation script
- `docs/submission_checklist.md`: final submission checklist
- `docs/glm_agent_layer.md`: optional model sidecar notes
- `scripts/verify_demo_current.py`: local acceptance verification script

## Disclaimer

This repository and its report artifacts are for demo presentation and research workflow illustration only. They do not constitute investment advice, legal advice, or production security guarantees.
