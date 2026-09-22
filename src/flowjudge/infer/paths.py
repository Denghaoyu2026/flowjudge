from __future__ import annotations

import re
from urllib.parse import urlsplit

_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
_INT_RE = re.compile(r"^-?\d+$")
_HASH_RE = re.compile(r"^[0-9a-fA-F]{16,}$")


def template_path(url: str) -> str:
    path = urlsplit(url).path
    if not path:
        return "/"
    parts = path.split("/")
    templated: list[str] = []
    for part in parts:
        if part == "":
            templated.append(part)
            continue
        if _UUID_RE.fullmatch(part):
            templated.append("{uuid}")
        elif _INT_RE.fullmatch(part):
            templated.append("{id}")
        elif _HASH_RE.fullmatch(part):
            templated.append("{hash}")
        else:
            templated.append(part)
    result = "/".join(templated)
    return result if result else "/"
