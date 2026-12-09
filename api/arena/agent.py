# -*- coding: utf-8 -*-
"""Vercel serverless function: /api/arena/agent.

The transport that lets the arena's sales agents reach Claude from our own
domain. A thin HTTP shell around arena_agent.process — the caps, the rate
limit and the upstream call are shared verbatim with the local server
(site/serve.py). Zero third-party packages; stdlib only.

⚠ A MESSAGE PROXY, NOT AN AGENT RUNNER. The tool loop runs in the BROWSER,
because every tool the agents have mutates the cart, the configurator and the
checkout, which live in the page. This end forwards one turn and returns the
model's reply verbatim — `tool_use` blocks and all — so the page can run the
tools and post the results back. It holds no conversation state, which is also
what makes it safe on a function that freezes between calls.

⚠ It is public and it spends money. See src/arena_agent.py for the four things
that bound it; the rate limit is the one that actually caps the bill.

With no ANTHROPIC_API_KEY it answers 503 and the arena keeps its agents
switched off, rather than drawing an Ask bar that cannot answer.
"""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "site", "src"))
import arena_agent  # noqa: E402

MAX_BODY = 64 * 1024


class handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if 0 < length <= MAX_BODY else b""
        status, payload = arena_agent.process(raw, self.headers.get)
        self._send(status, payload)

    def do_GET(self):
        # Probed at boot so the arena can decide whether to offer the agents
        # at all. Says only whether the key is there — never the key, and
        # never anything about a conversation.
        self._send(200, {"ok": arena_agent.configured()})
