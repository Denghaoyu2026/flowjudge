from dataclasses import dataclass
from typing import Literal

Confidence = Literal["high", "low", "optional", "insufficient"]
Verdict = Literal["breaking", "compatible", "inconclusive"]


@dataclass(frozen=True)
class EndpointKey:
    method: str  # 大写 GET/POST/...
    path_template: str  # /users/{id}
    status: int  # HTTP 状态码，契约按状态分组


@dataclass(frozen=True)
class FieldEvidence:
    path: tuple[str, ...]
    occurrences: int
    total_samples: int
    types: frozenset[str]
    example_values: tuple[str, ...]  # 已脱敏、截断到 32 字符，最多 3 个


@dataclass(frozen=True)
class InferredField:
    path: tuple[str, ...]
    presence: float
    types: frozenset[str]
    confidence: Confidence
    evidence: FieldEvidence


@dataclass(frozen=True)
class ContractSnapshot:
    snapshot_id: str
    endpoint: EndpointKey
    sample_count: int
    fields: tuple[InferredField, ...]
    created_at: str  # ISO-8601 UTC


@dataclass(frozen=True)
class Judgment:
    verdict: Verdict
    endpoint: EndpointKey
    field_path: tuple[str, ...] | None
    reason: str
    old_evidence: FieldEvidence | None
    new_types: frozenset[str] | None
