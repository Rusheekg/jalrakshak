# JalRakshak - write-up (draft)

**All data in this project is synthetic demo data.** (Draft: claims below must match what the final video shows; edit before submitting.)

## Problem
In a December supply cut, a hostel or apartment block can run its tank low while the tanker is late. Nobody notices a slow, steady rise in daily use until the tank is nearly empty. JalRakshak reads daily usage and the tank level, flags a possible hidden loss early, and tells the manager whether to order a tanker, restrict use, or just monitor.

## What it does
- **Flags a possible hidden loss.** Each day is compared with a same-weekday baseline (median of up to 4 previous weeks, else the median of up to 14 previous days). A day is flagged when it is more than 15% and more than 0.5 kL above that baseline; an alert is raised after 3 flagged days in a row. It flags a loss; it does not locate it. A person inspects.
- **Plans the tank.** From level, capacity, outflow, hours until supply and tanker lead time it returns ORDER_TANKER, RESTRICT or MONITOR, with a reason and how soon to order.
- **Manager confirms the inspection.** A ticket is confirmed once (a second confirm returns 409). A policy decides who may confirm: managers allowed, residents denied.

On the synthetic sample data: an alert on 18 Dec after 3 flagged days (16 to 18 Dec), 7.74 kL/day above baseline (18.4%), about Rs 581/day at an assumed Rs 75/kL. At 40,000 L, 32%, supply in 10 hours and 2,050 L/hr outflow, the plan is ORDER_TANKER; below about 985 L/hr it becomes MONITOR.

## How it is built
- Python 3.12 AWS Lambda-style handler (`src/handler.py`) with three POST endpoints (`/dashboard`, `/tank-plan`, `/confirm`), pure-Python deterministic logic (`src/logic.py`), DynamoDB for tickets (conditional put gives the 409), and the Cedar policy (`policy.cedar`) evaluated with `cedarpy`.
- One-file vanilla-JS front end with a hand-drawn canvas chart. Every number on screen comes from the API; the browser computes no alerts, forecasts or decisions.
- `template.yaml` describes the same function, API and table for AWS SAM.

## What was and was not run (honest limits)
- **Docker was not used. `sam local` was not run.** `template.yaml` and `env.local.json` exist but are untested.
- **The same `lambda_handler` runs behind `dev_server.py`** (a small Python HTTP server on port 3000), against **DynamoDB Local** (AWS's local DynamoDB, port 8000) with **Cedar** evaluated for real by `cedarpy`. This is what the demo shows.
- Each `/confirm` response carries `store` (`dynamodb` or `memory-fallback`) and `authz` (`cedar` or `mirror`); the UI shows both, and neither is presented as something it is not.
- Not deployed to AWS. No Bedrock, SNS, S3 or payments.
- The maths is a deterministic rule, not AI or ML.
- The Rs 75/kL tariff is an editable assumption. The role dropdown is a demo of the policy, not authentication.
- "One avoided tanker pays for the year" is an argument, not a measured result. No winter-specific water-supply statistic is quoted.
- Tests: `python -m unittest discover -s tests -v` (10 tests, passing at the time of writing).

## Hosted demo
A hosted link exists so judges can try the UI. Its ticket store is Redis, not AWS, and tickets reset after 30 minutes. The AWS-native stack (DynamoDB Local with a conditional write, Cedar policy) runs locally and is what the video shows.

## Pricing idea
Rs 999 per building per month, as an assumption to be tested, not a result.

## AI tools used
Claude Code (backend, tests, Cedar, docs), Codex (front end in `web/`) and Muse.ai (starter kit and spec).

## Next steps
Real meter integration, running `sam local` and deploying with SAM once Docker is available, per-pipe sensors so a flagged loss can be located, and real authentication instead of the demo role switch.
