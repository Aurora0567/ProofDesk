from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ROOT = Path(__file__).resolve().parents[1]
DEMO_CURRENT = ROOT / "demo" / "current"
DOCS_DIR = ROOT / "docs"
RESULT_PATH = DEMO_CURRENT / "integration_check_result.json"

sys.path.insert(0, str((ROOT / "backend").resolve()))
from evidence.hash_utils import hash_dict, hash_json_file, hash_text_file  # noqa: E402


HEX_66_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")


def find_first(base: Path, candidates: List[str]) -> Optional[Path]:
    for candidate in candidates:
        path = base / candidate
        if path.exists():
            return path
    return None


def load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def rel(path: Optional[Path]) -> Optional[str]:
    if path is None:
        return None
    return path.relative_to(ROOT).as_posix()


def add_check(checks: List[Dict[str, str]], name: str, status: str, details: str) -> None:
    checks.append({"name": name, "status": status, "details": details})


def parse_doc_verification(doc_path: Path) -> Dict[str, Optional[str]]:
    if not doc_path.exists():
        return {"verify_original": None, "verify_modified": None}
    text = doc_path.read_text(encoding="utf-8")
    original = re.search(r"verify original:\s*`?(true|false)`?", text, re.IGNORECASE)
    modified = re.search(r"verify modified:\s*`?(true|false)`?", text, re.IGNORECASE)
    return {
        "verify_original": original.group(1).lower() if original else None,
        "verify_modified": modified.group(1).lower() if modified else None,
    }


def check_gitignore_coverage(root: Path) -> Dict[str, Any]:
    gitignore_path = root / ".gitignore"
    patterns = gitignore_path.read_text(encoding="utf-8").splitlines() if gitignore_path.exists() else []
    sensitive_paths = []
    explicit_candidates = [
        root / ".env",
        root / ".env.local",
        root / "cobo_api_private_key.pem",
        root / "cobo_api_public_key.pem",
    ]
    sensitive_paths.extend(path for path in explicit_candidates if path.exists())
    for pattern in ["*.pem", "*.key", "*mnemonic*", "*secret*"]:
        sensitive_paths.extend(root.rglob(pattern))

    sensitive_files = sorted({p.relative_to(root).as_posix() for p in sensitive_paths if p.is_file()})
    matched_patterns = {
        ".env": ".env" in patterns,
        "cobo_api_private_key.pem": "cobo_api_private_key.pem" in patterns,
        "cobo_api_public_key.pem": "cobo_api_public_key.pem" in patterns,
    }
    return {
        "gitignore_exists": gitignore_path.exists(),
        "sensitive_files_found": sensitive_files,
        "matched_patterns": matched_patterns,
    }


def try_online_verification(root: Path, payload_file: Path, report_file: Path, tampered_file: Path) -> Dict[str, Any]:
    result = {
        "executed": False,
        "reason": "",
        "original_verify_result": None,
        "tampered_verify_result": None,
    }

    hardhat_cmd = root / "node_modules" / ".bin" / "hardhat.cmd"
    if not hardhat_cmd.exists():
        result["reason"] = "Hardhat runtime is not installed in this project directory."
        return result

    env = dict(os.environ)
    env["PROOF_PAYLOAD_FILE"] = str(payload_file.relative_to(root)).replace("\\", "/")

    try:
        original_cmd = [
            str(hardhat_cmd),
            "run",
            "scripts/verify_report.js",
            "--network",
            "sepolia",
        ]
        env["VERIFY_REPORT_PATH"] = str(report_file.relative_to(root)).replace("\\", "/")
        original_proc = subprocess.run(
            original_cmd,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=120,
            env=env,
            check=False,
        )
        tampered_env = dict(env)
        tampered_env["VERIFY_REPORT_PATH"] = str(tampered_file.relative_to(root)).replace("\\", "/")
        tampered_proc = subprocess.run(
            original_cmd,
            cwd=root,
            capture_output=True,
            text=True,
            timeout=120,
            env=tampered_env,
            check=False,
        )
        if original_proc.returncode != 0 or tampered_proc.returncode != 0:
            result["reason"] = "Hardhat verification command failed."
            return result
        original_json = json.loads(original_proc.stdout.strip())
        tampered_json = json.loads(tampered_proc.stdout.strip())
        result["executed"] = True
        result["original_verify_result"] = bool(original_json.get("verifyResult"))
        result["tampered_verify_result"] = bool(tampered_json.get("verifyResult"))
        return result
    except Exception as exc:  # pragma: no cover - defensive branch for local env
        result["reason"] = f"Online verification failed: {exc}"
        return result


def determine_overall_status(checks: List[Dict[str, str]]) -> str:
    statuses = {check["status"] for check in checks}
    if "FAIL" in statuses:
        return "FAIL"
    if "WARNING" in statuses:
        return "PASS_WITH_WARNINGS"
    return "PASS"


def main() -> None:
    checks: List[Dict[str, str]] = []
    warnings: List[str] = []
    errors: List[str] = []

    if DEMO_CURRENT.exists():
        add_check(checks, "demo_current_exists", "PASS", f"Found final demo directory at {rel(DEMO_CURRENT)}.")
    else:
        add_check(checks, "demo_current_exists", "FAIL", f"Missing final demo directory: {DEMO_CURRENT}")
        result = {
            "overall_status": "FAIL",
            "checks": checks,
            "computed_hashes": {},
            "payload_hashes": {},
            "warnings": warnings,
            "errors": [f"Missing final demo directory: {DEMO_CURRENT}"],
        }
        RESULT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("FAIL demo_current_exists")
        return

    file_map = {
        "final_report": find_first(DEMO_CURRENT, ["final_report.md"]),
        "evidence_bundle": find_first(DEMO_CURRENT, ["evidence_bundle.json"]),
        "proof_payload": find_first(DEMO_CURRENT, ["proof_payload.json", "final_demo_proof_payload.json"]),
        "deployment_info": find_first(
            DEMO_CURRENT,
            ["deployment_info.json", "deployment.md", "contract_info.json", "sepolia_deployment.json"],
        ),
        "payment_receipt": find_first(
            DEMO_CURRENT,
            ["payment_receipt.json", "caw_payment.json", "payment_summary_caw.json"],
        ),
        "submit_proof_receipt": find_first(
            DEMO_CURRENT,
            ["submit_proof_receipt.json", "onchain_receipt.json", "tx_receipt.json", "final_demo_onchain_receipt.json"],
        ),
        "verify_result": find_first(DEMO_CURRENT, ["verify_result.json", "verify_log.md"]),
    }

    missing_core = [name for name in ["final_report", "evidence_bundle", "proof_payload"] if file_map[name] is None]
    if missing_core:
        add_check(checks, "core_files_present", "FAIL", f"Missing core final demo files: {', '.join(missing_core)}")
        errors.append(f"Missing core files: {', '.join(missing_core)}")
    else:
        add_check(
            checks,
            "core_files_present",
            "PASS",
            "Found final report, evidence bundle, and proof payload (including equivalent final demo payload naming).",
        )

    payload = load_json(file_map["proof_payload"]) if file_map["proof_payload"] else {}
    evidence_bundle = load_json(file_map["evidence_bundle"]) if file_map["evidence_bundle"] else {}
    payment_receipt = load_json(file_map["payment_receipt"]) if file_map["payment_receipt"] else {}
    deployment_info = load_json(file_map["deployment_info"]) if file_map["deployment_info"] else {}
    submit_receipt = load_json(file_map["submit_proof_receipt"]) if file_map["submit_proof_receipt"] else {}

    payload_required_fields = [
        "taskId",
        "agentWallet",
        "reportHash",
        "evidenceBundleHash",
        "paymentAmountHash",
        "riskScore",
        "researchTarget",
        "chain",
        "proofStatus",
    ]
    missing_payload_fields = [field for field in payload_required_fields if field not in payload]
    if missing_payload_fields:
        detail = f"Payload is missing fields: {', '.join(missing_payload_fields)}"
        add_check(checks, "payload_required_fields", "WARNING", detail)
        warnings.append(detail)
    else:
        add_check(checks, "payload_required_fields", "PASS", "Payload contains all required fields.")

    agent_wallet = payload.get("agentWallet", "")
    if ADDRESS_RE.fullmatch(agent_wallet) and agent_wallet != "0xAgentWalletPlaceholder":
        add_check(checks, "agent_wallet_is_real_address", "PASS", f"Payload agentWallet is a real EVM address: {agent_wallet}")
    else:
        detail = "Payload agentWallet is missing, malformed, or still uses placeholder."
        add_check(checks, "agent_wallet_is_real_address", "FAIL", detail)
        errors.append(detail)

    chain_value = str(payload.get("chain", ""))
    if chain_value.lower() == "sepolia":
        add_check(checks, "payload_chain_is_sepolia", "PASS", "Payload chain is Sepolia.")
    else:
        detail = f"Payload chain is not Sepolia: {chain_value}"
        add_check(checks, "payload_chain_is_sepolia", "FAIL", detail)
        errors.append(detail)

    proof_status = str(payload.get("proofStatus", ""))
    if any(keyword in proof_status.lower() for keyword in ["submitted", "verified", "ready"]):
        status = "PASS"
        detail = f"Payload proofStatus is present: {proof_status}"
        if "ready" in proof_status.lower() and submit_receipt:
            status = "WARNING"
            detail = (
                f"Payload proofStatus remains '{proof_status}' even though a submitProof receipt exists. "
                "Consider updating it to submitted or verified."
            )
            warnings.append(detail)
        add_check(checks, "payload_proof_status", status, detail)
    else:
        detail = f"Payload proofStatus is missing or unclear: {proof_status}"
        add_check(checks, "payload_proof_status", "WARNING", detail)
        warnings.append(detail)

    payload_hashes = {
        "reportHash": payload.get("reportHash"),
        "evidenceBundleHash": payload.get("evidenceBundleHash"),
        "paymentAmountHash": payload.get("paymentAmountHash"),
    }
    malformed_hashes = [name for name, value in payload_hashes.items() if not isinstance(value, str) or not HEX_66_RE.fullmatch(value)]
    if malformed_hashes:
        detail = f"Malformed payload hashes: {', '.join(malformed_hashes)}"
        add_check(checks, "payload_hash_format", "FAIL", detail)
        errors.append(detail)
    else:
        add_check(checks, "payload_hash_format", "PASS", "All payload hashes use 0x + 64 hex format.")

    computed_hashes: Dict[str, Optional[str]] = {"reportHash": None, "evidenceBundleHash": None, "paymentAmountHash": None}
    if file_map["final_report"]:
        computed_hashes["reportHash"] = hash_text_file(str(file_map["final_report"]))
    if file_map["evidence_bundle"]:
        computed_hashes["evidenceBundleHash"] = hash_json_file(str(file_map["evidence_bundle"]))

    payment_hash_source = None
    if isinstance(evidence_bundle.get("payment_log"), dict):
        evidence_payment_hash = hash_dict(evidence_bundle["payment_log"])
        payment_hash_source = "evidence_bundle.payment_log"
        computed_hashes["paymentAmountHash"] = evidence_payment_hash
        if payment_receipt:
            payment_receipt_hash = hash_dict(payment_receipt)
            if payment_receipt_hash == evidence_payment_hash:
                add_check(
                    checks,
                    "payment_hash_source_confirmed",
                    "PASS",
                    "payment_summary_caw.json and evidence_bundle.payment_log produce the same paymentAmountHash.",
                )
            else:
                detail = "payment_summary_caw.json and evidence_bundle.payment_log produce different payment hashes."
                add_check(checks, "payment_hash_source_confirmed", "WARNING", detail)
                warnings.append(detail)
    elif payment_receipt:
        computed_hashes["paymentAmountHash"] = hash_dict(payment_receipt)
        payment_hash_source = "payment_summary_caw.json"
        add_check(checks, "payment_hash_source_confirmed", "WARNING", "Used payment_summary_caw.json because evidence_bundle payment_log was unavailable.")
    else:
        detail = "Could not determine payment hash source from final demo files."
        add_check(checks, "payment_hash_source_confirmed", "WARNING", detail)
        warnings.append(detail)

    onchain_or_receipt_hashes = {
        "reportHash": submit_receipt.get("reportHash"),
        "evidenceBundleHash": submit_receipt.get("evidenceBundleHash"),
        "paymentAmountHash": submit_receipt.get("paymentAmountHash"),
    }

    for hash_name in ["reportHash", "evidenceBundleHash", "paymentAmountHash"]:
        computed = computed_hashes.get(hash_name)
        payload_value = payload_hashes.get(hash_name)
        if computed and payload_value and computed.lower() == payload_value.lower():
            add_check(checks, f"{hash_name}_matches_payload", "PASS", f"Recomputed {hash_name} matches payload.")
        else:
            detail = f"Recomputed {hash_name} does not match payload."
            add_check(checks, f"{hash_name}_matches_payload", "FAIL", detail)
            errors.append(detail)

        receipt_value = onchain_or_receipt_hashes.get(hash_name)
        if computed and receipt_value and computed.lower() == str(receipt_value).lower():
            add_check(checks, f"{hash_name}_matches_receipt", "PASS", f"Recomputed {hash_name} matches on-chain receipt.")
        elif receipt_value:
            detail = f"Recomputed {hash_name} does not match on-chain receipt."
            add_check(checks, f"{hash_name}_matches_receipt", "FAIL", detail)
            errors.append(detail)

    contract_address = deployment_info.get("contractAddress") or submit_receipt.get("contractAddress")
    if ADDRESS_RE.fullmatch(str(contract_address or "")):
        add_check(checks, "contract_address_present", "PASS", f"Detected Sepolia contract address: {contract_address}")
    else:
        detail = "Could not find a valid contract address in deployment or receipt files."
        add_check(checks, "contract_address_present", "FAIL", detail)
        errors.append(detail)

    payment_wallet = payment_receipt.get("agent_wallet")
    submit_wallet = submit_receipt.get("agentWallet")
    if payment_wallet and submit_wallet and payment_wallet.lower() == submit_wallet.lower() == agent_wallet.lower():
        add_check(checks, "wallet_consistency", "PASS", "CAW payment wallet, proof payload agentWallet, and submitProof agentWallet are consistent.")
    else:
        detail = "Wallet identity is inconsistent across payload, payment receipt, and submitProof receipt."
        add_check(checks, "wallet_consistency", "WARNING", detail)
        warnings.append(detail)

    verify_original = submit_receipt.get("verifyResult")
    doc_verify = parse_doc_verification(DOCS_DIR / "blockchain-proof.md")
    if verify_original is True:
        add_check(checks, "verify_original_true", "PASS", "submitProof receipt records verifyResult=true for the original report hash.")
    elif doc_verify["verify_original"] == "true":
        add_check(checks, "verify_original_true", "PASS", "docs/blockchain-proof.md records verify original = true.")
    else:
        detail = "Could not confirm verifyReport(original) == true from final materials."
        add_check(checks, "verify_original_true", "FAIL", detail)
        errors.append(detail)

    tampered_file = DEMO_CURRENT / "final_report_tampered_tmp.md"
    tampered_text = file_map["final_report"].read_text(encoding="utf-8").rstrip() + "\n\nTampered for verification test.\n"
    tampered_file.write_text(tampered_text, encoding="utf-8")
    tampered_hash = hash_text_file(str(tampered_file))
    if computed_hashes["reportHash"] and tampered_hash.lower() != computed_hashes["reportHash"].lower():
        add_check(checks, "tampered_hash_differs", "PASS", "Tampered report hash differs from the original report hash.")
    else:
        detail = "Tampered report hash did not change."
        add_check(checks, "tampered_hash_differs", "FAIL", detail)
        errors.append(detail)

    online_verify = try_online_verification(ROOT, file_map["proof_payload"], file_map["final_report"], tampered_file)
    if online_verify["executed"]:
        if online_verify["original_verify_result"] is True:
            add_check(checks, "online_verify_original_true", "PASS", "Online Sepolia verification returned true for the original report.")
        else:
            detail = "Online Sepolia verification did not return true for the original report."
            add_check(checks, "online_verify_original_true", "FAIL", detail)
            errors.append(detail)

        if online_verify["tampered_verify_result"] is False:
            add_check(checks, "online_verify_tampered_false", "PASS", "Online Sepolia verification returned false for the tampered report.")
        else:
            detail = "Online Sepolia verification did not return false for the tampered report."
            add_check(checks, "online_verify_tampered_false", "FAIL", detail)
            errors.append(detail)
    else:
        detail = f"Online Sepolia verification not executed. {online_verify['reason']}"
        add_check(checks, "online_verification_executed", "WARNING", detail)
        warnings.append(detail)
        if doc_verify["verify_modified"] == "false":
            add_check(checks, "documented_tampered_verify_false", "PASS", "docs/blockchain-proof.md records verify modified = false.")
        else:
            detail = "Could not confirm tampered verifyReport == false from available offline materials."
            add_check(checks, "documented_tampered_verify_false", "WARNING", detail)
            warnings.append(detail)

    if tampered_file.exists():
        tampered_file.unlink()

    security_scan = check_gitignore_coverage(ROOT)
    if security_scan["sensitive_files_found"]:
        if security_scan["gitignore_exists"] and all(security_scan["matched_patterns"].values()):
            detail = "Detected .env and .pem-style sensitive files. .gitignore contains matching ignore entries, but repository tracking could not be confirmed locally."
            add_check(checks, "sensitive_file_scan", "WARNING", detail)
            warnings.append(detail)
        else:
            detail = "Detected sensitive-looking files without full .gitignore coverage."
            add_check(checks, "sensitive_file_scan", "FAIL", detail)
            errors.append(detail)
    else:
        add_check(checks, "sensitive_file_scan", "PASS", "No .env, key, mnemonic, or secret-like files were detected.")

    overall_status = determine_overall_status(checks)
    result = {
        "overall_status": overall_status,
            "checked_directory": rel(DEMO_CURRENT),
            "files": {name: rel(path) for name, path in file_map.items()},
        "checks": checks,
        "computed_hashes": {
            "reportHash": computed_hashes["reportHash"],
            "evidenceBundleHash": computed_hashes["evidenceBundleHash"],
            "paymentAmountHash": computed_hashes["paymentAmountHash"],
            "tamperedReportHash": tampered_hash,
        },
        "payload_hashes": payload_hashes,
        "receipt_hashes": onchain_or_receipt_hashes,
        "context": {
            "contractAddress": contract_address,
            "submitProofTxHash": submit_receipt.get("submitProofTxHash"),
            "paymentTxHash": payment_receipt.get("tx_hash") or payload.get("paymentTxHash"),
            "agentWallet": agent_wallet,
            "taskId": payload.get("taskId"),
            "payment_hash_source": payment_hash_source,
            "verify_original_result": verify_original if verify_original is not None else doc_verify["verify_original"],
            "verify_tampered_result": online_verify["tampered_verify_result"]
            if online_verify["executed"]
            else doc_verify["verify_modified"],
        },
        "warnings": warnings,
        "errors": errors,
    }
    RESULT_PATH.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for check in checks:
        print(f"{check['status']} {check['name']}: {check['details']}")
    print(f"overall_status: {overall_status}")
    print(f"reportHash: {computed_hashes['reportHash']}")
    print(f"evidenceBundleHash: {computed_hashes['evidenceBundleHash']}")
    print(f"paymentAmountHash: {computed_hashes['paymentAmountHash']}")
    print(f"tamperedReportHash: {tampered_hash}")


if __name__ == "__main__":
    main()
