"""Local HTTP server for Project 9: Personal Expense Tracker and Budget Dashboard.

Serves the project root on http://127.0.0.1:8080 and routes `/` directly to
dashboard_preview.html.
"""

from __future__ import annotations

import functools
import http.server
import socketserver
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
HOST = "127.0.0.1"
PORT = 8080


class ProjectHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static project files with `/` routed to dashboard_preview.html."""

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self.path = "/dashboard_preview.html"
        super().do_GET()


class ReusableTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    handler = functools.partial(ProjectHandler, directory=str(ROOT_DIR))
    httpd = None
    bound_port = PORT
    for candidate in range(PORT, PORT + 11):
        try:
            httpd = ReusableTCPServer((HOST, candidate), handler)
            bound_port = candidate
            break
        except OSError:
            continue
    if httpd is None:
        raise RuntimeError(f"No free port found between {PORT} and {PORT + 10}")

    with httpd:
        print(f"Serving Project 9 locally at http://{HOST}:{bound_port}/", flush=True)
        print(f"Dashboard preview: http://{HOST}:{bound_port}/dashboard_preview.html", flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
