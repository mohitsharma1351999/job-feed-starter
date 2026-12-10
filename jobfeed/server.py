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

def _first_file(candidates):
    for path in candidates:
        if path.is_file():
            return path
    return candidates[0]

def _repo_file(*parts):
    here = Path(__file__).resolve()
    return _first_file([
        here.parents[1].joinpath(*parts),
        Path.cwd().joinpath(*parts),
    ])

JOBS = load(_repo_file("data", "jobs.json"))
PAGE = _first_file([
    Path(__file__).resolve().parent / "page.html",
    Path.cwd() / "jobfeed" / "page.html",
]).read_text()
CITIES = sorted({job["city"] for job in fresher_feed(JOBS)})

def _flag(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"0", "false", "no"}

def handle_request(path, query, accept):
    """Return status, content type, and body for one GET."""
    path = (path or "/").rstrip("/") or "/"
    wants_html = "text/html" in (accept or "")
    if path == "/" or (path == "/jobs" and wants_html):
        options = ['<option value="">All cities</option>']
        options.extend(
            f'<option value="{html.escape(city)}">{html.escape(city)}</option>'
            for city in CITIES
        )
        page = PAGE.replace("<!--CITIES-->", "\n".join(options))
        return 200, "text/html; charset=utf-8", page.encode()
    if path != "/jobs":
        return 404, "application/json", json.dumps({"error": "not found"}).encode()
    qs = parse_qs(query or "")
    city = (qs.get("city") or [None])[0]
    role = (qs.get("q") or [None])[0]
    fresher_only = _flag((qs.get("fresher_only") or [None])[0], default=True)
    rows = search(JOBS, city=city, role_contains=role, fresher_only=fresher_only)
    return 200, "application/json", json.dumps(rows).encode()

def app(environ, start_response):
    """WSGI entrypoint used by Vercel. See pyproject.toml."""
    status, content_type, body = handle_request(
        environ.get("PATH_INFO"),
        environ.get("QUERY_STRING"),
        environ.get("HTTP_ACCEPT"),
    )
    reason = {200: "OK", 404: "Not Found"}.get(status, "Error")
    start_response(f"{status} {reason}", [
        ("Content-Type", content_type),
        ("Content-Length", str(len(body))),
    ])
    return [body]

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        parsed = urlparse(self.path)
        status, content_type, body = handle_request(
            parsed.path,
            parsed.query,
            self.headers.get("Accept"),
        )
        self._send_bytes(status, body, content_type)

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
