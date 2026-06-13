const { ethers, network } = require("hardhat");
const {
  assertAddress,
  assertBytes32,
  getRegistryAddress,
  isBytes32Hex,
  proofToObject,
  readPayload,
  taskIdToBytes32
} = require("./proof_helpers");

function cliValue(name) {
  const idx = process.argv.indexOf(name);
  return idx >= 0 ? process.argv[idx + 1] : undefined;
}

async function main() {
  if (network.name === "sepolia" && !process.env.SEPOLIA_RPC_URL) {
    throw new Error("Missing SEPOLIA_RPC_URL in .env before Sepolia getProof.");
  }

  const { payload } = readPayload();
  const registryAddress = getRegistryAddress(network.name);
  assertAddress("PROOF_REGISTRY_ADDRESS", registryAddress);

  const taskIdInput =
    cliValue("--task-id-bytes32") ||
    process.env.TASK_ID_BYTES32 ||
    cliValue("--task-id") ||
    process.env.TASK_ID ||
    payload.taskId;

  const taskIdBytes32 = isBytes32Hex(taskIdInput)
    ? taskIdInput
    : taskIdToBytes32(taskIdInput);
  assertBytes32("taskIdBytes32", taskIdBytes32);

  const registry = await ethers.getContractAt("ProofRegistry", registryAddress);
  const proof = proofToObject(await registry.getProof(taskIdBytes32));
  const exists = proof.timestamp !== "0";

  const comparison = exists
    ? {
        reportHashMatches: proof.reportHash.toLowerCase() === payload.reportHash.toLowerCase(),
        evidenceBundleHashMatches:
          proof.evidenceBundleHash.toLowerCase() === payload.evidenceBundleHash.toLowerCase(),
        paymentAmountHashMatches:
          proof.paymentAmountHash.toLowerCase() === payload.paymentAmountHash.toLowerCase()
      }
    : null;

  console.log(
    JSON.stringify(
      {
        taskIdInput,
        taskIdBytes32,
        exists,
        onchainProof: proof,
        localComparison: comparison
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
