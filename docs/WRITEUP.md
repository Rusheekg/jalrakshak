# JalRakshak: an early-warning tool for hidden water loss and late tanker orders

Built for WeMakeDevs x AWS Winter Hacks.

- Demo video (2:46): https://drive.google.com/file/d/1a2lHEjQ_hIj6lICQQjSWNmTByunS58rY/view?usp=sharing (a silent, captioned copy is in `docs/demo-silent.mp4`)
- Code: https://github.com/Rusheekg/jalrakshak
- Hosted demo (tickets stored in Redis, not AWS): https://jalrakshak-sage.vercel.app

**All data in this project is synthetic demo data.** JalRakshak flags a possible loss, it does not locate it.

## Who it is for, and the problem
Hostels and apartment buildings depend on a water tank that is refilled by scheduled supply and by tankers. Two things go wrong quietly: a leak or a stuck float valve can waste water for days before anyone notices, and a tanker is often ordered too late, once the tank is already low. JalRakshak is a small early-warning tool for the building manager (a hostel warden or apartment facility manager). It reads daily usage and the tank level, flags a possible hidden loss early, and says whether to order a tanker, restrict use, or just monitor.

## What it does
- **Flags a possible hidden loss.** Each day is compared with a same-weekday baseline (the median of up to 4 previous weeks, else the median of up to 14 previous days). A day is flagged when it is more than 15% and more than 0.5 kL above that baseline; an alert is raised after 3 flagged days in a row. It flags a loss; it does not locate it. A person inspects.
- **Plans the tank.** From level, capacity, outflow, hours until supply and tanker lead time it returns ORDER_TANKER, RESTRICT or MONITOR, with a reason and how soon to order.
- **One inspection ticket.** The manager confirms the inspection once; a second confirm is refused (409). A policy decides who may confirm: managers allowed, residents denied.
- **Three demo buildings, roles, bell and reports.** A portfolio strip across Hostel Block A, Hostel Block B (no alert) and Apartments Tower C, each with its own readings and tank. An in-app notification bell (no SMS or email is sent). Manager-only Reports (print as PDF or download CSV). Residents get a read-only view with no money figures.

On the synthetic sample data for Hostel Block A: an alert on 18 Dec after 3 flagged days (16 to 18 Dec), 7.74 kL/day above baseline (18.4%), about Rs 581/day at an assumed Rs 75/kL. At 40,000 L, 32%, supply in 10 hours and 2,050 L/hr outflow, the plan is ORDER_TANKER; below about 985 L/hr it becomes MONITOR.

## Where AWS fits
- **Lambda-style handler:** one `lambda_handler` (`src/handler.py`) serves three POST endpoints (`/dashboard`, `/tank-plan`, `/confirm`), with pure-Python deterministic logic in `src/logic.py`.
- **Amazon DynamoDB:** confirming a ticket is one conditional put (`attribute_not_exists`), which gives the 409 on a second confirm.
- **Cedar policy:** `/confirm` is authorised by `policy.cedar`, evaluated for real with `cedarpy`: only the manager role may confirm.
- `template.yaml` describes the same function, API and table for AWS SAM.

## What was and was not run (honest limits)
- **Docker was not used. `sam local` was not run.** `template.yaml` and `env.local.json` exist but are untested.
- **The same `lambda_handler` runs behind `dev_server.py`** (a small Python HTTP server on port 3000), against **DynamoDB Local** (AWS's local DynamoDB, port 8000) with **Cedar** evaluated for real. This is what the video shows.
- Each `/confirm` response carries `store` (`dynamodb` or `memory-fallback`) and `authz` (`cedar` or `mirror`); the UI shows both, and neither is presented as something it is not.
- Not deployed to AWS. No Bedrock, SNS, S3 or payments.
- The maths is a deterministic rule, not AI or ML.
- The Rs 75/kL tariff and the starting tank settings per building are editable demo assumptions. A flagged day is a "possible hidden loss", not a confirmed leak.
- The Manager/Resident switch is a demo switch, not authentication. The only rule enforced by the server is the Cedar check on `/confirm`.
- "One avoided tanker pays for the year" is an argument, not a measured result. No winter-specific water-supply statistic is quoted.
- Tests: `python -m unittest discover -s tests -v` (22 tests, passing).

## Hosted demo
A hosted link exists so judges can try the interface. Its ticket store is Redis, not AWS, and tickets reset after 30 minutes. The AWS-native stack (DynamoDB Local with a conditional write, Cedar policy) runs locally and is what the video shows.

## Pricing idea
Rs 999 per building per month, as an assumption to be tested, not a result.

## AI tools used
Claude Code (backend, tests, Cedar, docs), Codex (front end in `web/`) and Muse.ai (starter kit and spec).

## Next steps
Real meter integration, running `sam local` and deploying with SAM once Docker is available, per-pipe sensors so a flagged loss can be located, and real authentication instead of the demo role switch.
