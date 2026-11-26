# -*- coding: utf-8 -*-
"""The booster-application store behind `/become-a-booster`.

`apply.py` composed a validated application into a plain-text mail and handed it
to `mailer.send()`. That was the whole of it: no store, no queue, no way to turn
an applicant into a roster row, and — the part that actually lost work — an
application submitted while SMTP was unconfigured or refusing answered 503 and
**vanished**. The mail is a notification. This is the record.

It is the ninth store sibling of analytics / accounts / boosters / orders /
carts / mystery / guides / stock: stdlib only, no build step, Upstash Redis in
production and an NDJSON file in dev, and a **separate store** (`esb:apps` /
`applications.ndjson`). It reuses only analytics' Upstash *transport*, never its
data — analytics is anonymous by construction and an applicant's contact handle
would break the guarantee its header makes.

Load-bearing, and none of it cosmetic:

  * **A HASH keyed by id, not an append-only LIST.** An application *mutates* —
    `new → shortlisted → hired | rejected` — so it is the `carts.py` shape
    (`HSET`), not the `guides.py` one (`LPUSH`). A reviewer who cannot mark a
    row as read reviews it again every time.
  * **The store is written BEFORE the mail, and a failed mail does not discard
    it.** That inversion is the entire point of the module. `process_application`
    used to return 503 on an unconfigured mailbox, which told the applicant their
    application failed and threw it away; now it is kept and `mailed` records
    whether the notification got out, so recruiting can see what the inbox never
    received.
  * **It holds PII and is gated accordingly.** A handle, a contact handle
    (Discord/Telegram/email) and free text a stranger typed. There is no public
    read — `/api/apply` writes and nothing else — and the list comes back only
    through the password-gated `ops.py` `apps` action, fetched on demand the way
    session timelines and the accounts list are, never bundled into a refresh.
    It needs the same lawful basis, privacy-policy line and deletion path as
    carts / mystery / accounts before launch.
  * **`promote()` is the one write into the roster**, and it goes through
    `boosters.clean_booster()` like every other roster row — so an applicant
    cannot reach the board under the win-rate floor the boosters hero states out
    loud. The win rate is the operator's, supplied at promote time: an
    application has no verified one, and inventing it here is exactly the
    placeholder habit the roster is trying to grow out of.
  * **`funnel()` is what `D.VETTING`'s three figures should read.** Those are
    published claims — 1,840 applications, 96 trials, 11 hired — and nothing
    counted them. This counts them.
  * **Restart the server after touching this file.** `/api/apply` lives in
    `serve.py` and the `apps*` actions in `ops.py`; there is no watcher.
"""
import json
import os
import re
import secrets
import time

import analytics   # Upstash transport + store selection only — never its data
import boosters
import data as D

# ── limits ────────────────────────────────────────────────────────────────
MAX_APPS = int(os.environ.get("APPS_MAX", "20000") or 20000)
MAX_STR = 200
MAX_OP = 2000

LIST_KEY = "esb:apps"           # HASH: id -> row json

# `new` is unreviewed. `shortlisted` is in trial — the middle figure VETTING
# publishes. `hired` is on the roster and `rejected` is closed; both are
# terminal, which is what keeps a decided row from drifting back into the queue.
STATUSES = ("new", "shortlisted", "hired", "rejected")
OPEN_STATUSES = ("new", "shortlisted")

_BY_NAME = {g["name"]: g for g in D.GAMES}


def log_path():
    return os.environ.get("APPS_LOG", "").strip() or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "applications.ndjson")


_CTRL_RE = re.compile(r"[\x00-\x1f\x7f]")


def _s(v, n=MAX_STR):
    """Trim to a string, strip control chars, cap length — the same shape
    guides._s and carts._s have, against the same class of input."""
    return _CTRL_RE.sub("", str(v if v is not None else "")).strip()[:n]


def _int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def new_id():
    """A short opaque id. Not a secret — the list is gated — but unguessable
    costs nothing and keeps an id out of a URL somebody can walk."""
    import base64
    return "APP-" + base64.b32encode(secrets.token_bytes(8)).decode().rstrip("=")


def game_ref(index):
    """Resolve the application form's game select against the catalogue, to
    `(name, slug)`. Out of range answers the first game, never the client's own
    string — so a stored application can only ever name a game the site sells,
    and `promote()` always has a slug `clean_booster()` will accept.

    This is the ONE resolver; `apply.game_label` delegates to it, because two
    copies of it would drift the moment the catalogue is reordered.
    """
    games = getattr(D, "GAMES", []) or []
    if not games:
        return "Unknown", ""
    i = _int(index, 0)
    if not 0 <= i < len(games):
        i = 0
    g = games[i]
    return str(g.get("name", "Unknown")), str(g.get("slug", ""))


# ══════════════════════════════════════════════════════════════════════════
#  store — the carts.py HASH shape against a separate key
# ══════════════════════════════════════════════════════════════════════════
def _up():
    return analytics.upstash_config()[0]


def _read_file():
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
                if r.get("id"):
                    out[r["id"]] = r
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
    """Insert or replace one application. Never raises — a lost write must not
    turn into a 500 on the page the applicant is standing on."""
    rid = row.get("id")
    if not rid:
        return False
    row["updated"] = _int(time.time())
    blob = json.dumps(row, separators=(",", ":"))
    if _up():
        try:
            analytics._upstash([["HSET", LIST_KEY, rid, blob]])
            return True
        except analytics.StoreError:
            return False
    rows = _read_file()
    rows[rid] = row
    return _write_file(rows)


def get(rid):
    rid = _s(rid, 40)
    if not rid:
        return None
    if _up():
        try:
            res = analytics._upstash([["HGET", LIST_KEY, rid]])
        except analytics.StoreError:
            return None
        raw = res[0] if res else None
        if not raw:
            return None
        try:
            return json.loads(raw)
        except (ValueError, TypeError):
            return None
    return _read_file().get(rid)


def read(limit=MAX_APPS):
    """Every application, newest first."""
    if _up():
        try:
            res = analytics._upstash([["HGETALL", LIST_KEY]])
        except analytics.StoreError:
            return []
        flat = res[0] if res else []
        items = flat.values() if isinstance(flat, dict) else (flat or [])[1::2]
        rows = []
        for raw in items:
            try:
                rows.append(json.loads(raw))
            except (ValueError, TypeError):
                continue
    else:
        rows = list(_read_file().values())
    rows.sort(key=lambda r: -_int(r.get("at")))
    return rows[:limit]


def mark(rid, **fields):
    """Patch one application in place. Returns the updated row or None."""
    row = get(rid)
    if not row:
        return None
    row.update(fields)
    put(row)
    return row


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


# ══════════════════════════════════════════════════════════════════════════
#  writing one — called by apply.process_application
# ══════════════════════════════════════════════════════════════════════════
def row_from(app, ctx=None, mailed=False):
    """A cleaned application (apply.clean_application) into a stored row."""
    ctx = ctx or {}
    name, slug = game_ref(app.get("game_index"))
    # The caller resolved the display name already; keep its answer and take
    # only the slug from here, so the mail and the row name one game.
    if app.get("game"):
        name = _s(app["game"])
        slug = (_BY_NAME.get(name) or {}).get("slug", slug)
    return {
        "id": new_id(),
        "at": _int(time.time()),
        "status": "new",
        "handle": _s(app.get("handle"), 40),
        "game": name,
        "slug": slug,
        "rank": _s(app.get("rank"), 80),
        "contact": _s(app.get("contact"), 160),
        "op": _s(app.get("op"), MAX_OP),
        "co": _s(ctx.get("co"), 40),
        "cosrc": _s(ctx.get("cosrc"), 16),
        "mailed": 1 if mailed else 0,
    }


def set_status(rid, status):
    """Move one application. Returns the row, or None for an unknown id or an
    status this store does not define."""
    if status not in STATUSES:
        return None
    if status == "hired":
        # Hiring happens through promote(), which is the only path that puts a
        # row on the board. Setting the label on its own would publish a funnel
        # figure with nobody behind it — the exact gap this module closes.
        return None
    return mark(rid, status=status, decided_at=_int(time.time()))


def promote(rid, wr_n, region="", orders=None):
    """Put an applicant on the roster and mark the application hired.

    Returns `(True, row)` or `(False, reason)`. The win rate is the operator's
    and is required: an application carries a claimed rank, never a verified win
    rate, and `clean_booster()` refuses anything under `D.WR_FLOOR` — which is
    the floor the boosters page states in its own hero.
    """
    row = get(rid)
    if not row:
        return False, "unknown"
    if row.get("status") == "hired":
        return False, "already_hired"
    if not row.get("slug"):
        return False, "no_game"
    wr = _int(wr_n, -1)
    if wr < D.WR_FLOOR or wr > 100:
        return False, "win_rate"

    booster = {
        "handle": row.get("handle", ""),
        "slug": row["slug"],
        "wr_n": wr,
        "peak": row.get("rank", ""),
        "region": _s(region, 80),
        "queue": "free",
    }
    if orders is not None:
        booster["orders"] = _int(orders, 0)
    if not boosters.clean_booster(booster):
        return False, "rejected_by_roster"
    added = boosters.append([booster])
    if not added:
        # append() dedupes on handle, so this is almost always "that handle is
        # already on the board" rather than a store failure. Either way the
        # application must not be marked hired against a row that is not there.
        return False, "not_added"
    return True, mark(rid, status="hired", decided_at=_int(time.time()),
                      wr_n=wr, region=_s(region, 80))


# ══════════════════════════════════════════════════════════════════════════
#  reporting
# ══════════════════════════════════════════════════════════════════════════
def funnel(rows=None):
    """The three figures `D.VETTING` publishes, counted rather than claimed.

    `trials` counts everyone who reached the shortlist INCLUDING those since
    hired — a funnel step is how many got that far, not how many are sitting
    there now, and reading it as the latter makes the middle number fall every
    time somebody is hired.
    """
    rows = read() if rows is None else rows
    hired = sum(1 for r in rows if r.get("status") == "hired")
    return {
        "applications": len(rows),
        "trials": sum(1 for r in rows if r.get("status") in ("shortlisted", "hired")),
        "hired": hired,
    }


def summary(limit=400):
    """The `/ops` Applications tab payload. Read-only apart from the explicit
    `apps_status` / `apps_promote` actions beside it."""
    rows = read()
    by_status = {s: 0 for s in STATUSES}
    by_game = {}
    unmailed = 0
    for r in rows:
        st = r.get("status", "new")
        by_status[st] = by_status.get(st, 0) + 1
        g = r.get("game") or "Unknown"
        by_game[g] = by_game.get(g, 0) + 1
        if not r.get("mailed"):
            unmailed += 1
    return {
        "total": len(rows),
        "open": sum(by_status.get(s, 0) for s in OPEN_STATUSES),
        "status": by_status,
        "games": sorted(by_game.items(), key=lambda kv: (-kv[1], kv[0])),
        # Applications the notification mail never carried. Non-zero means the
        # inbox is NOT the full picture and this tab is the only record.
        "unmailed": unmailed,
        "funnel": funnel(rows),
        # The console's Hire field needs the floor the roster enforces, or it
        # offers a number clean_booster() is going to refuse.
        "wr_floor": D.WR_FLOOR,
        # What the boosters page currently PUBLISHES, beside what this store
        # actually counted. The two are meant to converge: VETTING's figures
        # are invented placeholders and the whole point of counting is to
        # replace them, so showing them apart is how anyone notices.
        "published": [fig for fig, _label in (D.VETTING.get("steps") or [])][:3],
        "rows": rows[:limit],
        "limit": limit,
    }
