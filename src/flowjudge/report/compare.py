from __future__ import annotations

from flowjudge.baseline.naive import naive_overall
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall

# 真值：该场景对客户端是否构成破坏性变更。
CASES: list[tuple[str, str, str, str]] = [
    ("S1 可选 email n=5", "fixtures/s1_optional_email_old.jsonl", "fixtures/s1_optional_email_new.jsonl", "not_breaking"),
    ("S2 删除 email n=20", "fixtures/s2_true_break_old.jsonl", "fixtures/s2_true_break_new.jsonl", "breaking"),
    ("S3 新增 avatar", "fixtures/s3_compatible_old.jsonl", "fixtures/s3_compatible_new.jsonl", "not_breaking"),
    ("S4 id 类型破坏", "fixtures/s4_type_break_old.jsonl", "fixtures/s4_type_break_new.jsonl", "breaking"),
    ("S6 n=7 仍不足", "fixtures/s6_n7_optional_old.jsonl", "fixtures/s6_n7_optional_new.jsonl", "not_breaking"),
    ("S6 n=8 达阈值", "fixtures/s6_n8_required_old.jsonl", "fixtures/s6_n8_required_new.jsonl", "breaking"),
    ("S7 请求新增 coupon", "fixtures/s7_request_break_old.jsonl", "fixtures/s7_request_break_new.jsonl", "breaking"),
]


def predict_flowjudge(old_path: str, new_path: str) -> str:
    old = infer_snapshots(load_jsonl(old_path))[0]
    new = infer_snapshots(load_jsonl(new_path))[0]
    verdict = overall(judge_snapshots(old, new))
    return "breaking" if verdict == "breaking" else "not_breaking"


def predict_naive(old_path: str, new_path: str) -> str:
    old = infer_snapshots(load_jsonl(old_path))[0]
    new = infer_snapshots(load_jsonl(new_path))[0]
    verdict = naive_overall(old, new)
    return "breaking" if verdict == "breaking" else "not_breaking"


def evaluate(predict) -> dict[str, float | int]:
    tp = fp = tn = fn = 0
    for _name, old_path, new_path, truth in CASES:
        pred = predict(old_path, new_path)
        if truth == "breaking" and pred == "breaking":
            tp += 1
        elif truth == "not_breaking" and pred == "breaking":
            fp += 1
        elif truth == "not_breaking" and pred == "not_breaking":
            tn += 1
        else:
            fn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": precision,
        "recall": recall,
    }


def render_markdown() -> str:
    rows = [
        "| 场景 | 真值 | Naive | FlowJudge |",
        "|---|---|---|---|",
    ]
    details: list[tuple[str, str, str, str]] = []
    for name, old_path, new_path, truth in CASES:
        naive = predict_naive(old_path, new_path)
        fj = predict_flowjudge(old_path, new_path)
        details.append((name, truth, naive, fj))
        rows.append(f"| {name} | {truth} | {naive} | {fj} |")
    naive_m = evaluate(predict_naive)
    fj_m = evaluate(predict_flowjudge)
    lines = [
        "# API 版本对照（精确率 / 召回率）",
        "",
        "把 `breaking` 当正类。`inconclusive` 计为 not_breaking：拒绝误报，不抢召回。",
        "",
        *rows,
        "",
        "| 方法 | TP | FP | TN | FN | 精确率 | 召回率 |",
        "|---|---|---|---|---|---|---|",
        (
            f"| Naive | {naive_m['tp']} | {naive_m['fp']} | {naive_m['tn']} | {naive_m['fn']} "
            f"| {naive_m['precision']:.2f} | {naive_m['recall']:.2f} |"
        ),
        (
            f"| FlowJudge | {fj_m['tp']} | {fj_m['fp']} | {fj_m['tn']} | {fj_m['fn']} "
            f"| {fj_m['precision']:.2f} | {fj_m['recall']:.2f} |"
        ),
        "",
        "S1 / S6(n=7) 是 Naive 误报、FlowJudge 正确拒绝的主对照。S7 请求新增必填是 Naive 漏报（基线只看旧响应字段）。",
        "",
    ]
    return "\n".join(lines)
