require("dotenv").config();

const crypto = require("crypto");
const fs = require("fs");
const path = require("path");
const { ethers } = require("ethers");

const ROOT = path.resolve(__dirname, "..");
const CHAIN_ID = "SETH";
const TASK_ID = "task_001_caw_wallet_submit";
const TX_HASH_RE = /^0x[0-9a-fA-F]{64}$/;
const BYTES32_RE = /^0x[0-9a-fA-F]{64}$/;
const PROOF_ABI = [
  "function submitProof(bytes32 taskId, bytes32 paymentAmountHash, bytes32 evidenceBundleHash, bytes32 reportHash)",
  "function getProof(bytes32 taskId) view returns (uint256 timestamp, address agentWallet, bytes32 paymentAmountHash, bytes32 evidenceBundleHash, bytes32 reportHash)",
  "function verifyReport(bytes32 taskId, bytes32 reportHash) view returns (bool)",
  "function proofExists(bytes32 taskId) view returns (bool)"
];

function absPath(file) {
  return path.isAbsolute(file) ? file : path.resolve(ROOT, file);
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(absPath(file), "utf8"));
}

function writeJson(file, value) {
  const target = absPath(file);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, `${JSON.stringify(value, null, 2)}\n`, "utf8");
}

function requireEnv(name) {
  const value = process.env[name];
  if (!value) throw new Error(`missing credentials: ${name}`);
  return value;
}

function assertBytes32(name, value) {
  if (!BYTES32_RE.test(value || "")) {
    throw new Error(`${name} must be 0x + 64 hex chars`);
  }
}

function taskIdToBytes32(taskId) {
  return ethers.keccak256(ethers.toUtf8Bytes(taskId));
}

function normalizeMarkdown(text) {
  const normalized = text.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
  return normalized
    .split("\n")
    .map((line) => line.replace(/[ \t]+$/g, ""))
    .join("\n")
    .trim();
}

function hashMarkdownFile(file) {
  const text = fs.readFileSync(absPath(file), "utf8");
  return `0x${crypto.createHash("sha256").update(normalizeMarkdown(text), "utf8").digest("hex")}`;
}

function etherscanTxUrl(txHash) {
  return `https://sepolia.etherscan.io/tx/${txHash}`;
}

function parseApiError(error) {
  const response = error?.response;
  const payload = response?.data;
  const apiError = payload?.error || {};
  return {
    http: response?.status || "-",
    code: apiError.code || "-",
    reason: apiError.reason || payload?.message || error?.message || "-",
    details: apiError.details || payload?.detail || "-",
    suggestion: payload?.suggestion || "-"
  };
}

function classifyApiError(error) {
  const parsed = parseApiError(error);
  const text = `${parsed.code} ${parsed.reason} ${parsed.suggestion}`.toLowerCase();
  if (text.includes("policy") || text.includes("denied") || text.includes("deny")) return "policy denied";
  if (text.includes("contract")) return "contract not allowed";
  if (text.includes("method") || text.includes("function") || text.includes("selector")) return "method not allowed";
  if (text.includes("balance") || text.includes("insufficient") || text.includes("gas")) return "CAW wallet insufficient gas";
  if (text.includes("approval") || text.includes("approve")) return "pact pending approval";
  return `API error: http=${parsed.http} code=${parsed.code} reason=${parsed.reason}`;
}

function buildWalletSubmitPayload(sourcePayload, cawWallet) {
  assertBytes32("reportHash", sourcePayload.reportHash);
  assertBytes32("evidenceBundleHash", sourcePayload.evidenceBundleHash);
  assertBytes32("paymentAmountHash", sourcePayload.paymentAmountHash);
  assertBytes32("paymentTxHash", sourcePayload.paymentTxHash);
  return {
    taskId: TASK_ID,
    agentWallet: cawWallet,
    reportHash: sourcePayload.reportHash,
    evidenceBundleHash: sourcePayload.evidenceBundleHash,
    paymentAmountHash: sourcePayload.paymentAmountHash,
    paymentTxHash: sourcePayload.paymentTxHash,
    researchTarget: sourcePayload.researchTarget || "Aave",
    chain: "Sepolia",
    proofStatus: "ready_for_caw_wallet_submit"
  };
}

async function resolveCawAgentAddress(walletId, ownerConfig, WalletsApi) {
  const walletsApi = new WalletsApi(ownerConfig);
  const response = await walletsApi.listWalletAddresses(walletId);
  const addresses = response?.data?.result || [];
  const evmAddress = addresses.find(
    (item) =>
      ethers.isAddress(item.address) &&
      (!item.compatible_chains || item.compatible_chains.includes(CHAIN_ID))
  );
  if (!evmAddress) {
    throw new Error("CAW Sepolia address not found. Run: caw wallet balance");
  }
  return evmAddress.address;
}

async function getCawSethBalance(walletId, ownerConfig, BalanceApi, address) {
  const balanceApi = new BalanceApi(ownerConfig);
  const response = await balanceApi.listBalances(walletId, CHAIN_ID, address, "SETH", true, 20);
  const balances = response?.data?.result || [];
  const balance = balances.find(
    (item) => item.token_id === "SETH" && item.address?.toLowerCase() === address.toLowerCase()
  );
  return balance?.amount || "0";
}

async function findActiveSubmitProofPact(pactsApi, walletId) {
  const response = await pactsApi.listPacts("active", walletId, undefined, undefined, undefined, 20, true);
  const result = response?.data?.result;
  const items = Array.isArray(result) ? result : result?.items || result?.pacts || [];
  const candidate = items.find((pact) => {
    const name = String(pact.name || "").toLowerCase();
    const intent = String(pact.intent || "").toLowerCase();
    return pact.status === "active" && (name.includes("submitproof") || intent.includes("submitproof"));
  });
  if (!candidate) return null;
  const detail = (await pactsApi.getPact(candidate.id)).data.result;
  return detail.status === "active" && detail.api_key ? detail : null;
}

async function submitContractCallPact(pactsApi, walletId, proofRegistry, selector) {
  const pactResp = await pactsApi.submitPact({
    wallet_id: walletId,
    name: "ProofDesk SubmitProof Contract Call Pact",
    intent:
      "Allow ProofDesk CAW wallet to call ProofRegistry.submitProof once on Sepolia with value 0 using previously computed proof hashes.",
    original_intent:
      "ProofDesk CAW wallet direct submitProof: SETH only, ProofRegistry only, submitProof selector only, native value must be 0.",
    spec: {
      policies: [
        {
          name: "proofdesk-submitproof-only",
          type: "contract_call",
          rules: {
            effect: "allow",
            when: {
              chain_in: [CHAIN_ID],
              target_in: [
                {
                  chain_id: CHAIN_ID,
                  contract_addr: proofRegistry,
                  function_id: selector
                }
              ]
            },
            deny_if: {
              amount_gt: "0.000000000000000001",
              usage_limits: {
                rolling_24h: {
                  tx_count_gt: 1
                }
              }
            }
          }
        }
      ],
      completion_conditions: [{ type: "tx_count", threshold: "1" }],
      execution_plan:
        "# Summary\nCall ProofRegistry.submitProof once from the CAW wallet.\n\n# Contract Operations\n- Chain: Sepolia / SETH\n- Contract: ProofRegistry\n- Method: submitProof(bytes32,bytes32,bytes32,bytes32)\n- Value: 0\n\n# Risk Controls\n- Only the ProofRegistry target and submitProof selector are allowlisted.\n- Native value above 0 is denied.\n- Pact completes after one transaction."
    }
  });
  return pactResp.data.result;
}

async function waitForTransactionHash({ initialResult, recordsApi, walletId, requestId }) {
  if (TX_HASH_RE.test(initialResult?.transaction_hash || "")) return initialResult.transaction_hash;
  const recordId = initialResult?.id;
  const maxPolls = Number(process.env.CAW_CONTRACT_TX_POLL_ATTEMPTS || "90");
  const delayMs = Number(process.env.CAW_CONTRACT_TX_POLL_DELAY_MS || "5000");
  for (let i = 0; i < maxPolls; i += 1) {
    const record = recordId
      ? (await recordsApi.getUserTransaction(walletId, recordId, true)).data.result
      : (await recordsApi.getUserTransactionByRequestId(walletId, requestId, true)).data.result;
    if (TX_HASH_RE.test(record?.transaction_hash || "")) return record.transaction_hash;
    const extHash = (record?.ext_transactions || [])
      .map((item) => item.transaction_hash || item.tx_hash || item.hash)
      .find((hash) => TX_HASH_RE.test(hash || ""));
    if (extHash) return extHash;
    if ([901, 902, 903].includes(record?.status)) {
      throw new Error(`CAW contract call failed: status=${record.status} ${record.status_display || ""}`);
    }
    await new Promise((resolve) => setTimeout(resolve, delayMs));
  }
  return null;
}

async function findLatestContractCallTxHash(recordsApi, walletId, cawWallet, proofRegistry) {
  const response = await recordsApi.listUserTransactions(
    walletId,
    undefined,
    undefined,
    undefined,
    20,
    undefined,
    "contract_call",
    undefined,
    CHAIN_ID,
    undefined,
    true
  );
  const result = response?.data?.result;
  const records = Array.isArray(result) ? result : result?.items || result?.transactions || [];
  const match = records.find((record) => {
    const sourceMatches =
      !record.src_address || record.src_address.toLowerCase() === cawWallet.toLowerCase();
    const contractAddr = record.data?.contract_addr || record.data?.contract_address;
    const contractMatches =
      !contractAddr || contractAddr.toLowerCase() === proofRegistry.toLowerCase();
    return (
      record.status === 900 &&
      record.type === "contract_call" &&
      sourceMatches &&
      contractMatches &&
      TX_HASH_RE.test(record.transaction_hash || "")
    );
  });
  return match?.transaction_hash || null;
}

async function writeSuccessfulReceipt({
  payload,
  taskIdBytes32,
  proofRegistry,
  cawWallet,
  txHash,
  registry,
}) {
  const proof = await registry.getProof(taskIdBytes32);
  const verifyResult = await registry.verifyReport(taskIdBytes32, payload.reportHash);
  const modifiedHash = hashMarkdownFile("backend/outputs/final_report_modified.md");
  const modifiedVerifyResult = await registry.verifyReport(taskIdBytes32, modifiedHash);

  const checks = {
    agentWalletMatches: proof.agentWallet.toLowerCase() === cawWallet.toLowerCase(),
    reportHashMatches: proof.reportHash.toLowerCase() === payload.reportHash.toLowerCase(),
    evidenceBundleHashMatches: proof.evidenceBundleHash.toLowerCase() === payload.evidenceBundleHash.toLowerCase(),
    paymentAmountHashMatches: proof.paymentAmountHash.toLowerCase() === payload.paymentAmountHash.toLowerCase()
  };
  if (!Object.values(checks).every(Boolean)) {
    throw new Error(`On-chain proof mismatch: ${JSON.stringify(checks)}`);
  }

  const receipt = {
    taskId: payload.taskId,
    taskIdBytes32,
    contractAddress: proofRegistry,
    agentWallet: cawWallet,
    submitProofTxHash: txHash,
    sepoliaExplorerUrl: etherscanTxUrl(txHash),
    reportHash: payload.reportHash,
    evidenceBundleHash: payload.evidenceBundleHash,
    paymentAmountHash: payload.paymentAmountHash,
    verifyResult,
    submittedBy: "cobo_agentic_wallet",
    submittedAt: new Date().toISOString()
  };
  writeJson("backend/outputs/onchain_receipt_caw_wallet_submit.json", receipt);
  updateDocs({ payload, receipt, cawWallet, proofRegistry, verifyResult, modifiedVerifyResult });
  return { receipt, proof, checks, modifiedVerifyResult };
}

function updateDocs({ payload, receipt, cawWallet, proofRegistry, verifyResult, modifiedVerifyResult }) {
  const docsPath = absPath("docs/blockchain-proof.md");
  let docs = fs.existsSync(docsPath) ? fs.readFileSync(docsPath, "utf8") : "";
  docs = docs.replace(/\n## CAW Wallet Submit Proof[\s\S]*$/m, "").trimEnd();
  docs += `

## CAW Wallet Submit Proof

Previous \`task_001_caw\` used CAW for payment and an EOA for proof submission.
New \`task_001_caw_wallet_submit\` uses the CAW wallet itself to call \`ProofRegistry.submitProof\`.
Therefore the on-chain \`agentWallet\` equals the CAW payment wallet.

- CAW wallet: ${cawWallet}
- ProofRegistry: ${proofRegistry}
- taskId: ${payload.taskId}
- taskIdBytes32: ${receipt.taskIdBytes32}
- submitProof txHash: ${receipt.submitProofTxHash}
- reportHash: ${payload.reportHash}
- evidenceBundleHash: ${payload.evidenceBundleHash}
- paymentAmountHash: ${payload.paymentAmountHash}
- verify original: ${verifyResult}
- verify modified: ${modifiedVerifyResult}
`;
  fs.writeFileSync(docsPath, docs, "utf8");

  const boundaryPath = absPath("docs/caw-security-boundary.md");
  if (fs.existsSync(boundaryPath)) {
    let boundary = fs.readFileSync(boundaryPath, "utf8");
    boundary = boundary.replace(/\n## CAW Contract Call Boundary[\s\S]*$/m, "").trimEnd();
    boundary += `

## CAW Contract Call Boundary

- Pact must allow \`contract_call\`.
- Allowed chain: SETH / Sepolia.
- Allowed contract: ${proofRegistry}.
- Allowed method: \`submitProof(bytes32,bytes32,bytes32,bytes32)\`.
- Value must be 0.
- Hashes must match \`backend/outputs/final_proof_payload.json\`.
- Current wallet-submit taskId: \`${payload.taskId}\`.
- Current wallet-submit txHash: \`${receipt.submitProofTxHash}\`.
`;
    fs.writeFileSync(boundaryPath, boundary, "utf8");
  }
}

async function main() {
  const basePath = requireEnv("AGENT_WALLET_API_URL");
  const apiKey = requireEnv("AGENT_WALLET_API_KEY");
  const walletId = requireEnv("AGENT_WALLET_WALLET_ID");
  const rpcUrl = requireEnv("SEPOLIA_RPC_URL");

  const {
    BalanceApi,
    Configuration,
    PactsApi,
    TransactionRecordsApi,
    TransactionsApi,
    WalletsApi
  } = await import("@cobo/agentic-wallet");

  const deployment = readJson("deployments/sepolia.json");
  const sourcePayload = readJson("backend/outputs/final_proof_payload.json");
  const paymentSummary = readJson("caw/payment_summary_caw.json");
  const proofRegistry = deployment.contractAddress;
  if (!ethers.isAddress(proofRegistry)) throw new Error("Invalid ProofRegistry address");
  if (paymentSummary.payment_type !== "cobo_agentic_wallet") {
    throw new Error("Current payment summary is not cobo_agentic_wallet");
  }

  const ownerConfig = new Configuration({ apiKey, basePath });
  const ownerRecordsApi = new TransactionRecordsApi(ownerConfig);
  const cawWallet = await resolveCawAgentAddress(walletId, ownerConfig, WalletsApi);
  if (cawWallet.toLowerCase() !== paymentSummary.agent_wallet.toLowerCase()) {
    throw new Error("CAW resolved wallet does not match payment_summary_caw agent_wallet");
  }
  const balance = await getCawSethBalance(walletId, ownerConfig, BalanceApi, cawWallet);
  if (ethers.parseEther(balance) <= 0n) {
    throw new Error("CAW wallet insufficient gas");
  }

  const payload = buildWalletSubmitPayload(sourcePayload, cawWallet);
  writeJson("backend/outputs/final_proof_payload_caw_wallet_submit.json", payload);

  const taskIdBytes32 = taskIdToBytes32(payload.taskId);
  const iface = new ethers.Interface(PROOF_ABI);
  const selector = iface.getFunction("submitProof").selector;
  const calldata = iface.encodeFunctionData("submitProof", [
    taskIdBytes32,
    payload.paymentAmountHash,
    payload.evidenceBundleHash,
    payload.reportHash
  ]);

  const provider = new ethers.JsonRpcProvider(rpcUrl);
  const registry = new ethers.Contract(proofRegistry, PROOF_ABI, provider);
  const exists = await registry.proofExists(taskIdBytes32);
  if (exists) {
    const txHash = await findLatestContractCallTxHash(
      ownerRecordsApi,
      walletId,
      cawWallet,
      proofRegistry
    );
    if (!txHash) {
      throw new Error(`Proof already exists for ${payload.taskId}, but txHash unavailable`);
    }
    const { receipt, proof, checks, modifiedVerifyResult } = await writeSuccessfulReceipt({
      payload,
      taskIdBytes32,
      proofRegistry,
      cawWallet,
      txHash,
      registry
    });
    console.log(
      JSON.stringify(
        {
          ...receipt,
          getProofAgentWallet: proof.agentWallet,
          agentWalletMatches: checks.agentWalletMatches,
          modifiedReportVerifyResult: modifiedVerifyResult,
          recoveredFromExistingProof: true
        },
        null,
        2
      )
    );
    return;
  }

  const pactsApi = new PactsApi(ownerConfig);
  let pact = await findActiveSubmitProofPact(pactsApi, walletId);
  if (!pact) {
    const submitted = await submitContractCallPact(pactsApi, walletId, proofRegistry, selector);
    const pactId = submitted.pact_id || submitted.id;
    const detail = pactId ? (await pactsApi.getPact(pactId)).data.result : submitted;
    if (detail.status !== "active" || !detail.api_key) {
      const pending = {
        status: "pending",
        failure_step: "pact pending approval",
        pact_id: pactId,
        approval_id: submitted.approval_id,
        taskId: payload.taskId,
        taskIdBytes32,
        contractAddress: proofRegistry,
        agentWallet: cawWallet,
        submittedBy: "cobo_agentic_wallet",
        reason: `Pact status is ${detail.status || submitted.status || "unknown"}. Approve it in Cobo Agentic Wallet App, then rerun node caw/caw_submit_proof.js.`,
        timestamp: new Date().toISOString()
      };
      writeJson("backend/outputs/onchain_receipt_caw_wallet_submit_pending.json", pending);
      console.log(JSON.stringify(pending, null, 2));
      process.exitCode = 1;
      return;
    }
    pact = detail;
  }

  const txApi = new TransactionsApi(new Configuration({ apiKey: pact.api_key, basePath }));
  const requestId = `proofdesk-wallet-submit-${Date.now()}`;
  const result = (
    await txApi.contractCall(walletId, {
      chain_id: CHAIN_ID,
      contract_addr: proofRegistry,
      value: "0",
      calldata,
      request_id: requestId,
      src_addr: cawWallet,
      description: "ProofDesk CAW wallet submitProof"
    })
  ).data.result;

  if (result.status === 100 || result.pending_operation_id || result.approval_id) {
    const pending = {
      status: "pending",
      failure_step: "pending operation approval",
      pending_operation_id: result.pending_operation_id,
      approval_id: result.approval_id,
      request_id: requestId,
      taskId: payload.taskId,
      taskIdBytes32,
      contractAddress: proofRegistry,
      agentWallet: cawWallet,
      submittedBy: "cobo_agentic_wallet",
      reason: "Contract call requires approval in Cobo Agentic Wallet App.",
      timestamp: new Date().toISOString()
    };
    writeJson("backend/outputs/onchain_receipt_caw_wallet_submit_pending.json", pending);
    console.log(JSON.stringify(pending, null, 2));
    process.exitCode = 1;
    return;
  }

  const txHash = await waitForTransactionHash({
    initialResult: result,
    recordsApi: ownerRecordsApi,
    walletId,
    requestId
  });
  if (!txHash) throw new Error("txHash unavailable");
  await provider.waitForTransaction(txHash, 1);

  const { receipt, proof, checks, modifiedVerifyResult } = await writeSuccessfulReceipt({
    payload,
    taskIdBytes32,
    proofRegistry,
    cawWallet,
    txHash,
    registry
  });

  console.log(
    JSON.stringify(
      {
        ...receipt,
        getProofAgentWallet: proof.agentWallet,
        agentWalletMatches: checks.agentWalletMatches,
        modifiedReportVerifyResult: modifiedVerifyResult
      },
      null,
      2
    )
  );
}

main().catch((error) => {
  const parsed = parseApiError(error);
  console.error(classifyApiError(error));
  console.error(
    JSON.stringify(
      {
        http: parsed.http,
        code: parsed.code,
        reason: parsed.reason,
        details: parsed.details,
        suggestion: parsed.suggestion
      },
      null,
      2
    )
  );
  process.exitCode = 1;
});
