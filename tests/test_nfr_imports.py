from pathlib import Path


def test_capture_does_not_import_infer_or_judge():
    root = Path("src/flowjudge/capture")
    blob = "\n".join(p.read_text(encoding="utf-8") for p in root.glob("*.py"))
    assert "flowjudge.infer" not in blob
    assert "flowjudge.judge" not in blob
