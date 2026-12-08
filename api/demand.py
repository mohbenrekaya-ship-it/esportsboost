"""Vercel shell for POST /api/demand — a thin mirror of the serve.py route.

The catalogue's demand capture: the name of a game somebody searched for and we
do not sell. See site/src/demand.py for why it is its own store and never
analytics. Always answers an empty 204.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "site", "src"))

from http.server import BaseHTTPRequestHandler  # noqa: E402

import demand  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except (TypeError, ValueError):
            n = 0
        raw = self.rfile.read(n) if n > 0 else b""
        status, _payload = demand.process(raw, self.headers.get)
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *_a):
        pass
