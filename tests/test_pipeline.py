from __future__ import annotations

import unittest

from dzen_showcase.adapters import FixedApproval
from dzen_showcase.agents import DemoWriterAgent, EditorAgent, MedicalSafetyAgent, ProductIntegrationAgent
from dzen_showcase.domain import ContentBrief, Publication, WorkflowStatus
from dzen_showcase.evidence import EvidenceSource, check_coverage
from dzen_showcase.pipeline import EditorialPipeline
from dzen_showcase.retrieval import HybridCatalog, load_demo_catalog
from dzen_showcase.tracing import InMemoryTraceSink


class RecordingPublisher:
    channel = "test"

    def __init__(self) -> None:
        self.calls = 0

    def publish(self, draft: object) -> Publication:
        self.calls += 1
        return Publication(channel=self.channel, external_id="article-42")


def make_pipeline(
    *, approved: bool, evidence: tuple[EvidenceSource, ...] = ()
) -> tuple[EditorialPipeline, RecordingPublisher, InMemoryTraceSink]:
    publisher = RecordingPublisher()
    traces = InMemoryTraceSink()
    pipeline = EditorialPipeline(
        DemoWriterAgent(),
        MedicalSafetyAgent(),
        ProductIntegrationAgent(HybridCatalog(load_demo_catalog())),
        EditorAgent(),
        FixedApproval(approved),
        publisher,
        traces,
        evidence=evidence,
    )
    return pipeline, publisher, traces


class EditorialPipelineTests(unittest.TestCase):
    def test_approved_article_is_retrieved_published_and_traced(self) -> None:
        pipeline, publisher, traces = make_pipeline(approved=True)

        result = pipeline.run(ContentBrief("сон на прогулке", "родители"))

        self.assertEqual(WorkflowStatus.PUBLISHED, result.draft.status)
        self.assertEqual("strollers", result.selected_product.category)
        self.assertEqual(1, publisher.calls)
        self.assertEqual("article.published", traces.events[-1].step)

    def test_rejected_article_never_reaches_publisher(self) -> None:
        pipeline, publisher, traces = make_pipeline(approved=False)

        result = pipeline.run(ContentBrief("игры для развития моторики", "родители"))

        self.assertEqual(WorkflowStatus.REJECTED, result.draft.status)
        self.assertEqual(0, publisher.calls)
        self.assertEqual("article.rejected", traces.events[-1].step)

    def test_unvetted_support_never_unblocks_generation_or_publishing(self) -> None:
        pipeline, publisher, traces = make_pipeline(approved=True, evidence=(
            EvidenceSource("fixture-a", ("layout",), vetted=True),
            EvidenceSource("fixture-b", ("materials",), vetted=False),
        ))

        result = pipeline.run(ContentBrief(
            "сон на прогулке", "родители", required_evidence=("layout", "materials"),
        ))

        self.assertEqual(WorkflowStatus.AWAITING_EVIDENCE, result.draft.status)
        self.assertEqual(("materials",), result.missing_evidence)
        self.assertEqual("", result.draft.body)
        self.assertIsNone(result.publication)
        self.assertEqual(0, publisher.calls)
        self.assertEqual(["research.awaiting_evidence"], [event.step for event in traces.events])

    def test_vetted_coverage_still_requires_human_approval(self) -> None:
        pipeline, publisher, traces = make_pipeline(approved=False, evidence=(
            EvidenceSource("fixture-a", ("layout", "materials"), vetted=True),
        ))

        result = pipeline.run(ContentBrief(
            "сон на прогулке", "родители", required_evidence=("layout", "materials"),
        ))

        self.assertEqual(WorkflowStatus.REJECTED, result.draft.status)
        self.assertEqual(0, publisher.calls)
        self.assertEqual("research.coverage_verified", traces.events[0].step)

    def test_duplicate_source_ids_count_once(self) -> None:
        coverage = check_coverage(
            ("layout", "materials"),
            (
                EvidenceSource("fixture-a", ("layout",), vetted=True),
                EvidenceSource(" FIXTURE-A ", ("materials",), vetted=True),
                EvidenceSource("", ("materials",), vetted=True),
            ),
        )
        self.assertEqual(1, coverage.unique_vetted_sources)
        self.assertEqual((), coverage.missing)

    def test_medical_topic_receives_disclaimer(self) -> None:
        pipeline, _, _ = make_pipeline(approved=False)

        result = pipeline.run(ContentBrief("температура и другие симптомы", "родители"))

        self.assertIn("обратитесь к врачу", result.draft.body)


if __name__ == "__main__":
    unittest.main()

