#!/usr/bin/env python3
"""The arena's own checkout — stdlib only, no framework, no network.

Run:  python3 site/tests/test_arena_checkout.py   (exits non-zero on any failure)

`/arena` takes the payment in its own modal and redirects to Stripe, so it is
the one surface that charges a card without passing through `/checkout.html`.
What that buys it is a set of failure modes the classic shop cannot have, and
every one of them has already happened once:

  * **a discount in the price that no token backs.** The arena's mystery card
    lives in the browser; the ENGINE only honours a token `mystery.py` itself
    issued. Show one without minting the other and the server re-prices at the
    sitewide sale, the two totals disagree, and `client_total` refuses the
    order with "the price updated since you configured this order" — the one
    message that cannot help, because the page is the side that is wrong.
    That shipped: `restoreBox()` restored the rate and not the claimed flag,
    so every player who opened the box and came back later had a dead
    checkout. `test_a_discount_is_only_real_when_a_token_backs_it` is that bug
    from the server's side and `test_a_restored_card_is_a_claimed_card` is the
    client's.
  * **a return destination taken from the request body.** Stripe sends the
    buyer back to a URL we hand it, so a path read from the browser is an open
    redirect wearing our own domain, met at the one moment a buyer will follow
    any link they are given.
  * **a body that sets its own discount.** `recovery_pct` and `offer_label`
    are stripped unconditionally and re-derived from a token checked against
    the store, so a crafted `{"recovery_pct": 0.99}` buys nothing.

Nothing here opens a socket: the mystery store is a temp file, `stripe_call`
is replaced by a stub that records what would have been sent, and the Stripe
key is a fake that only has to be non-empty.
"""

import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # site/
sys.path.insert(0, os.path.join(ROOT, "src"))

ARENA_JS = os.path.join(ROOT, "proto", "arena", "assets", "arena.js")

# Throwaway store, and no Upstash or SMTP env leaking in from the shell — that
# would send these writes to production.
for _k in ("UPSTASH_REDIS_REST_URL", "UPSTASH_REDIS_REST_TOKEN",
           "SMTP_USER", "SMTP_PASSWORD"):
    os.environ.pop(_k, None)
_TMP = tempfile.NamedTemporaryFile(prefix="esb-arena-test-", suffix=".ndjson",
                                   delete=False)
_TMP.close()
os.environ["BINGO_LOG"] = _TMP.name
# Only has to be non-empty: every call is stubbed below.
os.environ["STRIPE_SECRET_KEY"] = "sk_test_arena_suite_fake"

import mystery          # noqa: E402
import payments         # noqa: E402
import pricing          # noqa: E402

_fails = []
BASE = "https://esportsboost.com"


def check(cond, msg):
    if cond:
        print("  ok  " + msg)
    else:
        print("FAIL  " + msg)
        _fails.append(msg)


# ── the Stripe seam, replaced by a recorder ────────────────────────────────
# `process_checkout()` ends in exactly one `stripe_call`, so swapping it out
# gives the whole route end to end — the token resolution, the client_total
# guard, the return URLs — with nothing on the wire.
_sent = []


def _fake_stripe_call(path, params=None, method="POST", idempotency_key=None):
    _sent.append({"path": path, "params": params or {}, "method": method})
    return {"url": "https://checkout.stripe.com/c/pay/cs_test_stub",
            "id": "cs_test_stub"}


payments.stripe_call = _fake_stripe_call


def post(order):
    """POST a body the way the arena's `payBody()` builds it."""
    del _sent[:]
    status, payload = payments.process_checkout(
        json.dumps(order).encode(), BASE)
    return status, payload, (_sent[-1]["params"] if _sent else None)


def arena_body(**over):
    """The shape `payBody()` actually sends — every key it sets, so a field
    dropped on either side shows up here rather than at a real till."""
    g = "League of Legends"
    body = {
        "game": g, "service": "division", "from": "Iron IV", "to": "Gold IV",
        "mode": "Solo", "wins": 3, "placements": 3, "unranked": False,
        "region": "Europe West", "regionPicked": True, "addons": [],
        "promo": "", "bundle": None, "coach": 0, "pack": 0, "focus": [0],
        "slot": "", "account": "", "booster": "",
        "currency": "USD", "email": "player@example.com",
        "bingo": "", "cart": "", "hours": "", "notes": "",
        "fbp": "", "fbc": "", "return_to": "arena",
    }
    body.update(over)
    return body


def quote_of(body, **over):
    o = dict(body)
    o.update(over)
    o.pop("client_total", None)
    return pricing.quote(o)


# ── 1. the order reaches Stripe at all ─────────────────────────────────────
def test_the_arena_order_reaches_stripe():
    print("\n[arena] the arena's own body is a valid checkout")
    body = arena_body()
    q = quote_of(body)
    body["client_total"] = q["total"]
    status, payload, params = post(body)

    check(status == 200, "accepted (got %s %s)" % (status, payload))
    check(bool(payload.get("url")), "a Stripe URL comes back")
    check(payload.get("total") == q["total"],
          "the total reported is the engine's (%s)" % q["total"])
    check(params is not None, "a Session was created")
    if not params:
        return
    _cur, cents = pricing.charge_for(q["total"], "USD")
    check(params["line_items[0][price_data][unit_amount]"] == cents,
          "Stripe is charging the re-quoted amount (%d minor units)" % cents)
    # ⚠ The buyer must come back to the room they bought in, not to the
    # classic shop — which cannot see the arena's cart and would meet a
    # cancelled payment with a checkout page holding nothing.
    check(params["success_url"]
          == BASE + "/arena?paid={CHECKOUT_SESSION_ID}",
          "success returns to the arena, carrying the session id")
    check(params["cancel_url"] == BASE + "/arena?canceled=1",
          "cancel returns to the arena")
    check("{CHECKOUT_SESSION_ID}" in params["success_url"],
          "the success leg carries the marker Stripe substitutes")

    # the homepage is the same document at a different address
    home = arena_body(return_to="home")
    home["client_total"] = q["total"]
    _s, _p, hp = post(home)
    check(hp and hp["success_url"] == BASE + "/?paid={CHECKOUT_SESSION_ID}",
          "a buyer who entered at / comes back to /")


# ── 2. THE REGRESSION ──────────────────────────────────────────────────────
def test_a_discount_is_only_real_when_a_token_backs_it():
    print("\n[arena] a discount in the price needs a token behind it")
    mystery.clear()
    body = arena_body()
    sale = quote_of(body)["total"]

    # What the card promises, priced the way the server would price it if a
    # token were in play. Derived, never typed: a re-tune moves both sides.
    with_card = quote_of(body, recovery_pct=mystery.OFFER_PCT)["total"]
    check(with_card < sale,
          "the card is worth something (%s < %s)" % (with_card, sale))

    # (a) no token, sale price → fine. This is the arena with no card at all.
    plain = dict(body, client_total=sale)
    status, payload, _p = post(plain)
    check(status == 200, "the undiscounted order is accepted")

    # (b) ⚠ THE BUG AS THE PLAYER MET IT. The page shows the card's price and
    # sends no token, because the restored card was never marked as claimed.
    # The server knows nothing about any discount, re-prices at the sale, and
    # refuses. The refusal is CORRECT — locking it here is what stops someone
    # "fixing" the guard instead of the page.
    forged = dict(body, client_total=with_card, bingo="")
    status, payload, params = post(forged)
    check(status == 400,
          "a card price with no token is refused (got %s)" % status)
    check(params is None, "nothing reached Stripe")
    check("price updated" in (payload.get("error") or "").lower(),
          "and it is the price-mismatch refusal, not some other error")

    # (c) a token the server never issued buys nothing — same refusal.
    status, payload, _p = post(dict(body, client_total=with_card,
                                    bingo="BINGO-MADEUPTOKEN"))
    check(status == 400, "an invented token is refused too")

    # (d) with a real token, the same figure goes through and Stripe is
    # charged the discounted amount. This is the fix.
    st, issued = mystery.process_issue(
        json.dumps({"email": "card-holder@example.com"}).encode(),
        lambda _k, _d=None: "")
    token = (issued or {}).get("token", "")
    check(st == 200 and bool(token), "the store issued a token")
    status, payload, params = post(dict(body, client_total=with_card,
                                        bingo=token))
    check(status == 200,
          "the same price with a real token is accepted (got %s %s)"
          % (status, payload))
    if params:
        _c, cents = pricing.charge_for(with_card, "USD")
        check(params["line_items[0][price_data][unit_amount]"] == cents,
              "Stripe is charged the DISCOUNTED amount (%d minor units)" % cents)
        check(params.get("metadata[bingo]") == token,
              "the token rides into fulfilment so it can be burned")

    # (e) the rate is the engine's, not the card's. A body claiming a better
    # one is stripped before anything is priced.
    greedy = dict(body, client_total=1, bingo=token,
                  recovery_pct=0.99, offer_label="Totally legitimate")
    status, _payload, _p = post(greedy)
    check(status == 400, "a body that sets its own rate buys nothing")


# ── 3. the return destination is never the body's ──────────────────────────
def test_the_return_destination_is_never_the_bodys():
    print("\n[arena] Stripe is never handed a URL the browser chose")
    body = arena_body()
    body["client_total"] = quote_of(body)["total"]
    for hostile in ("https://evil.example.com", "//evil.example.com",
                    "javascript:alert(1)", "/arena?x=https://evil.example.com"):
        _s, _p, params = post(dict(body, return_to=hostile))
        ok = params and params["success_url"].startswith(
            BASE + "/checkout/success.html")
        check(bool(ok), "refused as a destination: %r" % hostile)


# ── 3b. embedded vs redirect: one session builder, two shapes ──────────────
def test_embedded_and_redirect_are_one_builder():
    """⚠ Stripe REFUSES the mix. `success_url` and `cancel_url` are rejected on
    an embedded session and `return_url` is required on one that offers a
    redirect-based method, so the two parameter sets are a swap and never an
    addition — a build that sent both would fail at the till, not in review.

    The mode is the SERVER's: the browser reads which it got off the response
    (`client_secret` or `url`), so the page can never disagree with the money.
    `force_redirect` is the one thing the client may ask for, because the only
    direction it can push is onto the path already proven with a real card."""
    print("\n[arena] embedded and redirect are one session builder")
    body = arena_body()
    body["client_total"] = quote_of(body)["total"]
    was = os.environ.get("STRIPE_EMBEDDED", "")
    try:
        os.environ["STRIPE_EMBEDDED"] = ""
        params, _o, _q = payments.build_session(dict(body), BASE)
        check("success_url" in params and "cancel_url" in params,
              "default: the redirect pair is sent")
        check("ui_mode" not in params and "return_url" not in params,
              "default: no embedded parameters")

        os.environ["STRIPE_EMBEDDED"] = "1"
        params, _o, _q = payments.build_session(dict(body), BASE)
        check(params.get("ui_mode") == "embedded_page",
              "embedded: ui_mode is 'embedded_page' — the value the production "
              "account's API version requires (the retired account wanted "
              "'embedded'; see the comment in payments.py)")
        check(params.get("return_url") == BASE + "/arena?paid={CHECKOUT_SESSION_ID}",
              "embedded: return_url is the SAME success leg the redirect uses")
        check("success_url" not in params and "cancel_url" not in params,
              "embedded: the rejected pair is not sent")

        params, _o, _q = payments.build_session(dict(body, force_redirect=1), BASE)
        check("success_url" in params and "ui_mode" not in params,
              "force_redirect falls back to the proven path")
    finally:
        if was:
            os.environ["STRIPE_EMBEDDED"] = was
        else:
            os.environ.pop("STRIPE_EMBEDDED", None)


# ── 4. THE CLIENT HALF, EXECUTED ───────────────────────────────────────────
# `restoreBox()` is pulled out of the shipped arena.js and RUN, rather than
# grepped for a line: what matters is the state it leaves behind, and a test
# that only proves a string is present passes the day somebody keeps the
# string and changes the meaning.
def _js_function(src, name):
    """The source of `function name(...) { … }`, by brace matching."""
    m = re.search(r"\nfunction %s\s*\(" % re.escape(name), src)
    if not m:
        return ""
    i = src.index("{", m.end())
    depth, j = 0, i
    while j < len(src):
        c = src[j]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[m.start():j + 1]
        j += 1
    return ""


def _node():
    for cand in (os.path.expanduser("~/.local/node/bin/node"), "node"):
        try:
            subprocess.run([cand, "-v"], capture_output=True, check=True)
            return cand
        except (OSError, subprocess.CalledProcessError):
            continue
    return ""


def test_a_restored_card_is_a_claimed_card():
    print("\n[arena] a card restored from storage is a CLAIMED card")
    src = open(ARENA_JS, encoding="utf-8").read()
    fn = _js_function(src, "restoreBox")
    check(bool(fn), "restoreBox() found in the shipped arena.js")
    if not fn:
        return
    node = _node()
    if not node:
        print("  --  node not found: skipping the executed half")
        check("S.promoOk = true" in fn,
              "(source only) a restored card sets promoOk")
        return

    # The deck the live site pays. The stale card below is deliberately above
    # it — that is the real case, since the box predates the cap and lives in
    # localStorage for ever.
    cap = int(round(mystery.OFFER_PCT * 100))

    def restore(card):
        """Run the SHIPPED restoreBox() over one stored card, return what it
        left in S and in the store."""
        harness = """
const DECK = [%d];
const BOX_KEY = "box";
const store = { box: %s };
const localStorage = {
  getItem: (k) => (k in store ? store[k] : null),
  setItem: (k, v) => { store[k] = String(v); },
};
const S = { promoPct: 0, promoCode: "", promo: "", promoOk: false,
            mystery: null, scene: { setMystery() {} } };
%s
restoreBox();
console.log(JSON.stringify({
  promoOk: S.promoOk, promoPct: S.promoPct, cardPct: S.mystery && S.mystery.pct,
  code: S.promoCode, written: JSON.parse(store.box).pct,
  writtenCode: JSON.parse(store.box).code,
}));
""" % (cap, json.dumps(json.dumps(card)), fn)
        out = subprocess.run([node, "--input-type=module", "-e", harness],
                             capture_output=True, text=True)
        if out.returncode != 0:
            check(False, "the extracted restoreBox() ran: %s"
                  % out.stderr.strip())
            return None
        return json.loads(out.stdout.strip().splitlines()[-1])

    got = restore({"pct": 30, "code": "ARENA30-OLD"})
    if got is None:
        return

    # ⚠ THE BUG. `mintCode()` reads promoOk to decide whether there is a card
    # to turn into a server-issued token. False here meant no token was ever
    # minted, the page quoted a discount the engine had not granted, and the
    # order died on `client_total` — see the server half above.
    check(got["promoOk"] is True,
          "a restored card is marked claimed, so mintCode() will mint it")
    # ⚠ THE CODE CARRIES THE FIGURE TOO, so clamping the rate without
    # re-minting it left `ARENA30-OLD` on a card paying the capped rate — and
    # that string is what the pay step prints on the discount row, so the
    # receipt named a rate the charge never made. It keeps its own SUFFIX, so
    # it is still the same card; only the figure in the name follows the
    # clamp. This assertion used to read `== "ARENA30-OLD"`, which locked the
    # bug in place.
    check(got["code"] == "ARENA%d-OLD" % cap,
          "the clamped card's code names the rate it actually pays")
    # ⚠ And its rate is clamped to what we actually pay, so the card, the
    # price and the charge cannot say three different numbers.
    check(got["cardPct"] == cap,
          "a stale %d%% card is clamped to the deck's %d%%" % (30, cap))
    check(abs(got["promoPct"] - cap / 100.0) < 1e-9,
          "and the price uses the clamped rate")
    check(got["written"] == cap,
          "the clamp is written back, so it is a one-off per card")

    # ⚠ AND THE CARD THAT HAS ALREADY BEEN HERE. This is the case the first
    # version of the fix missed, and it is the one almost every affected
    # browser is actually in: the clamp writes the capped rate back on the
    # FIRST restore, so by the time a fix ships the stored pct is already at
    # the ceiling and a repair hung off `m.pct > ceiling` never runs again.
    # The name is checked against the rate on every restore for exactly this
    # reason — a card can only be mended once somebody notices, and by then
    # it is no longer stale by the test that made it stale.
    seen = restore({"pct": cap, "code": "ARENA30-OLD"})
    if seen is None:
        return
    check(seen["code"] == "ARENA%d-OLD" % cap,
          "an ALREADY-clamped card still gets its name corrected")
    check(seen["writtenCode"] == "ARENA%d-OLD" % cap,
          "and the correction is written back, so it is a one-off too")
    check(seen["cardPct"] == cap, "without disturbing the rate it pays")

    # A card already naming its own rate is left completely alone — the repair
    # must not reshuffle a healthy card's identity on every page load.
    ok = restore({"pct": cap, "code": "ARENA%d-KEEP" % cap})
    if ok is None:
        return
    check(ok["code"] == "ARENA%d-KEEP" % cap, "a healthy card is untouched")


# ── 4b. a withdrawn card must leave no trace in the price ──────────────────
def test_a_withdrawn_card_leaves_no_stale_discount():
    """⚠ THE SECOND DEAD CHECKOUT, and it reached production.

    One card per inbox, ever. So an address that already spent its card gets
    `{"reason": "spent"}` back from the mint, and `mintCode()` correctly drops
    the rate and says so on the pay step — *"That inbox has already used its
    mystery code, so the 15% sale applies instead."*

    The price underneath it did not follow. A cart row stores the discount it
    was priced with, and `rowPrice()` only recomputed while the promo BEAT the
    sale; once the promo was withdrawn the test went false and it fell back to
    the row's stored figure — which had been computed with the card. So the
    note said 15% and the receipt charged 20%, the server quoted the sale, and
    `client_total` refused the order.

    The invariant: what a row was priced with WHEN IT WAS ADDED may never
    decide what it costs now."""
    print("\n[arena] a withdrawn mystery card leaves no stale discount")
    src = open(ARENA_JS, encoding="utf-8").read()
    node = _node()
    if not node:
        print("  --  node not found: skipping")
        return
    # `saleDiscOf` is the helper both of them lean on — extracted with them,
    # so the harness runs the real resolver rather than a stand-in.
    fns = "\n".join(_js_function(src, n)
                    for n in ("saleDiscOf", "rowPrice", "cartTotals"))
    check("function saleDiscOf" in fns,
          "saleDiscOf() found — the sale discount is resolved in one place")
    check("function rowPrice" in fns, "rowPrice() found")
    check("function cartTotals" in fns, "cartTotals() found")
    if "function rowPrice" not in fns:
        return

    # ⚠ THE FIXTURE IS THE ENGINE'S OWN ANSWER, not typed. This is a mirror
    # check: the figure the arena shows has to be the figure `pricing.quote()`
    # will charge, or `client_total` refuses the order. Typing 25/4/5 here
    # would make the test agree with itself and go stale on the next
    # re-price — the exact failure mode the repo's "never type a figure" rule
    # exists for.
    order = arena_body(**{"from": "Bronze IV", "to": "Silver IV"})
    q_sale = quote_of(order)                                    # no promo
    q_card = quote_of(order, recovery_pct=mystery.OFFER_PCT)    # card applied
    card = mystery.OFFER_PCT
    base = q_sale["subtotal"]
    want_sale = q_sale["discount"]          # what the engine charges
    want_card = q_card["discount"]          # what the card was worth
    check(want_card > want_sale,
          "the card beats the sale (%s vs %s), so withdrawing it must move "
          "the price" % (want_card, want_sale))
    # the sitewide rate the client reads off its own data file, so the
    # harness runs against the same number the browser does
    sale = json.load(open(os.path.join(
        ROOT, "proto", "arena", "assets", "arena.json")))["promo"]["pct"]

    harness = """
const S = { data: { promo: { pct: %s } }, promoPct: 0, cart: [] };
// A row added while the card was live: it stores the CARD's discount.
const row = { base: %d, subtotal: %d, discount: %d, saleDisc: %d,
              coaching: false };
%s
const out = [];
S.cart = [row];
S.promoPct = 0;                       // the mint came back "spent"
out.push({ when: "withdrawn", row: rowPrice(row), cart: cartTotals() });
S.promoPct = %s;                      // the card is live
out.push({ when: "live", row: rowPrice(row), cart: cartTotals() });
S.promoPct = 0.05;                    // a code worse than the sale
out.push({ when: "worse", row: rowPrice(row), cart: cartTotals() });
console.log(JSON.stringify(out));
""" % (sale, base, base, want_card, want_sale, fns, card)
    res = subprocess.run([node, "--input-type=module", "-e", harness],
                         capture_output=True, text=True)
    if res.returncode != 0:
        check(False, "rowPrice()/cartTotals() ran: %s" % res.stderr.strip())
        return
    got = {r["when"]: r for r in json.loads(res.stdout.strip().splitlines()[-1])}

    w = got["withdrawn"]
    check(w["row"]["discount"] == want_sale,
          "withdrawn: the row charges the SALE (%d), not the card's %d"
          % (want_sale, want_card))
    check(w["row"]["total"] == base - want_sale,
          "withdrawn: the total is %d, the figure the server will quote"
          % (base - want_sale))
    check(w["cart"]["disc"] == want_sale,
          "withdrawn: the cart agrees with the row")

    l = got["live"]
    check(l["row"]["discount"] == want_card,
          "live: the card is still worth %d" % want_card)
    check(l["cart"]["disc"] == want_card, "live: the cart agrees")

    # ⚠ Never-stack, best-wins: a code worth less than the sitewide sale
    # changes nothing, and must not drag the price UP either.
    b = got["worse"]
    check(b["row"]["discount"] == want_sale,
          "a code worse than the sale leaves the sale in place")


# ── 5. the fields the server depends on ────────────────────────────────────
def test_the_client_sends_what_the_server_needs():
    print("\n[arena] the client still sends the fields the flow depends on")
    src = open(ARENA_JS, encoding="utf-8").read()

    body = _js_function(src, "payBody")
    check(bool(body), "payBody() found")
    for field in ("client_total", "bingo", "return_to"):
        check(field in body, "payBody sends %s" % field)

    # ⚠ The cancel leg depends on this one. Stripe is a navigation away and
    # back, so a token held only in memory is gone by the time a buyer who
    # backed out returns — and the price they come back to would then be one
    # the server refuses.
    save = _js_function(src, "saveCart")
    check(bool(save), "saveCart() found")
    check("bingoToken" in save,
          "the cart kept across the hop carries the minted token")
    check("promoPct" in save and "promoOk" in save,
          "and the discount state that priced it")

    # The order id only exists between the server's answer and the redirect.
    pay = _js_function(src, "payNow")
    check(bool(pay), "payNow() found")
    # The stub is written by `stashPending()`, shared by the redirect and the
    # embedded mode — an embedded payment still ends in a redirect to the
    # return URL, so the order id is just as unrecoverable afterwards.
    stash = _js_function(src, "stashPending")
    check(bool(stash), "stashPending() found")
    check(bool(re.search(r"sessionStorage\s*\.\s*setItem\s*\(\s*PEND_KEY", stash)),
          "the stub is written to PEND_KEY")
    check("order_id" in stash, "and it carries the order id")

    if pay:
        # Matched on the CODE shapes, not the words: the comment above the
        # call says "after `location.href` there is no page", and a plain
        # substring search finds the prose before the statement it explains.
        m_stash = re.search(r"stashPending\s*\(", pay)
        m_go = re.search(r"location\s*\.\s*href\s*=", pay)
        check(bool(m_stash), "payNow stashes the receipt stub")
        check(bool(m_go), "payNow navigates to Stripe")
        check(bool(m_stash and m_go and m_stash.start() < m_go.start()),
              "the receipt stub is written BEFORE the navigation")

    # Nothing is "paid" because we were redirected: the DONE step is only
    # trusted once Stripe's own answer says so.
    ret = _js_function(src, "returnFromStripe")
    check(bool(ret), "returnFromStripe() found")
    check("/api/session" in ret,
          "a success return is confirmed against Stripe, not against the URL")


def main():
    for fn in (test_the_arena_order_reaches_stripe,
               test_a_discount_is_only_real_when_a_token_backs_it,
               test_the_return_destination_is_never_the_bodys,
               test_embedded_and_redirect_are_one_builder,
               test_a_restored_card_is_a_claimed_card,
               test_a_withdrawn_card_leaves_no_stale_discount,
               test_the_client_sends_what_the_server_needs):
        fn()
    print("\n" + ("=" * 52))
    if _fails:
        print("FAILED: %d check(s)" % len(_fails))
        for m in _fails:
            print("  - " + m)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
