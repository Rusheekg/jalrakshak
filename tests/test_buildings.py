import csv, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import handler  # noqa: E402
from logic import daily_series, detect_alerts  # noqa: E402


def load(name):
    with (ROOT / "data" / name).open() as f:
        return [{"date": r["date"], "usage_kl": float(r["usage_kl"])} for r in csv.DictReader(f)]


def flagged(name):
    return [d["date"] for d in daily_series(load(name)) if d["flagged"]]


class TestDemoBuildings(unittest.TestCase):
    def test_block_a_flags_16_17_18(self):
        self.assertEqual(flagged("sample-readings.csv"), ["2026-12-16", "2026-12-17", "2026-12-18"])

    def test_block_b_no_alert(self):
        self.assertEqual(detect_alerts(load("building-b.csv")), [])
        self.assertEqual(flagged("building-b.csv"), [])

    def test_block_c_four_days_alert_on_third(self):
        self.assertEqual(flagged("building-c.csv"),
                         ["2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18"])
        alerts = detect_alerts(load("building-c.csv"))
        self.assertEqual([a["alert_date"] for a in alerts], ["2026-12-17"])

    def test_confirm_accepts_building_ticket_ids(self):
        for tid in ("JR-A-2026-12-18", "JR-C-2026-12-18"):
            r = handler.lambda_handler({"httpMethod": "POST", "path": "/confirm",
                                        "body": '{"ticket_id": "%s", "role": "manager"}' % tid})
            self.assertEqual(r["statusCode"], 200, r["body"])
            self.assertIn(tid, r["body"])
