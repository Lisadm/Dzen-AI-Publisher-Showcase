from __future__ import annotations

from typing import Protocol

from .agents import DemoWriterAgent, EditorAgent, MedicalSafetyAgent, ProductIntegrationAgent
from .domain import ArticleDraft, ContentBrief, Publication, WorkflowResult, WorkflowStatus


class Approval(Protocol):
    def approve(self, draft: ArticleDraft) -> bool: ...


class Publisher(Protocol):
    channel: str

    def publish(self, draft: ArticleDraft) -> Publication: ...


class TraceSink(Protocol):
    def record(self, trace_id: str, step: str, **attributes: object) -> None: ...


class EditorialPipeline:
    """Orchestrates generation, safety, retrieval, approval and publishing."""

    def __init__(
        self,
        writer: DemoWriterAgent,
        safety: MedicalSafetyAgent,
        product_agent: ProductIntegrationAgent,
        editor: EditorAgent,
        approval: Approval,
        publisher: Publisher,
        traces: TraceSink,
    ) -> None:
        self.writer = writer
        self.safety = safety
        self.product_agent = product_agent
        self.editor = editor
        self.approval = approval
        self.publisher = publisher
        self.traces = traces

    def run(self, brief: ContentBrief) -> WorkflowResult:
        brief.validate()
        draft = self.writer.write(brief)
        self.traces.record(draft.trace_id, "article.generated", draft_id=draft.id)

        draft = self.safety.review(draft)
        self.traces.record(draft.trace_id, "article.safety_reviewed")

        draft, product = self.product_agent.integrate(draft, brief)
        self.traces.record(
            draft.trace_id,
            "catalog.retrieved",
            product_id=product.id if product else None,
        )

        draft = self.editor.edit(draft)
        self.traces.record(draft.trace_id, "article.edited")

        result = WorkflowResult(draft=draft, selected_product=product)
        if not self.approval.approve(draft):
            draft.status = WorkflowStatus.REJECTED
            self.traces.record(draft.trace_id, "article.rejected")
            return result

        draft.status = WorkflowStatus.APPROVED
        self.traces.record(draft.trace_id, "article.approved")
        result.publication = self.publisher.publish(draft)
        draft.status = WorkflowStatus.PUBLISHED
        self.traces.record(
            draft.trace_id,
            "article.published",
            channel=result.publication.channel,
            external_id=result.publication.external_id,
        )
        return result

