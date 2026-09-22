from flowjudge.baseline.naive import naive_overall
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall


def test_s1_naive_false_positive():
    old = infer_snapshots(load_jsonl("fixtures/s1_optional_email_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s1_optional_email_new.jsonl"))[0]
    assert naive_overall(old, new) == "breaking"
    assert overall(judge_snapshots(old, new)) == "inconclusive"
