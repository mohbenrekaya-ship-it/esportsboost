# -*- coding: utf-8 -*-
"""Abandoned checkout capture — the store behind the /ops "Carts" tab.

The **fifth sibling** of `analytics.py`, `accounts.py`, `boosters.py` and
`orders.py`: same house rules (stdlib only, no build step, Upstash Redis in prod
/ an NDJSON file in dev), same **separate store** (`esb:carts` / `carts.ndjson`,
never another store's key), reusing only analytics' Upstash *transport*.

Why it exists: `/ops` already lists abandoned configurations, but the analytics
store is sworn to hold **no PII**, so those rows carry no email and nobody can be
contacted. This store is where the email a buyer typed into the checkout form is
kept, next to the configuration they were about to buy.

Where it differs from its siblings — and the one reason it is not an append-only
list like the other four:

  * **Rows are mutated, not just appended.** A cart moves `pending → mailed →
    recovered` (or `expired`), so the Upstash side is a **HASH** keyed by token
    (`HSET esb:carts <token> <json>`) rather than a LIST. `LPUSH` + `LTRIM` can
    append a lot cheaply but cannot rewrite row 40 in place, and a recovery
    mailer that cannot mark a row as sent will mail the same person every sweep.
  * **The token is the discount.** `data.py`'s `PROMOS` is shipped to the browser
    in `data.js`, so a static recovery code would be public the day it ships and
    everyone would have 30% off forever. Each cart instead carries its own
    unguessable single-use token, resolved **server-side only** against this
    store. `TOKEN_BYTES` is what makes it unguessable; do not shorten it.
  * **It holds PII** (an email, a country), like `accounts.py` and `orders.py` —
    so the `/ops` payload is fetched on demand rather than bundled into every
    dashboard refresh.

A cart row is the configuration the buyer had built when they gave us their
address, so a recovery mail can name the exact climb and `pricing.quote()` can
re-price it server-side at send time. The **price is never trusted from the
client** — same rule as `payments.build_session()`; `total` here is only ever a
display figure recomputed on read.
"""
import json
import os
import re
import secrets
import time

import analytics   # Upstash transport + store selection only — never its data

# ── limits ────────────────────────────────────────────────────────────────
MAX_CARTS = int(os.environ.get("CARTS_MAX", "5000") or 5000)
MAX_STR = 120
MAX_EMAIL = 160
MAX_ADDONS = 8
RECENT_CAP = 500

LIST_KEY = "esb:carts"          # HASH: token -> row json

# How long after capture a cart counts as abandoned and becomes mailable.
# The buyer asked for 30 minutes; the sweep is what actually enforces it.
DELAY_SECS = int(os.environ.get("CART_DELAY_SECS", "1800") or 1800)
# A recovery token stops working after this. A discount that never expires is a
# discount that ends up on a coupon site.
TOKEN_TTL = int(os.environ.get("CART_TOKEN_TTL", str(7 * 86400)) or 7 * 86400)
# The recovery discount, as a fraction. Replaces the sitewide sale rather than
# stacking with it — see pricing.resolve_promo().
RECOVERY_PCT = float(os.environ.get("CART_RECOVERY_PCT", "0.30") or 0.30)

# ⚠ ACCOUNTS ARE DISCOUNTED DIFFERENTLY, AND IT IS A MARGIN DECISION, NOT A UI
# ONE. A boost is labour: 30% off it costs us hours somebody was going to work
# anyway. A ready-made account has a real acquisition cost behind it — it was
# bought or levelled — so a percentage off is taken straight out of the margin,
# which is the whole reason `pricing.quote()`'s account branch refuses the
# sitewide sale and every bundle. This is the ONE discount that branch honours,
# it is 10% rather than 30% for exactly that reason, and it is resolved
# server-side from a single-use token like every other token offer on the site.
# Raising it is a business call about margin per account, not a copy change.
ACCOUNT_PCT = float(os.environ.get("CART_ACCOUNT_PCT", "0.10") or 0.10)

# The SECOND mail on an account cart, measured from the moment the first one
# went out — "another recall after one day". Boosts get one mail and stop; an
# account is a considered purchase against a fixed shelf, so it earns one
# reminder and no more. There is no third: see the ⚠ on `due_chase()`.
ACCOUNT_CHASE_DELAY = int(os.environ.get("CART_ACCOUNT_CHASE_DELAY", "86400") or 86400)

TOKEN_BYTES = 8                 # ~13 chars of base32 — not guessable

STATUSES = ("pending", "mailed", "recovered", "expired")
# Where a row is in its mail sequence, orthogonal to `status`. A boost cart only
# ever reaches "first"; an account cart that has had its reminder is "chased",
# and `due_chase()` reads that field alone, so one reminder is one reminder even
# if the buyer re-configures afterwards.
STAGES = ("first", "chased")

_CTRL_RE = re.compile(r"[\x00-\x1f\x7f]")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s.]+\.[^@\s]{2,}$")
TOKEN_RE = re.compile(r"^BACK-[A-Z0-9]{8,20}$")


def log_path():
    return os.environ.get("CARTS_LOG", "").strip() or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "carts.ndjson")


def _s(v, n=MAX_STR):
    return _CTRL_RE.sub("", str(v if v is not None else "")).strip()[:n]


def _int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def new_token():
    """An unguessable, single-use recovery code. Base32 so it survives being
    read aloud, pasted from an email client, or typed in the promo box."""
    raw = secrets.token_bytes(TOKEN_BYTES)
    import base64
    body = base64.b32encode(raw).decode().rstrip("=")
    return "BACK-" + body


# ══════════════════════════════════════════════════════════════════════════
#  validation — everything a public endpoint writes goes through here
# ══════════════════════════════════════════════════════════════════════════
def clean_cart(body, now=None, country=""):
    """Validate one captured checkout. Returns a row dict or None.

    Mirrors `accounts.clean_signup()` / `orders.clean_order()`: allowlisted keys,
    length caps, no field the caller can use to inflate anything. The price is
    **not** read from the body — it is recomputed on read, so a tampered total
    can only ever mis-display in /ops, never mis-charge.
    """
    if not isinstance(body, dict):
        return None
    email = _s(body.get("email"), MAX_EMAIL).lower()
    if not email or not _EMAIL_RE.match(email):
        return None

    addons = body.get("addons")
    if not isinstance(addons, list):
        addons = []
    addons = [_s(a, 40) for a in addons[:MAX_ADDONS] if a]

    now = _int(now or time.time())
    return {
        "email": email,
        "at": now,
        "updated": now,
        "status": "pending",
        "game": _s(body.get("game")),
        "service": _s(body.get("service"), 20),
        "from": _s(body.get("from"), 40),
        "to": _s(body.get("to"), 40),
        "mode": _s(body.get("mode"), 20),
        "region": _s(body.get("region"), 40),
        "addons": addons,
        "wins": max(0, min(_int(body.get("wins"), 0), 99)),
        "placements": max(0, min(_int(body.get("placements"), 0), 99)),
        "unranked": bool(body.get("unranked")),
        "booster": _s(body.get("booster"), 40),
        "bundle": _s(body.get("bundle"), 60),
        # ⚠ On `service: "account"` this IS the price — `pricing.account_pick()`
        # resolves the listing from it and refuses the quote without it, so a
        # cart captured without it is a row the recovery mail can only ever
        # report as unpriceable. That is exactly what every account checkout did
        # before this field existed: captured, swept, found unpriceable and
        # retired, so the one product with a fixed shelf was the one product
        # nobody was ever chased about.
        "account": _s(body.get("account"), 40),
        # ⚠ And the buyer's currency is a PRICE INPUT on that product — a listing
        # carries one row per market and `D.account_price()` picks one rather
        # than converting. Store what they were reading, or the mail quotes a
        # European buyer the dollar row.
        "cur": _s(body.get("cur"), 8).lower(),
        "country": _s(country, 4).upper(),
        # The ANONYMOUS analytics session id the browser minted — what lets
        # /ops show this address beside that session's timeline. The join runs
        # this way only: an anonymous id may sit in this (PII) store, an email
        # may never sit in the analytics one.
        "session": _s(body.get("session"), 40),
        # ⚠ A QUIET row is a record, not a lead to mail: `due()` and
        # `due_chase()` skip it. The arena captures this way, because the
        # recovery mail's link opens the classic checkout, which cannot
        # rebuild an arena cart — mailing it would send somebody to a page
        # pricing a different order.
        "quiet": 1 if body.get("quiet") else 0,
        "stage": "first",
        "mailed_at": 0,
        "chased_at": 0,
        "recovered_at": 0,
        "order_id": "",
    }


def is_account(row):
    """Is this cart the accounts shop rather than a boost? The two are mailed
    differently, discounted differently and chased differently, and this is the
    one test that decides which — never the presence of a game name, which every
    cart carries."""
    return (row or {}).get("service") == "account" and bool((row or {}).get("account"))


def pct_for(row):
    """The discount THIS cart's token is worth. 10% on an account, 30% on a
    boost — see the ⚠ on `ACCOUNT_PCT`. Every caller that resolves a recovery
    token reads it through here (`recovery.py`, `payments.process_checkout()`,
    `process_resolve()`), so the rate the mail quotes, the rate the page prices
    at and the rate Stripe charges cannot disagree."""
    return ACCOUNT_PCT if is_account(row) else RECOVERY_PCT


# ══════════════════════════════════════════════════════════════════════════
#  store
# ══════════════════════════════════════════════════════════════════════════
def _up():
    return analytics.upstash_config()[0]


def _read_file():
    """Every row in the file store, last write per token winning."""
    out = {}
    try:
        with open(log_path()) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                t = r.get("token")
                if t:
                    out[t] = r
    except OSError:
        return {}
    return out


def _write_file(rows):
    try:
        with open(log_path(), "w") as f:
            for r in rows.values():
                f.write(json.dumps(r, separators=(",", ":")) + "\n")
        return True
    except OSError:
        return False


def put(row):
    """Insert or replace one cart by its token. Never raises — a lost capture
    must not 500 the checkout page the buyer is standing on."""
    token = row.get("token")
    if not token:
        return False
    row["updated"] = _int(time.time())
    blob = json.dumps(row, separators=(",", ":"))
    if _up():
        try:
            analytics._upstash([["HSET", LIST_KEY, token, blob]])
            return True
        except analytics.StoreError:
            return False
    rows = _read_file()
    rows[token] = row
    return _write_file(rows)


def get(token):
    """One cart by token, or None."""
    token = _s(token, 40).upper()
    if not TOKEN_RE.match(token):
        return None
    if _up():
        try:
            res = analytics._upstash([["HGET", LIST_KEY, token]])
        except analytics.StoreError:
            return None
        raw = res[0] if res else None
        if not raw:
            return None
        try:
            return json.loads(raw)
        except (ValueError, TypeError):
            return None
    return _read_file().get(token)


def read(limit=MAX_CARTS):
    """Every cart, newest first."""
    if _up():
        try:
            res = analytics._upstash([["HGETALL", LIST_KEY]])
        except analytics.StoreError:
            return []
        flat = res[0] if res else []
        rows = []
        # HGETALL comes back as [field, value, field, value, ...]
        if isinstance(flat, dict):
            items = flat.values()
        else:
            items = (flat or [])[1::2]
        for raw in items:
            try:
                rows.append(json.loads(raw))
            except (ValueError, TypeError):
                continue
    else:
        rows = list(_read_file().values())
    rows.sort(key=lambda r: -_int(r.get("at")))
    return rows[:limit]


def find_pending(email):
    """The open cart for an address, if there is one — so a buyer editing the
    checkout form updates their cart instead of minting a new one per keystroke
    batch, and one abandoned checkout is one recovery mail."""
    email = _s(email, MAX_EMAIL).lower()
    for r in read():
        if r.get("email") == email and r.get("status") in ("pending", "mailed"):
            return r
    return None


def mark(token, **fields):
    """Patch one cart in place. Returns the updated row or None."""
    row = get(token)
    if not row:
        return None
    row.update(fields)
    put(row)
    return row


def has_ordered(email):
    """Has this address ever placed a paid order?

    ⚠ The reason this exists: `recover()` burns a cart only when the Stripe
    webhook can match its token, which needs the buyer to have arrived through
    the `?cart=` link in the recovery mail. **Anybody who abandoned a cart and
    then simply came back and bought stays `pending` for ever** — so the sweep
    chased a paying customer about "the order you left behind", while their real
    support thread went unanswered. That happened to a real customer.

    The orders store is the authority on who bought, not the cart's own status.
    Never raises: if the lookup fails we would rather send the mail than lose
    the sweep, and the caller retires the row on a positive answer only."""
    email = _s(email, MAX_EMAIL).lower()
    if not email:
        return False
    try:
        import orders
        return bool(orders.by_email(email))
    except Exception:                                          # noqa: BLE001
        return False


def due(now=None, delay=None, limit=200):
    """Carts that are ready for a recovery mail: still `pending`, captured at
    least `delay` ago, not older than the token's own lifetime (there is no
    point mailing a discount that is already dead), and belonging to somebody
    who has **not** since placed an order.

    The orders check is last because it is the expensive one, and it retires the
    row as it goes: a customer who bought is not "not yet due", they are done,
    and leaving them `pending` would re-ask the question on every sweep."""
    now = _int(now or time.time())
    delay = DELAY_SECS if delay is None else delay
    out = []
    for r in read():
        if r.get("status") != "pending" or r.get("quiet"):
            continue
        at = _int(r.get("at"))
        if now - at < delay:
            continue
        if now - at > TOKEN_TTL:
            continue
        if has_ordered(r.get("email")):
            # Not a lead — a customer. Retire it so no later sweep asks again.
            mark(r["token"], status="recovered", recovered_at=now)
            continue
        out.append(r)
        if len(out) >= limit:
            break
    return out


def due_chase(now=None, delay=None, limit=200):
    """Account carts ready for their SECOND mail — the one-day recall.

    Accounts only, and deliberately: a boost cart gets one mail and stops. The
    row must have had its first mail (`status == "mailed"`), must still be on
    stage `first`, and the delay is measured from `mailed_at` rather than from
    capture — the first mail is what the reminder is a reminder *of*, and a
    sweep that fell behind must not fire both within a minute of each other.

    ⚠ There is no third mail and nothing here should grow one. Two messages to
    somebody who typed an address into a checkout form and left is the whole
    budget; a third is a spam complaint against the domain the order
    confirmations go out on.

    Same two guards `due()` has, for the same reasons: nothing past the token's
    own lifetime (a reminder about a dead discount is worse than silence), and
    nobody who has since bought — that check retires the row as it goes."""
    now = _int(now or time.time())
    delay = ACCOUNT_CHASE_DELAY if delay is None else delay
    out = []
    for r in read():
        if r.get("status") != "mailed" or r.get("stage", "first") != "first":
            continue
        if not is_account(r):
            continue
        mailed = _int(r.get("mailed_at"))
        if not mailed or now - mailed < delay:
            continue
        if now - _int(r.get("at")) > TOKEN_TTL:
            continue
        if has_ordered(r.get("email")):
            mark(r["token"], status="recovered", recovered_at=now)
            continue
        out.append(r)
        if len(out) >= limit:
            break
    return out


def mark_chased(token, now=None):
    """Flip a row out of `due_chase()`'s set. Called BEFORE the mail goes out —
    same rule `recovery.send_one()` follows for the first one: losing a reminder
    is a missed upsell, sending it four times is a complaint."""
    return mark(token, stage="chased", chased_at=_int(now or time.time()))


def redeemable(token, now=None):
    """The row a recovery token still entitles to a discount, or None.

    Single-use and time-boxed: a cart that has already been recovered, or whose
    token has aged past `TOKEN_TTL`, buys nothing. This is the **only** place the
    recovery percentage is resolved — never `D.PROMOS`, which ships to the
    browser.
    """
    row = get(token)
    if not row:
        return None
    if row.get("status") == "recovered":
        return None
    now = _int(now or time.time())
    if now - _int(row.get("at")) > TOKEN_TTL:
        return None
    return row


def recover(token, order_id="", now=None):
    """Burn a token when the order it belongs to is paid."""
    return mark(token, status="recovered", order_id=_s(order_id, 40),
                recovered_at=_int(now or time.time()))


def _display_price(row):
    """What a cart is worth, recomputed from its stored configuration — never a
    trusted total (the store keeps the config, not a price the client sent). The
    normal figure and the recovery figure, whole USD, or (0, 0) if the config no
    longer prices."""
    try:
        import recovery
        now_q, off_q = recovery.price_pair(row)
        if not now_q:
            return 0, 0
        # ⚠ Accounts are the one product priced in cents, so this one is rounded
        # to the cent rather than to the whole unit every boost figure uses.
        # `_int($77.99)` is $77, which understates the shelf on every row and
        # reports an offer the buyer was never shown.
        if now_q.get("cents"):
            return round(float(now_q.get("total") or 0), 2), \
                   round(float(off_q.get("total") or 0), 2)
        return _int(now_q.get("total")), _int(off_q.get("total"))
    except Exception:                                          # noqa: BLE001
        return 0, 0


def _climb(row):
    """A one-line description of the order, from the stored config."""
    svc = row.get("service") or "division"
    if svc in ("wins", "placements"):
        n = row.get(svc) or 0
        noun = "net win" if svc == "wins" else "placement"
        return "%d %s%s" % (n, noun, "" if n == 1 else "s")
    if svc == "coaching":
        return "coaching"
    if svc == "account":
        # The listing's own name, not a climb — an account order has no ranks,
        # and "→" between two empty strings is what this printed before.
        try:
            import data as _D
            acc = _D.account(row.get("account"))
            if acc:
                return acc["name"]
        except Exception:                                      # noqa: BLE001
            pass
        return "account"
    a, b = row.get("from") or "", row.get("to") or ""
    return ("%s → %s" % (a, b)).strip(" →") or (row.get("game") or "—")


def summary(days=30, now=None):
    """The Carts panel's list payload: totals, a status split, per-game and
    per-country breakdowns, the recovery figures (how many came back and what
    that was worth), and a recent list. Fetched on demand like Accounts and
    Orders — it holds PII, so it is never bundled into the dashboard refresh.
    """
    days = max(1, min(_int(days, 30), 365))
    now = _int(now or time.time())
    cutoff = now - days * 86400
    rows = [r for r in read() if _int(r.get("at")) >= cutoff]

    by_status = {s: 0 for s in STATUSES}
    by_game, by_country = {}, {}
    recovered_value = potential_value = 0
    # The accounts shop is reported separately, and it is not decoration. It is
    # a different product with a different discount (10% against 30%), a second
    # mail the boosts never get, and a fixed shelf behind it — folding the two
    # together would average a margin figure against a labour one and hide the
    # only funnel the reminder can be judged on.
    acc = {"total": 0, "mailed": 0, "chased": 0, "recovered": 0,
           "recovered_value": 0.0, "potential_value": 0.0}
    by_listing = {}
    recent = []
    for r in sorted(rows, key=lambda r: -_int(r.get("at"))):
        st = r.get("status", "pending")
        by_status[st] = by_status.get(st, 0) + 1

        normal, offer = _display_price(r)
        acct = is_account(r)
        potential_value += normal
        if st == "recovered":
            recovered_value += normal

        if acct:
            acc["total"] += 1
            if st in ("mailed", "recovered"):
                acc["mailed"] += 1
            if r.get("stage") == "chased":
                acc["chased"] += 1
            acc["potential_value"] += normal
            if st == "recovered":
                acc["recovered"] += 1
                acc["recovered_value"] += normal
            name = _climb(r)
            ls = by_listing.setdefault(name, {"listing": name, "count": 0,
                                              "recovered": 0})
            ls["count"] += 1
            if st == "recovered":
                ls["recovered"] += 1

        g = r.get("game") or "—"
        gs = by_game.setdefault(g, {"game": g, "count": 0, "recovered": 0})
        gs["count"] += 1
        if st == "recovered":
            gs["recovered"] += 1

        c = r.get("country") or "—"
        by_country[c] = by_country.get(c, 0) + 1

        if len(recent) < RECENT_CAP:
            recent.append({
                "token": r.get("token", ""),
                "email": r.get("email", ""),
                "at": _int(r.get("at")),
                "updated": _int(r.get("updated")),
                "mailed_at": _int(r.get("mailed_at")),
                "recovered_at": _int(r.get("recovered_at")),
                "status": st,
                "game": g,
                "service": r.get("service", "division"),
                "summary": _climb(r),
                "mode": r.get("mode", ""),
                "region": r.get("region", ""),
                "country": c,
                "value": normal,
                "offer": offer,
                "product": "account" if acct else "boost",
                "account": r.get("account", ""),
                "stage": r.get("stage", "first"),
                "chased_at": _int(r.get("chased_at")),
                "pct": pct_for(r),
                "order_id": r.get("order_id", ""),
                "session": r.get("session", ""),
                "syn": 1 if r.get("syn") else 0,
            })

    total = len(rows)
    recovered = by_status.get("recovered", 0)
    mailed = by_status.get("mailed", 0)
    # Recovery rate is of the carts we actually mailed (mailed → recovered), not
    # of every capture — an anonymous cart nobody could mail should not drag the
    # rate down.
    mailed_or_recovered = mailed + recovered
    rate = round(100.0 * recovered / mailed_or_recovered, 1) if mailed_or_recovered else 0.0

    acc_mailed = acc["mailed"]
    acc["recovery_rate"] = (round(100.0 * acc["recovered"] / acc_mailed, 1)
                            if acc_mailed else 0.0)
    acc["recovered_value"] = round(acc["recovered_value"], 2)
    acc["potential_value"] = round(acc["potential_value"], 2)
    acc["pct"] = ACCOUNT_PCT
    acc["chase_hours"] = ACCOUNT_CHASE_DELAY // 3600
    acc["listings"] = sorted(by_listing.values(), key=lambda x: -x["count"])

    games = sorted(by_game.values(), key=lambda x: -x["count"])
    countries = sorted(
        ({"country": k, "count": v} for k, v in by_country.items()),
        key=lambda x: -x["count"])

    return {
        "total": total,
        "days": days,
        "recovered": recovered,
        "recovered_value": recovered_value,
        "potential_value": potential_value,
        "recovery_rate": rate,
        "recovery_pct": RECOVERY_PCT,
        "delay_mins": DELAY_SECS // 60,
        "accounts": acc,
        "synthetic": sum(1 for r in rows if r.get("syn")),
        "statuses": [{"status": s, "count": by_status.get(s, 0)} for s in STATUSES],
        "games": games,
        "countries": countries,
        "recent": recent,
        "store": store_name(),
    }


def clear():
    if _up():
        try:
            analytics._upstash([["DEL", LIST_KEY]])
            return True
        except analytics.StoreError:
            return False
    return _write_file({})


def count():
    return len(read())


def store_name():
    return "upstash" if _up() else "file"


# ══════════════════════════════════════════════════════════════════════════
#  request handling — serve.py and api/cart.py are both thin shells over this
# ══════════════════════════════════════════════════════════════════════════
MAX_BODY = 4 * 1024


def _body(raw):
    if not raw or len(raw) > MAX_BODY:
        return None
    try:
        b = json.loads(raw.decode("utf-8", "replace") or "{}")
    except ValueError:
        return None
    return b if isinstance(b, dict) else None


def process_capture(raw, header_get, session_email=""):
    """POST /api/cart → (status, payload).

    Public and unauthenticated, like `/api/collect` and `/api/account` — the
    checkout form is reachable by anyone. Everything is allowlisted and capped in
    `clean_cart()`; the price is never read from the body.

    Two ways an address arrives, and the **caller resolves the second one**:

      * the buyer typed it into the checkout form (it is in the body), or
      * `session_email` — taken from the *verified* session cookie by the route
        shell, exactly the way `/api/orders` reads it. This is what lets a
        signed-in visitor be captured **while they configure**, with no field to
        fill and nothing to type. It is never read from the body: a browser that
        could name its own account would be able to write a cart against anyone
        else's address and have the site mail them.

    The session wins when both are present — it is verified and the form field
    is not. With neither, there is nothing to capture and the answer is 204.

    One open cart per address: a buyer editing the form or re-configuring updates
    their existing row rather than minting a token each time, so one abandoned
    checkout is one recovery mail. Returns the token so the client can stop
    re-posting.
    """
    body = _body(raw)
    if body is None:
        return 204, None
    if session_email:
        body = dict(body, email=session_email)

    get = header_get or (lambda _k: "")
    import geo
    edge = _s(get("x-vercel-ip-country") or "", 2).upper()
    country = geo.country(edge, _s(body.get("tz"), 64), _s(body.get("lang"), 12))

    row = clean_cart(body, country=country)
    if row is None:
        return 204, None

    existing = find_pending(row["email"])
    if existing and row.get("quiet") and not existing.get("quiet"):
        # A quiet capture may never take over a row that is in the recovery
        # sequence: it would overwrite the order the mail is about and switch
        # the mail off. It adds the session id and nothing else.
        if row.get("session"):
            mark(existing["token"], session=row["session"])
        return 200, {"ok": True, "token": existing["token"]}
    if existing:
        # Keep the token (it may already be in an inbox) and the original
        # capture time (the 30-minute clock must not restart on every keystroke),
        # but take the newer configuration.
        row["token"] = existing["token"]
        row["at"] = existing.get("at", row["at"])
        row["status"] = existing.get("status", "pending")
        row["mailed_at"] = existing.get("mailed_at", 0)
        # ⚠ Carry the mail sequence across, or a buyer who edits the checkout
        # form after the reminder has gone out is put back on stage `first` and
        # chased a second time. That exact bug reached real inboxes once already
        # through the mystery store's own re-capture path — see the ⚠ in
        # CLAUDE.md's follow-up section. A capture may change the configuration
        # and nothing else about where the row is in its sequence.
        row["stage"] = existing.get("stage", "first")
        row["chased_at"] = existing.get("chased_at", 0)
    else:
        row["token"] = new_token()
    put(row)
    return 200, {"ok": True, "token": row["token"]}


def process_resolve(token):
    """GET /api/cart?token=… → (status, payload).

    The **only** way a client learns the recovery percentage. It is not in
    `data.js`, so a token is the sole route to the discount and it is checked
    here against the store: unknown, spent or expired all answer the same
    `{"valid": false}` with no discount attached.

    The client needs the figure so its live quote matches what the server will
    charge — `payments.build_session()` refuses a total the page did not show.
    """
    row = redeemable(token)
    if not row:
        return 200, {"valid": False, "pct": 0}
    # The rate is the ROW's, never the module constant: an account cart is worth
    # 10% and a boost 30%, and the page has to price at the one the server will
    # charge or `build_session()`'s client_total guard refuses a valid order.
    return 200, {"valid": True, "pct": pct_for(row), "token": row["token"],
                 "account": row.get("account", ""), "cur": row.get("cur", ""),
                 "game": row.get("game", ""), "from": row.get("from", ""),
                 "to": row.get("to", ""), "mode": row.get("mode", ""),
                 "service": row.get("service", ""), "region": row.get("region", ""),
                 "addons": row.get("addons", []), "wins": row.get("wins", 0),
                 "placements": row.get("placements", 0),
                 "unranked": bool(row.get("unranked")), "email": row.get("email", "")}


def process_unsubscribe(token):
    """GET /api/cart/unsubscribe?token=… → (status, payload).

    One click, no login, no confirmation step — an unsubscribe that asks the
    reader to authenticate is an unsubscribe that does not work. Retires the
    cart so no further sweep can pick it up. Answers 200 either way: whether a
    token exists is not something an unauthenticated caller should learn.
    """
    row = get(token)
    if row:
        mark(row["token"], status="expired")
    return 200, {"ok": True}


def process_sweep(raw, header_get):
    """POST /api/cart/sweep → (status, payload).

    The 30-minute timer. Vercel functions cannot sleep, so an external caller
    drives this: Vercel Cron, cron-job.org, a GitHub Action — anything that can
    hit it on a schedule. Safe to call as often as the scheduler allows; `due()`
    only ever returns rows past `DELAY_SECS` and each send flips the row out of
    that set before the message goes out.

    **Protected by `CART_SWEEP_SECRET`.** Unset → 503 and nothing is sent, the
    same fail-closed contract `/api/ops` and `/api/webhook` have: an open sweep
    endpoint is a free way to make the site mail arbitrary people on demand.

    The secret may arrive three ways, checked in this order:
      * `x-sweep-secret` header — the explicit path (cron-job.org, curl);
      * `Authorization: Bearer <secret>` — what **Vercel Cron** sends, using the
        `CRON_SECRET` env var Vercel injects. Set `CART_SWEEP_SECRET` and
        `CRON_SECRET` to the same value and native cron just works;
      * `{"secret": …}` in the POST body — the fallback for a scheduler that can
        only set a body.
    Header paths are preferred: a query string or body ends up in more logs.
    """
    secret = os.environ.get("CART_SWEEP_SECRET", "").strip()
    if len(secret) < 16:
        return 503, {"error": "not_configured",
                     "message": "Set CART_SWEEP_SECRET (16+ chars) to enable the sweep."}
    get_h = header_get or (lambda _k: "")
    given = (get_h("x-sweep-secret") or "").strip()
    if not given:
        auth = (get_h("authorization") or "").strip()
        if auth[:7].lower() == "bearer ":
            given = auth[7:].strip()
    if not given:
        body = _body(raw) or {}
        given = str(body.get("secret") or "").strip()
    import hmac as _hmac
    if not _hmac.compare_digest(given, secret):
        return 401, {"error": "unauthorized"}

    # Two mailers, one timer. The mystery store's follow-up (`followup.py`)
    # runs on the same cadence and behind the same secret rather than growing a
    # second cron entry and a second shared secret to keep in step — the auth
    # above is the only reason this function is the one holding the door. Its
    # summary rides in `followup`; the cart fields stay at the top level so
    # anything already reading this response keeps working.
    import recovery
    out = recovery.sweep()

    # ⚠ OFF BY DEFAULT, and deliberately. The cart recovery above has been live
    # for a while and its one mail is understood; the follow-up is two MORE
    # messages per capture, at a higher rate, and it inherits a cron that already
    # runs every five minutes in production — so merging it in would have started
    # mailing real addresses within minutes of the deploy that carried it, with
    # nobody watching. An unattended mailer on the domain the order
    # confirmations go out on is not something a deploy should switch on by
    # itself. Set `BINGO_FOLLOWUP_ENABLED=1` when somebody is awake to watch the
    # first run; everything else about the feature ships and is inert until then.
    if os.environ.get("BINGO_FOLLOWUP_ENABLED", "").strip() != "1":
        out["followup"] = {"skipped": "BINGO_FOLLOWUP_ENABLED is not set"}
        return 200, out
    try:
        import followup
        out["followup"] = followup.sweep_all()
    except Exception as e:                                     # noqa: BLE001
        # A broken follow-up must never stop the cart recovery that shares this
        # timer — losing one upsell mail is cheaper than losing the sweep.
        import sys
        sys.stderr.write("[sweep] followup skipped: %s\n" % e)
        out["followup"] = {"error": str(e)[:200]}
    return 200, out
