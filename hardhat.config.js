require("dotenv").config();
require("@nomicfoundation/hardhat-ethers");

const { SEPOLIA_RPC_URL, PRIVATE_KEY } = process.env;

function sepoliaAccounts() {
  if (!PRIVATE_KEY) return [];
  const key = PRIVATE_KEY.startsWith("0x") ? PRIVATE_KEY : `0x${PRIVATE_KEY}`;
  return [key];
}

module.exports = {
  solidity: {
    version: "0.8.24",
    settings: {
      optimizer: {
        enabled: true,
        runs: 200
      }
    }
  },
  networks: {
    sepolia: {
      url: SEPOLIA_RPC_URL || "http://127.0.0.1:8545",
      accounts: sepoliaAccounts()
    }
  }
};
