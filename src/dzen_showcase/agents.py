from __future__ import annotations

import re

from .domain import ArticleDraft, ContentBrief, Product
from .retrieval import HybridCatalog


class DemoWriterAgent:
    """Deterministic stand-in for an LLM writer adapter."""

    def write(self, brief: ContentBrief) -> ArticleDraft:
        body = (
            f"## {brief.topic}\n\n"
            f"Материал подготовлен для аудитории: {brief.audience}. "
            f"Тон: {brief.tone}.\n\n"
            "Начните с наблюдения за реальной ситуацией и выберите решение, "
            "которое подходит вашему режиму. Проверяйте рекомендации на практике "
            "и сохраняйте контроль над итоговым решением."
        )
        return ArticleDraft(title=brief.topic.strip(), body=body, cover_id=brief.cover_id)


class MedicalSafetyAgent:
    MEDICAL_MARKERS = {"температура", "лекарство", "дозировка", "лечение", "симптом"}

    def review(self, draft: ArticleDraft) -> ArticleDraft:
        normalized = draft.body.casefold()
        draft.body = re.sub(r"(?i)гарантированно лечит", "может поддерживать комфорт", draft.body)
        if any(marker in normalized for marker in self.MEDICAL_MARKERS):
            draft.body += "\n\n> Материал носит информационный характер. По вопросам здоровья обратитесь к врачу."
        return draft


class ProductIntegrationAgent:
    def __init__(self, catalog: HybridCatalog) -> None:
        self.catalog = catalog

    def integrate(self, draft: ArticleDraft, brief: ContentBrief) -> tuple[ArticleDraft, Product | None]:
        # Route on the editorial intent, not generic prose from the generated
        # body: common words such as "control" can otherwise distort category
        # selection.
        hits = self.catalog.search(brief.topic, limit=1)
        if not hits or hits[0].score < 0.08:
            return draft, None
        product = hits[0].product
        draft.body += (
            f"\n\n> Подходящий пример для этого сценария — **{product.name}**. "
            f"{product.description} Перед выбором сравните характеристики с вашими задачами."
        )
        return draft, product


class EditorAgent:
    def edit(self, draft: ArticleDraft) -> ArticleDraft:
        draft.title = draft.title.rstrip(".!?")
        draft.body = "\n".join(line.rstrip() for line in draft.body.splitlines()).strip()
        return draft
