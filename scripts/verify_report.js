const fs = require("fs");
const path = require("path");
const { ethers, network } = require("hardhat");
const {
  ROOT,
  absPath,
  assertAddress,
  getRegistryAddress,
  hashMarkdownFile,
  proofToObject,
  readPayload,
  taskIdToBytes32
} = require("./proof_helpers");

function ensureModifiedReport(reportPath) {
  const target = absPath(reportPath);
  if (fs.existsSync(target)) return target;
  if (path.basename(target) !== "final_report_modified.md") {
    throw new Error(`Report file not found: ${target}`);
  }
  const source = absPath("backend/outputs/final_report.md");
  const original = fs.readFileSync(source, "utf8");
  fs.writeFileSync(
    target,
    `${original.trim()}\n\n[TAMPER TEST] This line intentionally changes the report hash.\n`,
    "utf8"
  );
  return target;
}

async function main() {
  if (network.name === "sepolia" && !process.env.SEPOLIA_RPC_URL) {
    throw new Error("Missing SEPOLIA_RPC_URL in .env before Sepolia verify.");
  }

  const { payload } = readPayload();
  const reportPath = ensureModifiedReport(
    process.env.VERIFY_REPORT_PATH || "backend/outputs/final_report.md"
  );
  const registryAddress = getRegistryAddress(network.name);
  assertAddress("PROOF_REGISTRY_ADDRESS", registryAddress);

  const taskId = process.env.TASK_ID || payload.taskId;
  const taskIdBytes32 = process.env.TASK_ID_BYTES32 || taskIdToBytes32(taskId);
  const localReportHash = hashMarkdownFile(reportPath);

  const registry = await ethers.getContractAt("ProofRegistry", registryAddress);
  const proof = proofToObject(await registry.getProof(taskIdBytes32));
  const verifyResult = await registry.verifyReport(taskIdBytes32, localReportHash);

  console.log(
    JSON.stringify(
      {
        reportPath: path.relative(ROOT, reportPath),
        taskId,
        taskIdBytes32,
        localReportHash,
        onchainReportHash: proof.reportHash,
        verifyResult
      },
      null,
      2
    )
  );
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
