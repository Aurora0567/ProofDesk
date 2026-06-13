# ProofDesk Web3 Due-Diligence Report: Aave

## 1. Executive Summary
Aave is being reviewed for DAO treasury exposure or strategic watchlist suitability. Based on the structured local evidence set and deterministic scoring workflow, the project received a rating of B with a total weighted score of 3.5. Suitable for strategic watchlist with monitoring.

## 2. Research Task and Scope
- Task ID: task_001
- Client type: DAO
- Research target: Aave
- Research goal: Evaluate whether Aave is suitable for DAO treasury exposure or strategic watchlist.
- Budget: 5 test USDC
- Delivery requirement: Generate a due-diligence report with risk score, evidence summary, payment proof placeholder, and final recommendation.
- Verification requirement: The final report and evidence bundle should be hash-verifiable on Sepolia.

## 3. Project Overview
- Project name: Aave
- Category: DeFi lending and borrowing protocol
- Official website: https://aave.com/
- Docs URL: https://aave.com/docs
- Short description: Aave is an open-source, non-custodial liquidity protocol that lets users supply crypto assets to earn yield, borrow against collateral, and participate in DAO-governed lending markets across multiple chains.
- Main products:
- Aave V3 liquidity markets
- Aave overcollateralized borrowing
- GHO decentralized stablecoin
- Umbrella safety and deficit coverage system
- Aave governance stack
- Target users:
- DAO treasuries seeking lending market exposure
- Crypto asset holders seeking onchain yield
- Borrowers using overcollateralized loans
- Developers integrating lending primitives
- Delegates, risk managers, and governance participants

## 4. Protocol Mechanism
- Problem solved: Aave provides non-custodial money markets so users can earn interest on idle assets and borrow against posted collateral without relying on a centralized lender.
- Business logic: Suppliers deposit assets into Aave pools and receive yield-bearing positions, while borrowers post collateral and pay variable borrowing costs. Risk parameters, supported assets, and market configurations are governed by the DAO, and unhealthy positions can be liquidated when collateral ratios fall below protocol thresholds.
- Token utility: AAVE is the governance token for proposal and voting power. Within the broader Aave system, governance can direct treasury policy, market parameters, and ecosystem initiatives, while Umbrella and related safety mechanisms create a backstop layer that can involve user-staked positions.
- Governance model: Aave uses a governance flow that combines forum discussion, offchain signaling, and onchain proposal execution. The ecosystem also documents protocol and governance guardians plus steward roles, which improves emergency response but introduces operational power concentration risk.
- Ecosystem position: Aave is one of the largest DeFi lending brands, has a multi-chain footprint, runs a native stablecoin product through GHO, and is widely tracked by third-party analytics platforms and public governance venues.

## 5. On-chain and Public Evidence
### Main Contracts
- Aave V3 Ethereum PoolAddressesProvider (Ethereum): `0x2f39d218133AFaB8F2B819B1066c7E434Ad94E9e`. Source: https://raw.githubusercontent.com/bgd-labs/aave-address-book/main/src/AaveV3Ethereum.sol. Note: Core registry for the Ethereum V3 market.
- Aave V3 Ethereum Pool Proxy (Ethereum): `0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2`. Source: https://raw.githubusercontent.com/bgd-labs/aave-address-book/main/src/AaveV3Ethereum.sol. Note: Primary pool entrypoint for supply, borrow, repay, and liquidation actions.
- Aave V3 Ethereum Pool Configurator (Ethereum): `0x64b761D848206f447Fe2dd461b0c635Ec39EbB27`. Source: https://raw.githubusercontent.com/bgd-labs/aave-address-book/main/src/AaveV3Ethereum.sol. Note: Used for market parameter and reserve configuration changes.
- Aave V3 Ethereum Protocol Data Provider (Ethereum): `0x0a16f2FCC0D44FaE41cc54e079281D84A363bECD`. Source: https://raw.githubusercontent.com/bgd-labs/aave-address-book/main/src/AaveV3Ethereum.sol. Note: Read-oriented helper contract for reserve and user market data.
- AAVE Token (Ethereum): `0x7Fc66500c84A76Ad7E9C93437bFc5Ac33E2DDaE9`. Source: https://etherscan.io/token/0x7fc66500c84a76ad7e9c93437bfc5ac33e2ddae9. Note: Governance token commonly used as the protocol's public market identifier.

### Data Sources
- Aave Official Website: https://aave.com/ (Official project overview). Relevance: Best source for positioning, product framing, and official product navigation.
- Aave Help Center: https://aave.com/help (Official educational and product documentation). Relevance: Useful for stable explanations of borrowing, governance, GHO, and ecosystem mechanics.
- Aave Security Page: https://aave.com/security (Official security and audit aggregation). Relevance: Provides a canonical security landing page for audits, bug bounty references, and security posture review.
- Aave Governance Forum: https://governance.aave.com/ (Public governance discussion archive). Relevance: Useful for proposal history, delegate behavior, and parameter change context.
- DefiLlama Aave Protocol Page: https://defillama.com/protocol/aave (Third-party protocol analytics). Relevance: Convenient public source for TVL, borrowed value, market cap, and chain footprint snapshots.
- DefiLlama Fees Summary for Aave: https://api.llama.fi/summary/fees/aave?dataType=dailyFees (Third-party fee and revenue snapshot API). Relevance: Useful for runtime-refreshable fee and revenue metrics.
- DefiLlama Governance Page for Aave: https://defillama.com/governance/aave (Public governance analytics). Relevance: Useful for proposal count, delegate visibility, and governance activity snapshots.
- Aave Address Book: https://github.com/bgd-labs/aave-address-book (Officially maintained contract address repository). Relevance: Best public reference for canonical contract addresses across deployments.
- Immunefi Aave Bug Bounty Page: https://immunefi.com/bug-bounty/aave/information/ (Public bounty program listing). Relevance: Helpful for independent confirmation that a live security bounty exists.

### Key Metrics
- Protocol TVL: 12483665814 USD (as of 2026-06-04; source: https://api.llama.fi/protocol/aave)
- Borrowed Value: 10139664824 USD (as of 2026-06-04; source: https://api.llama.fi/protocol/aave)
- AAVE Market Capitalization: 1088531938.36 USD (as of 2026-06-04; source: https://api.llama.fi/protocol/aave)
- Protocol Fees (24h): 1652381 USD (as of 2026-06-04; source: https://api.llama.fi/summary/fees/aave?dataType=dailyFees)
- Protocol Fees (30d): 50458994 USD (as of 2026-06-04; source: https://api.llama.fi/summary/fees/aave?dataType=dailyFees)
- Governance Proposals: 812 (as of 2026-06-04; source: https://defillama.com/governance/aave)

## 6. Risk Scoring
- protocol_fundamentals: score 4, weight 0.2, weighted score 0.8. Reason: Aave has a clear value proposition, strong category fit, and a mature product surface for lending, borrowing, and ecosystem expansion.
- onchain_activity: score 4, weight 0.2, weighted score 0.8. Reason: Public analytics show large TVL, large borrowed balances, and ongoing fee generation, although the final report should refresh these values at runtime.
- smart_contract_and_technical_risk: score 3, weight 0.2, weighted score 0.6. Reason: Security evidence is strong, but a large multichain code and oracle surface keeps technical risk meaningfully above zero.
- token_and_liquidity_risk: score 3, weight 0.15, weighted score 0.45. Reason: AAVE token volatility, GHO-related ecosystem dependence, and safety-module style backstop mechanics create moderate risk for treasury-oriented exposure.
- governance_risk: score 3, weight 0.15, weighted score 0.45. Reason: Governance is active and public, but guardian, steward, and delegation structures introduce some concentration and execution risk.
- transparency_and_evidence_quality: score 4, weight 0.1, weighted score 0.4. Reason: Aave has strong public evidence quality across docs, security materials, governance venues, and analytics, though dynamic metrics still require timestamped refresh before final hashing.
- Total weighted score: 3.5
- Final rating: B
- Rating explanation: The project is suitable for a strategic watchlist with continued monitoring before deeper treasury action.

## 7. Key Risk Points
- Smart Contract & Technical Risk | Large multichain smart contract and oracle surface: Aave operates across many deployments and relies on market parameters, liquidation logic, and oracle inputs to remain solvent. The system has strong security processes, but contract upgrades, integrations, or oracle-related failures can still create loss scenarios. Evidence or reasoning: The protocol is publicly security-reviewed and bounty-covered, yet the same public materials show a broad surface area spanning contracts, audits, and ongoing upgrades. More deployments and supported assets increase operational complexity. Source: https://aave.com/security
- Token & Liquidity Risk | AAVE exposure, GHO dependency, and backstop mechanics: Treasury exposure to Aave can involve AAVE token volatility and ecosystem-specific mechanisms such as GHO and Umbrella. These introduce market, peg, and backstop considerations beyond plain lending TVL. Evidence or reasoning: Aave documents GHO as a native decentralized stablecoin and Umbrella as a deficit coverage system. That broadens the economic surface area that governance and markets must keep stable over time. Source: https://aave.com/help/umbrella/what-is-umbrella
- Governance Risk | Delegation and guardian power concentration: Aave governance is transparent and active, but emergency guardians, steward roles, and delegated voting mean some decisions and risk changes can be influenced by a smaller operational set than the token holder base alone suggests. Evidence or reasoning: Aave's community and governance documentation explicitly describes guardians, steward roles, and multisig structures. These are useful for safety and fast response, but they also create governance centralization and key-person risk to monitor. Source: https://aave.com/help/governance/what-is-aave-community
- Market / Competitive Risk | Competition from alternative lending protocols: Aave remains a major lending venue, but treasury observers should compare it with other capital-efficient lending protocols that compete for deposits, borrow demand, and blue-chip collateral flows. Evidence or reasoning: DefiLlama tracks Aave alongside other large lending protocols such as Morpho Blue and SparkLend. Competitive shifts can affect growth, fee generation, and strategic relevance even if Aave remains high quality. Source: https://defillama.com/protocol/aave
- Regulatory Risk | DeFi lending and stablecoin policy exposure: Aave's combination of lending markets, governance operations, and a native USD-denominated stablecoin means the ecosystem may face evolving scrutiny around stablecoins, frontends, DAO participation, and cross-jurisdiction compliance expectations. Evidence or reasoning: The project publicly documents GHO as a decentralized stablecoin within the Aave ecosystem. That creates a broader regulatory surface than a single-purpose lending interface alone. Source: https://aave.com/docs/ecosystem/gho
- Transparency / Evidence Quality Risk | Metric fragmentation and runtime refresh requirements: Aave has strong public evidence quality overall, but some important decision metrics come from third-party analytics or dynamic dashboards and should be refreshed at report runtime rather than treated as static constants. Evidence or reasoning: TVL, fees, market cap, and proposal counts are all easy to source publicly, but they naturally change over time and can differ by methodology. A treasury-facing report should lock these values with fresh timestamps before hashing outputs. Source: https://defillama.com/protocol/aave

## 8. Evidence Summary
- Fact: Aave presents itself as an open-source and non-custodial liquidity protocol. Source: https://aave.com/help/aave-101/introduction-to-aave Used for: Project overview and protocol fundamentals section.
- Fact: Aave lets users supply assets to earn interest and borrow against collateral. Source: https://aave.com/help/aave-101/introduction-to-aave Used for: Business logic and product explanation.
- Fact: Aave documents deployments across multiple networks and references testnet access including Sepolia-oriented development workflows. Source: https://aave.com/help/aave-101/accessing-aave Used for: Deployment scope and demo compatibility with Sepolia verification.
- Fact: Aave governance uses a public community process and governance documentation for proposals, voting, and execution. Source: https://aave.com/help/governance/what-is-aave-governance Used for: Governance model summary.
- Fact: Aave community documentation publicly lists guardian and steward roles used for governance and protocol operations. Source: https://aave.com/help/governance/what-is-aave-community Used for: Governance risk analysis.
- Fact: GHO is an Aave ecosystem stablecoin with protocol-level economic relevance to the DAO. Source: https://aave.com/docs/ecosystem/gho Used for: Token utility, ecosystem strategy, and regulatory risk discussion.
- Fact: Umbrella is described by Aave as a mechanism for deficit coverage and safety support. Source: https://aave.com/help/umbrella/what-is-umbrella Used for: Smart contract, backstop, and token risk analysis.
- Fact: Aave maintains a public security landing page that aggregates audits and security information. Source: https://aave.com/security Used for: Technical diligence and security posture section.
- Fact: A live public bug bounty for Aave is listed on Immunefi. Source: https://immunefi.com/bug-bounty/aave/information/ Used for: Independent validation of active security incentives.
- Fact: DefiLlama publicly tracks Aave protocol TVL, borrowed value, and fees. Source: https://defillama.com/protocol/aave Used for: Onchain activity and market traction evidence.
- Fact: DefiLlama publicly tracks Aave governance proposal activity. Source: https://defillama.com/governance/aave Used for: Governance activity and operational maturity evidence.
- Fact: Aave's public address book exposes canonical contract addresses for specific deployments such as Ethereum V3. Source: https://github.com/bgd-labs/aave-address-book Used for: Evidence bundle contract references and reproducible verification.

## 9. Agent Execution Trace
- Objective: Evaluate whether Aave is suitable for DAO treasury exposure or strategic watchlist.
- Planned steps:
- Step 1: Protocol Overview. Goal: Summarize the target protocol, category, users, and high-level value proposition.. Expected output: A concise protocol overview with the target's positioning and intended treasury relevance.
- Step 2: Public Evidence Collection. Goal: Collect verifiable public sources, contract references, and time-sensitive metrics.. Expected output: A structured evidence inventory with sources, metrics, and reusable facts.
- Step 3: Risk Dimension Analysis. Goal: Review protocol, technical, token, governance, market, regulatory, and transparency risks.. Expected output: A risk-dimension narrative grounded in the provided risk points and evidence.
- Step 4: Risk Scoring. Goal: Convert structured scoring inputs into weighted dimensions and a final letter rating.. Expected output: A deterministic weighted scorecard with rating explanation.
- Step 5: Report Generation. Goal: Assemble an English due-diligence report using only the approved local inputs and computed score.. Expected output: A final markdown report suitable for demo review and local hashing.
- Step 6: Self Review and Evidence Packaging. Goal: Check report completeness, package tool outputs, and prepare local proof payload fields.. Expected output: A self-review checklist, evidence bundle, and proof payload ready for later onchain submission.

## 10. Payment and Proof
- Payment status: success
- Agent Wallet: 0x7b6a8d50a409ce4d51199163beadbf2d580693f0
- Receiver: 0x049a4e6913e3fdBcAa76e26bbA46E935c4c5248A
- Amount: 0.001
- Token: SepoliaETH
- Chain: Sepolia
- Payment TxHash: 0x95a23eaa960634623bc597d8ba892b41a0f26c967cd51b7542f8f8ee23b7fe47
- Payment Type: cobo_agentic_wallet
## 11. Final Recommendation
- Rating: B
- Recommendation: Suitable for strategic watchlist with monitoring.
- Demo angle: Frame the report as a strategic watchlist assessment for a DAO treasury: strong protocol fundamentals and evidence quality, balanced against governance concentration, technical complexity, and market/regulatory risks.

## 12. Disclaimer
This report is a deterministic local demo artifact generated from the provided structured inputs only. It is suitable for workflow demonstration and internal review, but it is not legal, accounting, or investment advice.
- Known limitations:
- TVL, borrowed value, fees, market cap, and governance counts are time-sensitive and should be refreshed before producing final report hashes.
- The contract list in this demo packet focuses on the Ethereum V3 market and does not enumerate every deployment on every supported network.
- Some public Aave pages are educational or marketing-oriented, so quantitative claims should be cross-checked against onchain or analytics sources in production.
- This demo packet is suitable for Agent input preparation, not for final legal, accounting, or investment approval.

[TAMPER TEST] This line intentionally changes the report hash.
