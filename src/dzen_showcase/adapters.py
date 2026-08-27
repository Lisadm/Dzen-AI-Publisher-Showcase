from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256

from .domain import ArticleDraft, Publication


@dataclass(slots=True)
class FixedApproval:
    """A deterministic substitute for a Telegram human-approval action."""

    approved: bool = True

    def approve(self, draft: ArticleDraft) -> bool:
        return self.approved


class ConsolePublisher:
    channel = "demo-channel"

    def publish(self, draft: ArticleDraft) -> Publication:
        external_id = sha256(draft.id.encode()).hexdigest()[:12]
        print(f"# {draft.title}\n\n{draft.body}")
        return Publication(channel=self.channel, external_id=external_id)

