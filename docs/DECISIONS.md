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
