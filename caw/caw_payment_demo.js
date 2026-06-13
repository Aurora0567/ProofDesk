require("dotenv").config();

const fs = require("fs");
const path = require("path");
const { ethers } = require("ethers");

const ROOT = path.resolve(__dirname, "..");
const CONFIG_PATH = path.resolve(ROOT, process.env.CAW_CONFIG_FILE || "caw/caw_config.json");
const SUMMARY_PATH = path.resolve(ROOT, "caw/payment_summary.json");
const CAW_SUMMARY_PATH = path.resolve(ROOT, "caw/payment_summary_caw.json");
const PENDING_SUMMARY_PATH = path.resolve(ROOT, "caw/payment_summary_caw_pending.json");
const TX_HASH_RE = /^0x[0-9a-fA-F]{64}$/;

function readConfig() {
  if (!fs.existsSync(CONFIG_PATH)) return {};
  return JSON.parse(fs.readFileSync(CONFIG_PATH, "utf8"));
}

function writeSummary(summary) {
  fs.writeFileSync(SUMMARY_PATH, `${JSON.stringify(summary, null, 2)}\n`, "utf8");
}

function writeCawSummary(summary) {
  fs.writeFileSync(CAW_SUMMARY_PATH, `${JSON.stringify(summary, null, 2)}\n`, "utf8");
}

function writePendingSummary(summary) {
  fs.writeFileSync(PENDING_SUMMARY_PATH, `${JSON.stringify(summary, null, 2)}\n`, "utf8");
}

function copyCawSummaryToMain() {
  fs.copyFileSync(CAW_SUMMARY_PATH, SUMMARY_PATH);
}

function splitList(value) {
  return (value || "")
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

function ensureWhitelisted(receiver, config) {
  const whitelist = [
    ...(config.allowed_receivers || []),
    ...splitList(process.env.WHITELISTED_RECEIVERS)
  ].map((addr) => addr.toLowerCase());
  if (!receiver || !ethers.isAddress(receiver)) {
    throw new Error(`Invalid receiver address: ${receiver || "(missing)"}`);
  }
  if (!whitelist.includes(receiver.toLowerCase())) {
    throw new Error(
      `Receiver ${receiver} is not whitelisted. Add it to caw/caw_config.json or WHITELISTED_RECEIVERS.`
    );
  }
  return true;
}

function normalizeEthAmount(value, fieldName) {
  const raw = String(value || "").trim().replace(/\s/g, "");
  const cleaned = raw.replace(/ETH$/i, "");
  if (!/^(0|[1-9]\d*)(\.\d+)?$/.test(cleaned)) {
    throw new Error(`${fieldName} must be a decimal ETH amount, got: ${value}`);
  }
  return cleaned;
}

function assertAmountWithinLimit(amount, limit) {
  const amountEth = normalizeEthAmount(amount, "PAYMENT_AMOUNT_ETH");
  const limitEth = normalizeEthAmount(limit, "PAYMENT_SINGLE_LIMIT_ETH");
  if (ethers.parseEther(amountEth) > ethers.parseEther(limitEth)) {
    throw new Error(`Payment amount ${amountEth} ETH exceeds single payment limit ${limitEth} ETH.`);
  }
  return { amountEth, limitEth };
}

async function runFallback(config) {
  const rpcUrl = process.env.SEPOLIA_RPC_URL;
  const privateKey = process.env.PAYMENT_PRIVATE_KEY || process.env.PRIVATE_KEY;
  const receiver =
    process.env.PAYMENT_RECEIVER_ADDRESS ||
    config.receiver ||
    (config.allowed_receivers || [])[0];
  const amount = process.env.PAYMENT_AMOUNT_ETH || config.amount || "0.001";
  const singleLimit =
    process.env.PAYMENT_SINGLE_LIMIT_ETH || config.single_payment_limit || "0.002";

  if (!rpcUrl) throw new Error("Missing SEPOLIA_RPC_URL for fallback payment.");
  if (!privateKey) throw new Error("Missing PRIVATE_KEY or PAYMENT_PRIVATE_KEY for fallback payment.");
  ensureWhitelisted(receiver, config);
  const { amountEth, limitEth } = assertAmountWithinLimit(amount, singleLimit);

  const provider = new ethers.JsonRpcProvider(rpcUrl);
  const network = await provider.getNetwork();
  if (network.chainId !== 11155111n) {
    throw new Error(`Fallback payment blocked: RPC chainId is ${network.chainId}, expected Sepolia 11155111.`);
  }

  const wallet = new ethers.Wallet(privateKey, provider);
  const tx = await wallet.sendTransaction({
    to: receiver,
    value: ethers.parseEther(amountEth)
  });
  const receipt = await tx.wait();

  const summary = {
    status: "success",
    agent_wallet: wallet.address,
    receiver,
    amount: amountEth,
    token: "SepoliaETH",
    chain: "Sepolia",
    tx_hash: receipt.hash,
    payment_type: "fallback_testnet_transfer",
    budget_limit: process.env.PAYMENT_TOTAL_BUDGET || config.budget_limit || "5 test USDC equivalent",
    single_payment_limit: `${limitEth} ETH`,
    whitelist_checked: true,
    timestamp: new Date().toISOString()
  };

  writeSummary(summary);
  console.log(JSON.stringify(summary, null, 2));
}

async function runCaw(config) {
  const {
    BalanceApi,
    Configuration,
    PactsApi,
    TransactionRecordsApi,
    TransactionsApi,
    WalletsApi
  } = await import("@cobo/agentic-wallet");

  const basePath = process.env.AGENT_WALLET_API_URL;
  const ownerKey = process.env.AGENT_WALLET_API_KEY;
  const walletId = process.env.AGENT_WALLET_WALLET_ID;
  const receiver =
    process.env.PAYMENT_RECEIVER_ADDRESS ||
    process.env.CAW_DESTINATION ||
    config.receiver ||
    (config.allowed_receivers || [])[0];
  const amount = process.env.PAYMENT_AMOUNT_ETH || process.env.CAW_AMOUNT || config.amount || "0.001";
  const singleLimit =
    process.env.PAYMENT_SINGLE_LIMIT_ETH || process.env.CAW_DENY_THRESHOLD || config.single_payment_limit || "0.002";
  const tokenId = process.env.CAW_TOKEN_ID || config.token_id || "SETH";
  const chainId = process.env.CAW_CHAIN_ID || config.chain_id || "SETH";

  if (!basePath) throw new Error("Missing AGENT_WALLET_API_URL.");
  if (!ownerKey) throw new Error("Missing AGENT_WALLET_API_KEY.");
  if (!walletId) throw new Error("Missing AGENT_WALLET_WALLET_ID.");
  if (chainId !== "SETH") {
    throw new Error(`non-Sepolia chain detected: ${chainId}. CAW payment requires SETH.`);
  }
  if (tokenId !== "SETH") {
    throw new Error(`unsupported CAW token: ${tokenId}. CAW payment requires SETH.`);
  }
  ensureWhitelisted(receiver, config);
  const { amountEth, limitEth } = assertAmountWithinLimit(amount, singleLimit);

  const ownerConfig = new Configuration({ apiKey: ownerKey, basePath });
  const agentWalletAddress = await resolveCawAgentAddress(
    walletId,
    ownerConfig,
    WalletsApi,
    chainId
  );
  const balance = await getCawSethBalance(
    walletId,
    ownerConfig,
    BalanceApi,
    agentWalletAddress,
    chainId,
    tokenId
  );
  if (balance === null) {
    throw new Error("SDK balance query unavailable. Run: caw wallet balance");
  }
  if (ethers.parseEther(balance.amount) < ethers.parseEther(amountEth)) {
    throw new Error(
      `no SETH balance: spendable=${balance.amount} SETH, required=${amountEth} SETH. Run: caw wallet balance`
    );
  }

  const pactsApi = new PactsApi(ownerConfig);
  const activePact = await findActiveProofDeskPact(pactsApi, walletId);
  let pactApiKey = activePact?.api_key;
  let pactId = activePact?.id;

  const pactSpec = {
    policies: [
      {
        name: "proofdesk-sepolia-payment-limit",
        type: "transfer",
        rules: {
          effect: "allow",
          when: {
            chain_in: [chainId],
            token_in: [{ chain_id: chainId, token_id: tokenId }]
          },
          deny_if: { amount_gt: limitEth }
        }
      }
    ],
    completion_conditions: [{ type: "time_elapsed", threshold: "86400" }]
  };

  if (!pactApiKey) {
    const pactResp = await pactsApi.submitPact({
      wallet_id: walletId,
      name: "ProofDesk Sepolia Payment Pact",
      intent:
        "Allow ProofDesk research agent to make one small Sepolia test payment to a whitelisted data provider and then anchor proof hashes on Sepolia.",
      original_intent:
        "ProofDesk CAW payment: Sepolia/SETH only, whitelisted receiver only, max transfer amount enforced.",
      spec: pactSpec
    });
    pactId = pactResp.data.result.pact_id || pactResp.data.result.id;
    console.log(`CAW pact submitted: ${pactId}`);

    const pact = (await pactsApi.getPact(pactId)).data.result;
    if (pact.status === "active" && pact.api_key) {
      pactApiKey = pact.api_key;
    } else {
      const pending = {
        status: "pending",
        failure_step: "pact not approved",
        reason: `Pact status is ${pact.status || "unknown"}. Approve it in Cobo Agentic Wallet App, then rerun PAYMENT_MODE=caw node caw/caw_payment_demo.js.`,
        pact_id: pactId,
        wallet_id: walletId,
        agent_wallet: agentWalletAddress,
        receiver,
        amount: amountEth,
        token: "SepoliaETH",
        chain: "Sepolia",
        payment_type: "cobo_agentic_wallet",
        timestamp: new Date().toISOString()
      };
      writePendingSummary(pending);
      throw new Error(
        `pact not approved: status=${pact.status || "unknown"}. Pending summary written to caw/payment_summary_caw_pending.json`
      );
    }
  }

  if (!pactApiKey) throw new Error("CAW pact was not approved before timeout.");

  const txApi = new TransactionsApi(new Configuration({ apiKey: pactApiKey, basePath }));
  const recordsApi = new TransactionRecordsApi(new Configuration({ apiKey: pactApiKey, basePath }));
  const requestId = `proofdesk-${Date.now()}`;
  const result = (
    await txApi.transferTokens(walletId, {
      chain_id: chainId,
      dst_addr: receiver,
      token_id: tokenId,
      amount: amountEth,
      request_id: requestId,
      src_addr: agentWalletAddress,
      description: "ProofDesk CAW Sepolia test payment"
    })
  ).data.result;

  const txHash = await waitForTransactionHash({
    initialResult: result,
    recordsApi,
    walletId,
    requestId
  });
  if (!txHash) {
    throw new Error(
      `txHash unavailable: CAW transfer submitted but no on-chain txHash returned. Track request_id=${requestId}.`
    );
  }

  const summary = {
    status: "success",
    agent_wallet: agentWalletAddress,
    receiver,
    amount: amountEth,
    token: tokenId === "SETH" ? "SepoliaETH" : tokenId,
    chain: "Sepolia",
    tx_hash: txHash,
    payment_type: "cobo_agentic_wallet",
    wallet_id: walletId,
    budget_limit: process.env.PAYMENT_TOTAL_BUDGET || config.budget_limit || "5 test USDC equivalent",
    single_payment_limit: `${limitEth} ETH`,
    whitelist_checked: true,
    timestamp: new Date().toISOString()
  };

  writeCawSummary(summary);
  copyCawSummaryToMain();
  console.log(JSON.stringify(summary, null, 2));
}

function parseApiError(error) {
  const response = error?.response;
  const payload = response?.data;
  const apiError = payload?.error || {};
  return {
    http: response?.status || "-",
    code: apiError.code || "-",
    reason: apiError.reason || payload?.message || error?.message || "-",
    suggestion: payload?.suggestion || "-"
  };
}

function classifyApiError(error) {
  const parsed = parseApiError(error);
  const text = `${parsed.code} ${parsed.reason} ${parsed.suggestion}`.toLowerCase();
  if (text.includes("balance") || text.includes("insufficient")) return "no SETH balance";
  if (text.includes("pair")) return "wallet not paired";
  if (text.includes("approval") || text.includes("approve")) return "pact not approved";
  if (text.includes("policy") || text.includes("denied") || text.includes("deny")) return "policy denied";
  return `API error: http=${parsed.http} code=${parsed.code} reason=${parsed.reason}`;
}

async function findActiveProofDeskPact(pactsApi, walletId) {
  const response = await pactsApi.listPacts("active", walletId, undefined, undefined, undefined, 20, true);
  const result = response?.data?.result;
  const items = Array.isArray(result)
    ? result
    : result?.items || result?.pacts || [];
  const candidate = items.find((pact) => {
    const name = String(pact.name || "").toLowerCase();
    const intent = String(pact.intent || "").toLowerCase();
    return pact.status === "active" && (name.includes("proofdesk") || intent.includes("proofdesk"));
  });
  if (!candidate) return null;
  const detail = (await pactsApi.getPact(candidate.id)).data.result;
  return detail.status === "active" && detail.api_key ? detail : null;
}

async function getCawSethBalance(walletId, ownerConfig, BalanceApi, address, chainId, tokenId) {
  const balanceApi = new BalanceApi(ownerConfig);
  const response = await balanceApi.listBalances(walletId, chainId, address, tokenId, true, 20);
  const balances = response?.data?.result;
  if (!Array.isArray(balances)) return null;
  const balance = balances.find(
    (item) =>
      item.wallet_uuid === walletId &&
      item.token_id === tokenId &&
      item.address?.toLowerCase() === address.toLowerCase()
  );
  if (!balance) return { amount: "0" };
  return { amount: balance.amount || "0", updated_at: balance.updated_at };
}

async function waitForTransactionHash({ initialResult, recordsApi, walletId, requestId }) {
  if (TX_HASH_RE.test(initialResult?.transaction_hash || "")) {
    return initialResult.transaction_hash;
  }
  const recordId = initialResult?.id;
  const maxPolls = Number(process.env.CAW_TX_POLL_ATTEMPTS || "60");
  const delayMs = Number(process.env.CAW_TX_POLL_DELAY_MS || "5000");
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
      throw new Error(`CAW transaction failed: status=${record.status} ${record.status_display || ""}`);
    }
    await new Promise((resolve) => setTimeout(resolve, delayMs));
  }
  return null;
}

async function resolveCawAgentAddress(walletId, ownerConfig, WalletsApi, chainId) {
  if (process.env.CAW_AGENT_WALLET_ADDRESS) {
    if (!ethers.isAddress(process.env.CAW_AGENT_WALLET_ADDRESS)) {
      throw new Error("CAW_AGENT_WALLET_ADDRESS must be an EVM address.");
    }
    return process.env.CAW_AGENT_WALLET_ADDRESS;
  }

  const walletsApi = new WalletsApi(ownerConfig);
  const response = await walletsApi.listWalletAddresses(walletId);
  const result = response?.data?.result;
  const addresses = Array.isArray(result)
    ? result
    : result?.items || result?.addresses || [];
  const evmAddress = addresses
    .map((item) => ({
      address: item.address || item.addr || item.wallet_address,
      chainId: item.chain_id || item.chainId || item.chain
    }))
    .find((item) => ethers.isAddress(item.address) && (!item.chainId || item.chainId === chainId));

  if (!evmAddress) {
    throw new Error(
      "Could not resolve an EVM agent wallet address from CAW. Set CAW_AGENT_WALLET_ADDRESS explicitly."
    );
  }
  return evmAddress.address;
}

async function main() {
  const mode = process.env.PAYMENT_MODE || "fallback";
  const config = readConfig();
  if (mode === "caw") {
    await runCaw(config);
    return;
  }
  if (mode !== "fallback") {
    throw new Error(`Unsupported PAYMENT_MODE=${mode}. Use caw or fallback.`);
  }
  await runFallback(config);
}

main().catch((error) => {
  const mode = process.env.PAYMENT_MODE || "fallback";
  if (mode === "caw") {
    console.error(classifyApiError(error));
    console.error(error.message);
  } else {
    console.error(error);
  }
  process.exitCode = 1;
});
