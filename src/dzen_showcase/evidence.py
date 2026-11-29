from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class EvidenceSource:
    """Offline, pre-reviewed evidence metadata, not article text or a fetch request."""

    source_id: str
    supports: tuple[str, ...]
    vetted: bool = False


@dataclass(frozen=True, slots=True)
class EvidenceCoverage:
    unique_vetted_sources: int
    missing: tuple[str, ...]


def check_coverage(
    required: tuple[str, ...], sources: tuple[EvidenceSource, ...]
) -> EvidenceCoverage:
    by_source: dict[str, set[str]] = {}
    for source in sources:
        source_id = source.source_id.strip().casefold()
        if source.vetted and source_id:
            aspects = by_source.setdefault(source_id, set())
            aspects.update(item.strip().casefold() for item in source.supports if item.strip())
    covered = set().union(*by_source.values())
    normalized = dict.fromkeys(item.strip().casefold() for item in required if item.strip())
    return EvidenceCoverage(len(by_source), tuple(item for item in normalized if item not in covered))
