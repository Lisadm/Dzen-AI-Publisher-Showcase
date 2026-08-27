from __future__ import annotations

import unittest

from dzen_showcase.retrieval import HybridCatalog, load_demo_catalog


class HybridCatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = HybridCatalog(load_demo_catalog())

    def test_routes_walk_and_sleep_to_stroller(self) -> None:
        hit = self.catalog.search("сон малыша на прогулке в парке", limit=1)[0]
        self.assertEqual("strollers", hit.product.category)
        self.assertGreater(hit.score, 0)

    def test_routes_car_trip_to_car_seat(self) -> None:
        hit = self.catalog.search("дальняя поездка с ребенком в машине", limit=1)[0]
        self.assertEqual("car-seats", hit.product.category)

    def test_empty_query_returns_no_hits(self) -> None:
        self.assertEqual([], self.catalog.search("   "))


if __name__ == "__main__":
    unittest.main()

