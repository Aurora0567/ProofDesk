# ProofDesk 60-90 Second Demo Script

ProofDesk is not just an AI report generator. The point is to make a model-agnostic agentic
research delivery auditable: the report, evidence bundle, payment record, and
on-chain proof all have to line up.

First, the Agent produces the research output: `final_report.md` and
`evidence_bundle.json`. The evidence bundle records the research plan, execution
trace, payment record, and delivery metadata. The system then hashes the report,
the evidence bundle, and the CAW payment summary using the project's canonical
hash rules. In the current MVP this workflow is deterministic and reproducible,
so the demo does not depend on any single remote model backend.

Second, the payment is executed by Cobo Agentic Wallet on Sepolia. The CAW wallet
`0x7b6a8d50a409ce4d51199163beadbf2d580693f0` paid the whitelisted receiver under
the Pact boundary. The real payment transaction is
`0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`.

Third, the same CAW wallet calls `ProofRegistry.submitProof`. This matters
because the on-chain `agentWallet` is `msg.sender`, not a JSON field we can fake.
For the final task `task_001_caw_wallet_submit`, the proof submitter is the same
CAW wallet that made the payment. The submitProof transaction is
`0xf5c2b954d5e0d8ca4809b5ffa938836c1d5a3e90d46279ce3bcd87338e6b5a96`.

Fourth, the contract stores only hashes and minimal metadata. It does not store
the full report, the full evidence bundle, raw payment logs, API keys, or private
keys. That keeps the proof layer verifiable without leaking sensitive content.

Finally, verification shows the security property. The original
`final_report.md` verifies true against the on-chain `reportHash`. The modified
file `final_report_modified.md` verifies false. So if anyone changes the report
after delivery, the chain-backed verification fails immediately.

There is also an optional experimental model sidecar for future LLM-backed
planning and self-review, but it is not the proof source of truth for the
accepted Demo path.
