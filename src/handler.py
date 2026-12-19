"""One Lambda handler, simple path routing (Ponytail: no framework).

Routes: POST /dashboard {readings, tariff_per_kl}
        POST /tank-plan {capacity_l, level_pct, outflow_l_per_hr, hours_until_supply}
        POST /confirm   {ticket_id, role}   -> 200 once, 409 on second confirm,
                                                403 for resident (Cedar policy)
        OPTIONS any     -> 204 (CORS preflight)
Ticket state: DynamoDB conditional write when ALERTS_TABLE is set; in-memory
fallback otherwise, labelled in the response (`store`) so the demo never claims
persistence it did not use. Authorisation is evaluated by Cedar (cedarpy);
`authz` says "cedar", or "mirror" if cedarpy cannot be imported.
# shortcut: readings arrive in the request; persist them when multi-building arrives.
"""
import json, os, re
from pathlib import Path
from logic import detect_alerts, daily_series, tank_plan

_confirmed = set()  # fallback only; DynamoDB conditional write is the real path
_HERE = Path(__file__).resolve().parent
# policy.cedar lives at the repo root locally; sam build copies it next to the handler.
_POLICY = next((p for p in (_HERE / "policy.cedar", _HERE.parent / "policy.cedar") if p.exists()), None)
TICKET_RE = re.compile(r"^JR-[A-Z]-\d{4}-\d{2}-\d{2}$")
MAX_BODY = 100_000  # bytes
CORS = {"Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "Content-Type",
        "Access-Control-Allow-Methods": "POST,OPTIONS"}


def _authorize(role):
    """Return (allowed, label). Real Cedar evaluation; label is honest."""
    try:
        import cedarpy
        res = cedarpy.is_authorized(
            {"principal": f'Role::"{role}"', "action": 'Action::"confirmTicket"',
             "resource": 'Ticket::"any"', "context": {}},
            _POLICY.read_text(), [])
        return res.allowed, "cedar"
    except (ImportError, AttributeError):  # no cedarpy or no policy file
        return role == "manager", "mirror"


def _confirm(ticket_id, role):
    if not isinstance(ticket_id, str) or not TICKET_RE.fullmatch(ticket_id):
        return 400, {"error": "ticket_id must look like JR-A-2026-12-18"}
    allowed, authz = _authorize(role)
    if not allowed:
        return 403, {"error": f"DENY: {role} cannot confirm tickets", "authz": authz}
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
        return 200, {"ticket_id": ticket_id, "status": "CONFIRMED",
                     "store": "dynamodb", "authz": authz}
    import store_redis  # hosted demo only: Redis, not AWS
    if store_redis.configured():
        if not store_redis.confirm_once(ticket_id):
            return 409, {"error": "already confirmed", "store": store_redis.LABEL}
        return 200, {"ticket_id": ticket_id, "status": "CONFIRMED",
                     "store": store_redis.LABEL, "authz": authz}
    if ticket_id in _confirmed:
        return 409, {"error": "already confirmed", "store": "memory-fallback"}
    _confirmed.add(ticket_id)
    return 200, {"ticket_id": ticket_id, "status": "CONFIRMED",
                 "store": "memory-fallback", "authz": authz}


def lambda_handler(event, _context=None):
    if event.get("httpMethod") == "OPTIONS":
        return {"statusCode": 204, "headers": CORS, "body": ""}
    path = event.get("path") or event.get("rawPath", "/")
    if len(event.get("body") or "") > MAX_BODY:
        return {"statusCode": 413, "headers": {"Content-Type": "application/json", **CORS},
                "body": json.dumps({"error": "request body over 100 KB"})}
    try:
        body = json.loads(event.get("body") or "{}")
        if path.endswith("/dashboard"):
            readings, tariff = body["readings"], body.get("tariff_per_kl", 75.0)
            status, payload = 200, {
                "data_label": body.get("data_label", "Synthetic demo data"),
                "alerts": detect_alerts(readings, tariff),
                "days": daily_series(readings)}
        elif path.endswith("/tank-plan"):
            status, payload = 200, tank_plan(
                body["capacity_l"], body["level_pct"], body["outflow_l_per_hr"],
                body["hours_until_supply"], body.get("tanker_lead_hours", 3.0))
        elif path.endswith("/confirm"):
            status, payload = _confirm(body["ticket_id"], body.get("role", "resident"))
        else:
            status, payload = 404, {"error": f"no route {path}"}
    except (KeyError, ValueError, TypeError) as e:
        status, payload = 400, {"error": str(e)}
    return {"statusCode": status, "headers": {"Content-Type": "application/json", **CORS},
            "body": json.dumps(payload)}
