#!/usr/bin/env python3
"""Static server for the arena prototype, with caching off.

`python3 -m http.server` answers 304 off Last-Modified, and a browser will
hold a module for the rest of the session: an edit to scene.js or arena.js
lands on disk, the page reloads, and the OLD file runs — which looks exactly
like a change that did nothing, and costs an afternoon before anyone suspects
the server. There is no build step here, so nothing else would catch it.

    python3 site/proto/arena/serve.py [port]
"""
import sys, os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))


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

    def log_message(self, fmt, *args):
        if "200" not in (args[1] if len(args) > 1 else ""):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4398
    print("arena → http://localhost:%d  (caching off)" % port)
    ThreadingHTTPServer(("", port), Handler).serve_forever()
