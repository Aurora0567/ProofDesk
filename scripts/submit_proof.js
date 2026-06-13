const { ethers, network } = require("hardhat");
const {
  assertBytes32,
  assertAddress,
  etherscanTxUrl,
  getRegistryAddress,
  hashMarkdownFile,
  readPayload,
  readJson,
  proofToObject,
  taskIdToBytes32,
  updateBlockchainProofDoc,
  writeJson
} = require("./proof_helpers");

async function main() {
  if (network.name === "sepolia" && !process.env.SEPOLIA_RPC_URL) {
    throw new Error("Missing SEPOLIA_RPC_URL in .env before Sepolia submit.");
  }
  if (network.name === "sepolia" && !process.env.PRIVATE_KEY) {
    throw new Error("Missing PRIVATE_KEY in .env before Sepolia submit.");
  }

  const { payloadPath, payload } = readPayload();
  const [signer] = await ethers.getSigners();
  if (!signer) {
    throw new Error("No signer. Set PRIVATE_KEY in .env before submitProof.");
  }

  const submitMode =
    process.env.SUBMIT_MODE || (payloadPath.includes("final") ? "final" : "dry-run");
  let paymentSummary = null;
  let isCawFinal = false;
  if (submitMode === "final") {
    try {
      paymentSummary = readJson("caw/payment_summary.json");
    } catch (_) {
      paymentSummary = null;
    }
    isCawFinal =
      payload.taskId === "task_001_caw" &&
      paymentSummary?.payment_type === "cobo_agentic_wallet";
    if (payload.agentWallet === "0xAgentWalletPlaceholder") {
      throw new Error("Final submit blocked: agentWallet is still placeholder.");
    }
    if (payload.paymentTxHash === "pending_caw_integration") {
      throw new Error("Final submit blocked: paymentTxHash is still pending.");
    }
    if (
      payload.agentWallet.toLowerCase() !== signer.address.toLowerCase() &&
      !isCawFinal &&
      process.env.ALLOW_DIFFERENT_PROOF_SUBMITTER !== "1"
    ) {
      throw new Error("Final submit blocked: payload.agentWallet differs from msg.sender.");
    }
  }

  assertBytes32("reportHash", payload.reportHash);
  assertBytes32("evidenceBundleHash", payload.evidenceBundleHash);
  assertBytes32("paymentAmountHash", payload.paymentAmountHash);

  const registryAddress = getRegistryAddress(network.name);
  assertAddress("PROOF_REGISTRY_ADDRESS", registryAddress);

  const taskIdBytes32 = taskIdToBytes32(payload.taskId);
  const registry = await ethers.getContractAt("ProofRegistry", registryAddress);
  const exists = await registry.proofExists(taskIdBytes32);
  if (exists) {
    throw new Error(
      `Proof already exists for ${payload.taskId} (${taskIdBytes32}). Use a new taskId for final submission.`
    );
  }

  const tx = await registry.submitProof(
    taskIdBytes32,
    payload.paymentAmountHash,
    payload.evidenceBundleHash,
    payload.reportHash
  );
  const receipt = await tx.wait();
  const verifyResult = await registry.verifyReport(taskIdBytes32, payload.reportHash);
  const proof = proofToObject(await registry.getProof(taskIdBytes32));

  const onchainReceipt = {
    taskId: payload.taskId,
    taskIdBytes32,
    contractAddress: registryAddress,
    agentWallet: signer.address,
    paymentAgentWallet: payload.agentWallet,
    submitProofTxHash: receipt.hash,
    sepoliaExplorerUrl: etherscanTxUrl(receipt.hash),
    reportHash: payload.reportHash,
    evidenceBundleHash: payload.evidenceBundleHash,
    paymentAmountHash: payload.paymentAmountHash,
    verifyResult,
    submittedAt: new Date().toISOString(),
    sourcePayload: payloadPath,
    submitMode
  };

  const receiptPath = isCawFinal
    ? "backend/outputs/onchain_receipt_caw.json"
    : "backend/outputs/onchain_receipt.json";
  writeJson(receiptPath, onchainReceipt);

  if (submitMode === "final") {
    const deployment = readJson("deployments/sepolia.json");
    const payment = paymentSummary || readJson("caw/payment_summary.json");
    const localReportHash = hashMarkdownFile("backend/outputs/final_report.md");
    const modifiedReportHash = hashMarkdownFile("backend/outputs/final_report_modified.md");
    const modifiedReportVerifyResult = await registry.verifyReport(
      taskIdBytes32,
      modifiedReportHash
    );
    updateBlockchainProofDoc({
      deployment,
      payment,
      payload,
      taskIdBytes32,
      onchainReceipt,
      localReportHash,
      onchainReportHash: proof.reportHash,
      verifyResult,
      modifiedReportVerifyResult
    });
    console.log("Updated docs/blockchain-proof.md");
  }

  console.log(`submitProof txHash: ${receipt.hash}`);
  console.log(`taskIdBytes32: ${taskIdBytes32}`);
  console.log(`agentWallet/msg.sender: ${signer.address}`);
  console.log(`verifyResult: ${verifyResult}`);
  console.log(`Receipt written to: ${receiptPath}`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
