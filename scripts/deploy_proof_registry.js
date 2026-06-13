const { ethers, network } = require("hardhat");
const {
  writeJson,
  etherscanTxUrl
} = require("./proof_helpers");

async function main() {
  if (network.name === "sepolia" && !process.env.SEPOLIA_RPC_URL) {
    throw new Error("Missing SEPOLIA_RPC_URL in .env before Sepolia deploy.");
  }
  if (network.name === "sepolia" && !process.env.PRIVATE_KEY) {
    throw new Error("Missing PRIVATE_KEY in .env before Sepolia deploy.");
  }

  const [deployer] = await ethers.getSigners();
  if (!deployer) {
    throw new Error("No signer. Set PRIVATE_KEY in .env before Sepolia deploy.");
  }

  const ProofRegistry = await ethers.getContractFactory("ProofRegistry");
  const registry = await ProofRegistry.deploy();
  await registry.waitForDeployment();

  const contractAddress = await registry.getAddress();
  const deployTxHash = registry.deploymentTransaction().hash;
  const deploymentFile =
    network.name === "sepolia"
      ? "deployments/sepolia.json"
      : `deployments/${network.name}.local.json`;
  const deployment = {
    network: network.name,
    chainId: Number(network.config.chainId || 11155111),
    contractName: "ProofRegistry",
    contractAddress,
    deployTxHash,
    deployer: deployer.address,
    etherscanUrl: network.name === "sepolia" ? etherscanTxUrl(deployTxHash) : null,
    deployedAt: new Date().toISOString()
  };

  writeJson(deploymentFile, deployment);

  console.log(`Contract deployed at: ${contractAddress}`);
  console.log(`Deploy tx hash: ${deployTxHash}`);
  console.log(`Network: ${network.name === "sepolia" ? "Sepolia" : network.name}`);
  console.log(`Deployment written to: ${deploymentFile}`);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
