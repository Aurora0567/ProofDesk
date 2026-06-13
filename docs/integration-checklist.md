# ProofDesk Integration Checklist

## Final Stage: CAW Wallet Submit Proof

- [x] CAW wallet payment succeeded
- [x] CAW wallet contract-call Pact approved
- [x] CAW wallet called `ProofRegistry.submitProof`
- [x] `getProof(task_001_caw_wallet_submit).agentWallet` equals CAW wallet
- [x] `final_report.md` verifies true
- [x] `final_report_modified.md` verifies false
- [x] `demo/current` files prepared

## Final Demo Inputs

- [x] `demo/current/final_report.md`
- [x] `demo/current/final_report_modified.md`
- [x] `demo/current/evidence_bundle.json`
- [x] `demo/current/payment_summary_caw.json`
- [x] `demo/current/final_demo_proof_payload.json`
- [x] `demo/current/final_demo_onchain_receipt.json`
- [x] `demo/current/sepolia_deployment.json`

## Verification Commands

```bash
TASK_ID=task_001_caw_wallet_submit npm run verify:report
```

```bash
TASK_ID=task_001_caw_wallet_submit VERIFY_REPORT_PATH=backend/outputs/final_report_modified.md npm run verify:report
```

## Historical Runs

- [x] Fallback Sepolia transfer archived under `archive/history/`
- [x] CAW payment + EOA proof submitter archived under `archive/history/`
- [x] Pending CAW approval artifacts archived under `archive/pending/`

Historical files must not be used as the final Demo source. The final source is
`demo/current/`.
