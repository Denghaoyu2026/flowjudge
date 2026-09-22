from __future__ import annotations

import json
from typing import Any


def load_jsonl(path: str) -> list[dict]:
    rows: list[dict] = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            rec = json.loads(line)
            rows.append(_normalize_record(rec))
    return rows


def load_har(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        har = json.load(fh)
    entries = har.get("log", {}).get("entries", [])
    return [_record_from_har_entry(entry) for entry in entries]


def _normalize_record(rec: dict) -> dict:
    return {
        "method": str(rec.get("method", "")).upper(),
        "url": rec.get("url", ""),
        "status": int(rec.get("status", 0)),
        "request_headers": dict(rec.get("request_headers") or {}),
        "response_headers": dict(rec.get("response_headers") or {}),
        "request_json": rec.get("request_json"),
        "response_json": rec.get("response_json"),
    }


def _headers_from_har(headers: Any) -> dict[str, str]:
    out: dict[str, str] = {}
    if not isinstance(headers, list):
        return out
    for item in headers:
        if not isinstance(item, dict):
            continue
        name = item.get("name")
        if name is None:
            continue
        out[str(name)] = str(item.get("value", ""))
    return out


def _parse_json_body(mime_type: str | None, text: str | None) -> object | None:
    if not text:
        return None
    if mime_type is None or "json" not in mime_type.lower():
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def _record_from_har_entry(entry: dict) -> dict:
    request = entry.get("request") or {}
    response = entry.get("response") or {}
    post = request.get("postData") or {}
    content = response.get("content") or {}
    return {
        "method": str(request.get("method", "")).upper(),
        "url": request.get("url", ""),
        "status": int(response.get("status", 0)),
        "request_headers": _headers_from_har(request.get("headers")),
        "response_headers": _headers_from_har(response.get("headers")),
        "request_json": _parse_json_body(post.get("mimeType"), post.get("text")),
        "response_json": _parse_json_body(content.get("mimeType"), content.get("text")),
    }
