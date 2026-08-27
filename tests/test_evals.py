from __future__ import annotations

import unittest

from dzen_showcase.evals import run_retrieval_evals


class RetrievalEvalTests(unittest.TestCase):
    def test_demo_eval_set_passes(self) -> None:
        result = run_retrieval_evals()
        self.assertEqual(result.total, result.passed)
        self.assertEqual(1.0, result.accuracy)


if __name__ == "__main__":
    unittest.main()

