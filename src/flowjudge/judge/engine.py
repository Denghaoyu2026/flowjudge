from __future__ import annotations

from flowjudge.infer.confidence import classify
from flowjudge.infer.fields import walk_fields
from flowjudge.models import (
    ContractSnapshot,
    EndpointKey,
    FieldEvidence,
    InferredField,
    Judgment,
    Verdict,
)

_NULL = {"null"}


def judge_snapshots(
    old: ContractSnapshot,
    new: ContractSnapshot,
    optional_paths: frozenset[tuple[str, ...]] | None = None,
) -> list[Judgment]:
    skip = optional_paths or frozenset()
    new_by_path = {field.path: field for field in new.fields}
    old_by_path = {field.path: field for field in old.fields}
    judgments: list[Judgment] = []
    for field in old.fields:
        if field.path in skip:
            continue
        if _is_request_path(field.path) and field.path not in new_by_path:
            continue
        judgment = _judge_field(old.endpoint, field, new_by_path.get(field.path))
        if judgment is not None:
            judgments.append(judgment)
    judgments.extend(_request_additions(old.endpoint, old_by_path, new, skip))
    return judgments


def overall(verdicts: list[Judgment]) -> str:
    names = [item.verdict for item in verdicts]
    if "breaking" in names:
        return "breaking"
    if "inconclusive" in names:
        return "inconclusive"
    return "compatible"


def snapshot_from_response(
    endpoint: EndpointKey,
    response_json: object,
    now: str = "2026-09-15T00:00:00Z",
) -> ContractSnapshot:
    fields: list[InferredField] = []
    if response_json is not None:
        walked = walk_fields(response_json)
        for path, type_name in walked.items():
            types = frozenset({type_name})
            evidence = FieldEvidence(
                path=path,
                occurrences=1,
                total_samples=1,
                types=types,
                example_values=(),
            )
            fields.append(
                InferredField(
                    path=path,
                    presence=1.0,
                    types=types,
                    confidence=classify(1, 1),
                    evidence=evidence,
                )
            )
    return ContractSnapshot(
        snapshot_id="",
        endpoint=endpoint,
        sample_count=1,
        fields=tuple(fields),
        created_at=now,
    )


def _judge_field(
    endpoint: EndpointKey,
    old_field: InferredField,
    new_field: InferredField | None,
) -> Judgment | None:
    missing = new_field is None
    if old_field.confidence == "high":
        if missing:
            return _judgment(
                "breaking",
                endpoint,
                old_field,
                new_field,
                "高置信必填字段缺失",
            )
        if _old_types_only_null(old_field):
            return _judgment(
                "inconclusive",
                endpoint,
                old_field,
                new_field,
                "旧字段仅有 null 类型，无法判定类型兼容",
            )
        if not _types_compatible(old_field, new_field):
            return _judgment(
                "breaking",
                endpoint,
                old_field,
                new_field,
                "高置信字段类型不兼容",
            )
        return None
    if old_field.confidence == "low" and missing:
        return _judgment(
            "inconclusive",
            endpoint,
            old_field,
            new_field,
            "疑似必填字段缺失，样本不足以判定",
        )
    if old_field.confidence == "insufficient":
        return _judgment(
            "inconclusive",
            endpoint,
            old_field,
            new_field,
            "样本不足，拒绝判定为破坏性变更",
        )
    return None


def _is_request_path(path: tuple[str, ...]) -> bool:
    return bool(path) and path[0] == "$request"


def _request_additions(
    endpoint: EndpointKey,
    old_by_path: dict[tuple[str, ...], InferredField],
    new: ContractSnapshot,
    skip: frozenset[tuple[str, ...]],
) -> list[Judgment]:
    extra: list[Judgment] = []
    for field in new.fields:
        if field.path in skip or field.path in old_by_path:
            continue
        if not _is_request_path(field.path):
            continue
        if field.confidence != "high":
            continue
        extra.append(
            Judgment(
                verdict="breaking",
                endpoint=endpoint,
                field_path=field.path,
                reason="新版本新增高置信请求必填字段",
                old_evidence=field.evidence,
                new_types=field.types,
            )
        )
    return extra


def _old_types_only_null(field: InferredField) -> bool:
    return not (field.types - _NULL)


def _types_compatible(old_field: InferredField, new_field: InferredField) -> bool:
    return bool((old_field.types - _NULL) & (new_field.types - _NULL))


def _judgment(
    verdict: Verdict,
    endpoint: EndpointKey,
    old_field: InferredField,
    new_field: InferredField | None,
    reason: str,
) -> Judgment:
    return Judgment(
        verdict=verdict,
        endpoint=endpoint,
        field_path=old_field.path,
        reason=reason,
        old_evidence=old_field.evidence,
        new_types=None if new_field is None else new_field.types,
    )
