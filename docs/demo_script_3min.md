# ProofDesk 3-5 分钟 Demo 讲稿

## 1. Opening：30 秒

大家好，我们做的项目叫 ProofDesk。

在 Web3 研究任务里，DAO、项目方和研究团队经常遇到一个很现实的问题：研究报告交付之后，很难验证这是不是最终版本；预算已经支付了，但很难证明这笔钱对应的是哪一份交付；如果是外包研究、Grant 或 Bounty，最后验收时也很容易发生争议。ProofDesk 想解决的，就是研究交付里的可信、可追溯和可验证问题。

## 2. Product：40 秒

ProofDesk 是一个 model-agnostic Agentic Web3 Research & Payment Workbench。

简单来说，DAO 可以发一个 research task，给一个预算，然后 Agent workflow 负责把任务整理成研究交付：生成报告、整理证据包、准备支付记录和 proof payload。接着由 CAW 执行测试网支付，再把 `reportHash`、`evidenceBundleHash`、`paymentAmountHash` 锚定到 Sepolia，最后任何人都可以重新计算 hash 做验证。

## 3. Agent Workflow：60 秒

先看 Agent workflow。

这里我们展示 `demo/current/final_report.md` 和 `demo/current/evidence_bundle.json`。

`final_report.md` 是最终尽调报告，里面有研究对象概览、风险判断、证据摘要和最终建议。`evidence_bundle.json` 则是结构化证据包，记录了任务输入、研究步骤、payment log、self-review 和最终交付元数据。

这里要强调的是，当前 MVP 采用的是 deterministic local workflow。也就是说，这条主线是为了保证黑客松演示稳定、可复现、可验收。它已经能完整展示任务输入、报告生成、Evidence Bundle、self-review 和 hash-ready delivery，而不是依赖某一个在线模型 API 才能成立。

## 4. CAW Payment：45 秒

接下来是支付环节。

我们展示 `demo/current/payment_summary_caw.json`。这里可以看到，CAW Agent Wallet 地址是 `0x7b6a8d50a409ce4d51199163beadbf2d580693f0`，它在 Sepolia 测试网上完成了这笔支付。

重点不只是“付了钱”，而是这笔支付会被整理成 payment summary，并计算出 `paymentAmountHash`。这样支付记录就可以和研究交付绑定起来，形成一个可验证的 Agentic Commerce 流程。

## 5. Sepolia Proof：60 秒

然后看链上证明。

这里展示 `demo/current/sepolia_deployment.json`、`demo/current/final_demo_onchain_receipt.json` 和 `demo/current/final_demo_proof_payload.json`。

`sepolia_deployment.json` 记录的是 `ProofRegistry` 合约地址。`final_demo_proof_payload.json` 记录的是最终提交到链上的核心字段，包括 `reportHash`、`evidenceBundleHash`、`paymentAmountHash`、`agentWallet` 和 `taskId`。`final_demo_onchain_receipt.json` 则说明这次 `submitProof` 已经成功。

这里最关键的是，同一个 CAW Agent Wallet 既完成了支付，也完成了 `submitProof`。所以资金执行和交付证明是在同一个 Agent identity 下完成的。

## 6. Verification：45 秒

最后看验证结果。

这里展示 `demo/current/verify_result.json` 和 `demo/current/integration_check_result.json`。

验证结果表明：原始报告的 `verifyReport` 是 `true`，篡改后的报告验证结果是 `false`。同时本地集成检查结果是 `PASS_WITH_WARNINGS`。这个 warning 不是 proof 失败，而是当前最终目录没有 Hardhat runtime，所以没有重新在线调用 Sepolia；我们依赖的是已经保存好的链上回执和验证记录。但对 Demo 结论来说，核心 proof 链条已经成立。

## 7. Optional Model Layer：20 秒

我们也保留了一个 optional GLM-5.1 sidecar，用于未来替换 deterministic workflow。

它目前支持 Z.AI API 和 Hugging Face 上的开源 GLM-5.1 路径，但在这台本地环境里，Z.AI 调用遇到了认证问题，Hugging Face 调用遇到了 SSL 和网络问题，所以当前进入 fallback。也就是说，这条线是 optional / experimental，不是本次主 Demo 的成功路径。

## 8. Closing：30 秒

总结一下，ProofDesk 不只是把 AI 用来写报告。

它把 Web3 research 变成了一个可执行、可支付、可验真的 agentic commerce workflow：研究任务有预算，Agent workflow 完成交付，CAW 执行支付，Sepolia 存证，最后通过 `verifyReport` 证明原始报告为真、篡改报告为假。

一句话总结就是：

**ProofDesk turns Web3 research into an agentic commerce workflow with verifiable delivery.**
