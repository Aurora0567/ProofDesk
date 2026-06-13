# ProofDesk Final Blockchain Proof

## Final Main Result

- taskId: `task_001_caw_wallet_submit`
- CAW wallet: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`
- Proof submitter: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`
- Wallets match: `true`
- ProofRegistry: `0x0A6224b134B987f10b23dE16CfD49ca9b49D82a1`
- CAW payment txHash: `0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`
- submitProof txHash: `0xf5c2b954d5e0d8ca4809b5ffa938836c1d5a3e90d46279ce3bcd87338e6b5a96`
- verify original: `true`
- verify modified: `false`

## Network

Sepolia

## Contract

- ProofRegistry address: `0x0A6224b134B987f10b23dE16CfD49ca9b49D82a1`
- Deploy txHash: `0xeaf5b0788e1d674f018c273e445bd19a0fbdf42074d4d9a4015315718bbe8f9d`
- Etherscan link: `https://sepolia.etherscan.io/tx/0xeaf5b0788e1d674f018c273e445bd19a0fbdf42074d4d9a4015315718bbe8f9d`

## Payment

- Payment type: `cobo_agentic_wallet`
- CAW wallet id: `4dd1e771-c5eb-4639-86e5-d9ac485e6aee`
- Agent wallet: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`
- Receiver: `0x049a4e6913e3fdBcAa76e26bbA46E935c4c5248A`
- Amount: `0.001`
- Token: `SepoliaETH`
- Payment txHash: `0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`
- Payment Etherscan link: `https://sepolia.etherscan.io/tx/0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`

## Proof Payload

- taskId: `task_001_caw_wallet_submit`
- taskIdBytes32: `0x5718ea08aaee6e2d849d93e9391655d6c9e229967a2bba967b8e6c7e35644345`
- reportHash: `0x6bdc8a2ee8a55287c011c2c214d1863156671ea4f67800b7c15cd41ba880281b`
- evidenceBundleHash: `0x796adeea239ac0aedccb0f68bb0a41af5ba69f7de951b746a1d25e5e5c9bec40`
- paymentAmountHash: `0x9365ec2179b8da3aedf6ad6915d85ddea5601e0e719de20d733f5a591cc513c1`

## On-chain Submission

- submitProof txHash: `0xf5c2b954d5e0d8ca4809b5ffa938836c1d5a3e90d46279ce3bcd87338e6b5a96`
- submitProof Etherscan link: `https://sepolia.etherscan.io/tx/0xf5c2b954d5e0d8ca4809b5ffa938836c1d5a3e90d46279ce3bcd87338e6b5a96`
- Proof submitter: `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`

## Verification

- localReportHash: `0x6bdc8a2ee8a55287c011c2c214d1863156671ea4f67800b7c15cd41ba880281b`
- onchainReportHash: `0x6bdc8a2ee8a55287c011c2c214d1863156671ea4f67800b7c15cd41ba880281b`
- verifyResult: `true`
- modifiedReportVerifyResult: `false`

## Historical: CAW Payment + EOA Submitter

This run proved the CAW payment and report hash path, but the proof submission
was sent by an EOA. It is retained only as history.

- taskId: `task_001_caw`
- taskIdBytes32: `0x0f1bd34622d56b68d99a2d087a04262fd20ead91987fd48af2cbb6c77f9ff5c2`
- CAW payment txHash: `0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47`
- submitProof txHash: `0xb9d311df7be2232768ee90a49b95188b345b51abd0ae5791e52c6bd7cedbd086`
- Proof submitter: `0x8618a2C2D2b6715Cb71b9593BfEAf40582ace0f9`
- reportHash: `0x6bdc8a2ee8a55287c011c2c214d1863156671ea4f67800b7c15cd41ba880281b`
- evidenceBundleHash: `0x796adeea239ac0aedccb0f68bb0a41af5ba69f7de951b746a1d25e5e5c9bec40`
- paymentAmountHash: `0x9365ec2179b8da3aedf6ad6915d85ddea5601e0e719de20d733f5a591cc513c1`

## Historical: Fallback Transfer

This run used a normal Sepolia testnet transfer. It is not CAW execution and
must remain labeled `fallback_testnet_transfer`.

- taskId: `task_001_final`
- taskIdBytes32: `0x07a675dbffe698d67c0a5ab4db86ffb65948c5427c041f55f3e7fc7f75f4a19a`
- Payment type: `fallback_testnet_transfer`
- Fallback payment txHash: `0xa00ad7cfceb67408dbc908b4630317c647a3592709c30f02e773178e04b43f0d`
- submitProof txHash: `0x9391c1d67bc46b1582b050ffa1b93f0b5c644dabca94392d14fa4c4235d4fd03`
- Proof submitter: `0x8618a2C2D2b6715Cb71b9593BfEAf40582ace0f9`

## Notes

- Full report is not stored on-chain.
- Evidence bundle is not stored on-chain.
- Only hashes and minimal metadata are stored.
- Demo uses Sepolia testnet only.
- `demo/current/` is the final handoff folder.
