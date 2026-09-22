from __future__ import annotations

from flowjudge.models import ContractSnapshot


def render_test_module(snapshot: ContractSnapshot) -> str:
    endpoint = snapshot.endpoint
    name = (
        f"test_contract_{endpoint.method.lower()}_"
        f"{_slug(endpoint.path_template)}_{endpoint.status}"
    )
    lines = [
        f"# Contract snapshot {snapshot.snapshot_id or '(unnamed)'}",
        f"# {endpoint.method} {endpoint.path_template} {endpoint.status}",
        "",
        f"def {name}():",
        f"    # {endpoint.path_template}",
    ]
    for field in snapshot.fields:
        if field.confidence != "high":
            continue
        path = ".".join(field.path)
        lines.append(f"    # assert high-confidence field present: {path}")
    lines.append("    pass")
    return "\n".join(lines) + "\n"


def _slug(path_template: str) -> str:
    return path_template.strip("/").replace("/", "_").replace("{", "").replace("}", "") or "root"
