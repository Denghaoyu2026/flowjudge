from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots


def test_s1_old_email_is_insufficient():
    recs = load_jsonl("fixtures/s1_optional_email_old.jsonl")
    snaps = infer_snapshots(recs)
    assert len(snaps) == 1
    snap = snaps[0]
    assert snap.endpoint.path_template == "/users/{id}"
    assert snap.sample_count == 5
    email = next(f for f in snap.fields if f.path == ("email",))
    assert email.confidence == "insufficient"
    assert email.presence == 1.0
