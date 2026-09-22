from __future__ import annotations

from pathlib import Path


def load_optional_paths(path: str) -> frozenset[tuple[str, ...]]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    out: list[tuple[str, ...]] = []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        out.append(tuple(part for part in line.split(".") if part))
    return frozenset(out)
