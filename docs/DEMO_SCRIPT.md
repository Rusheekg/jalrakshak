# JalRakshak demo script (target 2:50, hard limit 3:00)

Put this file at `docs/DEMO_SCRIPT.md`.

## Before you record (once)
1. Close all server windows. Run `powershell -ExecutionPolicy Bypass -File .\start-local.ps1` (fresh ticket). Page server: `python -m http.server 8080`.
2. Open `http://localhost:8080/web/index.html`, Ctrl+Shift+R. Browser at 100% zoom, one tab, bookmarks bar hidden, window about 1280x720.
3. Role: Manager. Building: Hostel Block A. Nothing loaded yet.
4. Dry run once, then restart `start-local.ps1` again (the dry run uses up the ticket) and record.
5. Record with Win+Alt+R (Xbox Game Bar) or OBS. Speak slowly. Cuts are fine.

## Shot list

| Time | On screen | Say (plain, short) |
|---|---|---|
| 0:00-0:15 | Empty Dashboard, Block A, banner visible | "In hostels and apartments, a leaking tank or a pipe fault goes unnoticed for days, and then the tanker is ordered too late. JalRakshak is a small early-warning tool for the building manager." |
| 0:15-0:40 | Click **Load sample data**. Pause on the four cards and the trend | "This is synthetic demo data. Latest day 49.7 kilolitres. Excess 7.74 kL a day. At an assumed Rs 75 a kilolitre, that is Rs 581 a day. Three days in a row above normal. It flags a possible hidden loss. It does not locate it." |
| 0:40-1:05 | **Usage & Analysis**: trend with red days, scroll to daily table | "The rule is plain maths, not AI. Expected usage is the median of the same weekday over earlier weeks. A day is flagged when it is more than 15 percent above that. Three flagged days in a row raise an alert." |
| 1:05-1:35 | **Tank Planning**. Point at ORDER TANKER, 6.2 h, order within 3.2 h. Drag outflow down to about 950, show MONITOR, drag back to 2050 | "At 32 percent the tank empties in 6.2 hours. Supply is 10 hours away and a tanker takes 3, so: order within 3.2 hours. Lower the outflow and the advice changes to monitor. All numbers come from the API." |
| 1:35-2:05 | **Inspection Tickets**: Review & confirm, then click again | "The manager confirms the inspection. The server writes it to DynamoDB with a conditional write, so the first confirm succeeds. A second confirm is refused as already confirmed, nobody can double-book the same ticket." |
| 2:05-2:30 | Switch role to **Resident**, open Tickets, click **Try to confirm anyway** | "Residents see the same data but cannot act. If a resident tries to confirm anyway, a Cedar policy on the server says deny. The role switch is a demo switch, not authentication. The Cedar check on confirm is the real rule." |
| 2:30-2:45 | Back to Manager. Switch building to **Block B** (no alert, MONITOR), then **Tower C** (alert, order tanker). Open the bell, then **Reports**, point at Print and Download CSV | "Each building has its own readings and tank. The bell is an in-app list only, no SMS or email. Reports can be printed or downloaded as CSV." |
| 2:45-2:50 | Dashboard, banner visible | "Built with a Lambda handler, DynamoDB and Cedar, running locally. Data is synthetic, and a person must inspect any possible loss. Thank you." |

## Do not say
- "Deployed on AWS" or "live on AWS". The demo runs the AWS pieces locally, say so if asked.
- "Leak detected" or "leak confirmed". Say "possible hidden loss".
- "AI" or "machine learning" for the detection.
- Any water statistic you have not checked.

## If something goes wrong while recording
- Ticket already confirmed from an earlier take: restart `start-local.ps1`, reload the page, retake.
- Numbers differ from the table above: you are not on Block A or sample data was not reloaded.
- Do not edit code during recording day. Re-record instead.

## After recording
Upload to YouTube as Unlisted (or Public), open the link signed out in a private window, and check it plays under 3:00.
