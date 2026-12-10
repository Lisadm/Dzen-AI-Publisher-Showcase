from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .domain import ArticleDraft, Publication, WorkflowStatus


@dataclass(frozen=True, slots=True)
class ArticleContent:
    title: str
    body: str
    cover_id: str | None


@dataclass(frozen=True, slots=True)
class ArticlePreview:
    revision: str
    content: ArticleContent


class PublicationEditor(Protocol):
    channel: str

    def stage(self, content: ArticleContent) -> ArticlePreview: ...

    def publish_revision(self, revision: str) -> Publication: ...


class PublicationBlocked(Exception):
    pass


class VerifiedPublisher:
    def __init__(self, editor: PublicationEditor) -> None:
        self.editor = editor
        self.channel = editor.channel

    def publish(self, draft: ArticleDraft) -> Publication:
        if draft.status is not WorkflowStatus.APPROVED:
            raise PublicationBlocked("approval_required")
        approved = ArticleContent(draft.title, draft.body, draft.cover_id)
        preview = self.editor.stage(approved)
        if preview.content != approved:
            raise PublicationBlocked("preview_mismatch")
        return self.editor.publish_revision(preview.revision)
