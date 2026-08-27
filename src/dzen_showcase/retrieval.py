from __future__ import annotations

import json
import math
import re
from collections import Counter
from importlib.resources import files
from typing import Iterable

from .domain import Product, SearchHit


TOKEN_RE = re.compile(r"[a-zа-яё0-9]+", re.IGNORECASE)

TOKEN_ALIASES = {
    "сном": "сон",
    "прогулке": "прогулка",
    "машине": "машина",
    "поездки": "поездка",
    "игры": "игра",
    "игрушки": "игрушка",
    "развития": "развитие",
    "моторики": "моторика",
    "прикорме": "прикорм",
    "столом": "стол",
    "наблюдать": "наблюдение",
}

# A tiny, transparent semantic layer for the offline demo. Production uses a
# real embedding model; the public version stays deterministic and dependency-free.
SEMANTIC_GROUPS = (
    {"сон", "спать", "засыпание", "режим", "sleep"},
    {"прогулка", "улица", "парк", "гулять", "walk"},
    {"машина", "автомобиль", "поездка", "дорога", "car"},
    {"игра", "игрушка", "развитие", "моторика", "play"},
    {"кормление", "еда", "стол", "прикорм", "feeding"},
    {"безопасность", "наблюдение", "камера", "контроль", "safety"},
)

CATEGORY_HINTS = {
    "strollers": {"сон", "прогулка", "улица", "парк", "гулять"},
    "car-seats": {"машина", "автомобиль", "поездка", "дорога"},
    "toys": {"игра", "игрушка", "развитие", "моторика"},
    "feeding": {"кормление", "еда", "стол", "прикорм"},
    "monitors": {"безопасность", "наблюдение", "камера", "контроль"},
}


def tokenize(text: str) -> tuple[str, ...]:
    return tuple(TOKEN_ALIASES.get(token, token) for token in TOKEN_RE.findall(text.casefold()))


def expand(tokens: Iterable[str]) -> set[str]:
    expanded = set(tokens)
    for group in SEMANTIC_GROUPS:
        if expanded.intersection(group):
            expanded.update(group)
    return expanded


def load_demo_catalog() -> list[Product]:
    raw = json.loads(files("dzen_showcase").joinpath("data/products.json").read_text(encoding="utf-8"))
    return [
        Product(
            id=item["id"],
            name=item["name"],
            category=item["category"],
            description=item["description"],
            keywords=tuple(item["keywords"]),
        )
        for item in raw
    ]


class HybridCatalog:
    """Combines lexical TF-IDF, semantic expansion and category routing."""

    def __init__(self, products: Iterable[Product]) -> None:
        self.products = tuple(products)
        if not self.products:
            raise ValueError("catalog must not be empty")
        self._documents = {
            product.id: tokenize(" ".join((product.name, product.description, *product.keywords)))
            for product in self.products
        }
        self._idf = self._build_idf(self._documents.values())

    @staticmethod
    def _build_idf(documents: Iterable[tuple[str, ...]]) -> dict[str, float]:
        docs = tuple(documents)
        document_frequency = Counter(token for doc in docs for token in set(doc))
        return {
            token: math.log((1 + len(docs)) / (1 + count)) + 1
            for token, count in document_frequency.items()
        }

    def _tfidf(self, tokens: Iterable[str]) -> dict[str, float]:
        counts = Counter(tokens)
        total = sum(counts.values()) or 1
        return {token: (count / total) * self._idf.get(token, 1.0) for token, count in counts.items()}

    @staticmethod
    def _cosine(left: dict[str, float], right: dict[str, float]) -> float:
        common = left.keys() & right.keys()
        numerator = sum(left[token] * right[token] for token in common)
        left_norm = math.sqrt(sum(value * value for value in left.values()))
        right_norm = math.sqrt(sum(value * value for value in right.values()))
        return numerator / (left_norm * right_norm) if left_norm and right_norm else 0.0

    @staticmethod
    def _category_bonus(query_tokens: set[str], category: str) -> float:
        hints = CATEGORY_HINTS.get(category, set())
        return 1.0 if query_tokens.intersection(hints) else 0.0

    def search(self, query: str, *, limit: int = 3) -> list[SearchHit]:
        query_tokens = tokenize(query)
        if not query_tokens:
            return []
        query_vector = self._tfidf(query_tokens)
        expanded_query = expand(query_tokens)
        hits: list[SearchHit] = []

        for product in self.products:
            document_tokens = self._documents[product.id]
            lexical = self._cosine(query_vector, self._tfidf(document_tokens))
            expanded_document = expand(document_tokens)
            semantic = len(expanded_query & expanded_document) / len(expanded_query | expanded_document)
            category = self._category_bonus(expanded_query, product.category)
            score = 0.55 * lexical + 0.30 * semantic + 0.15 * category
            hits.append(SearchHit(product, score, lexical, semantic, category))

        return sorted(hits, key=lambda hit: (-hit.score, hit.product.id))[:limit]
