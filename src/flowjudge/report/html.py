from __future__ import annotations

from html import escape


def render_html(payload: dict) -> str:
    overall = escape(str(payload.get("overall", "")))
    rows: list[str] = []
    for item in payload.get("judgments", []):
        rows.append(_render_judgment(item))
    body = "".join(rows) or "<p>无字段级判定（兼容演进或无差异）。</p>"
    return (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
        "<title>FlowJudge 判定报告</title>"
        f"{_css()}</head><body>"
        "<h1>FlowJudge 判定报告</h1>"
        f"<p class=\"overall {overall}\">总判定 overall: <strong>{overall}</strong></p>"
        f"{body}"
        "</body></html>"
    )


def _render_judgment(item: dict) -> str:
    verdict = escape(str(item.get("verdict", "")))
    reason = escape(str(item.get("reason", "")))
    path = item.get("field_path")
    path_text = escape(".".join(path) if isinstance(path, list) else str(path))
    endpoint = item.get("endpoint") or {}
    method = escape(str(endpoint.get("method", "")))
    template = escape(str(endpoint.get("path_template", "")))
    status = escape(str(endpoint.get("status", "")))
    evidence = item.get("old_evidence") or {}
    new_types = item.get("new_types")
    occ = evidence.get("occurrences")
    total = evidence.get("total_samples")
    types = ", ".join(str(t) for t in evidence.get("types") or [])
    examples = ", ".join(str(e) for e in evidence.get("example_values") or [])
    why = _why_not_inconclusive(item)
    new_types_text = "缺失" if new_types is None else ", ".join(str(t) for t in new_types)
    return (
        f"<section class=\"judgment {verdict}\">"
        f"<h2>{path_text or '(endpoint)'} · {verdict}</h2>"
        f"<p>endpoint: {method} {template} {status}</p>"
        f"<p>reason: {reason}</p>"
        "<h3>旧流量证据 old_evidence</h3>"
        "<ul>"
        f"<li>path: {escape('.'.join(evidence.get('path') or []) or path_text)}</li>"
        f"<li>occurrences: {escape(str(occ))}</li>"
        f"<li>total_samples: {escape(str(total))}</li>"
        f"<li>types: {escape(types)}</li>"
        f"<li>example_values: {escape(examples)}</li>"
        "</ul>"
        f"<p>新样本类型 new_types: {escape(new_types_text)}</p>"
        "<h3>判定说明（为何是 / 不是 inconclusive）</h3>"
        f"<p>{escape(why)}</p>"
        "</section>"
    )


def _why_not_inconclusive(item: dict) -> str:
    verdict = item.get("verdict")
    evidence = item.get("old_evidence") or {}
    occ = evidence.get("occurrences")
    total = evidence.get("total_samples")
    if verdict == "inconclusive":
        return (
            "本条就是 inconclusive：样本不足或仅疑似必填，"
            "拒绝把合法缺席报成破坏性变更。"
        )
    if verdict == "compatible":
        return "字段仍在且类型可兼容，或属于兼容演进，无需 inconclusive。"
    if verdict == "breaking":
        if total is not None and occ is not None:
            return (
                f"旧样本 n={total} 且该字段出现 {occ} 次，达到高置信必填阈值"
                f"（默认 n≥8 且 presence=1.0），因此是 breaking 而不是 inconclusive。"
            )
        return "高置信必填条件已满足，因此是 breaking 而不是 inconclusive。"
    return "见 reason。"


def _css() -> str:
    return (
        "<style>"
        "body{font-family:sans-serif;max-width:880px;margin:24px auto;padding:0 16px;}"
        ".overall{padding:12px 16px;border-radius:8px;}"
        ".overall.breaking{background:#fde8e8;}"
        ".overall.inconclusive{background:#fff4d6;}"
        ".overall.compatible{background:#e7f6e7;}"
        "section.judgment{border:1px solid #ddd;border-radius:8px;padding:12px 16px;margin:16px 0;}"
        "section.breaking{border-color:#d9534f;}"
        "section.inconclusive{border-color:#f0ad4e;}"
        "</style>"
    )
