from flowjudge.report.html import render_html


def test_debug_report_includes_evidence_and_why_not_inconclusive():
    payload = {
        "overall": "breaking",
        "judgments": [
            {
                "verdict": "breaking",
                "endpoint": {
                    "method": "GET",
                    "path_template": "/users/{id}",
                    "status": 200,
                },
                "field_path": ["email"],
                "reason": "高置信必填字段缺失",
                "old_evidence": {
                    "path": ["email"],
                    "occurrences": 20,
                    "total_samples": 20,
                    "types": ["string"],
                    "example_values": ["a@b.c"],
                },
                "new_types": None,
            }
        ],
    }
    html = render_html(payload)
    assert "<html" in html.lower()
    assert "overall" in html.lower() or "总判定" in html
    assert "breaking" in html
    assert "email" in html
    assert "20" in html
    assert "高置信必填字段缺失" in html
    assert "为何不是 inconclusive" in html or "判定说明" in html
    assert "GET" in html
    assert "/users/{id}" in html
