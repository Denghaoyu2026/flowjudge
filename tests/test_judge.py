from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall


def test_s1_inconclusive_not_breaking():
    old = infer_snapshots(load_jsonl("fixtures/s1_optional_email_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s1_optional_email_new.jsonl"))[0]
    js = judge_snapshots(old, new)
    assert overall(js) == "inconclusive"
    assert all(j.verdict != "breaking" for j in js)


def test_s2_breaking_on_deleted_email():
    old = infer_snapshots(load_jsonl("fixtures/s2_true_break_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s2_true_break_new.jsonl"))[0]
    js = judge_snapshots(old, new)
    assert overall(js) == "breaking"
    email = next(j for j in js if j.field_path == ("email",))
    assert email.verdict == "breaking"
    assert email.old_evidence is not None
    assert email.old_evidence.occurrences == 20


def test_s3_compatible_added_field():
    old = infer_snapshots(load_jsonl("fixtures/s3_compatible_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s3_compatible_new.jsonl"))[0]
    assert overall(judge_snapshots(old, new)) == "compatible"


def test_s4_type_break():
    old = infer_snapshots(load_jsonl("fixtures/s4_type_break_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s4_type_break_new.jsonl"))[0]
    assert overall(judge_snapshots(old, new)) == "breaking"
