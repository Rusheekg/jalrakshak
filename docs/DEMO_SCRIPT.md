# JalRakshak demo: final script (2:46)

This is the narration used in the submitted demo video, matched to what is on screen. Demo video: https://drive.google.com/file/d/1a2lHEjQ_hIj6lICQQjSWNmTByunS58rY/view?usp=sharing . A silent captioned copy is `docs/demo-silent.mp4`.

How the video was made: the screen was recorded from the local stack (`start-local.ps1` for the Lambda-style handler and DynamoDB Local, `python -m http.server 8080` for the page), the voice was recorded per scene, and the two were edited together.

| Scene | On screen | Narration |
|---|---|---|
| 1 | Empty Dashboard with title overlay | In hostels and apartments, a leaking pipe or a stuck float valve can waste water for days before anyone notices. Then the tank runs low, and the tanker is ordered too late. JalRakshak is a small early-warning tool for the building manager. |
| 2 | Load sample data, Hostel Block A | We load synthetic demo data for Hostel Block A. Latest day: forty-nine point seven kilolitres. Excess usage: seven point seven four kilolitres a day. At an assumed seventy-five rupees a kilolitre, that is five hundred eighty-one rupees a day, for three days in a row. JalRakshak flags a possible hidden loss. It does not locate it. |
| 3 | Usage and Analysis, switching buildings | The rule is plain maths, not AI. Expected usage is the median of the same weekday over earlier weeks. A day is flagged when it is more than fifteen percent above that, and three flagged days in a row raise the alert. Each building has its own readings. |
| 4 | Tank Planning for Block A, B, then Tower C | Tank planning turns this into a decision. Block A's tank is low, so the advice is: order a tanker within three point two hours. Healthy Block B just says monitor. Tower C has a bigger tank: order within eight hours. Every number comes from the API. |
| 5 | Inspection Tickets, confirm twice (Tower C) | The manager confirms the inspection for Tower C. The server writes the ticket to DynamoDB with a conditional write, so the first confirm succeeds. A second confirm is refused as already confirmed. Nobody can book the same inspection twice. |
| 6 | Reports | Managers can also open a report, to print or download as a CSV. |
| 7 | Resident role, bell, denied attempt | Now switch to a resident. Same readings, same buildings, but no money figures and no controls. The bell is an in-app list only, with no SMS or email. If a resident tries to confirm anyway, a Cedar policy on the server says deny, and the attempt is logged. The role switch is a demo switch, not real sign-in. The Cedar check on confirm is the real rule. |
| 8 | Dashboard, Block A | JalRakshak runs on a Lambda handler, DynamoDB and Cedar, running locally for this demo. A hosted version is linked in our write-up. It stores tickets in Redis, not AWS. All data is synthetic, and a person must always inspect a possible loss. Thank you. |

## Things the video must not claim
- Deployed on AWS or live on AWS. The AWS pieces run locally.
- "Leak detected" or "leak confirmed". It is a possible hidden loss.
- AI or machine learning for the detection. It is plain maths.
