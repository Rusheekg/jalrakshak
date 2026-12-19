"""Hosted demo only: wrap lambda_handler as a Vercel Python function (BaseHTTPRequestHandler)."""
import json, sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from handler import lambda_handler  # noqa: E402


def make_handler(route):
    class handler(BaseHTTPRequestHandler):
        def _run(self, method):
            n = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(min(n, 100_001)).decode("utf-8", "replace") if n else ""
            try:
                r = lambda_handler({"httpMethod": method, "path": route, "body": body})
            except Exception as e:  # e.g. Redis unreachable: say so, never fake success
                r = {"statusCode": 502, "headers": {"Content-Type": "application/json",
                     "Access-Control-Allow-Origin": "*"},
                     "body": json.dumps({"error": f"backend error: {type(e).__name__}"})}
            out = r["body"].encode()
            self.send_response(r["statusCode"])
            for k, v in r["headers"].items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def do_POST(self): self._run("POST")
        def do_OPTIONS(self): self._run("OPTIONS")
    return handler
