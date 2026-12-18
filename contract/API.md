# API contract (frozen). Based on the starter's handler; the only additions are `days`, `authz`, and OPTIONS.
Base URL `http://127.0.0.1:3000` (SAM local). JSON in, JSON out. Fixtures in `contract/fixtures/` are real outputs of the engine.

## POST /dashboard
Body: `{"readings":[{"date":"2026-11-14","usage_kl":37.62}, ...], "tariff_per_kl":75}` (`tariff_per_kl` optional, default 75, an assumption).
200: `{"data_label":"Synthetic demo data", "alerts":[...], "days":[...]}` (fixture `dashboard.json`; no-alert case `dashboard-no-alert.json`)
- `alerts[]` (0 or more; the UI uses `alerts[0]`): `{alert_date, days:[{date,actual_kl,expected_kl,excess_kl}], excess_kl_per_day, excess_pct, cost_per_day_inr, tariff_per_kl_inr, message}`
- `days[]` (**new**, one per reading): `{date, usage_kl, expected_kl|null, excess_kl|null, flagged}`; `flagged` = excess > 15% of expected and > 0.5 kL for that day. `expected_kl` is the same-weekday median of up to 4 previous weeks, else the median of up to 14 previous days.
- 400 `{"error": "..."}` on bad input.
Sample data result: alert on 2026-12-18, 3 flagged days (16, 17, 18 Dec), 7.74 kL/day, 18.4%, Rs 581/day at the assumed Rs 75/kL.

## POST /tank-plan
Body: `{"capacity_l":40000,"level_pct":32,"outflow_l_per_hr":2050,"hours_until_supply":10,"tanker_lead_hours":3}` (last optional, default 3).
200: `{usable_l, hours_left, decision:"ORDER_TANKER"|"RESTRICT"|"MONITOR", reason, order_within_hours}`
Rule: ORDER_TANKER if hours_left < hours_until_supply + lead; else RESTRICT if level < 25%; else MONITOR.
Fixtures: `tank-plan-order.json` (2,050 L/hr), `tank-plan-monitor.json` (900 L/hr), `tank-plan-restrict.json` (level 20%, 600 L/hr).
At 40,000 L, 32%, supply in 10 h, the decision flips from ORDER_TANKER to MONITOR when outflow drops below about 985 L/hr.

## POST /confirm
Body: `{"ticket_id":"JR-2026-12-18","role":"manager"|"resident"}` (the UI builds the id as `JR-` plus `alerts[0].alert_date`).
- 200 `{ticket_id, status:"CONFIRMED", store:"dynamodb"|"memory-fallback", authz:"cedar"|"mirror"}`
- 409 `{error:"already confirmed", store}` on a second confirm
- 403 `{error:"DENY: resident cannot confirm tickets", authz}` (authorisation happens before the table is touched)
`store` and `authz` are honesty labels. The UI shows them, and the demo never presents `memory-fallback` as DynamoDB or `mirror` as Cedar.

## OPTIONS (any path)
Return 204 with CORS headers (`Access-Control-Allow-Origin: *`, `Allow-Headers: Content-Type`, `Allow-Methods: POST,OPTIONS`), because the browser page on another port sends a preflight.
