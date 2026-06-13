# ProofDesk Submission Checklist

## Required Submission Materials

- [ ] GitHub Repo
- [ ] README.md
- [ ] Demo video
- [ ] `demo/current/`
- [ ] `docs/final_integration_check.md`
- [ ] `scripts/verify_demo_current.py`
- [ ] Sepolia contract address
- [ ] Agent Wallet address
- [ ] CAW payment txHash
- [ ] `submitProof` txHash
- [ ] Final report
- [ ] Evidence bundle
- [ ] Verification result
- [ ] Security boundary explanation

## Optional Submission Materials

- [ ] `demo/glm_agent_demo/`
- [ ] `docs/glm_agent_layer.md`
- [ ] Optional model sidecar artifacts

## Concrete Final References

- Repo root README: `README.md`
- Final demo directory: `demo/current/`
- Final integration report: `docs/final_integration_check.md`
- Main demo script: `docs/demo_script_3min.md`
- Submission checklist: `docs/submission_checklist.md`
- Acceptance script: `scripts/verify_demo_current.py`

## Chain and Wallet References

- Sepolia contract address: `0x0A6224b134B987f10b23dE16CfD49ca9b49D82a1`
- Agent Wallet address: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`
- CAW payment txHash: `0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`
- `submitProof` txHash: `0xf5c2b954d5e0d8ca4809b5ffa938836c1d5a3e90d46279ce3bcd87338e6b5a96`

## Final Demo Files To Present

- `demo/current/final_report.md`
- `demo/current/evidence_bundle.json`
- `demo/current/final_demo_proof_payload.json`
- `demo/current/payment_summary_caw.json`
- `demo/current/final_demo_onchain_receipt.json`
- `demo/current/sepolia_deployment.json`
- `demo/current/verify_result.json`
- `demo/current/integration_check_result.json`

## Security Boundary Notes

- No private key should be submitted.
- No real `.env` should be submitted.
- `.env.example` is acceptable.
- `.gitignore` should include `.env`, PEM files, and private key patterns.
- Demo assets should remain on Sepolia only.

## Narrative Reminder

- Main story: Cobo Agentic Commerce plus Sepolia proof-backed delivery
- Agent layer: deterministic and model-agnostic in the current MVP
- Optional model sidecar: experimental only, not required for the core proof path
