from __future__ import annotations

from dataclasses import dataclass, replace
from uuid import uuid4

from .domain import ArticleDraft, Publication
from .publication import ArticleContent, ArticlePreview, PublicationBlocked


@dataclass(slots=True)
class FixedApproval:
    """A deterministic substitute for a Telegram human-approval action."""

    approved: bool = True

    def approve(self, draft: ArticleDraft) -> bool:
        return self.approved


class ConsoleEditor:
    channel = "demo-channel"

    def __init__(self, *, cover_ready: bool = True) -> None:
        self.cover_ready = cover_ready
        self.preview: ArticlePreview | None = None

    def stage(self, content: ArticleContent) -> ArticlePreview:
        observed = content if self.cover_ready else replace(content, cover_id=None)
        self.preview = ArticlePreview(uuid4().hex, observed)
        return self.preview

    def publish_revision(self, revision: str) -> Publication:
        if self.preview is None or self.preview.revision != revision:
            raise PublicationBlocked("preview_changed")
        content = self.preview.content
        self.preview = None
        print(f"# {content.title}\n\n{content.body}")
        return Publication(channel=self.channel, external_id=revision)

