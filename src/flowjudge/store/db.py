from __future__ import annotations

import json
import sqlite3

from flowjudge.models import (
    ContractSnapshot,
    EndpointKey,
    FieldEvidence,
    InferredField,
)


def init_db(path: str) -> None:
    with sqlite3.connect(path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS snapshots ("
            "snapshot_id TEXT PRIMARY KEY, "
            "payload TEXT NOT NULL)"
        )
        conn.commit()


def save_snapshot(path: str, snapshot: ContractSnapshot) -> None:
    if not snapshot.snapshot_id:
        raise ValueError("snapshot_id required")
    payload = json.dumps(snapshot_to_dict(snapshot), ensure_ascii=False)
    with sqlite3.connect(path) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO snapshots(snapshot_id, payload) VALUES (?, ?)",
            (snapshot.snapshot_id, payload),
        )
        conn.commit()


def load_snapshot(path: str, snapshot_id: str) -> ContractSnapshot:
    with sqlite3.connect(path) as conn:
        row = conn.execute(
            "SELECT payload FROM snapshots WHERE snapshot_id = ?",
            (snapshot_id,),
        ).fetchone()
    if row is None:
        raise KeyError(snapshot_id)
    return snapshot_from_dict(json.loads(row[0]))


def snapshot_to_dict(snapshot: ContractSnapshot) -> dict:
    return {
        "snapshot_id": snapshot.snapshot_id,
        "endpoint": {
            "method": snapshot.endpoint.method,
            "path_template": snapshot.endpoint.path_template,
            "status": snapshot.endpoint.status,
        },
        "sample_count": snapshot.sample_count,
        "fields": [_field_to_dict(field) for field in snapshot.fields],
        "created_at": snapshot.created_at,
    }


def _field_to_dict(field: InferredField) -> dict:
    return {
        "path": list(field.path),
        "presence": field.presence,
        "types": sorted(field.types),
        "confidence": field.confidence,
        "evidence": {
            "path": list(field.evidence.path),
            "occurrences": field.evidence.occurrences,
            "total_samples": field.evidence.total_samples,
            "types": sorted(field.evidence.types),
            "example_values": list(field.evidence.example_values),
        },
    }


def snapshot_from_dict(data: dict) -> ContractSnapshot:
    endpoint = data["endpoint"]
    fields = tuple(_field_from_dict(item) for item in data.get("fields", []))
    return ContractSnapshot(
        snapshot_id=data["snapshot_id"],
        endpoint=EndpointKey(
            method=endpoint["method"],
            path_template=endpoint["path_template"],
            status=int(endpoint["status"]),
        ),
        sample_count=int(data["sample_count"]),
        fields=fields,
        created_at=data["created_at"],
    )


def _field_from_dict(data: dict) -> InferredField:
    evidence = data["evidence"]
    path = tuple(data["path"])
    types = frozenset(data["types"])
    return InferredField(
        path=path,
        presence=float(data["presence"]),
        types=types,
        confidence=data["confidence"],
        evidence=FieldEvidence(
            path=tuple(evidence["path"]),
            occurrences=int(evidence["occurrences"]),
            total_samples=int(evidence["total_samples"]),
            types=frozenset(evidence["types"]),
            example_values=tuple(evidence["example_values"]),
        ),
    )
