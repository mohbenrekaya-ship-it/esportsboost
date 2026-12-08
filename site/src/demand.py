# -*- coding: utf-8 -*-
"""What visitors wanted and we did not sell — the catalogue's own demand signal.

The site sells 41 games. Somebody who searches `/games` for a 42nd has told us
its name, unprompted, with real intent — they came looking for it. Until this
existed that was thrown away three times over: `initCatalog()` fired no events
at all, so a zero-result search was invisible; the empty state's "Ask for a
game" sent them to the generic support form, where they had to re-type it; and
`support.py` deliberately stores nothing, so nothing counted it.

This is the tenth store sibling of analytics / accounts / boosters / orders /
carts / mystery / guides / stock / applications — stdlib only, Upstash in
production, an NDJSON file in dev, its own key (`esb:demand`).

Two kinds of row, and the difference is the whole value of the tab:

  * **search** — written automatically when a query matches nothing. No email,
    no prompt, no friction. It is REVEALED demand: what people typed when they
    thought nobody was looking, which is worth more than what they would answer
    to a survey ("WoW", from somebody who plays Hearthstone).
  * **ask** — a QUOTE REQUEST. They name the game, where they are, where they
    want to be, and an address to answer on. Rarer, and far stronger, because
    it is somebody asking to buy a game the catalogue has not got.

⚠ **THE RANKS ARE FREE TEXT AND THERE IS NO PRICE.** `quote()` resolves a game
through `BY_NAME` and answers "Unknown game" for anything else — it has no
ladder, no `factor` and no `DAYS_*` for a game that is not in `data.py`, so any
figure put on one of these would be invented. The ETA is worse: the guarantee
page pays a **15% credit** past it. So this flow captures and says a person
will answer; it must never quote, and the confirmation copy is conditional for
that reason. Fulfilment is a human finding a booster, exactly like the account
backorder — see the ⚠ on `stock.notify_backorder()`.

⚠ **THE QUERY IS FREE TEXT A STRANGER TYPED, AND IT DOES NOT GO IN ANALYTICS.**
`analytics.py`'s whole value is that it is anonymous by construction and
therefore out of consent-banner territory; its own header says not to add a
field that could identify a person. A search box accepts anything — somebody
pastes an email into it sooner or later. So this is a separate store, capped
hard, control characters stripped, gated behind the /ops password like every
other store holding something a person typed. It needs the same lawful basis,
privacy-policy line and deletion path as carts / mystery / applications.

⚠ **Nothing here promises the game.** The row is a request, never a commitment:
`quote()` cannot price a ladder it has not got, 32 of the 41 games already have
no boosters, and the ETA carries a 15% credit. The copy says we will look at
adding it, which is true; a waitlist mail, if one is ever sent, is a separate
decision with a separate consent.
"""
import json
import os
import re
import time

import analytics   # Upstash transport + store selection only — never its data
import data as D

MAX_ROWS = int(os.environ.get("DEMAND_MAX", "20000") or 20000)
MAX_Q = 80            # a game name; anything longer is paste, not a title
MAX_EMAIL = 160
MAX_RANK = 60         # a rank name on a ladder we do not have; free text

LIST_KEY = "esb:demand"

KINDS = ("search", "ask")

_CTRL_RE = re.compile(r"[\x00-\x1f\x7f]")
_EMAIL_RE = re.compile(r"^[^@\s]{1,64}@[^@\s]{1,128}\.[A-Za-z]{2,24}$")
# Fold for counting only — the raw text is kept as typed, because "cod mw3" and
# "Call of Duty" are the same want and have to add up, while the tab still has
# to show what was actually typed.
_FOLD_RE = re.compile(r"[^a-z0-9]+")


def log_path():
    return os.environ.get("DEMAND_LOG", "").strip() or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "demand.ndjson")


def _int(v, hi=100000):
    try:
        return max(0, min(int(v), hi))
    except (TypeError, ValueError):
        return 0


def _s(v, n):
    return _CTRL_RE.sub("", str(v if v is not None else "")).strip()[:n]


def fold(q):
    return _FOLD_RE.sub("", (q or "").lower())


_TOK_RE = re.compile(r"[a-z0-9]+")
_SOLD_NAMES = {fold(g["name"]) for g in D.GAMES} - {""}
_SOLD_SHORTS = {(g.get("short") or "").lower().strip() for g in D.GAMES} - {""}
_SOLD_FOLDED = _SOLD_NAMES | {fold(s) for s in _SOLD_SHORTS}


def is_sold(q):
    """True when the query names a game the site already sells. The client only
    beacons a MISS, but the server re-checks rather than trusting it — a row
    claiming nobody can buy League would skew the one list this tab exists to
    produce.

    ⚠ **Matching is by WHOLE TOKEN, never by raw substring**, and that is not
    fussiness. A short code is two or three letters, so a substring test makes
    them land inside ordinary words: "World of Warcraft" folds to a string
    containing `rl` (Rocket League) and "Guilty Gear Strive" contains `riv`
    (Marvel Rivals). Both were dropped as games we already sell — so the list
    this module exists to produce was silently missing exactly the titles
    people most asked for, which is the worst way for it to be wrong.
    """
    f = fold(q)
    if not f:
        return False
    if f in _SOLD_FOLDED:
        return True
    toks = set(_TOK_RE.findall((q or "").lower()))
    # A short code counts only as a word of its own: "lol" yes, the "rl" inside
    # "world" no.
    if toks & _SOLD_SHORTS:
        return True
    # A full name may appear inside a longer phrase ("buy league of legends
    # boost"), but only a name long enough that the containment means something.
    return any(n in f for n in _SOLD_NAMES if len(n) >= 8)


def clean(body):
    """One submission into a stored row, or `{"error": …}`."""
    if not isinstance(body, dict):
        return {"error": "bad"}
    kind = _s(body.get("kind"), 12)
    if kind not in KINDS:
        return {"error": "kind"}
    q = _s(body.get("q"), MAX_Q)
    if len(q) < 2:
        return {"error": "q"}
    if is_sold(q):
        # Not demand — they found us. Recording it would put games we already
        # sell at the top of a list of games we do not.
        return {"error": "sold"}
    email = _s(body.get("email"), MAX_EMAIL).lower()
    if email and not _EMAIL_RE.match(email):
        return {"error": "email"}
    return {
        "at": int(time.time()),
        "kind": kind,
        "q": q,
        "fold": fold(q),
        "email": email,
        # Free text, and it has to be: there is no ladder for a game we do not
        # sell, so there is no control to pick a rung from and nothing to
        # validate against. Capped and stripped like everything else a stranger
        # types, and read by a person rather than by the pricing engine.
        "frm": _s(body.get("frm"), MAX_RANK),
        "to": _s(body.get("to"), MAX_RANK),
        # How far apart the visitor said the two ranks are, and the figure they
        # were SHOWN for it. Kept because the reply has to honour that number or
        # say why it changed — without it nobody can tell afterwards what this
        # person was quoted.
        "rungs": _int(body.get("rungs")),
        "shown": _int(body.get("shown")),
        "co": _s(body.get("co"), 40),
    }


def append(row):
    """Persist one row. Never raises — a lost signal must not 500 the page the
    visitor is standing on."""
    if not row or row.get("error"):
        return False
    blob = json.dumps(row, separators=(",", ":"))
    if analytics.upstash_config()[0]:
        try:
            analytics._upstash([["LPUSH", LIST_KEY, blob],
                                ["LTRIM", LIST_KEY, 0, MAX_ROWS - 1]])
            return True
        except analytics.StoreError:
            return False
    try:
        with open(log_path(), "a") as f:
            f.write(blob + "\n")
        return True
    except OSError:
        return False


def read(limit=MAX_ROWS):
    """Every row, newest first."""
    limit = max(1, min(int(limit or MAX_ROWS), MAX_ROWS))
    if analytics.upstash_config()[0]:
        try:
            res = analytics._upstash([["LRANGE", LIST_KEY, 0, limit - 1]])
        except analytics.StoreError:
            return []
        rows = res[0] if res else []
    else:
        try:
            with open(log_path()) as f:
                rows = f.read().splitlines()
        except OSError:
            return []
        rows = rows[-limit:][::-1]
    out = []
    for raw in rows or []:
        try:
            r = json.loads(raw)
        except (ValueError, TypeError):
            continue
        if isinstance(r, dict) and r.get("q"):
            out.append(r)
    return out


def clear():
    if analytics.upstash_config()[0]:
        try:
            analytics._upstash([["DEL", LIST_KEY]])
            return True
        except analytics.StoreError:
            return False
    try:
        open(log_path(), "w").close()
        return True
    except OSError:
        return False


def process(raw, header_get=None):
    """POST /api/demand → (status, payload). Public and unauthenticated, like
    /api/collect: it is written from a page anyone can open.

      · stored            → (204, None)
      · a game we sell    → (204, None)   — accepted and dropped, see clean()
      · unparseable/junk  → (204, None)
      · never anything else: this endpoint must not become a read oracle, and a
        visitor must never see an error for a thing they did not ask to do.
    """
    if not raw or len(raw) > 4096:
        return 204, None
    try:
        body = json.loads(raw.decode("utf-8", "replace") or "{}")
    except ValueError:
        return 204, None
    get = header_get or (lambda *_a, **_k: "")
    row = clean(body)
    if not row.get("error"):
        try:
            import geo
            edge = _s(get("x-vercel-ip-country") or "", 2).upper()
            row["co"] = geo.country(edge, _s(body.get("tz"), 64), _s(body.get("lang"), 12))
        except Exception:
            pass
        append(row)
    return 204, None


def summary(limit=300):
    """The /ops Demand tab. Read-only."""
    rows = read()
    want = {}
    for r in rows:
        f = r.get("fold") or fold(r.get("q"))
        w = want.setdefault(f, {"q": r.get("q"), "n": 0, "asked": 0, "mails": 0, "last": 0})
        w["n"] += 1
        if r.get("kind") == "ask":
            w["asked"] += 1
            # The label follows the deliberate ask, not the first stray typo —
            # somebody who pressed the button typed the name with more care.
            w["q"] = r.get("q") or w["q"]
        if r.get("email"):
            w["mails"] += 1
        w["last"] = max(w["last"], int(r.get("at") or 0))
    ranked = sorted(want.values(), key=lambda w: (-w["asked"], -w["n"], w["q"].lower()))
    # The quote requests are the part somebody has to ACT on: a person owes
    # each of these an answer, and nothing in the system sends it.
    quotes = [r for r in rows if r.get("kind") == "ask" and r.get("email")]
    return {
        "quotes": quotes[:limit],
        "owed": len(quotes),
        "total": len(rows),
        "searches": sum(1 for r in rows if r.get("kind") == "search"),
        "asks": sum(1 for r in rows if r.get("kind") == "ask"),
        "mails": sum(1 for r in rows if r.get("email")),
        "distinct": len(want),
        "wanted": ranked[:limit],
        "rows": rows[:limit],
        "limit": limit,
        "catalogue": len(D.GAMES),
    }
