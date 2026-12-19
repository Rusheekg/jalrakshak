# Decisions

- Docker is not used anywhere. `sam local` was not run; `template.yaml` and `env.local.json` are kept but untested.
- The same `lambda_handler` is served by `dev_server.py` on port 3000 (CORS, OPTIONS gives 204). It sets dummy AWS credentials for boto3 and returns 502 if DynamoDB is unreachable (no silent fallback).
- Table backend is AWS DynamoDB Local 3.3.2 (jar from AWS) on Java 25, port 8000, `-inMemory -sharedDb`; the `Alerts` table is created with the AWS CLI. (moto was the fallback and was not needed.)
- Cedar is evaluated with `cedarpy` 4.12.2 (works on Windows); `authz` is `cedar`, or `mirror` only if the import or policy file fails.
- `policy.cedar` is read from next to `handler.py`, else the repo root. `sam build` would only package `src/`, so a SAM deploy needs the policy copied into `src/` (otherwise `authz` shows `mirror`). Not done: untested path.
- `viewDashboard` permit removed from `policy.cedar` (unused).
- `data_label` defaults to "Synthetic demo data", per `contract/API.md`.
- 409 responses carry `store` only (as in the contract fixture), not `authz`.
- Dev state (`.dynamodb-local/`) is git-ignored.
- `start-local.ps1` starts everything: it kills any listener on :8000 first, so every run gives a clean empty `Alerts` table (first manager confirm is 200).
- Role gating in the UI is a convenience for the demo; the only enforced rule is Cedar on /confirm

## Demo buildings
Synthetic demo data, not claims. Engine run at Rs 75/kL (assumed tariff), 3 buildings:
- Block A (data/sample-readings.csv): alert 2026-12-18, excess 7.74 kL/day, Rs 581/day, flagged 16, 17, 18 Dec.
- Hostel Block B (data/building-b.csv): no alert, no flagged days.
- Apartments Tower C (data/building-c.csv): alert 2026-12-17, excess 27.17 kL/day, Rs 2038/day, flagged 15, 16, 17, 18 Dec (+22% hidden loss from 15 Dec, ~118 kL/day base).
- `/confirm` takes `ticket_id` as an opaque string, so `JR-A-2026-12-18` / `JR-C-2026-12-18` work unchanged.
- B and C weekend bases sit within 10% of weekdays so the 14-day fallback baseline raises no false flags in the first weeks.

## Demo buildings: tank defaults

These editable settings are demo assumptions. Load sample data restores them and reads the level from the last CSV row. Switching buildings or roles preserves edits for each building.

| Building | CSV level | Capacity (L) | Outflow (L/hr) | Supply in (h) | Lead (h) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hostel Block A | 32% | 40000 | 2050 | 10 | 3 |
| Hostel Block B | 55% | 30000 | 1000 | 10 | 3 |
| Apartments Tower C | 55% | 120000 | 6000 | 10 | 3 |

Hosted demo (Vercel) uses Upstash Redis via urllib (`SET ticket:<id> CONFIRMED NX EX 1800`), labelled `redis (hosted demo)`; the AWS path is unchanged. ticket_id is now validated (`^JR-[A-Z]-\d{4}-\d{2}-\d{2}$`) on every store, so two old test ids (`JR-1`, `JR-2`) became valid ones. CSVs are copied into `web/data/` at Vercel build time (not committed).
- Vercel only detects a literal `class handler(BaseHTTPRequestHandler)` in api/*.py, so handlers are written out per file and share `serve()`; functions config keyed by exact file.
