"""Run: python3 -m unittest discover -s tests -v   (from repo root)"""
import sys, unittest
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from logic import detect_alerts, tank_plan  # noqa: E402


def series(days=35, leak_from=None, leak_pct=0.18):
    start, rows = date(2026, 11, 14), []  # a Saturday
    base = {0: 42, 1: 42, 2: 42, 3: 42, 4: 42, 5: 38, 6: 36}  # Mon..Sun kL
    for i in range(days):
        d = start + timedelta(days=i)
        usage = base[d.weekday()]
        if leak_from is not None and i >= leak_from:
            usage *= (1 + leak_pct)
        rows.append({"date": d.isoformat(), "usage_kl": round(usage, 2)})
    return rows


class TestJalRakshak(unittest.TestCase):
    def test_normal_month_no_alert(self):
        self.assertEqual(detect_alerts(series()), [])

    def test_leak_alerts_on_third_day(self):
        alerts = detect_alerts(series(leak_from=28))  # leak starts day 29
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["alert_date"], series()[30]["date"])  # day 31
        self.assertTrue(6.5 < alerts[0]["excess_kl_per_day"] < 8.0)
        self.assertTrue(16 < alerts[0]["excess_pct"] < 20)

    def test_tank_decision_and_flip(self):
        plan = tank_plan(40_000, 32, 2_050, hours_until_supply=10)
        self.assertAlmostEqual(plan["hours_left"], 6.24, places=1)
        self.assertEqual(plan["decision"], "ORDER_TANKER")
        # Halve outflow (restrict / leak fixed): decision flips live.
        flipped = tank_plan(40_000, 32, 900, hours_until_supply=10)
        self.assertEqual(flipped["decision"], "MONITOR")


if __name__ == "__main__":
    unittest.main()
