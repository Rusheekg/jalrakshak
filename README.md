# JalRakshak

## Demo

- **Demo video (2:46, with voice):** https://drive.google.com/file/d/1a2lHEjQ_hIj6lICQQjSWNmTByunS58rY/view?usp=sharing
- **Silent captioned copy:** [`docs/demo-silent.mp4`](docs/demo-silent.mp4)
- **Hosted demo** (tickets stored in Redis, not AWS; they reset after 30 minutes): https://jalrakshak-sage.vercel.app
- **Write-up:** [`docs/WRITEUP.md`](docs/WRITEUP.md)

The AWS-native stack (Lambda-style handler, DynamoDB Local, Cedar policy) runs locally and is what the video shows. It was not deployed to a live AWS account. All data is synthetic. JalRakshak flags a possible loss, it does not locate it.


Water early warning for a hostel or apartment block: flags a **possible hidden loss** from daily readings and plans the tank (order a tanker, restrict, or monitor).

**All data is synthetic demo data.** JalRakshak flags a loss, it does not locate it; a person inspects. The maths is deterministic (same-weekday baseline, 3-day persistence rule), not AI/ML. The Rs 75/kL tariff is an editable assumption. The role switch is a demo of the policy, not authentication.

## Run locally (Windows, no Docker)

`sam local` was **not run**: it needs Docker, which is not used here. `template.yaml` and `env.local.json` are kept for SAM, but untested. The same `lambda_handler` is served by `dev_server.py`.

```powershell
pip install -r src/requirements.txt          # boto3, cedarpy
# 1. DynamoDB Local (needs Java 17+), port 8000
#    download dynamodb_local_latest.zip from AWS, unzip to .dynamodb-local/ddb
java "-Djava.library.path=.dynamodb-local/ddb/DynamoDBLocal_lib" -jar .dynamodb-local/ddb/DynamoDBLocal.jar -sharedDb -inMemory -port 8000
# 2. Table (dummy credentials are fine locally)
$env:AWS_ACCESS_KEY_ID="dummy"; $env:AWS_SECRET_ACCESS_KEY="dummy"; $env:AWS_DEFAULT_REGION="us-east-1"
aws dynamodb create-table --endpoint-url http://localhost:8000 --table-name Alerts --billing-mode PAY_PER_REQUEST --attribute-definitions AttributeName=ticket_id,AttributeType=S --key-schema AttributeName=ticket_id,KeyType=HASH
# 3. API on http://127.0.0.1:3000
python dev_server.py
```

**One command instead of the three steps:** `powershell -ExecutionPolicy Bypass -File .\start-local.ps1` (stops any old DynamoDB Local on :8000, starts a fresh one in its own window, creates `Alerts`, runs `dev_server.py` here). Each run gives an empty table.

The table is in-memory: restarting DynamoDB Local clears it (and the confirmed tickets).

Tests: `python -m unittest discover -s tests -v`. API: `contract/API.md`.

## Terminal beat (copy-paste, PowerShell, repo root)

Needs DynamoDB Local on :8000, the `Alerts` table, and `python dev_server.py` running (see above). Use `curl.exe`, not the `curl` alias. DynamoDB Local is in-memory, so restart it to reset the ticket before a retake.

```powershell
# 1. Readings from the synthetic CSV -> alert (expect 2026-12-18, 7.74 kL/day, Rs 581/day at the assumed Rs 75/kL)
$r = Import-Csv data/sample-readings.csv | ForEach-Object { @{date=$_.date; usage_kl=[double]$_.usage_kl} }
@{readings=@($r); tariff_per_kl=75} | ConvertTo-Json -Depth 4 | Set-Content $env:TEMP\dash.json
curl.exe -s -X POST http://127.0.0.1:3000/dashboard -d "@$env:TEMP\dash.json" | python -c "import sys,json; d=json.load(sys.stdin); a=d['alerts'][0]; print(d['data_label'], a['alert_date'], a['excess_kl_per_day'], a['cost_per_day_inr'])"

# 2. Tank plan (expect ORDER_TANKER)
curl.exe -s -X POST http://127.0.0.1:3000/tank-plan -d '{\"capacity_l\":40000,\"level_pct\":32,\"outflow_l_per_hr\":2050,\"hours_until_supply\":10,\"tanker_lead_hours\":3}'

# 3. Resident confirm -> 403, authz "cedar"
curl.exe -s -i -X POST http://127.0.0.1:3000/confirm -d '{\"ticket_id\":\"JR-2026-12-18\",\"role\":\"resident\"}'

# 4. Manager confirm -> 200 (store "dynamodb", authz "cedar"); run it again -> 409
curl.exe -s -i -X POST http://127.0.0.1:3000/confirm -d '{\"ticket_id\":\"JR-2026-12-18\",\"role\":\"manager\"}'
curl.exe -s -i -X POST http://127.0.0.1:3000/confirm -d '{\"ticket_id\":\"JR-2026-12-18\",\"role\":\"manager\"}'

# 5. The item in DynamoDB Local, and the policy that decided
aws dynamodb scan --endpoint-url http://localhost:8000 --table-name Alerts
Get-Content policy.cedar
```

If a `store` shows `memory-fallback` or an `authz` shows `mirror`, say so on camera; do not call it DynamoDB or Cedar.

## Hosted demo (Vercel)
A hosted copy lets anyone try the UI. It is **not built on AWS**: the three `api/*.py` functions call the same `src/handler.py`, but tickets are stored in Redis (Upstash, REST API, `store: "redis (hosted demo)"`) and expire after 30 minutes. Authorisation is still Cedar (`authz: "cedar"`, or `"mirror"` if `cedarpy` cannot load there). Data is synthetic. The AWS-native path (DynamoDB Local + Cedar, `start-local.ps1`) is unchanged and is what the video shows. Store choice by environment: `ALERTS_TABLE` -> DynamoDB; else `KV_REST_API_URL` + `KV_REST_API_TOKEN` -> Redis; else in-memory fallback.

## Honesty labels
Every `/confirm` response carries `store` (`dynamodb` or `memory-fallback`) and `authz` (`cedar` = `policy.cedar` evaluated by cedarpy; `mirror` = plain role check, only if cedarpy is missing). The UI shows both.

## Not claimed
No Bedrock, SNS, S3 or payments. No verified winter water-supply statistic. "One avoided tanker pays for the year" is an argument, not a measured result.
