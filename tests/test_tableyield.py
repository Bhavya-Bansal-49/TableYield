from dataclasses import replace
from itertools import product
import unittest

from tableyield.evaluate import evaluate
from tableyield.model import forecast, generate, optimize, options


class TableYieldTests(unittest.TestCase):
    def setUp(self):
        self.data = generate(weeks=4)

    def test_seed_and_forecast_do_not_use_hidden_outcomes(self):
        self.assertEqual(self.data, generate(weeks=4))
        upcoming = self.data[-21:]
        altered = [replace(slot, demand=999, seated=999, response=(99, 99)) for slot in upcoming]
        self.assertEqual(forecast(self.data[:-21], upcoming), forecast(self.data[:-21], altered))
        self.assertEqual(options(upcoming[0], 10), options(altered[0], 10))

    def test_capacity_and_points_reserve(self):
        slot = self.data[0]
        _, boost, points = options(slot, 17, capacity=18)
        self.assertEqual((boost.extra, points.extra), (1, 1))
        self.assertEqual(points.spend, 54)
        self.assertEqual(points.reserve, 54)
        self.assertLess(points.net, 0)

    def test_optimizer_matches_exhaustive_search(self):
        rows = [options(slot, 8) for slot in self.data[:5]]
        for budget in (0, 80, 150, 250, 500):
            feasible = [plan for plan in product(*rows) if sum(a.reserve for a in plan) <= budget]
            key = lambda plan: (round(sum(a.net for a in plan), 2), -sum(a.reserve for a in plan))
            self.assertEqual(key(optimize(rows, budget)), max(map(key, feasible)))

    def test_holdout_checks_weekly_budget(self):
        error, naive, results = evaluate()
        self.assertGreater(error, 0)
        self.assertGreater(naive, 0)
        self.assertTrue(all(len(weeks) == 16 for weeks in results.values()))
        self.assertTrue(all(0 <= spend <= reserved <= 400
                            for weeks in results.values() for _, spend, _, reserved in weeks))
        self.assertTrue(all(net == 0 for net, *_ in results["No promotion"]))


if __name__ == "__main__":
    unittest.main()
