from __future__ import annotations


def walk_fields(value: object) -> dict[tuple[str, ...], str]:
    out: dict[tuple[str, ...], str] = {}
    _walk(value, (), out)
    return out


def _walk(value: object, path: tuple[str, ...], out: dict[tuple[str, ...], str]) -> None:
    if path:
        out[path] = _type_name(value)
    if isinstance(value, dict):
        for key, child in value.items():
            _walk(child, path + (str(key),), out)
        return
    if isinstance(value, (list, tuple)):
        for child in value:
            _walk(child, path + ("*",), out)


def _type_name(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (int, float)):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, (list, tuple)):
        return "array"
    return type(value).__name__
