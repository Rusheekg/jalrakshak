"""Serve the same lambda_handler on http://127.0.0.1:3000 (stand-in for `sam local start-api`).

Run from the repo root:  python dev_server.py
Needs DynamoDB on :8000 with an `Alerts` table (see README). Dummy AWS values are set
below because boto3 insists on credentials even for a local endpoint.
# shortcut: single-threaded http.server; fine for a demo, not for production.
"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

os.environ.setdefault("AWS_ACCESS_KEY_ID", "dummy")
os.environ.setdefault("AWS_SECRET_ACCESS_KEY", "dummy")
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")
os.environ.setdefault("ALERTS_TABLE", "Alerts")
os.environ.setdefault("DYNAMODB_ENDPOINT", "http://localhost:8000")
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from handler import lambda_handler  # noqa: E402


class H(BaseHTTPRequestHandler):
    def _run(self, method):
        n = int(self.headers.get("Content-Length") or 0)
        event = {"httpMethod": method, "path": self.path.split("?")[0],
                 "body": self.rfile.read(n).decode() if n else ""}
        try:
            r = lambda_handler(event)
        except Exception as e:  # e.g. DynamoDB not reachable: say so, never fake success
            r = {"statusCode": 502, "headers": {"Content-Type": "application/json",
                 "Access-Control-Allow-Origin": "*"},
                 "body": json.dumps({"error": f"backend error: {type(e).__name__}: {e}"})}
        self.send_response(r["statusCode"])
        for k, v in r["headers"].items():
            self.send_header(k, v)
        body = r["body"].encode()
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self): self._run("POST")
    def do_OPTIONS(self): self._run("OPTIONS")


if __name__ == "__main__":
    print("JalRakshak dev server on http://127.0.0.1:3000 (table:", os.environ["ALERTS_TABLE"], ")")
    HTTPServer(("127.0.0.1", 3000), H).serve_forever()
