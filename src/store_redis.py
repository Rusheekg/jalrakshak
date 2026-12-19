"""Hosted-demo ticket store: Upstash Redis over its REST API (urllib, no dependency).
Not AWS. The label says so; the local AWS path (DynamoDB Local) is unchanged."""
import json, os, urllib.request

LABEL = "redis (hosted demo)"
TTL_S = 1800  # demo tickets reset after 30 minutes


def configured():
    return bool(os.environ.get("KV_REST_API_URL") and os.environ.get("KV_REST_API_TOKEN"))


def _post(command):
    req = urllib.request.Request(
        os.environ["KV_REST_API_URL"], data=json.dumps(command).encode(), method="POST",
        headers={"Authorization": "Bearer " + os.environ["KV_REST_API_TOKEN"],
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as r:  # tests patch this module's _post
        return json.loads(r.read())


def confirm_once(ticket_id):
    """One conditional write. True if created, False if the ticket already existed."""
    return _post(["SET", f"ticket:{ticket_id}", "CONFIRMED", "NX", "EX", str(TTL_S)]).get("result") == "OK"
