from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict


ROOT = Path(__file__).resolve().parents[2]
OUTPUTS = ROOT / "backend" / "outputs"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.proof.build_final_proof_payload import build_payload, write_json
PAYMENT_SECTION_RE = re.compile(
    r"^## 10\. Payment and Proof(?: Placeholder)?\n.*?(?=^## \d+\.|\Z)",
    re.MULTILINE | re.DOTALL,
)
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
TX_HASH_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")
ZERO_ADDRESS = "0x0000000000000000000000000000000000000000"
ZERO_HASH = "0x" + "0" * 64


def read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def payment_section(payment: Dict[str, Any]) -> str:
    return "\n".join(
        [
            "## 10. Payment and Proof",
            f"- Payment status: {payment['status']}",
            f"- Agent Wallet: {payment['agent_wallet']}",
            f"- Receiver: {payment['receiver']}",
            f"- Amount: {payment['amount']}",
            f"- Token: {payment['token']}",
            f"- Chain: {payment['chain']}",
            f"- Payment TxHash: {payment['tx_hash']}",
            f"- Payment Type: {payment['payment_type']}",
            "",
        ]
    )


def validate_payment_summary(payment: Dict[str, Any]) -> None:
    required = [
        "status",
        "agent_wallet",
        "receiver",
        "amount",
        "token",
        "chain",
        "tx_hash",
        "payment_type",
        "budget_limit",
        "single_payment_limit",
        "whitelist_checked",
        "timestamp",
    ]
    errors = []
    for field in required:
        if field not in payment:
            errors.append(f"missing field: {field}")
    if errors:
        raise ValueError("; ".join(errors))

    if payment["status"] != "success":
        errors.append("payment status must be success")
    if payment["chain"] != "Sepolia":
        errors.append("payment chain must be Sepolia")
    if payment["agent_wallet"] == "0xAgentWalletPlaceholder":
        errors.append("agent_wallet is placeholder")
    if payment["receiver"] == "0xDataProviderPlaceholder":
        errors.append("receiver is placeholder")
    if not ADDRESS_RE.match(payment["agent_wallet"]):
        errors.append("agent_wallet must be a valid EVM address")
    if not ADDRESS_RE.match(payment["receiver"]):
        errors.append("receiver must be a valid EVM address")
    if payment["agent_wallet"].lower() == ZERO_ADDRESS:
        errors.append("agent_wallet cannot be zero address")
    if payment["receiver"].lower() == ZERO_ADDRESS:
        errors.append("receiver cannot be zero address")
    if payment["tx_hash"] == "pending_caw_integration":
        errors.append("tx_hash is pending_caw_integration")
    if not TX_HASH_RE.match(payment["tx_hash"]):
        errors.append("tx_hash must be 0x + 64 hex chars")
    if payment["tx_hash"].lower() == ZERO_HASH:
        errors.append("tx_hash cannot be zero hash")
    if payment["payment_type"] not in {"cobo_agentic_wallet", "fallback_testnet_transfer"}:
        errors.append("payment_type must be cobo_agentic_wallet or fallback_testnet_transfer")
    if payment["whitelist_checked"] is not True:
        errors.append("whitelist_checked must be true")
    if any("Placeholder" in str(value) for value in payment.values()):
        errors.append("payment summary still contains Placeholder")

    if errors:
        raise ValueError("; ".join(errors))


def update_evidence_bundle(payment: Dict[str, Any]) -> None:
    evidence_path = OUTPUTS / "evidence_bundle.json"
    evidence = read_json(evidence_path)
    evidence["payment_log"] = payment
    write_json(evidence_path, evidence)


def update_report(payment: Dict[str, Any]) -> None:
    report_path = OUTPUTS / "final_report.md"
    report = report_path.read_text(encoding="utf-8")
    replacement = payment_section(payment)
    if PAYMENT_SECTION_RE.search(report):
        report = PAYMENT_SECTION_RE.sub(replacement, report)
    else:
        report = f"{report.rstrip()}\n\n{replacement}"
    report_path.write_text(report.rstrip() + "\n", encoding="utf-8")


def write_modified_report() -> None:
    source = (OUTPUTS / "final_report.md").read_text(encoding="utf-8").rstrip()
    modified = (
        source
        + "\n\n[TAMPER TEST] This line intentionally changes the report hash.\n"
    )
    (OUTPUTS / "final_report_modified.md").write_text(modified, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--payment", default="caw/payment_summary.json")
    parser.add_argument("--source-payload", default="backend/outputs/proof_payload.json")
    parser.add_argument("--output", default="backend/outputs/final_proof_payload.json")
    parser.add_argument("--final-task-id", default=None)
    args = parser.parse_args()

    payment_path = ROOT / args.payment
    payment = read_json(payment_path)
    try:
        validate_payment_summary(payment)
    except ValueError as exc:
        print(f"Invalid payment summary: {exc}", file=sys.stderr)
        sys.exit(1)

    update_evidence_bundle(payment)
    update_report(payment)
    write_modified_report()

    final_payload = build_payload(
        payment_path=payment_path,
        source_payload_path=ROOT / args.source_payload,
        final_task_id=args.final_task_id,
    )
    write_json(ROOT / args.output, final_payload)
    print(json.dumps(final_payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
