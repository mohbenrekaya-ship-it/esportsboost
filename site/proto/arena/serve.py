#!/usr/bin/env python3
"""Static server for the arena prototype, with caching off — and the three
API routes the arena's own checkout needs, delegated to the real shop.

`python3 -m http.server` answers 304 off Last-Modified, and a browser will
hold a module for the rest of the session: an edit to scene.js or arena.js
lands on disk, the page reloads, and the OLD file runs — which looks exactly
like a change that did nothing, and costs an afternoon before anyone suspects
the server. There is no build step here, so nothing else would catch it.

    python3 site/proto/arena/serve.py [port]

⚠ THE PAY BUTTON IS LIVE HERE, and it has to be. The arena's index.html
carries `<meta name="esb-checkout">`, which is what sets `LIVE` — so this
copy has always believed the shop's API was behind it and posted to
/api/checkout on every Pay. On a plain static server that 404s, the JSON
parse throws, and the buyer gets "Could not reach payment" — the prototype's
checkout was simply dead, and it was dead in a way that looks like a bug in
the arena rather than a missing route.

So the three routes the flow actually uses are delegated to the real modules:
POST /api/checkout (create the Session), GET /api/session (confirm it on the
way back) and POST /api/bingo (mint the mystery token the price is quoted
against — without it the arena quotes a discount the engine will not honour
and the checkout is refused on the `client_total` guard).

They are the SAME functions `site/serve.py` calls, never a second copy: a
prototype that re-implements the till is a prototype that proves nothing.
Secrets come from the repo's own .env exactly as serve.py loads them, so a
`sk_test_…` key takes a real test payment here and a live key would take a
real one — there is no third behaviour to be surprised by.

The webhook is deliberately NOT here. It is Stripe calling us, it needs a
public URL and a signature, and fulfilment (the order row, the mail, the
Meta CAPI event) belongs to the real server. A payment taken here is
confirmed on screen and goes no further, which is the honest limit of a
prototype server and is why it says so on startup.
"""
import sys, os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(os.path.dirname(ROOT))          # …/site
REPO = os.path.dirname(SITE)
sys.path.insert(0, os.path.join(SITE, "src"))


def _load_dotenv():
    """The same dependency-free .env read serve.py does, so STRIPE_SECRET_KEY
    reaches this process without being typed on a command line (where it ends
    up in a shell history)."""
    for path in (os.path.join(REPO, ".env"), os.path.join(SITE, ".env")):
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
        except OSError:
            pass


_load_dotenv()
import json
import urllib.parse
import payments                                             # noqa: E402
import mystery                                              # noqa: E402


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store, max-age=0")
        super().end_headers()

    def send_header(self, key, value):
        # SimpleHTTPRequestHandler sends Last-Modified, which is what the
        # browser revalidates against and then reuses. Drop it.
        if key.lower() == "last-modified":
            return
        super().send_header(key, value)

    # ── API ───────────────────────────────────────────────────────────
    def _json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = 0
        return self.rfile.read(n) if n > 0 else b""

    def _origin(self):
        """What Stripe's success/cancel URLs are built against. The request's
        own host, so a session created from http://localhost:4398 comes back
        to http://localhost:4398 — PUBLIC_BASE_URL in .env is the production
        origin and would send the buyer off this machine mid-test."""
        host = self.headers.get("Host") or ("localhost:%d" % PORT)
        return "http://" + host

    def do_POST(self):
        route = self.path.split("?", 1)[0]
        if route == "/api/checkout":
            status, payload = payments.process_checkout(
                self._body(), self._origin(), self.headers.get)
            return self._json(status, payload)
        if route == "/api/bingo":
            # No session cookie here — this server mints no sessions, so the
            # address is the one typed into the arena's own email step, which
            # is the only one it has. `payload is None` is mystery.py's
            # "nothing to say" (a bad body), answered as an empty status the
            # same way serve.py answers it.
            status, payload = mystery.process_issue(self._body(), self.headers.get)
            if payload is None:
                self.send_response(status)
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            return self._json(status, payload)
        self.send_error(404)

    def do_GET(self):
        route = self.path.split("?", 1)[0]
        if route == "/api/session":
            sid = urllib.parse.parse_qs(
                urllib.parse.urlsplit(self.path).query).get("id", [""])[0]
            return self._json(*payments.process_session(sid))
        return super().do_GET()

    def log_message(self, fmt, *args):
        if "200" not in (args[1] if len(args) > 1 else ""):
            super().log_message(fmt, *args)


PORT = 4398

if __name__ == "__main__":
    PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4398
    key = payments.stripe_key()
    # Say which Stripe this is, every time. The difference between a test key
    # and a live one is one character in a file nobody opens, and it is the
    # difference between a rehearsal and somebody's money.
    mode = ("TEST payments (sk_test)" if key.startswith("sk_test")
            else "⚠ LIVE PAYMENTS — real cards" if key
            else "no Stripe key: checkout falls back to the demo confirmation")
    print("arena → http://localhost:%d  (caching off)" % PORT)
    print("        %s" % mode)
    print("        no webhook here: a payment is confirmed on screen and "
          "fulfils nowhere")
    ThreadingHTTPServer(("", PORT), Handler).serve_forever()
