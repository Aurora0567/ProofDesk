from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict


ROOT = Path(__file__).resolve().parents[2]
OUTPUTS = ROOT / "backend" / "outputs"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.evidence.hash_utils import hash_dict, hash_json_file, hash_text_file


def read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, obj: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def build_payload(
    payment_path: Path,
    source_payload_path: Path,
    final_task_id: str | None = None,
) -> Dict[str, Any]:
    source_payload = read_json(source_payload_path)
    payment_summary = read_json(payment_path)

    task_id = final_task_id or source_payload.get("taskId") or "task_001"
    if task_id == source_payload.get("taskId"):
        suffix = "_caw" if payment_summary.get("payment_type") == "cobo_agentic_wallet" else "_final"
        task_id = f"{task_id}{suffix}"

    return {
        "taskId": task_id,
        "agentWallet": payment_summary["agent_wallet"],
        "reportHash": hash_text_file(str(OUTPUTS / "final_report.md")),
        "evidenceBundleHash": hash_json_file(str(OUTPUTS / "evidence_bundle.json")),
        "paymentAmountHash": hash_dict(payment_summary),
        "riskScore": source_payload.get("riskScore"),
        "researchTarget": source_payload.get("researchTarget"),
        "chain": "Sepolia",
        "proofStatus": "ready_for_final_onchain_submission",
        "paymentTxHash": payment_summary["tx_hash"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--payment", default="caw/payment_summary.json")
    parser.add_argument("--source-payload", default="backend/outputs/proof_payload.json")
    parser.add_argument("--output", default="backend/outputs/final_proof_payload.json")
    parser.add_argument("--final-task-id", default=None)
    args = parser.parse_args()

    payload = build_payload(
        payment_path=ROOT / args.payment,
        source_payload_path=ROOT / args.source_payload,
        final_task_id=args.final_task_id,
    )
    write_json(ROOT / args.output, payload)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
