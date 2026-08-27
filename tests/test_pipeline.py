from __future__ import annotations

import unittest

from dzen_showcase.adapters import FixedApproval
from dzen_showcase.agents import DemoWriterAgent, EditorAgent, MedicalSafetyAgent, ProductIntegrationAgent
from dzen_showcase.domain import ContentBrief, Publication, WorkflowStatus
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


def make_pipeline(*, approved: bool) -> tuple[EditorialPipeline, RecordingPublisher, InMemoryTraceSink]:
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

    def test_medical_topic_receives_disclaimer(self) -> None:
        pipeline, _, _ = make_pipeline(approved=False)

        result = pipeline.run(ContentBrief("температура и другие симптомы", "родители"))

        self.assertIn("обратитесь к врачу", result.draft.body)


if __name__ == "__main__":
    unittest.main()

