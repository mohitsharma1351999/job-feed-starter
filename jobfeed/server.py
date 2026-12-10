"""Fresher job page, plus GET /jobs?city=Pune&q=analyst as JSON.

Run from the repo root:

    python -m jobfeed.server

A browser gets the page. A client that does not ask for HTML gets JSON.
"""
import html
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import fresher_feed, load, search

ROOT = Path(__file__).resolve().parents[1]
JOBS = load(ROOT / "data" / "jobs.json")
PAGE = (Path(__file__).parent / "page.html").read_text()
CITIES = sorted({job["city"] for job in fresher_feed(JOBS)})

def _flag(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no"}

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        wants_html = "text/html" in (self.headers.get("Accept") or "")
        if path == "/" or (path == "/jobs" and wants_html):
            options = ['<option value="">All cities</option>']
            options.extend(
                f'<option value="{html.escape(city)}">{html.escape(city)}</option>'
                for city in CITIES
            )
            page = PAGE.replace("<!--CITIES-->", "\n".join(options))
            self._send_bytes(200, page.encode(), "text/html; charset=utf-8")
            return
        if path != "/jobs":
            self._send(404, {"error": "not found"})
            return
        qs = parse_qs(parsed.query)
        city = (qs.get("city") or [None])[0]
        role = (qs.get("q") or [None])[0]
        fresher_only = _flag((qs.get("fresher_only") or [None])[0], default=True)
        rows = search(JOBS, city=city, role_contains=role, fresher_only=fresher_only)
        self._send(200, rows)

    def _send(self, status, payload):
        self._send_bytes(status, json.dumps(payload).encode(), "application/json")

    def _send_bytes(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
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
