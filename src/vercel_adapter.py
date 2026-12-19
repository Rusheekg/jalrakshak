"""Hosted demo only: wrap lambda_handler as a Vercel Python function (BaseHTTPRequestHandler)."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from handler import lambda_handler  # noqa: E402


def serve(h, method, route):
    n = int(h.headers.get("Content-Length") or 0)
    body = h.rfile.read(min(n, 100_001)).decode("utf-8", "replace") if n else ""
    try:
        r = lambda_handler({"httpMethod": method, "path": route, "body": body})
    except Exception as e:  # e.g. Redis unreachable: say so, never fake success
        r = {"statusCode": 502, "headers": {"Content-Type": "application/json",
             "Access-Control-Allow-Origin": "*"},
             "body": json.dumps({"error": f"backend error: {type(e).__name__}"})}
    out = r["body"].encode()
    h.send_response(r["statusCode"])
    for k, v in r["headers"].items():
        h.send_header(k, v)
    h.send_header("Content-Length", str(len(out)))
    h.end_headers()
    h.wfile.write(out)
