from __future__ import annotations

import json
from dataclasses import dataclass
from importlib.resources import files

from .retrieval import HybridCatalog, load_demo_catalog


@dataclass(frozen=True, slots=True)
class EvalResult:
    passed: int
    total: int

    @property
    def accuracy(self) -> float:
        return self.passed / self.total if self.total else 0.0


def run_retrieval_evals() -> EvalResult:
    cases = json.loads(files("dzen_showcase").joinpath("data/eval_cases.json").read_text(encoding="utf-8"))
    catalog = HybridCatalog(load_demo_catalog())
    passed = 0
    for case in cases:
        hits = catalog.search(case["query"], limit=1)
        if hits and hits[0].product.category == case["expected_category"]:
            passed += 1
    return EvalResult(passed=passed, total=len(cases))


def main() -> None:
    result = run_retrieval_evals()
    print(f"retrieval_accuracy={result.accuracy:.0%} ({result.passed}/{result.total})")
    raise SystemExit(0 if result.passed == result.total else 1)


if __name__ == "__main__":
    main()

