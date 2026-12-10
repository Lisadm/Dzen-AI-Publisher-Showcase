from __future__ import annotations

from typing import Protocol

from .agents import DemoWriterAgent, EditorAgent, MedicalSafetyAgent, ProductIntegrationAgent
from .domain import ArticleDraft, ContentBrief, Publication, WorkflowResult, WorkflowStatus
from .evidence import EvidenceSource, check_coverage
from .publication import PublicationBlocked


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
        *,
        evidence: tuple[EvidenceSource, ...] = (),
    ) -> None:
        self.writer = writer
        self.safety = safety
        self.product_agent = product_agent
        self.editor = editor
        self.approval = approval
        self.publisher = publisher
        self.traces = traces
        self.evidence = evidence

    def run(self, brief: ContentBrief) -> WorkflowResult:
        brief.validate()
        coverage = check_coverage(brief.required_evidence, self.evidence)
        if coverage.missing:
            draft = ArticleDraft(
                title=brief.topic, body="", status=WorkflowStatus.AWAITING_EVIDENCE
            )
            self.traces.record(
                draft.trace_id, "research.awaiting_evidence",
                missing=coverage.missing, unique_vetted_sources=coverage.unique_vetted_sources,
            )
            return WorkflowResult(draft=draft, missing_evidence=coverage.missing)

        draft = self.writer.write(brief)
        if brief.required_evidence:
            self.traces.record(
                draft.trace_id, "research.coverage_verified",
                unique_vetted_sources=coverage.unique_vetted_sources,
            )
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
        try:
            result.publication = self.publisher.publish(draft)
        except PublicationBlocked as reason:
            draft.status = WorkflowStatus.PUBLICATION_BLOCKED
            self.traces.record(draft.trace_id, "article.publication_blocked", reason=str(reason))
            return result
        draft.status = WorkflowStatus.PUBLISHED
        self.traces.record(
            draft.trace_id,
            "article.published",
            channel=result.publication.channel,
            external_id=result.publication.external_id,
        )
        return result

