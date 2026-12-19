import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from vercel_adapter import serve  # noqa: E402


# Vercel detects a literal `class handler(BaseHTTPRequestHandler)`; a factory is not detected.
class handler(BaseHTTPRequestHandler):
    def do_POST(self): serve(self, "POST", "/dashboard")
    def do_OPTIONS(self): serve(self, "OPTIONS", "/dashboard")
