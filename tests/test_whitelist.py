from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall
from flowjudge.judge.whitelist import load_optional_paths


def test_whitelist_skips_declared_optional_field():
    old = infer_snapshots(load_jsonl("fixtures/s2_true_break_old.jsonl"))[0]
    new = infer_snapshots(load_jsonl("fixtures/s2_true_break_new.jsonl"))[0]
    assert overall(judge_snapshots(old, new)) == "breaking"
    optional = load_optional_paths("fixtures/optional_email.txt")
    js = judge_snapshots(old, new, optional_paths=optional)
    assert overall(js) == "compatible"
    assert all(j.field_path != ("email",) for j in js)
