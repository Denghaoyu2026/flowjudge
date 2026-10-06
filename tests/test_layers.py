from pathlib import Path

from flowjudge.baseline import naive as naive_mod


def test_capture_still_isolated_from_infer_and_judge():
    root = Path("src/flowjudge/capture")
    blob = "\n".join(p.read_text(encoding="utf-8") for p in root.glob("*.py"))
    assert "flowjudge.infer" not in blob
    assert "flowjudge.judge" not in blob


def test_naive_does_not_call_classify():
    src = Path(naive_mod.__file__).read_text(encoding="utf-8")
    assert "classify" not in src
    assert "flowjudge.infer" not in src
    assert "flowjudge.judge" not in src


def test_judge_does_not_import_capture():
    src = Path("src/flowjudge/judge/engine.py").read_text(encoding="utf-8")
    assert "flowjudge.capture" not in src
