from flowjudge.capture.reader import load_jsonl
from flowjudge.generate.pytest_gen import render_test_module
from flowjudge.infer.pipeline import infer_snapshots


def test_renders_function_name():
    snap = infer_snapshots(load_jsonl("fixtures/s2_true_break_old.jsonl"))[0]
    src = render_test_module(snap)
    assert "def test_contract_" in src
    assert "/users/{id}" in src
