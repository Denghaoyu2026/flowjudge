from typer.testing import CliRunner

from flowjudge.cli import app


def test_cli_s1_and_s5(tmp_path):
    runner = CliRunner()
    san = tmp_path / "san.jsonl"
    r = runner.invoke(app, ["ingest", "--input", "fixtures/s5_secret.har", "--out", str(san)])
    assert r.exit_code == 0
    assert "secret-token-xyz" not in san.read_text(encoding="utf-8")

    old_json = tmp_path / "old.json"
    new_json = tmp_path / "new.json"
    db = tmp_path / "t.db"
    assert runner.invoke(app, ["ingest", "--input", "fixtures/s1_optional_email_old.jsonl", "--out", str(tmp_path / "o.jsonl")]).exit_code == 0
    assert runner.invoke(app, ["ingest", "--input", "fixtures/s1_optional_email_new.jsonl", "--out", str(tmp_path / "n.jsonl")]).exit_code == 0
    assert runner.invoke(app, ["infer", "--input", str(tmp_path / "o.jsonl"), "--out", str(old_json)]).exit_code == 0
    assert runner.invoke(app, ["infer", "--input", str(tmp_path / "n.jsonl"), "--out", str(new_json)]).exit_code == 0
    assert runner.invoke(app, ["snapshot", "--input", str(old_json), "--name", "old", "--db", str(db)]).exit_code == 0
    assert runner.invoke(app, ["snapshot", "--input", str(new_json), "--name", "new", "--db", str(db)]).exit_code == 0
    outj = tmp_path / "j.json"
    r = runner.invoke(app, ["judge", "--old", "old", "--new", "new", "--db", str(db), "--out", str(outj)])
    assert r.exit_code == 2
    html = tmp_path / "r.html"
    assert runner.invoke(app, ["report", "--judgment", str(outj), "--out", str(html)]).exit_code == 0
    assert "inconclusive" in html.read_text(encoding="utf-8")
    r2 = runner.invoke(app, ["baseline", "--old", "old", "--new", "new", "--db", str(db), "--out", str(tmp_path / "b.json")])
    assert r2.exit_code == 1
