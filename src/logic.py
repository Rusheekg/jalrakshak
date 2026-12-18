"""JalRakshak core logic. Pure functions, standard library only.

Honesty rules baked in:
- Daily readings can flag unexplained excess; they cannot locate a leak.
- Every number here is deterministic maths on the manager's own readings,
  not an ML prediction. The UI/writeup must say so.
"""
from statistics import median
from datetime import date


def _as_date(value):
    return value if isinstance(value, date) else date.fromisoformat(str(value))


def expected_usage_kl(history, target_date):
    """Expected usage for target_date from prior readings only.

    history: list of {"date": ..., "usage_kl": float}, all before target_date.
    Same-weekday median of the previous 4 weeks; falls back to the
    median of the last 14 days when there is not enough weekday history.
    Returns None when there is no history at all.
    """
    target = _as_date(target_date)
    prior = [r for r in history if _as_date(r["date"]) < target]
    if not prior:
        return None
    same_weekday = [r["usage_kl"] for r in prior
                    if _as_date(r["date"]).weekday() == target.weekday()][-4:]
    if len(same_weekday) >= 2:
        return median(same_weekday)
    return median([r["usage_kl"] for r in prior][-14:])


def daily_series(readings):
    """One row per reading for the chart. `flagged` uses the same per-day test
    as detect_alerts (excess > 15% of expected and > 0.5 kL)."""
    rows = sorted(readings, key=lambda r: _as_date(r["date"]))
    out = []
    for i, row in enumerate(rows):
        expected = expected_usage_kl(rows[:i], row["date"])
        if expected is None or expected <= 0:
            out.append({"date": str(_as_date(row["date"])), "usage_kl": round(row["usage_kl"], 2),
                        "expected_kl": None, "excess_kl": None, "flagged": False})
            continue
        excess = row["usage_kl"] - expected
        out.append({"date": str(_as_date(row["date"])), "usage_kl": round(row["usage_kl"], 2),
                    "expected_kl": round(expected, 2), "excess_kl": round(excess, 2),
                    "flagged": excess > 0.15 * expected and excess > 0.5})
    return out


def detect_alerts(readings, tariff_per_kl=75.0):
    """Flag persistent unexplained excess.

    Alert fires once, on the 3rd consecutive day where excess is both
    >15% of expected and >0.5 kL. tariff_per_kl is a manager input;
    the default is a labelled assumption, not a claimed real tariff.
    """
    rows = sorted(readings, key=lambda r: _as_date(r["date"]))
    alerts, streak = [], []
    for i, row in enumerate(rows):
        expected = expected_usage_kl(rows[:i], row["date"])
        if expected is None or expected <= 0:
            streak = []
            continue
        excess = row["usage_kl"] - expected
        if excess > 0.15 * expected and excess > 0.5:
            streak.append({"date": str(_as_date(row["date"])),
                           "actual_kl": round(row["usage_kl"], 2),
                           "expected_kl": round(expected, 2),
                           "excess_kl": round(excess, 2)})
            if len(streak) == 3:
                per_day = sum(s["excess_kl"] for s in streak) / 3
                alerts.append({
                    "alert_date": streak[-1]["date"],
                    "days": list(streak),
                    "excess_kl_per_day": round(per_day, 2),
                    "excess_pct": round(100 * per_day /
                                        (sum(s["expected_kl"] for s in streak) / 3), 1),
                    "cost_per_day_inr": round(per_day * tariff_per_kl),
                    "tariff_per_kl_inr": tariff_per_kl,
                    "message": ("Usage has been above the same-weekday baseline "
                                "for 3 straight days. This flags unexplained loss; "
                                "it does not locate it. Inspect."),
                })
        else:
            streak = []
    return alerts


def tank_plan(capacity_l, level_pct, outflow_l_per_hr,
              hours_until_supply, tanker_lead_hours=3.0):
    """One decision: ORDER_TANKER / RESTRICT / MONITOR, with the maths shown."""
    if capacity_l <= 0 or outflow_l_per_hr <= 0:
        raise ValueError("capacity and outflow must be positive")
    usable_l = capacity_l * level_pct / 100.0
    hours_left = usable_l / outflow_l_per_hr
    if hours_left < hours_until_supply + tanker_lead_hours:
        decision = "ORDER_TANKER"
        reason = (f"Tank empties in {hours_left:.1f}h, before the next supply "
                  f"({hours_until_supply:.1f}h) plus {tanker_lead_hours:.0f}h tanker lead time.")
    elif level_pct < 25:
        decision = "RESTRICT"
        reason = f"Tank at {level_pct:.0f}% with {hours_left:.1f}h left: restrict non-essential use."
    else:
        decision = "MONITOR"
        reason = f"{hours_left:.1f}h of water left; next supply in {hours_until_supply:.1f}h."
    return {"usable_l": round(usable_l), "hours_left": round(hours_left, 2),
            "decision": decision, "reason": reason,
            # Latest safe order point, hours from now (never negative).
            "order_within_hours": round(max(0.0, hours_left - tanker_lead_hours), 2)}
