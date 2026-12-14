"""HelpDesk Lite web server. Standard library only.

    python app.py            start on http://localhost:8000
    python app.py --reset    put the board back to its starting tickets
"""
import json
import os
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import tickets

STATIC = Path(__file__).parent / "static"
CONTENT_TYPES = {".html": "text/html", ".js": "text/javascript", ".css": "text/css"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")

    def do_DELETE(self):
        self._handle("DELETE")

    def _handle(self, method):
        try:
            url = urlparse(self.path)
            if url.path.startswith("/api/"):
                self._api(method, url)
            else:
                self._static(url.path)
        except Exception:
            traceback.print_exc()
            self._json(500, {"error": "Internal Server Error"})

    def _api(self, method, url):
        parts = url.path.strip("/").split("/")  # ["api", "tickets", id?, action?]
        if parts[:2] != ["api", "tickets"]:
            return self._json(404, {"error": "Not found"})

        if len(parts) == 2 and method == "GET":
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            return self._json(200, tickets.list_tickets(
                query=q.get("q", ""),
                severity=q.get("severity", ""),
                status=q.get("status", ""),
                sort=q.get("sort", "newest"),
            ))

        if len(parts) == 2 and method == "POST":
            body = self._body()
            ticket = tickets.add_ticket(
                title=body.get("title", ""),
                reporter=body.get("reporter", ""),
                description=body.get("description", ""),
                severity=body.get("severity") or None,
            )
            return self._json(201, ticket)

        ticket_id = int(parts[2])
        if len(parts) == 3 and method == "DELETE":
            tickets.delete_ticket(ticket_id)
            return self._json(204, None)
        if len(parts) == 4 and method == "POST" and parts[3] == "resolve":
            return self._json(200, tickets.resolve_ticket(ticket_id))
        if len(parts) == 4 and method == "POST" and parts[3] == "assign":
            return self._json(200, tickets.assign_ticket(ticket_id, self._body().get("assignee", "")))

        return self._json(404, {"error": "Not found"})

    def _static(self, path):
        file = STATIC / ("index.html" if path == "/" else path.lstrip("/"))
        if not file.is_file() or STATIC not in file.resolve().parents:
            return self._json(404, {"error": "Not found"})
        data = file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", CONTENT_TYPES.get(file.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(length) or b"{}")

    def _json(self, status, payload):
        data = b"" if payload is None else json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.command, self.path))


def main():
    if "--reset" in sys.argv:
        tickets.reset()
        print("Board reset to the starting tickets.")
        return
    port = int(os.environ.get("PORT", 8000))
    print(f"HelpDesk Lite running at http://localhost:{port}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
