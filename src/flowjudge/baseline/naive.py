from __future__ import annotations

from flowjudge.models import ContractSnapshot, InferredField

_NULL = {"null"}


def naive_overall(old: ContractSnapshot, new: ContractSnapshot) -> str:
    new_by_path = {field.path: field for field in new.fields}
    for field in old.fields:
        if field.presence != 1.0:
            continue
        new_field = new_by_path.get(field.path)
        if new_field is None:
            return "breaking"
        if not _types_compatible(field, new_field):
            return "breaking"
    return "compatible"


def _types_compatible(old_field: InferredField, new_field: InferredField) -> bool:
    return bool((old_field.types - _NULL) & (new_field.types - _NULL))
