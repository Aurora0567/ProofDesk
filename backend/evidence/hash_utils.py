from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict


def normalize_text(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = "\n".join(line.rstrip() for line in normalized.split("\n"))
    return normalized.strip()


def sha256_hex(data: str) -> str:
    digest = hashlib.sha256(data.encode("utf-8")).hexdigest()
    return f"0x{digest}"


def hash_text_file(path: str) -> str:
    text = Path(path).read_text(encoding="utf-8")
    return sha256_hex(normalize_text(text))


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def hash_json_file(path: str) -> str:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return sha256_hex(_canonical_json(data))


def hash_dict(obj: Dict[str, Any]) -> str:
    return sha256_hex(_canonical_json(obj))
