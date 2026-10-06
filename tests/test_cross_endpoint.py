from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots


def test_same_field_across_endpoints_can_raise_confidence():
    snaps = infer_snapshots(load_jsonl("fixtures/s8_cross_endpoint.jsonl"))
    by_path = {s.endpoint.path_template: s for s in snaps}
    users = by_path["/users/{id}"]
    profile = by_path["/profile/{id}"]
    u_email = next(f for f in users.fields if f.path == ("email",))
    p_email = next(f for f in profile.fields if f.path == ("email",))
    assert users.sample_count == 5
    assert profile.sample_count == 5
    assert u_email.presence == 1.0
    assert p_email.presence == 1.0
    assert u_email.confidence == "high"
    assert p_email.confidence == "high"
