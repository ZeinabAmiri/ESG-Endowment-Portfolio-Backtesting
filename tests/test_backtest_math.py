import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from run_monthly_backtest import metrics


class MonthlyMathTests(unittest.TestCase):
    def test_constant_returns(self):
        r = [0.01] * 12
        x = metrics(r)
        self.assertAlmostEqual(x["terminal_wealth"], 1.01 ** 12, places=10)
        self.assertAlmostEqual(x["annualized_compounded_return"], 1.01 ** 12 - 1, places=10)
        self.assertAlmostEqual(x["maximum_drawdown"], 0.0, places=12)

    def test_drawdown_initial_dollar_included(self):
        x = metrics([-0.10, 0.05, 0.06])
        self.assertAlmostEqual(x["maximum_drawdown"], -0.10, places=10)

    def test_counts(self):
        x = metrics([0.04, -0.02, 0.01, 0.02])
        self.assertEqual(x["monthly_return_count"], 4)


if __name__ == "__main__":
    unittest.main()
