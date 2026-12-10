# -*- coding: utf-8 -*-
"""The chat log — every conversation between a visitor and an arena agent.

A **store sibling** of analytics / accounts / boosters / orders / carts /
mystery / guides / stock / maillog / applications: stdlib only, Upstash Redis
in production, an NDJSON file in dev, a **separate store** (`esb:chat*` /
`chats.ndjson`) that reuses only analytics' Upstash *transport*.

Why it exists: Nova and the six booth experts are real tool-using agents that
price orders, fill the cart and open checkout — and until this existed nothing
anybody said to them, or that they said back, was kept anywhere. A wrong quote,
an off-topic jailbreak, a player who asked three times and gave up: all of it
vanished with the tab.

⚠ IT IS WRITTEN BY THE SERVER, inside `arena_agent.process()`, not posted by
the browser. The proxy is the one place every turn passes through, so a
conversation cannot reach the model without being recorded, and what is stored
as the agent's reply is what the API actually returned — not the page's copy of
it. The browser contributes only a conversation id, the agent's id and the
greeting it drew locally (which never reaches the API and would otherwise be
missing from the top of every transcript).

What a transcript holds, per event:
  greeting   the opening line the page drew (client-supplied, display only)
  user       what the visitor typed
  assistant  the model's text
  tool       a tool the model called, with its input
  result     what that tool returned when the browser ran it
  error      a refused turn — rate limited, upstream failure

⚠ It holds free text a stranger typed, which can be anything — including a
password the agent was told never to accept. It is read only through the
password-gated `/ops` (`chats` / `chat` actions), fetched on demand and never
bundled into a dashboard refresh, it is retention-capped (`MAX_CHATS`, and a
TTL per conversation on Upstash), and it needs the same lawful basis,
privacy-policy line and deletion path as the other PII stores before launch —
plus a line in the arena itself saying chats are kept.

**`record()` never raises.** It runs inside the proxy, and a logging failure
must never become a dead chat for the player.

Shape on Upstash, chosen so a write needs no read:
  esb:chat:<id>    LIST of event JSON (RPUSH, LTRIM, EXPIRE)
  esb:chats:meta   HASH id → first-seen meta (HSETNX — set once, never edited)
  esb:chats:n      HASH id → event count (HINCRBY)
  esb:chats:idx    ZSET id scored by last activity — the ordering and the cap
"""
import hashlib
import json
import os
import re
import time

import analytics   # Upstash transport + store selection only — never its data

PREFIX = "esb:chat:"
META_KEY = "esb:chats:meta"
COUNT_KEY = "esb:chats:n"
IDX_KEY = "esb:chats:idx"

MAX_CHATS = int(os.environ.get("CHATS_MAX", "5000") or 5000)
TTL = int(os.environ.get("CHATS_TTL", str(90 * 86400)) or 90 * 86400)
MAX_EVENTS = 400           # per conversation; a real chat is a dozen
MAX_TEXT = 4000
MAX_INPUT = 1500           # a tool's input / result, serialised
RECENT_CAP = 400
FILE_MAX_BYTES = 8 * 1024 * 1024

ROLES = ("greeting", "user", "assistant", "tool", "result", "error")

_ID_RE = re.compile(r"^[A-Za-z0-9_-]{6,64}$")
_AGENT_RE = re.compile(r"^[a-z0-9:_-]{1,48}$")
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

# The two tools that mean the conversation moved money forward. The console
# reads them as the outcome of a chat, the way a funnel reads its steps.
SALE_TOOLS = ("add_to_cart", "open_checkout")


def log_path():
    return os.environ.get("CHATS_LOG", "").strip() or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "chats.ndjson")


def _s(v, n):
    return _CTRL_RE.sub("", str(v if v is not None else "")).strip()[:n]


def _int(v, default=0):
    try:
        return int(v)
    except (TypeError, ValueError):
        return default


def _up():
    return analytics.upstash_config()[0]


def clean_id(v):
    v = str(v or "").strip()
    return v if _ID_RE.match(v) else ""


def clean_agent(v):
    v = str(v or "").strip().lower()
    return v if _AGENT_RE.match(v) else "unknown"


def fallback_id(client_id, agent):
    """A conversation id for a caller that sent none (an older page). Groups
    that client's turns with that agent by day rather than dropping them."""
    day = time.strftime("%Y%m%d", time.gmtime())
    return "x" + hashlib.sha256(("%s|%s|%s" % (client_id, agent, day)).encode()).hexdigest()[:23]


def _blob(v):
    if isinstance(v, str):
        return _s(v, MAX_INPUT)
    try:
        return _s(json.dumps(v, ensure_ascii=False, separators=(",", ":")), MAX_INPUT)
    except (TypeError, ValueError):
        return ""


def event(role, text="", name="", data=None, ok=True, at=None):
    """One normalised event. Unknown roles are refused (None)."""
    if role not in ROLES:
        return None
    ev = {"at": _int(at or time.time()), "role": role}
    if text:
        ev["text"] = _s(text, MAX_TEXT)
    if name:
        ev["name"] = _s(name, 64)
    if data is not None:
        ev["data"] = _blob(data)
    if not ok:
        ev["ok"] = 0
    return ev


def events_from_turn(messages, reply=None, error=""):
    """What one proxied turn adds to the transcript.

    `messages` is the CLEANED list the proxy forwarded. Only its LAST message
    is new — everything before it was recorded on an earlier turn, because the
    page resends the recent history every time. That last message is either
    the visitor's text (a fresh turn) or the tool results the browser posted
    back (a hop inside one turn).
    """
    out = []
    last = messages[-1] if messages else None
    if last and last.get("role") == "user":
        c = last.get("content")
        if isinstance(c, str):
            out.append(event("user", c))
        elif isinstance(c, list):
            for b in c:
                if b.get("type") == "text":
                    out.append(event("user", b.get("text")))
                elif b.get("type") == "tool_result":
                    out.append(event("result", data=b.get("content"),
                                     name=b.get("tool_use_id"),
                                     ok=not b.get("is_error")))
    for b in (reply or []):
        if not isinstance(b, dict):
            continue
        if b.get("type") == "text" and (b.get("text") or "").strip():
            out.append(event("assistant", b.get("text")))
        elif b.get("type") == "tool_use":
            out.append(event("tool", name=b.get("name"), data=b.get("input") or {}))
    if error:
        out.append(event("error", text=error, ok=False))
    return [e for e in out if e]


def record(chat_id, agent, events, meta=None, now=None):
    """Append events to one conversation. **Never raises**; returns a bool."""
    try:
        cid = clean_id(chat_id)
        events = [e for e in (events or []) if isinstance(e, dict) and e.get("role") in ROLES]
        if not cid or not events:
            return False
        now = _int(now or time.time())
        m = dict(meta or {})
        head = {
            "id": cid, "agent": clean_agent(agent), "started": now,
            "name": _s(m.get("name"), 32), "vid": _s(m.get("vid"), 64),
            "sid": _s(m.get("sid"), 64), "country": _s(m.get("country"), 2).upper(),
            "page": _s(m.get("page"), 120),
        }
        blobs = [json.dumps(e, ensure_ascii=False, separators=(",", ":")) for e in events]
        if _up():
            key = PREFIX + cid
            analytics._upstash([
                ["RPUSH", key] + blobs,
                ["LTRIM", key, -MAX_EVENTS, -1],
                ["EXPIRE", key, TTL],
                ["HSETNX", META_KEY, cid, json.dumps(head, separators=(",", ":"))],
                ["HINCRBY", COUNT_KEY, cid, len(events)],
                ["ZADD", IDX_KEY, now, cid],
            ])
            _trim_upstash()
            return True
        with open(log_path(), "a") as f:
            for e in events:
                row = dict(e, chat=cid)
                f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
            # The head rides as its own line, first one wins on read.
            f.write(json.dumps(dict(head, role="_meta", at=now), ensure_ascii=False,
                               separators=(",", ":")) + "\n")
        _trim_file()
        return True
    except Exception:                                           # noqa: BLE001
        return False


def _trim_upstash():
    res = analytics._upstash([["ZCARD", IDX_KEY]])
    n = _int(res[0] if res else 0)
    if n <= MAX_CHATS:
        return
    old = analytics._upstash([["ZRANGE", IDX_KEY, 0, n - MAX_CHATS - 1]])[0] or []
    if not old:
        return
    cmds = [["ZREM", IDX_KEY] + old, ["HDEL", META_KEY] + old, ["HDEL", COUNT_KEY] + old]
    cmds += [["DEL", PREFIX + i] for i in old]
    analytics._upstash(cmds)


def _trim_file():
    """Dev store only: halve the file once it passes FILE_MAX_BYTES."""
    p = log_path()
    try:
        if os.path.getsize(p) <= FILE_MAX_BYTES:
            return
        with open(p) as f:
            lines = f.readlines()
        with open(p, "w") as f:
            f.writelines(lines[len(lines) // 2:])
    except OSError:
        pass


def _read_file():
    """{id: {"meta": {...}, "events": [...]}} from the dev file."""
    chats = {}
    try:
        with open(log_path()) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                cid = row.get("chat") or (row.get("id") if row.get("role") == "_meta" else "")
                if not cid:
                    continue
                c = chats.setdefault(cid, {"meta": None, "events": []})
                if row.get("role") == "_meta":
                    if c["meta"] is None:
                        row.pop("role", None)
                        c["meta"] = row
                else:
                    row.pop("chat", None)
                    c["events"].append(row)
    except OSError:
        return {}
    return chats


def _heads(limit):
    """[(meta, count, last)] newest first."""
    if _up():
        try:
            ids = analytics._upstash([["ZREVRANGE", IDX_KEY, 0, limit - 1, "WITHSCORES"]])[0] or []
        except analytics.StoreError:
            return []
        pairs = list(zip(ids[0::2], ids[1::2]))
        if not pairs:
            return []
        keys = [p[0] for p in pairs]
        try:
            res = analytics._upstash([["HMGET", META_KEY] + keys, ["HMGET", COUNT_KEY] + keys])
        except analytics.StoreError:
            return []
        out = []
        for (cid, score), raw, n in zip(pairs, res[0] or [], res[1] or []):
            try:
                meta = json.loads(raw) if raw else {"id": cid}
            except ValueError:
                meta = {"id": cid}
            out.append((meta, _int(n), _int(float(score))))
        return out
    out = []
    for cid, c in _read_file().items():
        ev = c["events"]
        if not ev:
            continue
        meta = c["meta"] or {"id": cid, "agent": "unknown", "started": ev[0].get("at")}
        out.append((meta, len(ev), max(_int(e.get("at")) for e in ev)))
    out.sort(key=lambda t: -t[2])
    return out[:limit]


def transcript(chat_id):
    """One conversation, oldest event first, or None."""
    cid = clean_id(chat_id)
    if not cid:
        return None
    if _up():
        try:
            res = analytics._upstash([["LRANGE", PREFIX + cid, 0, -1],
                                      ["HGET", META_KEY, cid]])
        except analytics.StoreError:
            return None
        events = []
        for raw in res[0] or []:
            try:
                events.append(json.loads(raw))
            except (ValueError, TypeError):
                continue
        try:
            meta = json.loads(res[1]) if res[1] else {"id": cid}
        except ValueError:
            meta = {"id": cid}
    else:
        c = _read_file().get(cid)
        if not c:
            return None
        events, meta = c["events"], c["meta"] or {"id": cid}
    if not events:
        return None
    return {"meta": meta, "events": events}


def _outcome(events):
    tools = {e.get("name") for e in events if e.get("role") == "tool"}
    if "open_checkout" in tools:
        return "checkout"
    if "add_to_cart" in tools:
        return "cart"
    # the cashier's priced chips: answered by the page, logged with name "page"
    if any(e.get("role") == "assistant" and e.get("name") == "page" for e in events):
        return "extra"
    if any(e.get("role") == "error" for e in events):
        return "error"
    return "talk"


def clear():
    if _up():
        try:
            ids = analytics._upstash([["ZRANGE", IDX_KEY, 0, -1]])[0] or []
            cmds = [["DEL", PREFIX + i] for i in ids]
            cmds += [["DEL", META_KEY], ["DEL", COUNT_KEY], ["DEL", IDX_KEY]]
            analytics._upstash(cmds)
            return True
        except analytics.StoreError:
            return False
    try:
        open(log_path(), "w").close()
        return True
    except OSError:
        return False


def store_name():
    return "upstash" if _up() else "file"


def summary(days=30, now=None, agent="", limit=RECENT_CAP):
    """The /ops Chats tab: one row per conversation, newest first.

    The preview and the outcome need the events, so each listed chat's
    transcript is read — bounded by `limit`, and fetched on demand only."""
    days = max(1, min(_int(days, 30), 365))
    now = _int(now or time.time())
    cutoff = now - days * 86400
    heads = [h for h in _heads(MAX_CHATS) if h[2] >= cutoff]
    by_agent = {}
    for meta, n, last in heads:
        a = meta.get("agent") or "unknown"
        by_agent.setdefault(a, {"agent": a, "name": meta.get("name") or "", "count": 0})
        by_agent[a]["count"] += 1
    if agent:
        heads = [h for h in heads if (h[0].get("agent") or "") == agent]

    rows, outcomes, user_msgs = [], {"checkout": 0, "cart": 0, "extra": 0, "error": 0, "talk": 0}, 0
    file_chats = None if _up() else _read_file()
    for meta, n, last in heads[:limit]:
        cid = meta.get("id")
        if file_chats is not None:
            events = (file_chats.get(cid) or {}).get("events") or []
        else:
            t = transcript(cid)
            events = t["events"] if t else []
        users = [e for e in events if e.get("role") == "user"]
        user_msgs += len(users)
        oc = _outcome(events)
        outcomes[oc] += 1
        rows.append({
            "id": cid, "agent": meta.get("agent") or "unknown", "name": meta.get("name") or "",
            "started": _int(meta.get("started")) or (events[0].get("at") if events else last),
            "last": last, "events": n, "user_msgs": len(users),
            "first": (users[0].get("text") if users else "")[:160],
            "outcome": oc, "country": meta.get("country") or "",
            "vid": meta.get("vid") or "", "sid": meta.get("sid") or "",
        })
    return {
        "total": len(heads), "days": days, "shown": len(rows),
        "user_msgs": user_msgs, "outcomes": outcomes,
        "agents": sorted(by_agent.values(), key=lambda x: -x["count"]),
        "recent": rows, "store": store_name(), "cap": MAX_CHATS,
        "ttl_days": TTL // 86400,
    }
