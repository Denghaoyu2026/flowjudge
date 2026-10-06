from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall


def test_new_high_confidence_request_field_is_breaking():
    old = infer_snapshots(load_jsonl("fixtures/s7_request_break_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s7_request_break_new.jsonl"))[0]
    coupon = next(f for f in new.fields if f.path == ("$request", "coupon"))
    assert coupon.confidence == "high"
    assert coupon.presence == 1.0
    js = judge_snapshots(old, new)
    assert overall(js) == "breaking"
    hit = next(j for j in js if j.field_path == ("$request", "coupon"))
    assert hit.verdict == "breaking"
    assert "请求" in hit.reason


def test_response_rules_do_not_treat_removed_request_field_as_breaking():
    old = infer_snapshots(load_jsonl("fixtures/s7_request_break_new.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s7_request_break_old.jsonl"))[0]
    js = judge_snapshots(old, new)
    assert overall(js) != "breaking"
    assert all(j.field_path != ("$request", "coupon") or j.verdict != "breaking" for j in js)
