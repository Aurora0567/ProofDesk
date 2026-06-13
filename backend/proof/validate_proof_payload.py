from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.evidence.hash_utils import hash_dict, hash_json_file, hash_text_file

BYTES32_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
ZERO_ADDRESS = "0x0000000000000000000000000000000000000000"
ZERO_HASH = "0x" + "0" * 64
ALLOWED_STATUS = {
    "ready_for_onchain_submission",
    "ready_for_final_onchain_submission",
    "ready_for_caw_wallet_submit",
}


def read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate(
    payload: Dict[str, Any],
    mode: str,
    report_path: Path | None = None,
    evidence_path: Path | None = None,
    payment_path: Path | None = None,
) -> tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    if not payload.get("taskId"):
        errors.append("taskId is required.")

    for field in ("reportHash", "evidenceBundleHash", "paymentAmountHash"):
        value = payload.get(field)
        if not isinstance(value, str) or not BYTES32_RE.match(value):
            errors.append(f"{field} must be 0x + 64 hex chars.")

    if payload.get("chain") != "Sepolia":
        errors.append("chain must be Sepolia.")

    if payload.get("proofStatus") not in ALLOWED_STATUS:
        errors.append(
            "proofStatus must be one of: "
            + ", ".join(sorted(ALLOWED_STATUS))
            + "."
        )

    agent_wallet = payload.get("agentWallet")
    if agent_wallet == "0xAgentWalletPlaceholder":
        if mode == "final":
            errors.append("agentWallet is placeholder in final mode.")
        else:
            warnings.append("agentWallet is placeholder; dry-run only.")
    elif agent_wallet and not ADDRESS_RE.match(agent_wallet):
        errors.append("agentWallet must be a valid EVM address when present.")
    elif mode == "final" and agent_wallet and agent_wallet.lower() == ZERO_ADDRESS:
        errors.append("agentWallet cannot be zero address in final mode.")

    payment_tx_hash = payload.get("paymentTxHash")
    if mode == "final":
        if not payment_tx_hash:
            errors.append("paymentTxHash is required in final mode.")
        elif payment_tx_hash == "pending_caw_integration":
            errors.append("paymentTxHash is pending_caw_integration in final mode.")
        elif not BYTES32_RE.match(payment_tx_hash):
            errors.append("paymentTxHash must be 0x + 64 hex chars in final mode.")
        elif payment_tx_hash.lower() == ZERO_HASH:
            errors.append("paymentTxHash cannot be zero hash in final mode.")
        if any("Placeholder" in str(value) for value in payload.values()):
            errors.append("final mode payload still contains Placeholder.")
        if any(str(value) == "pending_caw_integration" for value in payload.values()):
            errors.append("final mode payload still contains pending_caw_integration.")

        report_path = report_path or ROOT / "backend/outputs/final_report.md"
        evidence_path = evidence_path or ROOT / "backend/outputs/evidence_bundle.json"
        payment_path = payment_path or ROOT / "caw/payment_summary.json"
        if not report_path.exists():
            errors.append(f"missing final report file: {report_path}")
        if not evidence_path.exists():
            errors.append(f"missing evidence bundle file: {evidence_path}")
        if not payment_path.exists():
            errors.append(f"missing payment summary file: {payment_path}")

        if report_path.exists() and payload.get("reportHash") != hash_text_file(str(report_path)):
            errors.append("reportHash mismatch against backend/outputs/final_report.md.")
        if evidence_path.exists() and payload.get("evidenceBundleHash") != hash_json_file(str(evidence_path)):
            errors.append("evidenceBundleHash mismatch against backend/outputs/evidence_bundle.json.")
        if payment_path.exists():
            payment_summary = read_json(payment_path)
            if payload.get("paymentAmountHash") != hash_dict(payment_summary):
                errors.append("paymentAmountHash mismatch against caw/payment_summary.json.")
    elif payment_tx_hash == "pending_caw_integration":
        warnings.append("paymentTxHash is pending; dry-run only.")

    return errors, warnings


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--mode", choices=("dry-run", "final"), required=True)
    parser.add_argument("--report", default="backend/outputs/final_report.md")
    parser.add_argument("--evidence", default="backend/outputs/evidence_bundle.json")
    parser.add_argument("--payment", default="caw/payment_summary.json")
    args = parser.parse_args()

    path = Path(args.file)
    payload = read_json(path)
    errors, warnings = validate(
        payload,
        args.mode,
        report_path=ROOT / args.report,
        evidence_path=ROOT / args.evidence,
        payment_path=ROOT / args.payment,
    )

    result = {
        "file": str(path),
        "mode": args.mode,
        "valid": not errors,
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
