from flowjudge.baseline.naive import naive_overall
from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.confidence import classify
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall


def test_default_threshold_still_locks_n8():
    assert classify(7, 7) == "insufficient"
    assert classify(8, 8) == "high"


def test_n7_all_present_missing_in_new_is_inconclusive_naive_breaks():
    old = infer_snapshots(load_jsonl("fixtures/s6_n7_optional_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s6_n7_optional_new.jsonl"))[0]
    email = next(f for f in old.fields if f.path == ("email",))
    assert old.sample_count == 7
    assert email.presence == 1.0
    assert email.confidence == "insufficient"
    assert naive_overall(old, new) == "breaking"
    assert overall(judge_snapshots(old, new)) == "inconclusive"


def test_n8_all_present_missing_in_new_is_breaking():
    old = infer_snapshots(load_jsonl("fixtures/s6_n8_required_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s6_n8_required_new.jsonl"))[0]
    email = next(f for f in old.fields if f.path == ("email",))
    assert email.confidence == "high"
    assert overall(judge_snapshots(old, new)) == "breaking"
