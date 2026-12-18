"""One Lambda handler, simple path routing (Ponytail: no framework).

Routes: POST /dashboard {readings, tariff_per_kl}
        POST /tank-plan {capacity_l, level_pct, outflow_l_per_hr, hours_until_supply}
        POST /confirm   {ticket_id, role}   -> 200 once, 409 on second confirm,
                                                403 for resident (Cedar policy)
Ticket state: DynamoDB (Local in dev) conditional write when ALERTS_TABLE is
set; in-memory fallback otherwise, labelled in the response so the demo never
claims persistence it did not use.
# shortcut: readings arrive in the request; persist them when multi-building arrives.
"""
import json, os
from logic import detect_alerts, tank_plan

_confirmed = set()  # fallback only; DynamoDB conditional write is the real path


def _confirm(ticket_id, role):
    # Mirrors policy.cedar: only manager may confirm. Wire real Cedar
    # evaluation at Gate 1 and keep this as the enforcement point;
    # do not claim Cedar in the demo until the terminal shows it deciding.
    if role != "manager":
        return 403, {"error": "DENY: resident cannot confirm tickets (policy.cedar)"}
    table = os.environ.get("ALERTS_TABLE")
    if table:
        import boto3
        from botocore.exceptions import ClientError
        ddb = boto3.resource("dynamodb",
                             endpoint_url=os.environ.get("DYNAMODB_ENDPOINT") or None)
        try:
            ddb.Table(table).put_item(
                Item={"ticket_id": ticket_id, "status": "CONFIRMED"},
                ConditionExpression="attribute_not_exists(ticket_id)")
        except ClientError as e:
            if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
                return 409, {"error": "already confirmed", "store": "dynamodb"}
            raise
        return 200, {"ticket_id": ticket_id, "status": "CONFIRMED", "store": "dynamodb"}
    if ticket_id in _confirmed:
        return 409, {"error": "already confirmed", "store": "memory-fallback"}
    _confirmed.add(ticket_id)
    return 200, {"ticket_id": ticket_id, "status": "CONFIRMED", "store": "memory-fallback"}


def lambda_handler(event, _context=None):
    path = event.get("path") or event.get("rawPath", "/")
    body = json.loads(event.get("body") or "{}")
    try:
        if path.endswith("/dashboard"):
            status, payload = 200, {"alerts": detect_alerts(
                body["readings"], body.get("tariff_per_kl", 75.0)),
                "data_label": body.get("data_label", "manager readings")}
        elif path.endswith("/tank-plan"):
            status, payload = 200, tank_plan(
                body["capacity_l"], body["level_pct"], body["outflow_l_per_hr"],
                body["hours_until_supply"], body.get("tanker_lead_hours", 3.0))
        elif path.endswith("/confirm"):
            status, payload = _confirm(body["ticket_id"], body.get("role", "resident"))
        else:
            status, payload = 404, {"error": f"no route {path}"}
    except (KeyError, ValueError) as e:
        status, payload = 400, {"error": str(e)}
    return {"statusCode": status,
            "headers": {"Content-Type": "application/json",
                        "Access-Control-Allow-Origin": "*"},
            "body": json.dumps(payload)}
