from __future__ import annotations

import json
import os
import ssl
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = ROOT / "docs" / "zai_connectivity_check.md"
DEFAULT_MODEL = "glm-5.1"


@dataclass
class CheckResult:
    test_name: str
    full_url: str
    model: str
    http_status: str
    result: str
    safe_error_summary: str


def mask_key(api_key: str) -> str:
    if not api_key:
        return "not_set"
    if len(api_key) <= 8:
        return "****"
    return f"{api_key[:4]}****{api_key[-4:]}"


def build_full_url(base_url: str) -> str:
    normalized = base_url.rstrip("/")
    return f"{normalized}/chat/completions"


def minimal_payload(model: str) -> Dict[str, Any]:
    return {
        "model": model,
        "messages": [
            {"role": "user", "content": "Reply with OK."},
        ],
        "temperature": 0.1,
        "max_tokens": 16,
    }


def extract_preview(response_json: Dict[str, Any]) -> str:
    model = response_json.get("model", "unknown")
    preview = ""
    try:
        preview = response_json["choices"][0]["message"]["content"]
    except Exception:
        preview = json.dumps(response_json, ensure_ascii=False)[:80]
    preview = str(preview).replace("\n", " ").strip()[:80]
    return f"Success: response model={model}, content_preview={preview}"


def classify_http_error(status_code: int) -> str:
    if status_code == 401:
        return "Authentication failed: check API key validity, account permissions, or endpoint-key mismatch."
    if status_code == 404:
        return "Endpoint or model path not found: check base URL and model name."
    return f"HTTP error {status_code}: request reached server but did not succeed."


def run_single_check(test_name: str, base_url: str, model: str, api_key: str) -> CheckResult:
    full_url = build_full_url(base_url)
    payload = json.dumps(minimal_payload(model)).encode("utf-8")
    request = urllib.request.Request(
        full_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=45, context=ssl.create_default_context()) as response:
            raw = response.read().decode("utf-8")
            body = json.loads(raw)
            preview = extract_preview(body)
            return CheckResult(
                test_name=test_name,
                full_url=full_url,
                model=model,
                http_status=str(response.status),
                result="PASS",
                safe_error_summary=preview,
            )
    except urllib.error.HTTPError as exc:
        return CheckResult(
            test_name=test_name,
            full_url=full_url,
            model=model,
            http_status=str(exc.code),
            result="FAIL",
            safe_error_summary=classify_http_error(exc.code),
        )
    except urllib.error.URLError as exc:
        return CheckResult(
            test_name=test_name,
            full_url=full_url,
            model=model,
            http_status="NETWORK_ERROR",
            result="FAIL",
            safe_error_summary=f"Network error: {exc.reason}",
        )
    except Exception as exc:  # pragma: no cover - defensive branch
        return CheckResult(
            test_name=test_name,
            full_url=full_url,
            model=model,
            http_status="UNEXPECTED_ERROR",
            result="FAIL",
            safe_error_summary=f"Unexpected error: {exc}",
        )


def print_table(results: List[CheckResult]) -> None:
    headers = ["test_name", "full_url", "model", "http_status", "result", "safe_error_summary"]
    rows = [[r.test_name, r.full_url, r.model, r.http_status, r.result, r.safe_error_summary] for r in results]
    widths = [len(header) for header in headers]
    for row in rows:
        widths = [max(width, len(str(cell))) for width, cell in zip(widths, row)]

    def fmt(row: List[str]) -> str:
        return " | ".join(str(cell).ljust(width) for cell, width in zip(row, widths))

    print(fmt(headers))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(fmt(row))


def build_conclusion(results: List[CheckResult], api_key_set: bool) -> str:
    if not api_key_set:
        return "No live connectivity test was executed because ZAI_API_KEY is not set."
    if any(r.result == "PASS" for r in results):
        return "At least one endpoint completed a real API response successfully."
    statuses = sorted({r.http_status for r in results})
    if statuses == ["401"]:
        return "All tested endpoints returned 401 Unauthorized. The request format is reaching the server, but authentication or permissions are failing."
    return "No tested endpoint succeeded. Review status codes, endpoint selection, model permissions, and API key validity."


def write_markdown(results: List[CheckResult], api_key: str, model: str) -> None:
    DOC_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    api_key_set = bool(api_key)
    endpoint_lines = "\n".join(f"- `{result.full_url}` -> `{result.http_status}`" for result in results)
    table_lines = [
        "| Test Name | Full URL | Model | HTTP Status | Result | Safe Error Summary |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for result in results:
        table_lines.append(
            f"| {result.test_name} | `{result.full_url}` | `{result.model}` | `{result.http_status}` | `{result.result}` | {result.safe_error_summary} |"
        )

    content = f"""# Z.AI Connectivity Check

## Run Time

- Run time: `{timestamp}`
- `ZAI_API_KEY` is set: `{api_key_set}`
- Key length: `{len(api_key)}`
- Key mask: `{mask_key(api_key)}`
- Model tested: `{model}`

## Endpoints Tested

- General endpoint without trailing slash normalization input
- General endpoint with trailing slash normalization input
- Coding endpoint without trailing slash normalization input
- Coding endpoint with trailing slash normalization input
- No `/v1` path was appended in this script

## Endpoint Results

{endpoint_lines}

## Detailed Results

{chr(10).join(table_lines)}

## Conclusion

{build_conclusion(results, api_key_set)}

## Suggested Next Steps

- Recreate a fresh API key in the Z.AI Open Platform.
- Confirm whether your account has general API permission, Coding Plan permission, or both.
- Confirm whether the correct endpoint is the general endpoint or the coding endpoint for your account.
- Re-copy the API key to ensure there is no trailing whitespace or newline.
- Contact Z.AI support or hackathon track staff to confirm account-side permissions if 401 continues.

## Security Note

- This script did not save the API key to any project file.
- The full Authorization header was never printed.
- The connectivity check did not modify `demo/current/` or any on-chain proof artifact.
"""
    DOC_PATH.write_text(content.rstrip() + "\n", encoding="utf-8")


def main() -> None:
    api_key = os.getenv("ZAI_API_KEY", "").strip()
    model = os.getenv("ZAI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL

    print(f"ZAI_API_KEY is set: {bool(api_key)}")
    print(f"ZAI_API_KEY length: {len(api_key)}")
    print(f"ZAI_API_KEY mask: {mask_key(api_key)}")
    print(f"Model: {model}")

    if not api_key:
        results = [
            CheckResult(
                test_name="skipped_missing_key",
                full_url="not_tested",
                model=model,
                http_status="SKIPPED",
                result="FAIL",
                safe_error_summary="ZAI_API_KEY is not set, so no live request was sent.",
            )
        ]
        print_table(results)
        write_markdown(results, api_key, model)
        return

    tests = [
        ("general_endpoint", "https://api.z.ai/api/paas/v4"),
        ("general_endpoint_trailing_slash", "https://api.z.ai/api/paas/v4/"),
        ("coding_endpoint", "https://api.z.ai/api/coding/paas/v4"),
        ("coding_endpoint_trailing_slash", "https://api.z.ai/api/coding/paas/v4/"),
    ]

    results = [run_single_check(name, base_url, model, api_key) for name, base_url in tests]
    print_table(results)
    write_markdown(results, api_key, model)


if __name__ == "__main__":
    main()
