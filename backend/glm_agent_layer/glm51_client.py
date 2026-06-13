from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Dict, Optional


DEFAULT_GLM_BACKEND = "auto"
DEFAULT_ZAI_BASE_URL = "https://api.z.ai/api/paas/v4"
DEFAULT_ZAI_MODEL = "glm-5.1"
DEFAULT_HF_MODEL = "zai-org/GLM-5.1"

_LAST_CALL_INFO: Dict[str, Any] = {
    "backend": "fallback",
    "status": "not_called",
    "message": "No GLM backend call attempted yet.",
    "model": DEFAULT_ZAI_MODEL,
    "base_url": DEFAULT_ZAI_BASE_URL,
    "zai_api_attempted": False,
    "huggingface_attempted": False,
    "fallback_used": False,
    "error_summary": "",
}


def get_glm_config() -> Dict[str, str]:
    return {
        "backend": (os.getenv("GLM_BACKEND", DEFAULT_GLM_BACKEND).strip() or DEFAULT_GLM_BACKEND).lower(),
        "zai_api_key": os.getenv("ZAI_API_KEY", "").strip(),
        "zai_base_url": os.getenv("ZAI_BASE_URL", DEFAULT_ZAI_BASE_URL).rstrip("/"),
        "zai_model": os.getenv("ZAI_MODEL", DEFAULT_ZAI_MODEL).strip() or DEFAULT_ZAI_MODEL,
        "hf_token": os.getenv("HF_TOKEN", "").strip(),
        "hf_model": os.getenv("HF_MODEL", DEFAULT_HF_MODEL).strip() or DEFAULT_HF_MODEL,
    }


def get_last_call_info() -> Dict[str, Any]:
    return dict(_LAST_CALL_INFO)


def _set_last_call_info(**kwargs: Any) -> None:
    _LAST_CALL_INFO.update(kwargs)


def _reset_last_call_info(config: Dict[str, str]) -> None:
    _LAST_CALL_INFO.clear()
    _LAST_CALL_INFO.update(
        {
            "backend": "fallback",
            "status": "not_called",
            "message": "No GLM backend call attempted yet.",
            "model": config["zai_model"],
            "base_url": config["zai_base_url"],
            "zai_api_attempted": False,
            "huggingface_attempted": False,
            "fallback_used": False,
            "error_summary": "",
        }
    )


def _call_with_openai_sdk(
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> Optional[str]:
    try:
        from openai import OpenAI  # type: ignore
    except ImportError:
        return None

    try:
        client = OpenAI(api_key=api_key, base_url=base_url)
        response = client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content
        return content if isinstance(content, str) else None
    except Exception:
        return None


def _call_zai_with_urllib(
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> str:
    endpoint = f"{base_url}/chat/completions"
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        response_data = json.loads(response.read().decode("utf-8"))
    return response_data["choices"][0]["message"]["content"]


def _merge_prompt(system_prompt: str, user_prompt: str) -> str:
    return (
        f"System:\n{system_prompt}\n\n"
        f"User:\n{user_prompt}\n\n"
        "Please return strict JSON only."
    )


def _extract_hf_text(response_json: Any) -> str:
    if isinstance(response_json, list) and response_json:
        first = response_json[0]
        if isinstance(first, dict) and isinstance(first.get("generated_text"), str):
            return first["generated_text"]
    if isinstance(response_json, dict):
        if isinstance(response_json.get("generated_text"), str):
            return response_json["generated_text"]
        if "error" in response_json:
            raise RuntimeError(str(response_json["error"]))
        if "estimated_time" in response_json:
            raise RuntimeError(f"Model loading or hosted inference unavailable. estimated_time={response_json['estimated_time']}")
    raise RuntimeError("Unexpected Hugging Face response shape.")


def _call_huggingface_with_urllib(
    hf_token: str,
    hf_model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> str:
    endpoint = f"https://api-inference.huggingface.co/models/{hf_model}"
    payload = {
        "inputs": _merge_prompt(system_prompt, user_prompt),
        "parameters": {
            "max_new_tokens": 1024,
            "temperature": temperature,
            "return_full_text": False,
        },
    }
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {hf_token}",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        response_json = json.loads(response.read().decode("utf-8"))
    return _extract_hf_text(response_json)


def _safe_hf_http_message(exc: urllib.error.HTTPError) -> str:
    if exc.code == 401:
        return "HF token authentication failed."
    if exc.code == 403:
        return "HF token lacks permission or model is gated."
    if exc.code == 404:
        return "model not found or endpoint unavailable."
    if exc.code == 503:
        return "model loading or hosted inference unavailable."
    return f"Hugging Face HTTP error {exc.code}: {exc.reason}"


def _attempt_zai(
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> Optional[str]:
    _set_last_call_info(zai_api_attempted=True)
    content = _call_with_openai_sdk(api_key, base_url, model, system_prompt, user_prompt, temperature)
    if content is not None:
        return content
    return _call_zai_with_urllib(api_key, base_url, model, system_prompt, user_prompt, temperature)


def _attempt_huggingface(
    hf_token: str,
    hf_model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
) -> str:
    _set_last_call_info(huggingface_attempted=True)
    return _call_huggingface_with_urllib(hf_token, hf_model, system_prompt, user_prompt, temperature)


def _mark_fallback(status: str, message: str, model: str, base_url: str, error_summary: str) -> None:
    _set_last_call_info(
        backend="fallback",
        status=status,
        message=message,
        model=model,
        base_url=base_url,
        fallback_used=True,
        error_summary=error_summary,
    )


def call_glm51(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> Optional[str]:
    config = get_glm_config()
    _reset_last_call_info(config)
    backend = config["backend"]

    if backend == "fallback":
        _mark_fallback(
            status="skipped_missing_token",
            message="GLM_BACKEND is set to fallback. Deterministic demo output will be used.",
            model=config["zai_model"],
            base_url=config["zai_base_url"],
            error_summary="Fallback selected explicitly by configuration.",
        )
        return None

    if backend in {"auto", "zai_api"}:
        if not config["zai_api_key"]:
            if backend == "zai_api":
                _mark_fallback(
                    status="skipped_missing_token",
                    message="ZAI_API_KEY is not set. Falling back to deterministic demo output.",
                    model=config["zai_model"],
                    base_url=config["zai_base_url"],
                    error_summary="ZAI_API_KEY is missing.",
                )
                return None
        else:
            try:
                content = _attempt_zai(
                    api_key=config["zai_api_key"],
                    base_url=config["zai_base_url"],
                    model=config["zai_model"],
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                )
                _set_last_call_info(
                    backend="zai_api",
                    status="called",
                    message="GLM-5.1 call succeeded through Z.AI API.",
                    model=config["zai_model"],
                    base_url=config["zai_base_url"],
                    fallback_used=False,
                    error_summary="",
                )
                return content
            except urllib.error.HTTPError as exc:
                zai_error = f"Z.AI HTTP {exc.code}: {exc.reason}"
                if backend == "zai_api":
                    _mark_fallback(
                        status="error_fallback",
                        message=f"HTTP error while calling Z.AI GLM-5.1: {exc.code} {exc.reason}",
                        model=config["zai_model"],
                        base_url=config["zai_base_url"],
                        error_summary=zai_error,
                    )
                    return None
            except urllib.error.URLError as exc:
                zai_error = f"Z.AI network error: {exc.reason}"
                if backend == "zai_api":
                    _mark_fallback(
                        status="error_fallback",
                        message=f"Network error while calling Z.AI GLM-5.1: {exc.reason}",
                        model=config["zai_model"],
                        base_url=config["zai_base_url"],
                        error_summary=zai_error,
                    )
                    return None
            except Exception as exc:
                zai_error = f"Z.AI unexpected error: {exc}"
                if backend == "zai_api":
                    _mark_fallback(
                        status="error_fallback",
                        message=f"Unexpected error while calling Z.AI GLM-5.1: {exc}",
                        model=config["zai_model"],
                        base_url=config["zai_base_url"],
                        error_summary=zai_error,
                    )
                    return None
        if backend == "auto":
            zai_error = _LAST_CALL_INFO.get("error_summary", "")
    else:
        zai_error = ""

    if backend in {"auto", "huggingface_glm51"}:
        if not config["hf_token"]:
            if backend == "huggingface_glm51":
                _mark_fallback(
                    status="skipped_missing_token",
                    message="HF_TOKEN is not set. Falling back to deterministic demo output.",
                    model=config["hf_model"],
                    base_url=f"https://api-inference.huggingface.co/models/{config['hf_model']}",
                    error_summary="HF_TOKEN is missing.",
                )
                return None
        else:
            try:
                content = _attempt_huggingface(
                    hf_token=config["hf_token"],
                    hf_model=config["hf_model"],
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=temperature,
                )
                _set_last_call_info(
                    backend="huggingface_glm51",
                    status="called",
                    message="GLM-5.1 call succeeded through Hugging Face hosted inference.",
                    model=config["hf_model"],
                    base_url=f"https://api-inference.huggingface.co/models/{config['hf_model']}",
                    fallback_used=False,
                    error_summary="",
                )
                return content
            except urllib.error.HTTPError as exc:
                hf_error = _safe_hf_http_message(exc)
                _mark_fallback(
                    status="error_fallback",
                    message=f"Hugging Face backend failed with HTTP {exc.code}.",
                    model=config["hf_model"],
                    base_url=f"https://api-inference.huggingface.co/models/{config['hf_model']}",
                    error_summary=hf_error if backend == "huggingface_glm51" else "; ".join(filter(None, [zai_error, hf_error])),
                )
                return None
            except urllib.error.URLError as exc:
                hf_error = f"Hugging Face network error: {exc.reason}"
                _mark_fallback(
                    status="error_fallback",
                    message=f"Network error while calling Hugging Face GLM backend: {exc.reason}",
                    model=config["hf_model"],
                    base_url=f"https://api-inference.huggingface.co/models/{config['hf_model']}",
                    error_summary=hf_error if backend == "huggingface_glm51" else "; ".join(filter(None, [zai_error, hf_error])),
                )
                return None
            except Exception as exc:
                hf_error = f"Hugging Face unexpected error: {exc}"
                _mark_fallback(
                    status="error_fallback",
                    message=f"Unexpected error while calling Hugging Face GLM backend: {exc}",
                    model=config["hf_model"],
                    base_url=f"https://api-inference.huggingface.co/models/{config['hf_model']}",
                    error_summary=hf_error if backend == "huggingface_glm51" else "; ".join(filter(None, [zai_error, hf_error])),
                )
                return None

    _mark_fallback(
        status="skipped_missing_token",
        message="No remote GLM backend could be attempted. Falling back to deterministic demo output.",
        model=config["hf_model"],
        base_url=f"https://api-inference.huggingface.co/models/{config['hf_model']}",
        error_summary="No usable token was configured for the selected backend.",
    )
    return None
