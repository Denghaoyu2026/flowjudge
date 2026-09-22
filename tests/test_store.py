from dataclasses import replace

from flowjudge.capture.reader import load_jsonl
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.store.db import init_db, load_snapshot, save_snapshot


def test_roundtrip(tmp_path):
    db = str(tmp_path / "t.db")
    init_db(db)
    snap = infer_snapshots(load_jsonl("fixtures/s2_true_break_old.jsonl"))[0]
    snap = replace(snap, snapshot_id="old20")
    save_snapshot(db, snap)
    got = load_snapshot(db, "old20")
    assert got.sample_count == 20
    email = next(f for f in got.fields if f.path == ("email",))
    assert email.confidence == "high"
