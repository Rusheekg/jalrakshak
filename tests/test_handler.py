import csv, json, os, sys, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import handler  # noqa: E402
from logic import daily_series, tank_plan  # noqa: E402


def sample():
    with (ROOT / "data" / "sample-readings.csv").open() as f:
        return [{"date": r["date"], "usage_kl": float(r["usage_kl"])} for r in csv.DictReader(f)]


def call(path, body=None, method="POST"):
    r = handler.lambda_handler({"httpMethod": method, "path": path, "body": json.dumps(body or {})})
    return r["statusCode"], (json.loads(r["body"]) if r["body"] else None), r["headers"]


class TestSeries(unittest.TestCase):
    def test_daily_series_flags_exactly_three_days(self):
        days = daily_series(sample())
        self.assertEqual(len(days), 35)
        self.assertEqual([d["date"] for d in days if d["flagged"]],
                         ["2026-12-16", "2026-12-17", "2026-12-18"])

    def test_restrict(self):
        plan = tank_plan(40_000, 20, 600, hours_until_supply=10)
        self.assertEqual(plan["decision"], "RESTRICT")


class TestHandler(unittest.TestCase):
    def setUp(self):
        handler._confirmed.clear()
        p = mock.patch.dict(os.environ, {}, clear=False)
        p.start(); self.addCleanup(p.stop)
        os.environ.pop("ALERTS_TABLE", None)  # memory-fallback path, labelled in the response

    def test_dashboard(self):
        s, b, _ = call("/dashboard", {"readings": sample()})
        self.assertEqual(s, 200)
        self.assertEqual(b["alerts"][0]["alert_date"], "2026-12-18")
        self.assertEqual(b["alerts"][0]["cost_per_day_inr"], 581)
        self.assertEqual(sum(d["flagged"] for d in b["days"]), 3)
        self.assertEqual(b["data_label"], "Synthetic demo data")

    def test_confirm_200_then_409(self):
        s, b, _ = call("/confirm", {"ticket_id": "JR-A-2026-12-01", "role": "manager"})
        self.assertEqual((s, b["status"], b["store"], b["authz"]), (200, "CONFIRMED", "memory-fallback", "cedar"))
        s, b, _ = call("/confirm", {"ticket_id": "JR-A-2026-12-01", "role": "manager"})
        self.assertEqual((s, b["error"]), (409, "already confirmed"))

    def test_confirm_403_resident(self):
        s, b, _ = call("/confirm", {"ticket_id": "JR-A-2026-12-02", "role": "resident"})
        self.assertEqual((s, b["authz"]), (403, "cedar"))
        self.assertNotIn("JR-A-2026-12-02", handler._confirmed)  # denied before any write

    def test_options_204_cors(self):
        s, _, h = call("/confirm", method="OPTIONS")
        self.assertEqual(s, 204)
        self.assertEqual(h["Access-Control-Allow-Origin"], "*")
        self.assertIn("OPTIONS", h["Access-Control-Allow-Methods"])

    def test_bad_input_400(self):
        self.assertEqual(call("/dashboard", {})[0], 400)


if __name__ == "__main__":
    unittest.main()
