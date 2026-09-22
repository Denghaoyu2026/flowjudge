from __future__ import annotations

from collections import defaultdict
from dataclasses import replace

from flowjudge.infer.confidence import classify
from flowjudge.infer.fields import walk_fields
from flowjudge.infer.paths import template_path
from flowjudge.models import ContractSnapshot, EndpointKey, FieldEvidence, InferredField

_CONF_RANK = {"insufficient": 0, "optional": 1, "low": 2, "high": 3}


def infer_snapshots(
    records: list[dict], now: str = "2026-09-15T00:00:00Z"
) -> list[ContractSnapshot]:
    groups: dict[tuple[str, str, int], list[dict]] = defaultdict(list)
    for rec in records:
        method = str(rec.get("method", "")).upper()
        path = template_path(str(rec.get("url", "")))
        status = int(rec.get("status", 0))
        groups[(method, path, status)].append(rec)

    snapshots: list[ContractSnapshot] = []
    for (method, path, status), recs in groups.items():
        snapshots.append(_infer_group(method, path, status, recs, now))
    return _apply_cross_endpoint_boost(snapshots)


def _infer_group(
    method: str,
    path: str,
    status: int,
    recs: list[dict],
    now: str,
) -> ContractSnapshot:
    n = len(recs)
    occ: dict[tuple[str, ...], int] = defaultdict(int)
    types: dict[tuple[str, ...], set[str]] = defaultdict(set)
    raw_values: dict[tuple[str, ...], list[object]] = defaultdict(list)

    for rec in recs:
        _collect_body(rec.get("response_json"), (), occ, types, raw_values)
        _collect_body(rec.get("request_json"), ("$request",), occ, types, raw_values)

    fields: list[InferredField] = []
    for field_path in sorted(occ.keys(), key=lambda p: (len(p), p)):
        occurrences = occ[field_path]
        type_set = frozenset(types[field_path])
        example_values = _examples(raw_values[field_path])
        evidence = FieldEvidence(
            path=field_path,
            occurrences=occurrences,
            total_samples=n,
            types=type_set,
            example_values=example_values,
        )
        fields.append(
            InferredField(
                path=field_path,
                presence=occurrences / n if n else 0.0,
                types=type_set,
                confidence=classify(occurrences, n),
                evidence=evidence,
            )
        )

    return ContractSnapshot(
        snapshot_id="",
        endpoint=EndpointKey(method=method, path_template=path, status=status),
        sample_count=n,
        fields=tuple(fields),
        created_at=now,
    )


def _collect_body(
    body: object,
    prefix: tuple[str, ...],
    occ: dict[tuple[str, ...], int],
    types: dict[tuple[str, ...], set[str]],
    raw_values: dict[tuple[str, ...], list[object]],
) -> None:
    if body is None:
        return
    walked = walk_fields(body)
    for field_path, type_name in walked.items():
        path = prefix + field_path
        occ[path] += 1
        types[path].add(type_name)
        raw_values[path].append(_lookup(body, field_path))


def _apply_cross_endpoint_boost(snapshots: list[ContractSnapshot]) -> list[ContractSnapshot]:
    by_path: dict[tuple[str, ...], list[tuple[int, InferredField]]] = defaultdict(list)
    for index, snap in enumerate(snapshots):
        for field in snap.fields:
            by_path[field.path].append((index, field))

    upgrades: dict[tuple[int, tuple[str, ...]], str] = {}
    for path, items in by_path.items():
        endpoints = {snapshots[index].endpoint for index, _ in items}
        if len(endpoints) < 2:
            continue
        combined_n = sum(snapshots[index].sample_count for index, _ in items)
        combined_occ = sum(field.evidence.occurrences for _, field in items)
        boosted = classify(combined_occ, combined_n)
        for index, field in items:
            if _CONF_RANK[boosted] > _CONF_RANK[field.confidence]:
                upgrades[(index, path)] = boosted

    if not upgrades:
        return snapshots

    out: list[ContractSnapshot] = []
    for index, snap in enumerate(snapshots):
        fields = []
        for field in snap.fields:
            new_conf = upgrades.get((index, field.path))
            fields.append(field if new_conf is None else replace(field, confidence=new_conf))
        out.append(replace(snap, fields=tuple(fields)))
    return out


def _lookup(value: object, path: tuple[str, ...]) -> object:
    cur: object = value
    for part in path:
        if part == "*":
            if isinstance(cur, (list, tuple)) and cur:
                cur = cur[0]
            else:
                return None
        elif isinstance(cur, dict):
            cur = cur.get(part)
        else:
            return None
    return cur


def _examples(values: list[object]) -> tuple[str, ...]:
    out: list[str] = []
    seen: set[str] = set()
    for value in values:
        text = str(value)
        if len(text) > 32:
            text = text[:32]
        if text in seen:
            continue
        seen.add(text)
        out.append(text)
        if len(out) == 3:
            break
    return tuple(out)
