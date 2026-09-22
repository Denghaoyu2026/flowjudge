from __future__ import annotations

from copy import deepcopy
from typing import Any

SENSITIVE_KEYS: frozenset[str] = frozenset(
    {
        "authorization",
        "cookie",
        "set-cookie",
        "x-api-key",
        "token",
        "access_token",
        "refresh_token",
        "password",
        "secret",
        "api_key",
        "passwd",
    }
)

_HEADER_FIELDS = ("request_headers", "response_headers")
_JSON_FIELDS = ("request_json", "response_json")


def _is_sensitive(key: str) -> bool:
    return key.casefold() in SENSITIVE_KEYS


def mask_headers(headers: dict[str, str]) -> dict[str, str]:
    return {k: ("***" if _is_sensitive(k) else v) for k, v in headers.items()}


def mask_json(value: object) -> object:
    if isinstance(value, dict):
        out: dict[Any, Any] = {}
        for k, v in value.items():
            if isinstance(k, str) and _is_sensitive(k):
                out[k] = "***"
            else:
                out[k] = mask_json(v)
        return out
    if isinstance(value, list):
        return [mask_json(item) for item in value]
    return value


def sanitize_record(record: dict) -> dict:
    out = deepcopy(record)
    for field in _HEADER_FIELDS:
        if field in out and isinstance(out[field], dict):
            out[field] = mask_headers(out[field])
    for field in _JSON_FIELDS:
        if field in out:
            out[field] = mask_json(out[field])
    return out
