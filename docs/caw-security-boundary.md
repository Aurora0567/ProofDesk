# CAW Security Boundary

## Final Demo Boundary

Final demo uses the CAW wallet for both payment and proof submission.

- Payment wallet: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`
- Proof submitter: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`
- Wallets match: `true`
- Testnet only
- No mainnet funds
- Allowed chain: Sepolia / SETH
- Allowed token: SepoliaETH / SETH
- Whitelisted receiver: `0x049a4e6913e3fdBcAa76e26bbA46E935c4c5248A`
- Single payment limit: `0.002 ETH`
- Total budget limit: `5 test USDC equivalent`

## Payment Pact Boundary

- Chain: Sepolia / SETH only
- Token: SepoliaETH / SETH only
- Receiver: `0x049a4e6913e3fdBcAa76e26bbA46E935c4c5248A`
- Amount: `0.001 ETH`
- Payment type: `cobo_agentic_wallet`
- CAW payment txHash: `0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`

## Contract-call Pact Allowlist

- Operation: `contract_call`
- Chain: SETH / Sepolia
- Contract: ProofRegistry `0x0A6224b134B987f10b23dE16CfD49ca9b49D82a1`
- Method: `submitProof(bytes32,bytes32,bytes32,bytes32)`
- Value: `0`
- taskId: `task_001_caw_wallet_submit`
- submitProof txHash: `0xf5c2b954d5e0d8ca4809b5ffa938836c1d5a3e90d46279ce3bcd87338e6b5a96`
- Hash inputs must match `demo/current/final_demo_proof_payload.json`

## Manual Intervention Conditions

Stop execution and require human intervention if any of these occur:

- payment failed
- insufficient balance
- hash mismatch
- receiver not whitelisted
- non-Sepolia chain detected
- placeholder still exists in final mode
- contract call Pact is not approved
- ProofRegistry address does not match the allowlist
- method selector is not `submitProof(bytes32,bytes32,bytes32,bytes32)`
- native value is nonzero

## Historical Fallback Boundary

Fallback is historical backup only. It was a normal Sepolia testnet wallet
transfer used to prove the payment-log and hash flow before CAW execution was
completed. It is not the final Demo path and must remain labeled
`fallback_testnet_transfer`.

- Fallback payment txHash: `0xa00ad7cfceb67408dbc908b4630317c647a3592709c30f02e773178e04b43f0d`
- Archive files:
  - `archive/history/payment_summary_fallback.json`
  - `archive/history/onchain_receipt_fallback.json`
