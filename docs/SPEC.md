# JalRakshak - Spec v2 (built on the starter kit)

Starter = `jalrakshak-starter.zip` (from Muse.ai), reviewed: unit tests pass; the Cedar policy decides manager ALLOW / resident DENY (checked with cedarpy); the sample data triggers exactly one alert on 18 Dec after 3 flagged days (16 to 18 Dec) and was stable across 300 random seeds (no misses, no false alerts). **Build on it. Do not rewrite it.**
Deadline: submit by 6 PM IST Sun 20 Dec 2026 (hard close midnight). Ponytail rule: the best code is code never written.

## Honesty rules (requirements)
- Data is synthetic and labelled "Synthetic demo data" in the UI, README and write-up.
- Readings can flag a loss, not locate it. Say "possible hidden loss", never "leak confirmed". Inspection is by a human.
- Maths is deterministic. No AI, no ML claim.
- Tariff Rs 75/kL is an editable assumption, labelled wherever Rs appears.
- The role dropdown is a demo of the policy, labelled "demo switch, not authentication".
- `store` and `authz` labels are shown. Never present a memory-fallback confirm as DynamoDB, or a role check mirror as Cedar.
- Every number on screen comes from the API. The browser does not compute alerts, forecasts or decisions.
- No claim in the write-up that the video does not show. No Bedrock, SNS, S3 or payment claims.
- I found no verified winter-specific water-supply statistic; the write-up states the December supply-cut scenario in one plain sentence and quotes no figure.

## What exists (keep) and what to change
| Area | Starter | Change |
|---|---|---|
| `src/logic.py` | alert logic and tank plan, tested | add `daily_series()` for the `days` field; keep the rest as is |
| `src/handler.py` | `/dashboard`, `/tank-plan`, `/confirm`; conditional put gives 409; role check mirrors the policy | return `days`; OPTIONS 204; evaluate Cedar for real (`cedarpy`) and add `authz`; keep `store` |
| `policy.cedar` | manager permit, default deny | remove the unused `viewDashboard` permit |
| `template.yaml` | one function, one API, one table | give the table `TableName: Alerts` and set `ALERTS_TABLE: Alerts`; add CORS; local endpoint through an env-vars file |
| `tests/` | 3 tests | add: `daily_series` flags exactly 3 days; RESTRICT case; handler 200/409/403/OPTIONS |
| `web/index.html` | dark theme, emoji, hard-coded chart and numbers, decision computed in the browser, fake "offline mirror" confirm | **replace** with the minimal Annapurna-style page below, fed only by the API |
| `README-FIRST-HOUR.md` | tonight's gate | keep; Claude Code follows it |

## Likely problems (verify at the gate tonight; I could not run Docker or SAM here)
1. Local table name: `!Ref AlertsTable` may resolve to the logical id locally, while the gate creates a table called `Alerts`. Fixed by the literal name above.
2. Browser preflight: a page on port 8000 calling the API on 3000 with a JSON body sends OPTIONS first; without CORS config SAM local may reject it. Fixed by the Cors block plus the OPTIONS handling.
3. The Lambda container reaching DynamoDB Local: `host.docker.internal:8000`, or a shared docker network with `--docker-network`. Use `sam local start-api --env-vars env.local.json`.
4. `cedarpy` must be in `src/requirements.txt` so `sam build` packages it. If it will not install, use the Cedar CLI via `subprocess`; if neither works by midnight, keep the mirror and label `authz:"mirror"`, and say exactly that.
5. Fallback if SAM is not running by midnight: the same `handler.py` behind a plain Python HTTP server (about 20 lines) plus DynamoDB Local. Decide tonight.

## UI (`web/index.html`): minimal, in the style of Annapurna
Follow `docs/STYLE.md` and `docs/style-reference/annapurna-home.png`. One file, vanilla JS, canvas chart drawn by hand, no framework, no build step, no emoji, no gradients.
One scroll, top to bottom:
1. **Top strip** (dark green): "SYNTHETIC DEMO DATA - JALRAKSHAK FLAGS A LOSS, IT DOES NOT LOCATE IT".
2. **Header**: wordmark "JalRakshak", tagline "Know before the tank runs dry."; on the right a "Demo role" select (Manager / Resident) with "demo switch, not authentication".
3. **Hero band**: eyebrow "WATER EARLY WARNING, HOSTEL TO TANKER"; H1 "Know before the tank *runs dry*."; one sentence; buttons "Load sample data" (primary) and "Choose CSV" (outline). Two counters like Annapurna's: "kL/day possible loss" (`alerts[0].excess_kl_per_day`) and "Rs/day at an assumed Rs 75/kL" (`cost_per_day_inr`, tariff field editable and re-posted). Em dash until loaded.
4. **Three-point row**: "Flags, does not locate" / "Assumed tariff, editable" / "Synthetic demo data".
5. **Two columns.** Left: heading "Usage vs *baseline*." and a thin rule; the chart from `days` (bars for `usage_kl`, a line for `expected_kl`, flagged days in the loss colour **and** hatched **and** labelled; axis labels, legend) and the caption "Flags a loss, does not locate it." Right: a rounded beige "Tank plan" panel with two white cards:
   - **Decision card**: `decision` as the headline (ORDER TANKER / RESTRICT / MONITOR), `reason`, "Order within X h" when ORDER, a thin level bar, the outflow slider (0.6 to 3.0 kL/hr) with its value, and small fields for level % (pre-filled from the CSV's last `tank_level_pct`), capacity (40,000 L), hours until supply (10) and tanker lead (3). Posts to `/tank-plan` with a 150 ms debounce on every change.
   - **Ticket card**: "Ticket JR-<alert_date>", status chip Open / Confirmed, "Confirm inspection" button. Success banner on 200 showing `store` and `authz`; "Only a manager can approve (policy: DENY)" on 403; "Already confirmed" on 409. If the API cannot be reached: "Can't reach the API. Start SAM local." (no fake confirm).
6. **Footer**: one line of limits.
Loading, empty and error states. Respect reduced-motion. Readable at 1280x720 for recording, usable at 390px.

## Tests that must pass
`python3 -m unittest discover -s tests -v` (the starter's 3, plus the additions above) before any UI polish. Never loosen an assertion to make a test pass.

## Demo (under 3:00), with the real numbers
1. 0:00 Problem: supply cut, tanker late, tank at 32%, usage about 18% above normal for 3 days.
2. 0:20 Load sample data: chart, 3 marked days, 7.74 kL/day, Rs 581/day at the assumed tariff.
3. 0:50 Tank plan: ORDER TANKER (empty in 6.2 h, order within 3.2 h); drag the slider below about 985 L/hr: it flips to MONITOR live. (RESTRICT shows when level is under 25%: set 20% and 600 L/hr.)
4. 1:30 Manager confirms (200); confirm again (409); switch to resident: DENY.
5. 2:00 Terminal: SAM local running, the `Alerts` item in DynamoDB Local, the Cedar decision.
6. 2:30 Rs 999/building/month and limits stated. "One avoided tanker pays for the year" is an argument, not a measured result; say it as one.

## Timeline and split (IST)
Fri 18 tonight: commit the starter as-is first (judges want history), tests, the gate, fixtures committed. Sat 19: handler fixes and Cedar in the morning, UI in the afternoon, wiring and one full rehearsal in the evening; cut line 18:00. Sun 20: bug-fix only after 12:00, record, upload, open every link signed out, submit by 18:00.
Claude Code owns `src/`, `tests/`, `template.yaml`, `policy.cedar`, `data/`, `contract/`, `README*`. Codex owns `web/` only.
