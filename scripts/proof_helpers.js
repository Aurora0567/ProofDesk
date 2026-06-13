const crypto = require("crypto");
const fs = require("fs");
const path = require("path");
const { ethers } = require("hardhat");

const ROOT = path.resolve(__dirname, "..");
const BYTES32_RE = /^0x[0-9a-fA-F]{64}$/;
const ADDRESS_RE = /^0x[0-9a-fA-F]{40}$/;

function absPath(relativeOrAbsolute) {
  return path.isAbsolute(relativeOrAbsolute)
    ? relativeOrAbsolute
    : path.resolve(ROOT, relativeOrAbsolute);
}

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(absPath(filePath), "utf8"));
}

function writeJson(filePath, value) {
  const target = absPath(filePath);
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, `${JSON.stringify(value, null, 2)}\n`, "utf8");
}

function isBytes32Hex(value) {
  return typeof value === "string" && BYTES32_RE.test(value);
}

function assertBytes32(name, value) {
  if (!isBytes32Hex(value)) {
    throw new Error(`${name} must be 0x + 64 hex chars, got: ${value}`);
  }
}

function taskIdToBytes32(taskId) {
  if (isBytes32Hex(taskId)) return taskId;
  if (!taskId || typeof taskId !== "string") {
    throw new Error("taskId must be a non-empty string or bytes32 hex");
  }
  return ethers.keccak256(ethers.toUtf8Bytes(taskId));
}

function getPayloadPath() {
  if (process.env.PROOF_PAYLOAD_FILE) return absPath(process.env.PROOF_PAYLOAD_FILE);
  if (process.env.SUBMIT_MODE === "final") {
    return absPath("backend/outputs/final_proof_payload.json");
  }
  const finalPayload = absPath("backend/outputs/final_proof_payload.json");
  if (fs.existsSync(finalPayload) && process.env.PROOF_USE_INITIAL !== "1") {
    return finalPayload;
  }
  return absPath("backend/outputs/proof_payload.json");
}

function readPayload() {
  const payloadPath = getPayloadPath();
  return { payloadPath, payload: readJson(payloadPath) };
}

function getRegistryAddress(networkName = "sepolia") {
  if (process.env.PROOF_REGISTRY_ADDRESS) return process.env.PROOF_REGISTRY_ADDRESS;
  const deploymentFileByNetwork = {
    sepolia: "deployments/sepolia.json",
    hardhat: "deployments/hardhat.local.json",
    localhost: "deployments/localhost.local.json"
  };
  const deploymentFile =
    deploymentFileByNetwork[networkName] || `deployments/${networkName}.local.json`;
  const deploymentPath = absPath(deploymentFile);
  if (fs.existsSync(deploymentPath)) {
    const deployment = readJson(deploymentPath);
    if (deployment.contractAddress) return deployment.contractAddress;
  }
  throw new Error(
    `Missing PROOF_REGISTRY_ADDRESS and ${deploymentFile} contractAddress for network ${networkName}`
  );
}

function assertAddress(name, value) {
  if (!ADDRESS_RE.test(value || "")) {
    throw new Error(`${name} must be an EVM address, got: ${value}`);
  }
}

function normalizeMarkdown(text) {
  const normalized = text.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
  return normalized
    .split("\n")
    .map((line) => line.replace(/[ \t]+$/g, ""))
    .join("\n")
    .trim();
}

function hashMarkdownFile(filePath) {
  const text = fs.readFileSync(absPath(filePath), "utf8");
  const digest = crypto
    .createHash("sha256")
    .update(normalizeMarkdown(text), "utf8")
    .digest("hex");
  return `0x${digest}`;
}

function canonicalJson(obj) {
  return JSON.stringify(sortJsonValue(obj));
}

function sortJsonValue(value) {
  if (Array.isArray(value)) return value.map(sortJsonValue);
  if (value && typeof value === "object") {
    return Object.keys(value)
      .sort()
      .reduce((acc, key) => {
        acc[key] = sortJsonValue(value[key]);
        return acc;
      }, {});
  }
  return value;
}

function hashJsonObject(obj) {
  const digest = crypto
    .createHash("sha256")
    .update(canonicalJson(obj), "utf8")
    .digest("hex");
  return `0x${digest}`;
}

function proofToObject(proof) {
  return {
    timestamp: proof.timestamp.toString(),
    agentWallet: proof.agentWallet,
    paymentAmountHash: proof.paymentAmountHash,
    evidenceBundleHash: proof.evidenceBundleHash,
    reportHash: proof.reportHash
  };
}

function etherscanTxUrl(txHash) {
  return `https://sepolia.etherscan.io/tx/${txHash}`;
}

function updateBlockchainProofDoc({
  deployment,
  payment,
  payload,
  taskIdBytes32,
  onchainReceipt,
  localReportHash,
  onchainReportHash,
  verifyResult,
  modifiedReportVerifyResult
}) {
  const contractAddress =
    deployment?.contractAddress || onchainReceipt.contractAddress || "pending";
  const deployTxHash = deployment?.deployTxHash || "pending";
  const deployLink =
    deployTxHash === "pending" ? "pending" : etherscanTxUrl(deployTxHash);
  const paymentTxHash = payment?.tx_hash || "pending";
  const paymentLink =
    paymentTxHash === "pending" ? "pending" : etherscanTxUrl(paymentTxHash);
  const content = `# ProofDesk Blockchain Proof

## Network
Sepolia

## Contract
ProofRegistry address: ${contractAddress}
Deploy txHash: ${deployTxHash}
Etherscan link: ${deployLink}

## Agent Wallet
Address: ${payment?.agent_wallet || onchainReceipt.agentWallet}

## Payment
Payment type: ${payment?.payment_type || "pending"}
Receiver: ${payment?.receiver || "pending"}
Amount: ${payment?.amount || "pending"}
Token: ${payment?.token || "pending"}
Payment txHash: ${paymentTxHash}
Payment Etherscan link: ${paymentLink}

## Proof Payload
taskId: ${payload.taskId}
taskIdBytes32: ${taskIdBytes32}
reportHash: ${payload.reportHash}
evidenceBundleHash: ${payload.evidenceBundleHash}
paymentAmountHash: ${payload.paymentAmountHash}

## On-chain Submission
submitProof txHash: ${onchainReceipt.submitProofTxHash}
submitProof Etherscan link: ${onchainReceipt.sepoliaExplorerUrl}
Proof submitter: ${onchainReceipt.agentWallet}

## Verification
localReportHash: ${localReportHash}
onchainReportHash: ${onchainReportHash}
verifyResult: ${verifyResult}
modifiedReportVerifyResult: ${modifiedReportVerifyResult}

## Notes
- Full report is not stored on-chain.
- Evidence bundle is not stored on-chain.
- Only hashes and minimal metadata are stored.
- Demo uses Sepolia testnet only.
- If payment_type is fallback_testnet_transfer, it is a fallback testnet transfer, not full Cobo Agentic Wallet production execution.
${payment?.payment_type === "cobo_agentic_wallet" ? `
## CAW Payment Proof

CAW wallet id: ${payment.wallet_id}
CAW agent wallet: ${payment.agent_wallet}
Receiver: ${payment.receiver}
Amount: ${payment.amount}
Token: ${payment.token}
CAW payment txHash: ${payment.tx_hash}
Payment type: cobo_agentic_wallet

## CAW On-chain Proof

taskId: ${payload.taskId}
taskIdBytes32: ${taskIdBytes32}
ProofRegistry address: ${contractAddress}
submitProof txHash: ${onchainReceipt.submitProofTxHash}
reportHash: ${payload.reportHash}
evidenceBundleHash: ${payload.evidenceBundleHash}
paymentAmountHash: ${payload.paymentAmountHash}
verifyResult: ${verifyResult}
modifiedReportVerifyResult: ${modifiedReportVerifyResult}
` : ""}`;
  fs.writeFileSync(absPath("docs/blockchain-proof.md"), content, "utf8");
}

module.exports = {
  ROOT,
  absPath,
  readJson,
  writeJson,
  isBytes32Hex,
  assertBytes32,
  taskIdToBytes32,
  readPayload,
  getPayloadPath,
  getRegistryAddress,
  assertAddress,
  hashMarkdownFile,
  hashJsonObject,
  proofToObject,
  etherscanTxUrl,
  updateBlockchainProofDoc
};
