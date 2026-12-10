from __future__ import annotations

from .adapters import ConsoleEditor, FixedApproval
from .agents import DemoWriterAgent, EditorAgent, MedicalSafetyAgent, ProductIntegrationAgent
from .domain import ContentBrief
from .evidence import EvidenceSource
from .pipeline import EditorialPipeline
from .publication import VerifiedPublisher
from .retrieval import HybridCatalog, load_demo_catalog
from .tracing import InMemoryTraceSink


def main() -> None:
    traces = InMemoryTraceSink()
    editor = ConsoleEditor()
    pipeline = EditorialPipeline(
        writer=DemoWriterAgent(),
        safety=MedicalSafetyAgent(),
        product_agent=ProductIntegrationAgent(HybridCatalog(load_demo_catalog())),
        editor=EditorAgent(),
        approval=FixedApproval(approved=True),
        publisher=VerifiedPublisher(editor),
        traces=traces,
        evidence=(
            EvidenceSource("fixture-a", ("layout",), vetted=True),
            EvidenceSource("FIXTURE-A", ("layout",), vetted=True),
            EvidenceSource("fixture-b", ("materials",), vetted=True),
            EvidenceSource("fixture-c", ("maintenance",), vetted=False),
        ),
    )
    result = pipeline.run(
        ContentBrief(
            topic="Как организовать спокойный сон малыша на прогулке",
            audience="родители маленьких детей",
            tone="спокойно и практично",
            required_evidence=("layout", "materials"),
        )
    )
    print(f"\nstatus={result.draft.status}")
    print(f"selected_product={result.selected_product.name if result.selected_product else 'none'}")
    print(f"trace_events={len(traces.events)}")

    held = pipeline.run(
        ContentBrief(
            topic="Пример материала с неполной проверкой источников",
            audience="редакторы",
            required_evidence=("layout", "maintenance"),
        )
    )
    print(f"hold_status={held.draft.status}")
    print(f"missing_evidence={','.join(held.missing_evidence)}")

    editor.cover_ready = False
    blocked = pipeline.run(
        ContentBrief(
            topic="Пример статьи с незагруженной обложкой",
            audience="редакторы",
            cover_id="demo-cover",
        )
    )
    print(f"cover_status={blocked.draft.status}")


if __name__ == "__main__":
    main()

