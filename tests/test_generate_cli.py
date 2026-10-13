from pathlib import Path

from typer.testing import CliRunner

from flowjudge.cli import app


def test_generate_writes_pytest_module(tmp_path):
    runner = CliRunner()
    old_json = tmp_path / "old.json"
    db = tmp_path / "t.db"
    out = tmp_path / "test_contract_users.py"
    assert (
        runner.invoke(
            app,
            ["ingest", "--input", "fixtures/s2_true_break_old.jsonl", "--out", str(tmp_path / "o.jsonl")],
        ).exit_code
        == 0
    )
    assert (
        runner.invoke(app, ["infer", "--input", str(tmp_path / "o.jsonl"), "--out", str(old_json)]).exit_code
        == 0
    )
    assert (
        runner.invoke(app, ["snapshot", "--input", str(old_json), "--name", "old20", "--db", str(db)]).exit_code
        == 0
    )
    r = runner.invoke(
        app,
        ["generate", "--snapshot", "old20", "--db", str(db), "--out", str(out)],
    )
    assert r.exit_code == 0, r.output
    src = Path(out).read_text(encoding="utf-8")
    assert "def test_contract_" in src
    assert "/users/{id}" in src
