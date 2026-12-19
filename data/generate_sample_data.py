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


# --- Extra demo buildings (synthetic). Block A above is unchanged. ---
def building(name, seed, base, jitter, leak_from=None, leak_mult=1.0):
    r = random.Random(seed)
    s, out_rows = date(2026, 11, 19), []  # 30 days ending 2026-12-18
    for i in range(30):
        d = s + timedelta(days=i)
        u = base[d.weekday()] + r.uniform(-jitter, jitter)
        if leak_from is not None and d >= leak_from:
            u *= leak_mult
        out_rows.append({"date": d.isoformat(), "usage_kl": round(u, 2),
                         "tank_level_pct": 55 if i == 29 else ""})
    p = Path(__file__).with_name(name)
    with p.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "usage_kl", "tank_level_pct"])
        w.writeheader(); w.writerows(out_rows)
    print(f"wrote {p} ({len(out_rows)} rows, synthetic)")


# Hostel Block B: normal usage, no loss.
building("building-b.csv", 7, {0: 24, 1: 24, 2: 24, 3: 24, 4: 24, 5: 25, 6: 26}, 0.4)
# Apartments Tower C: large; hidden loss (+22%) from 15 Dec.
building("building-c.csv", 31, {0: 118, 1: 118, 2: 118, 3: 118, 4: 118, 5: 124, 6: 126}, 1.5,
         leak_from=date(2026, 12, 15), leak_mult=1.22)
