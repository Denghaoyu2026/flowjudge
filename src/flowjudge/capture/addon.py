from __future__ import annotations

import json
from pathlib import Path

try:
    from mitmproxy import http  # noqa: F401
except Exception:
    http = None  # type: ignore[assignment]


class FlowDumpAddon:
    def __init__(self, out_path: str) -> None:
        self.out_path = out_path

    def response(self, flow) -> None:
        if getattr(flow, "response", None) is None:
            return
        record = {
            "method": str(getattr(flow.request, "method", "")).upper(),
            "url": getattr(flow.request, "pretty_url", None) or getattr(flow.request, "url", ""),
            "status": int(getattr(flow.response, "status_code", 0)),
            "request_headers": _headers(getattr(flow.request, "headers", {})),
            "response_headers": _headers(getattr(flow.response, "headers", {})),
            "request_json": _parse_body(getattr(flow.request, "text", None)),
            "response_json": _parse_body(getattr(flow.response, "text", None)),
        }
        path = Path(self.out_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def _headers(raw) -> dict[str, str]:
    if hasattr(raw, "items"):
        return {str(k): str(v) for k, v in raw.items()}
    return {}


def _parse_body(text: str | None) -> object | None:
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None
