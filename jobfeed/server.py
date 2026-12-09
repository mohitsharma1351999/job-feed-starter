"""GET /jobs?city=Pune&q=analyst — fresher feed as JSON, newest first.

Run from the repo root:

    python -m jobfeed.server
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

ROOT = Path(__file__).resolve().parents[1]
JOBS = load(ROOT / "data" / "jobs.json")

def _flag(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no"}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.rstrip("/") != "/jobs":
            self._send(404, {"error": "not found"})
            return
        qs = parse_qs(parsed.query)
        city = (qs.get("city") or [None])[0]
        role = (qs.get("q") or [None])[0]
        fresher_only = _flag((qs.get("fresher_only") or [None])[0], default=True)
        rows = search(JOBS, city=city, role_contains=role, fresher_only=fresher_only)
        self._send(200, rows)

    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))

def main():
    import os
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"job feed on http://127.0.0.1:{port}/jobs")
    server.serve_forever()

if __name__ == "__main__":
    main()
