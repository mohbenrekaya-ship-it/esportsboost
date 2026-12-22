/* ─────────────────────────────────────────────────────────────────────────
   esportsboost — Vercel Edge Middleware: hand the browser its country
   ---------------------------------------------------------------------------
   The ONE JavaScript file in this project that is not a browser asset, and the
   only thing here that does not run on Python. It exists because of a gap
   nothing else can close:

     · Every page is STATIC and CDN-cached, so the HTML cannot carry a
       per-visitor value.
     · `x-vercel-ip-country` is the country Vercel resolves at the edge from the
       request IP. It is geo.py's first and best signal — the one the /ops
       dashboard already reports — and the only one that follows the CONNECTION
       rather than the device, so it is the one a VPN, a roaming SIM or a
       traveller's laptop gets right.
     · A browser cannot read that header on a document response.

   So this copies it into a plain cookie, which i18n.js reads synchronously at
   parse time — before ESB_LOCALE is published, with no request and no flash of
   the wrong currency. Without it the client falls back to the browser timezone
   and behaves exactly as it did before; see `cookieCountry()` there.

   Load-bearing:

   · It MUST continue the request. `x-middleware-next: 1` is what tells Vercel
     to carry on to the static asset or function that would otherwise have
     served this URL — it is what `next()` from @vercel/edge compiles to, spelled
     out here because this project ships no package.json and installs nothing.
     Get this wrong and every URL on the site returns an empty 200.
   · It MUST NOT throw. This runs in front of every document request, so an
     exception here is the whole site down. Everything is inside a try, and the
     catch still returns the continue-header — a missing cookie costs a European
     visitor a currency default, an exception costs everybody the page.
   · The cookie is NOT HttpOnly, deliberately: i18n.js has to read it. It holds a
     two-letter country code and nothing else — no id, no IP, nothing that
     identifies a person — which is what keeps it a functional preference cookie
     of the same kind as a language cookie, and keeps the analytics store's
     anonymous-by-construction promise intact.
   ───────────────────────────────────────────────────────────────────────── */

/* ⚠ THE SITE IS CLOSED (2026-12-22, the owner's call: esportsboost is shut down
   for good). While CLOSED is true every URL answers 410 Gone with one short
   page, and that includes the API: no checkout, no sign-up, no chat, no sweep.
   Nothing was deleted to do it. The build, the pages and the functions are all
   still deployed behind this switch, so `CLOSED = false` plus the old matcher
   (recorded below) is the whole way back.

   STILL_OPEN is what has to keep answering after the doors shut:
     · /api/webhook        a payment already on Stripe's page must still fulfil
     · /ops, /api/ops      the owner still has orders and stock to wind down
     · the two unsubscribe routes, because those links are in inboxes already
   Assets stay on the CDN (the matcher skips them): /ops needs its own, and a
   stylesheet with no page in front of it sells nothing.

   The old matcher, documents only:
     '/((?!api/|assets/|_vercel/|favicon|robots\\.txt|sitemap\\.xml).*)' */
const CLOSED = true;
const STILL_OPEN = /^\/(ops(\.html)?|api\/(webhook|ops|cart\/unsubscribe|bingo\/unsubscribe))\/?$/;

const CLOSED_PAGE = `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>esportsboost is closed</title>
<style>html,body{height:100%;margin:0}body{display:flex;align-items:center;justify-content:center;
background:#0b0a09;color:#f3efe9;font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif;padding:24px;box-sizing:border-box}
main{max-width:460px;text-align:center}h1{font-size:28px;margin:0 0 12px}p{margin:0 0 10px;color:#b9b2a8}
a{color:#ff7a3d}</style></head><body><main>
<h1>esportsboost is closed</h1>
<p>We have shut down and are no longer taking orders.</p>
<p>If you have an open order or a question about a past one, write to
<a href="mailto:info@esportsboost.com">info@esportsboost.com</a>.</p>
</main></body></html>`;

export const config = {
  matcher: ['/((?!assets/|_vercel/).*)'],
};

export default function middleware(request) {
  if (CLOSED) {
    let path = '/';
    try { path = new URL(request.url).pathname; } catch (e) { /* treat as closed */ }
    if (!STILL_OPEN.test(path)) {
      const api = path.indexOf('/api/') === 0;
      return new Response(api ? '{"error":"closed"}' : CLOSED_PAGE, {
        status: 410,
        headers: {
          'content-type': api ? 'application/json' : 'text/html; charset=utf-8',
          'cache-control': 'no-store',
          'x-robots-tag': 'noindex, nofollow',
        },
      });
    }
    return new Response(null, { headers: { 'x-middleware-next': '1' } });
  }
  const headers = { 'x-middleware-next': '1' };
  try {
    const cc = (request.headers.get('x-vercel-ip-country') || '').trim().toUpperCase();
    /* Validated, not trusted: this value is echoed into a Set-Cookie, and a
       header carrying a stray `;` would otherwise let an upstream write cookie
       attributes of its own choosing. Two ASCII letters or nothing. */
    if (/^[A-Z]{2}$/.test(cc)) {
      headers['set-cookie'] =
        `esb_geo=${cc}; Path=/; Max-Age=86400; SameSite=Lax; Secure`;
    }
  } catch (e) {
    /* fall through — the page still serves, the client still has the timezone */
  }
  return new Response(null, { headers });
}
