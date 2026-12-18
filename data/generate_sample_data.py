"""Generate the labelled-synthetic demo CSV. Deterministic (fixed seed).

35 days ending 18 Dec 2026. Normal weekday/weekend pattern, then a
hidden-loss of +18% for the last 3 days so the alert fires on demo day.
This is synthetic data for the prototype — say so in the UI and writeup.
Run: python3 data/generate_sample_data.py
"""
import csv, random
from datetime import date, timedelta
from pathlib import Path

rng = random.Random(18)
start = date(2026, 11, 14)
base = {0: 42, 1: 42, 2: 42, 3: 42, 4: 42, 5: 38, 6: 36}
rows = []
for i in range(35):
    d = start + timedelta(days=i)
    usage = base[d.weekday()] + rng.uniform(-0.6, 0.6)
    if i >= 32:  # last 3 days: unexplained excess
        usage *= 1.18
    rows.append({"date": d.isoformat(), "usage_kl": round(usage, 2),
                 "tank_level_pct": 32 if i == 34 else ""})

out = Path(__file__).with_name("sample-readings.csv")
with out.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["date", "usage_kl", "tank_level_pct"])
    w.writeheader(); w.writerows(rows)
print(f"wrote {out} ({len(rows)} rows, synthetic)")
