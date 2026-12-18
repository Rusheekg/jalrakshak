# JalRakshak — first hour (tonight, Fri 18 Dec)

Goal by midnight: Gate 1 proven or fallback chosen. Nothing else matters tonight.
Deadline: submit by **6 PM IST Sun 20 Dec**, hard close midnight.

## 0. Repo (10 min)
Fresh **public** repo `jalrakshak`. Commit this skeleton as-is first —
judges want a brand-new project built during the event, with commit history.
Do not commit secrets, `.aws/`, or any audit report.

## 1. Logic gate (5 min) — already green when this kit was made, re-run it
```bash
python3 -m unittest discover -s tests -v
python3 data/generate_sample_data.py
```
Pass = 3 tests OK (no-alert month · leak alerts day 3 · tank decision flips).

## 2. AWS gate (the risky one — one laptop, tonight)
> Superseded on this machine: no Docker. Use `README.md` (DynamoDB Local jar + `dev_server.py`). The Docker/SAM commands below were not run.
```bash
docker run -d --name dynamodb-local -p 8000:8000 amazon/dynamodb-local
aws dynamodb create-table --endpoint-url http://localhost:8000 \
  --table-name Alerts --billing-mode PAY_PER_REQUEST \
  --attribute-definitions AttributeName=ticket_id,AttributeType=S \
  --key-schema AttributeName=ticket_id,KeyType=HASH
sam local start-api        # serves http://127.0.0.1:3000
curl -X POST localhost:3000/tank-plan -H 'Content-Type: application/json' \
  -d '{"capacity_l":40000,"level_pct":32,"outflow_l_per_hr":2050,"hours_until_supply":10}'
curl -X POST localhost:3000/confirm -H 'Content-Type: application/json' \
  -d '{"ticket_id":"t1","role":"manager"}'     # expect 200, store dynamodb
curl -X POST localhost:3000/confirm -H 'Content-Type: application/json' \
  -d '{"ticket_id":"t1","role":"manager"}'     # expect 409
curl -X POST localhost:3000/confirm -H 'Content-Type: application/json' \
  -d '{"ticket_id":"t2","role":"resident"}'    # expect 403 DENY
```
Note: inside SAM local, DynamoDB endpoint must be reachable from the
container — set `DYNAMODB_ENDPOINT=http://host.docker.internal:8000` in
template.yaml if `store` comes back `memory-fallback`. That label is honest;
never demo a memory-fallback confirm as DynamoDB.

Cedar: evaluate `policy.cedar` with the Cedar CLI/cedarpy at this gate and
screenshot manager=ALLOW, resident=DENY. Until that terminal output exists,
the handler's role check is a mirror of the policy, not Cedar deciding —
say exactly that if asked, and wire real evaluation Saturday.

**Fallback if SAM is not running by midnight:** same `handler.py` behind a
plain Python HTTP server + DynamoDB Local in Docker; `template.yaml` stays
in the repo. Decide tonight, not Sunday.

## 3. UI gate (5 min)
Open `web/index.html`. Chart with 3 red days, alert card, outflow slider
flipping ORDER TANKER → MONITOR, role switch. With SAM running, confirm
hits the real API; without it, the page labels itself an offline mirror.

## Honesty checklist (judges punish the opposite)
- [ ] "Synthetic demo data" visible in UI, README and writeup
- [ ] Deterministic maths stated; no "AI predicts leaks" claim
- [ ] Daily readings flag loss, do not locate it — inspection by a human
- [ ] Tariff ₹75/kL labelled an assumption / manager input
- [ ] No Bedrock/SNS/S3 claims — local SAM + DynamoDB Local + Cedar only
- [ ] Credits: problem-statement suggestion doc; libraries used
- [ ] AI coding tools listed: Claude Code + Codex (+ anything else actually used)
- [ ] Delete any writeup claim the demo video does not show

## Split reminder
Rusheek — logic, handler, SAM/DynamoDB/Cedar, tests.
Shailu — index.html polish, demo recording, writeup/README.
Saturday: endpoints + UI + Cedar wired + static deploy + rehearse once.
Sunday: bug-fix only after noon, record under 3:00, submit by 6 PM.
