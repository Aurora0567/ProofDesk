# ProofDesk CAW Payment Demo

This module generates `caw/payment_summary.json`, which is later injected into
`backend/outputs/evidence_bundle.json` and `backend/outputs/final_report.md`.

## CAW mode

Install and configure Cobo Agentic Wallet first:

```bash
npm install @cobo/agentic-wallet
cp caw/caw_config.example.json caw/caw_config.json
```

Required environment:

```bash
PAYMENT_MODE=caw
AGENT_WALLET_API_URL=https://api.agenticwallet.cobo.com
AGENT_WALLET_API_KEY=...
AGENT_WALLET_WALLET_ID=...
CAW_AGENT_WALLET_ADDRESS=0x... # optional if SDK can resolve the wallet address
CAW_DESTINATION=0x...
WHITELISTED_RECEIVERS=0x...
```

Run:

```bash
npm run payment:caw
```

The script submits a Sepolia transfer pact, waits for owner approval, executes a
small allowed payment, and writes `payment_summary.json` only after it receives a
transaction hash.

## Fallback mode

Fallback is only a Sepolia testnet transfer. It is not CAW.

```bash
cp caw/caw_config.example.json caw/caw_config.json
PAYMENT_MODE=fallback npm run payment:fallback
```

Required environment:

```bash
SEPOLIA_RPC_URL=...
PRIVATE_KEY=...
PAYMENT_RECEIVER_ADDRESS=0x...
WHITELISTED_RECEIVERS=0x...
```
