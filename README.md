# JalRakshak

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

The table is in-memory: restarting DynamoDB Local clears it (and the confirmed tickets).

Tests: `python -m unittest discover -s tests -v`. API: `contract/API.md`.

## Honesty labels
Every `/confirm` response carries `store` (`dynamodb` or `memory-fallback`) and `authz` (`cedar` = `policy.cedar` evaluated by cedarpy; `mirror` = plain role check, only if cedarpy is missing). The UI shows both.

## Not claimed
No Bedrock, SNS, S3 or payments. No verified winter water-supply statistic. "One avoided tanker pays for the year" is an argument, not a measured result.
