from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import typer

from flowjudge.baseline.naive import naive_overall
from flowjudge.capture.reader import load_har, load_jsonl
from flowjudge.generate.pytest_gen import render_test_module
from flowjudge.infer.pipeline import infer_snapshots
from flowjudge.judge.engine import judge_snapshots, overall, snapshot_from_response
from flowjudge.judge.whitelist import load_optional_paths
from flowjudge.models import EndpointKey, FieldEvidence, Judgment
from flowjudge.report.html import render_html
from flowjudge.sanitize import sanitize_record
from flowjudge.store.db import (
    init_db,
    load_snapshot,
    save_snapshot,
    snapshot_from_dict,
    snapshot_to_dict,
)

app = typer.Typer(add_completion=False)

_EXIT_CODES = {
    "compatible": 0,
    "breaking": 1,
    "inconclusive": 2,
}


def serialize_judgment(verdict: str, judgments: list) -> dict:
    return {
        "overall": verdict,
        "judgments": [_judgment_to_dict(item) for item in judgments],
    }


@app.command()
def ingest(
    input: str = typer.Option(..., "--input"),
    out: str = typer.Option(..., "--out"),
) -> None:
    rows = _load_input(input)
    sanitized = [sanitize_record(row) for row in rows]
    _write_jsonl(out, sanitized)


@app.command()
def infer(
    input: str = typer.Option(..., "--input"),
    out: str = typer.Option(..., "--out"),
) -> None:
    records = load_jsonl(input)
    snapshots = infer_snapshots(records)
    Path(out).write_text(
        json.dumps([snapshot_to_dict(item) for item in snapshots], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@app.command()
def snapshot(
    input: str = typer.Option(..., "--input"),
    name: str = typer.Option(..., "--name"),
    db: str = typer.Option(..., "--db"),
) -> None:
    payload = json.loads(Path(input).read_text(encoding="utf-8"))
    snapshots = [snapshot_from_dict(item) for item in payload]
    init_db(db)
    if len(snapshots) == 1:
        save_snapshot(db, replace(snapshots[0], snapshot_id=name))
        return
    for item in snapshots:
        snapshot_id = (
            f"{name}::{item.endpoint.method}::{item.endpoint.path_template}::{item.endpoint.status}"
        )
        save_snapshot(db, replace(item, snapshot_id=snapshot_id))


@app.command()
def judge(
    old: str = typer.Option(..., "--old"),
    db: str = typer.Option(..., "--db"),
    out: str = typer.Option(..., "--out"),
    new: str | None = typer.Option(None, "--new"),
    response: str | None = typer.Option(None, "--response"),
    optional: str | None = typer.Option(None, "--optional"),
) -> None:
    payload, verdict = _run_judge(
        old=old, new=new, response=response, db=db, optional=optional
    )
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    raise typer.Exit(_EXIT_CODES[verdict])


@app.command()
def baseline(
    old: str = typer.Option(..., "--old"),
    new: str = typer.Option(..., "--new"),
    db: str = typer.Option(..., "--db"),
    out: str = typer.Option(..., "--out"),
) -> None:
    old_snap = load_snapshot(db, old)
    new_snap = load_snapshot(db, new)
    verdict = naive_overall(old_snap, new_snap)
    payload = {"overall": verdict, "judgments": []}
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    raise typer.Exit(1 if verdict == "breaking" else 0)


@app.command()
def report(
    judgment: str = typer.Option(..., "--judgment"),
    out: str = typer.Option(..., "--out"),
) -> None:
    payload = json.loads(Path(judgment).read_text(encoding="utf-8"))
    Path(out).write_text(render_html(payload), encoding="utf-8")


@app.command()
def compare(
    out: str = typer.Option(..., "--out"),
) -> None:
    from flowjudge.report.compare import render_markdown

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(render_markdown(), encoding="utf-8")


@app.command()
def generate(
    snapshot: str = typer.Option(..., "--snapshot"),
    db: str = typer.Option(..., "--db"),
    out: str = typer.Option(..., "--out"),
) -> None:
    snap = load_snapshot(db, snapshot)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(render_test_module(snap), encoding="utf-8")


def _load_input(path: str) -> list[dict]:
    suffix = Path(path).suffix.lower()
    if suffix == ".har":
        return load_har(path)
    return load_jsonl(path)


def _write_jsonl(path: str, rows: list[dict]) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _run_judge(
    old: str,
    new: str | None,
    response: str | None,
    db: str,
    optional: str | None = None,
) -> tuple[dict, str]:
    old_snap = _load_snapshot_or_none(db, old)
    if old_snap is None:
        judgment = _missing_snapshot(old, None)
        payload = serialize_judgment("inconclusive", [judgment])
        return payload, "inconclusive"

    if response:
        body = json.loads(Path(response).read_text(encoding="utf-8"))
        new_snap = snapshot_from_response(old_snap.endpoint, body)
    elif new:
        new_snap = _load_snapshot_or_none(db, new)
        if new_snap is None:
            judgment = _missing_snapshot(old, old_snap.endpoint)
            payload = serialize_judgment("inconclusive", [judgment])
            return payload, "inconclusive"
        if new_snap.endpoint != old_snap.endpoint:
            judgment = _missing_snapshot(old, new_snap.endpoint)
            payload = serialize_judgment("inconclusive", [judgment])
            return payload, "inconclusive"
    else:
        raise typer.BadParameter("必须提供 --new 或 --response")

    optional_paths = load_optional_paths(optional) if optional else None
    judgments = judge_snapshots(old_snap, new_snap, optional_paths=optional_paths)
    verdict = overall(judgments)
    return serialize_judgment(verdict, judgments), verdict


def _load_snapshot_or_none(db: str, snapshot_id: str):
    try:
        return load_snapshot(db, snapshot_id)
    except KeyError:
        return None


def _missing_snapshot(old_id: str, endpoint: EndpointKey | None) -> Judgment:
    key = endpoint or EndpointKey(method="GET", path_template="/", status=0)
    return Judgment(
        verdict="inconclusive",
        endpoint=key,
        field_path=None,
        reason=f"缺失快照: {old_id}",
        old_evidence=None,
        new_types=None,
    )


def _judgment_to_dict(item: Judgment) -> dict:
    return {
        "verdict": item.verdict,
        "endpoint": {
            "method": item.endpoint.method,
            "path_template": item.endpoint.path_template,
            "status": item.endpoint.status,
        },
        "field_path": None if item.field_path is None else list(item.field_path),
        "reason": item.reason,
        "old_evidence": _evidence_to_dict(item.old_evidence),
        "new_types": None if item.new_types is None else sorted(item.new_types),
    }


def _evidence_to_dict(evidence: FieldEvidence | None) -> dict | None:
    if evidence is None:
        return None
    return {
        "path": list(evidence.path),
        "occurrences": evidence.occurrences,
        "total_samples": evidence.total_samples,
        "types": sorted(evidence.types),
        "example_values": list(evidence.example_values),
    }
