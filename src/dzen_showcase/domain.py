from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import uuid4


class WorkflowStatus(StrEnum):
    AWAITING_EVIDENCE = "awaiting_evidence"
    GENERATED = "generated"
    REJECTED = "rejected"
    APPROVED = "approved"
    PUBLICATION_BLOCKED = "publication_blocked"
    PUBLISHED = "published"


@dataclass(frozen=True, slots=True)
class ContentBrief:
    topic: str
    audience: str
    tone: str = "clear and useful"
    required_evidence: tuple[str, ...] = ()
    cover_id: str | None = None

    def validate(self) -> None:
        if not self.topic.strip():
            raise ValueError("topic must not be empty")
        if not self.audience.strip():
            raise ValueError("audience must not be empty")


@dataclass(frozen=True, slots=True)
class Product:
    id: str
    name: str
    category: str
    description: str
    keywords: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class SearchHit:
    product: Product
    score: float
    lexical_score: float
    semantic_score: float
    category_bonus: float


@dataclass(slots=True)
class ArticleDraft:
    title: str
    body: str
    id: str = field(default_factory=lambda: str(uuid4()))
    trace_id: str = field(default_factory=lambda: str(uuid4()))
    status: WorkflowStatus = WorkflowStatus.GENERATED
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    cover_id: str | None = None


@dataclass(frozen=True, slots=True)
class Publication:
    channel: str
    external_id: str


@dataclass(slots=True)
class WorkflowResult:
    draft: ArticleDraft
    selected_product: Product | None = None
    publication: Publication | None = None
    missing_evidence: tuple[str, ...] = ()

