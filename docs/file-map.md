# ProofDesk File Map

## `contracts/`

Solidity proof layer. `ProofRegistry.sol` stores only minimal metadata and
hashes: task id, agent wallet, payment hash, evidence bundle hash, report hash,
and timestamp.

## `scripts/`

Hardhat scripts for deployment, proof submission, proof reading, and report
verification. These scripts use Sepolia and the deployed `ProofRegistry`.

## `caw/`

Payment and CAW execution scripts. The final Demo uses
`caw/payment_summary_caw.json` as the real CAW payment record and
`caw/caw_submit_proof.js` for CAW wallet contract-call proof submission.

## `backend/`

Python backend modules for planning, report generation, evidence construction,
hash utilities, and proof payload validation. The Agent research logic is kept
separate from the blockchain proof layer.

## `backend/outputs/`

Working output directory from the backend and proof flow. It contains generated
reports, evidence bundle, proof payloads, and on-chain receipts. Historical files
remain here for audit continuity, but the final Demo should read from
`demo/current/`.

## `demo/current/`

Final Demo handoff directory. This is the canonical folder for front-end,
presentation, and judge-facing files.

- `final_report.md`
- `final_report_modified.md`
- `evidence_bundle.json`
- `payment_summary_caw.json`
- `final_demo_proof_payload.json`
- `final_demo_onchain_receipt.json`
- `sepolia_deployment.json`

## `archive/history/`

Historical successful runs that are not the final Demo main line. This includes
the fallback testnet transfer and the CAW payment with EOA proof submitter.

## `archive/pending/`

Pending or approval-stage artifacts retained for audit trail only. These must
not be used as final Demo results.

## `docs/`

Human-readable documentation for the blockchain proof, CAW security boundary,
integration checklist, file map, and Demo script.

## `deployments/`

Deployment records. `deployments/sepolia.json` records the final Sepolia
ProofRegistry address and deployment transaction.
