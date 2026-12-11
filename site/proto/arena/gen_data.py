# -*- coding: utf-8 -*-
"""Read-only: dumps the REAL catalogue, ladders and price matrices for the arena.

The handoff (`design_handoff_arena_shop`) ships its own pricing formula and
flags it as placeholder — "Climb: sum over divisions from x (1 + tierIndex x
0.55)...", "Duo x1.4, Priority x1.2, Stream x1.1" — and says outright to wire
it to the real thing. This is that wiring, and it is done by PRECOMPUTING the
engine's own answers rather than by porting the formula into JS a third time:
`pricing.py` is authoritative, `app.js` already mirrors it for the live shop,
and a third mirror is a third thing to keep in step. Every figure the arena
renders comes out of this file, so the prototype cannot quote a price the
checkout would refuse.

Six games, the handoff's own six, which are all `D.ORIGINAL_SLUGS` — the ones
with the hand-set price tables, the roster and the ad spend.

Touches nothing in the live site. Re-run after any re-price:
    python3 -I site/proto/arena/gen_data.py
"""
import colorsys
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", ".."))

import data as D          # noqa: E402
import pricing as P       # noqa: E402
import build as B         # noqa: E402  (for the product gates and the floors)

# The six booths, as the catalogue's slugs. The handoff's own six carried
# Dota 2 in the last slot; the owner swapped it for Rocket League
# (2026-12-11). Still six of `D.ORIGINAL_SLUGS`.
SLUGS = ["league-of-legends", "valorant", "marvel-rivals",
         "teamfight-tactics", "overwatch-2", "rocket-league"]
BY = {g["slug"]: g for g in D.GAMES}

# The two paid add-ons a given queue offers: `priority` always, plus one of the
# mode-conditional pair. Everything else in D.ADDONS is an inclusion or the
# free-but-optional screen share, none of which moves money.
MODE_ADDON = {"Solo": "soloq", "Duo queue": "schedule"}

MODES = ("Solo", "Duo queue")


def hex_for(hue, sat=0.82, lit=0.60):
    """A booth's neon colour, from the game's OWN `hue` in data.py.

    ⚠ The handoff ships a per-title colour table (LoL #3fd8ff, Valorant
    #ff4d6d...). This build deliberately does not: the catalogue card's art
    wash and hover edge are already `hsl(var(--h) ...)` off this one number, so
    a second table drifts from the key art the moment a game is re-tinted —
    which is the note on `.gc-card`'s accent. One number, read not typed.
    """
    r, g, b = colorsys.hls_to_rgb((hue % 360) / 360.0, lit, sat)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


class Etas(object):
    """Per-game dedupe table for the ETA strings, so a 45-rung ladder ships
    "12-16 days" once instead of 900 times."""

    def __init__(self):
        self.list = []
        self.idx = {}

    def __call__(self, s):
        if s not in self.idx:
            self.idx[s] = len(self.list)
            self.list.append(s)
        return self.idx[s]


def cell(q, etas, mode, extra):
    """One priced order, compressed.

      [base, discount, days, etaIdx, aPriority, aModeAddon, addonBase]

    The client adds the add-on deltas it needs:
        subtotal = base + sum(deltas)
        total    = base + sum(deltas) - discount

    Both properties are the engine's, not an assumption: the sitewide sale is
    taken off the BOOST alone (`pricing.quote()`'s comment says so, and it is
    why the strikethrough is never a grossed-up reference price), and each
    add-on is its own `round(addon_base * pct)` so the money is additive.
    `verify()` at the foot of this file walks random orders through
    `P.quote()` and fails the build if either stops being true.
    """
    if q.get("invalid"):
        return None
    out = [q["base"], q["discount"], q["days"], etas(q["eta"])]
    for aid in ("priority", MODE_ADDON[mode]):
        qa = P.quote(dict(extra, mode=mode, addons=[aid]))
        out.append(qa["addons"])
    # The UNROUNDED boost every add-on is a percentage of. Only the struck
    # reference price beside the free screen share reads it (`addon_list_price()`
    # on the live site), and taking it off the rounded figure instead is a
    # dollar out on most orders.
    out.append(round(q.get("addon_base", q["base"]), 2))
    return out


def one(slug):
    g = BY[slug]
    ladder = list(g["ladder"])
    etas = Etas()

    tiers = []
    for t in list(g["tiers"]):
        ranks = g["divmap"].get(t, [t])
        idx = [ladder.index(r) for r in ranks if r in ladder]
        if not idx:
            continue
        tiers.append({
            "name": t,
            "color": D.tier_color(g, t),
            "rungs": idx,
            # the division label inside the tier ("IV", "1", "") — what the
            # second dropdown offers. Derived off the rung name, never typed:
            # nine ladders number their divisions five different ways.
            "labels": [ladder[i][len(t):].strip() or t for i in idx],
        })

    base = {"game": g["name"], "service": "division"}
    grid = {}
    for mode in MODES:
        rows = []
        for a in range(len(ladder)):
            row = []
            for b in range(len(ladder)):
                if b <= a:
                    row.append(None)
                    continue
                extra = dict(base, **{"from": ladder[a], "to": ladder[b]})
                row.append(cell(P.quote(dict(extra, mode=mode, addons=[])),
                                etas, mode, extra))
            rows.append(row)
        grid[mode] = rows

    units = {}
    for svc, key in (("wins", "wins"), ("placements", "placements")):
        if not (svc == "wins" and B.offers_wins(g)
                or svc == "placements" and B.offers_placements(g)):
            continue
        per_mode = {}
        for mode in MODES:
            rows = []
            for a in range(len(ladder)):
                row = []
                for n in range(1, P.UNIT_MAX + 1):
                    extra = {"game": g["name"], "service": svc,
                             "from": ladder[a], key: n}
                    row.append(cell(P.quote(dict(extra, mode=mode, addons=[])),
                                    etas, mode, extra))
                rows.append(row)
            per_mode[mode] = rows
        units[svc] = per_mode

    # Unranked placements — no MMR to read, so the rank picker comes off and
    # the price falls back to the ladder floor. Rank-independent, so one row.
    unranked = None
    if "placements" in units:
        unranked = {}
        for mode in MODES:
            row = []
            for n in range(1, P.UNIT_MAX + 1):
                extra = {"game": g["name"], "service": "placements",
                         "from": ladder[0], "placements": n, "unranked": True}
                row.append(cell(P.quote(dict(extra, mode=mode, addons=[])),
                                etas, mode, extra))
            unranked[mode] = row

    roster = [b for b in D.BOOSTERS if b.get("slug") == slug]
    free = [b for b in roster if b.get("queue") == "free"]

    # That ladder's own reviews. ⚠ A game page may not borrow another ladder's
    # proof — the rule `gp_who()` enforces — so a game with none ships none and
    # its panel drops the block rather than showing somebody else's.
    short = g["short"]
    # `REVIEWS[].game` is a display string — "LoL \u00b7 EUW", "Overwatch 2 \u00b7 NA" —
    # and the left half is the game's SHORT on some rows and its NAME on
    # others, so match against both rather than picking one and silently
    # finding nothing (which is how four of the six booths shipped with an
    # empty proof block the first time this ran).
    keys = {k.lower() for k in (short, g["name"], g.get("tab") or "") if k}
    revs = [{"stars": r["stars"], "by": r["by"], "initials": r["initials"],
             "text": r["text"], "rank": r["rank"], "where": r["game"],
             "days": r["days"]}
            for r in D.REVIEWS
            if str(r.get("game", "")).split("\u00b7")[0].strip().lower() in keys]

    floors = {s: B.service_floor(g, s)
              for s in ("division", "wins", "placements", "coaching")
              if s != "coaching" or B.offers_coaching(g)}

    return {
        "slug": slug, "name": g["name"], "short": short,
        "hue": g["hue"], "color": hex_for(g["hue"]),
        "blurb": g.get("blurb", ""), "note": g.get("note", ""),
        "sub": D.GAME_SUBS.get(slug, ""),
        "services": B.services_of(g),
        "regions": list(g["regions"]),
        "picks": D.picks_label(g["name"]),
        "ladder": ladder, "tiers": tiers,
        "grid": grid, "units": units, "unranked": unranked,
        "etas": etas.list,
        "floors": floors, "floor": floors["division"],
        "offers": {"wins": bool(B.offers_wins(g)),
                   "placements": bool(B.offers_placements(g)),
                   "coaching": bool(B.offers_coaching(g)),
                   "duo": bool(B.offers_duo(g))},
        "roster": {"free": len(free), "all": len(roster)},
        "boosters": [{"handle": b["handle"], "peak": b["peak"],
                      "wr": b["wr"], "orders": b["orders"],
                      "rating": b["rating"], "region": b.get("region", ""),
                      "free": b.get("queue") == "free",
                      "hue": b.get("hue", 20)} for b in roster[:8]],
        "reviews": revs[:6],
    }


# ── coaching: a booking, not a climb ─────────────────────────────────────
# The handoff draws an hours slider 1-10 at a flat "$18 x hours". The engine
# prices `coach.rate x pack.hours x (1 - pack.disc)`, so the control is a coach
# and a pack — which is also the only shape that can quote the pack discount
# the struck price reads.
etas_c = Etas()
coach_grid = []
for ci, c in enumerate(D.COACHES):
    row = []
    for pi, pk in enumerate(D.COACH_PACKS):
        q = P.quote({"game": BY[SLUGS[0]]["name"], "service": "coaching",
                     "coach": ci, "pack": pi})
        row.append([q["total"], q["subtotal"], q["discount"],
                    pk["hours"], etas_c(q["eta"])])
    coach_grid.append(row)

q0 = P.quote({"game": BY[SLUGS[0]]["name"], "service": "division",
              "from": BY[SLUGS[0]]["ladder"][0],
              "to": BY[SLUGS[0]]["ladder"][1], "mode": "Solo", "addons": []})

out = {
    # The site's own ember, not the handoff's #ff7a2a and not the scene
    # module's #d4ff3a default. The handoff's own gradient (#ffa53a -> #ff5a1f)
    # IS this gradient, so only the flat accent had to be reconciled.
    "accent": "#ff5a1f", "accentLit": "#ffa53a",
    "games": [one(s) for s in SLUGS],
    "addons": [{
        "id": a["id"], "name": a["label"], "note": a.get("note", ""),
        "pct": a["pct"], "wasPct": a.get("was_pct") or 0,
        "mode": a.get("mode") or "", "incl": bool(a.get("incl")),
    } for a in D.ADDONS],
    "coach": {
        "coaches": [{"name": c["name"], "handle": c["handle"],
                     "role": c["role"], "rank": c["rank"],
                     "rating": c["rating"], "rate": c["rate"]}
                    for c in D.COACHES],
        "packs": [{"hours": p["hours"], "disc": p["disc"]} for p in D.COACH_PACKS],
        "focus": list(D.COACH_FOCUS), "slots": list(D.COACH_SLOTS),
        "grid": coach_grid, "etas": etas_c.list,
    },
    "stats": {
        "rating": D.STATS["trustpilot"],
        "tpReviews": D.STATS["trustpilot_reviews"],
        "reviews": D.STATS["reviews"],
        "clients": D.STATS["clients"],
        "closed24": D.STATS["closed_24h"],
        "claim": D.STATS["median_claim"],
        "reply": D.STATS["reply"],
        "online": D.STATS["online"], "freeNow": D.STATS["free_now"],
        "discord": D.STATS["discord"],
    },
    "dist": {str(k): v for k, v in D.REVIEW_DIST.items()},
    "guarantees": [{"kicker": g[2], "title": g[3], "body": g[4], "proof": g[5]}
                   for g in D.GUARANTEES],
    "inline": [t for _ico, t in B.GUARANTEES_INLINE],
    # The delivered-boosts tab. ⚠ These four rows ARE D.LIVE_FEED and nothing
    # generates a fifth — the homepage feed has the same standing.
    "feed": [{"slug": f["slug"], "region": f["region"], "mins": f["mins"],
              "booster": f["booster"],
              "frm": list(f["frm"]), "to": list(f["to"]),
              "frmColor": D.tier_color(BY[f["slug"]], f["frm"][0]),
              "toColor": D.tier_color(BY[f["slug"]], f["to"][0])}
             # ⚠ Only this arena's six. D.LIVE_FEED carries a CS2 row, and a
             # row whose game is not on the ring resolved to the first booth
             # on the board — which labelled a Counter-Strike order "LoL",
             # the exact mistake `gp_who()` exists to stop.
             for f in D.LIVE_FEED if f["slug"] in SLUGS],
    "unitMax": P.UNIT_MAX,
    "duoMult": P.DUO_MULT,
    "promo": {"code": q0.get("promo_code", ""), "pct": q0.get("promo_pct", 0),
              "label": q0.get("promo_label", ""), "ends": q0.get("promo_ends", "")},
    "roster": {"free": sum(1 for b in D.BOOSTERS if b.get("queue") == "free"),
               "all": len(D.BOOSTERS)},
    "classic": "/games/",
}


def verify():
    """Walk real orders back through `P.quote()` and fail rather than ship a
    price the checkout would refuse.

    Checks the two properties the compressed cell depends on: that the sitewide
    discount does not move when an add-on is ticked, and that add-on money is
    additive. Both are true of the engine today; neither is guaranteed by it,
    so the generator is where that gets caught.
    """
    import random
    random.seed(7)
    bad = []
    for g in out["games"]:
        lad = g["ladder"]
        for _ in range(140):
            mode = random.choice(MODES)
            a = random.randrange(len(lad) - 1)
            b = random.randrange(a + 1, len(lad))
            c = g["grid"][mode][a][b]
            if not c:
                continue
            pick = random.choice([[], ["priority"], [MODE_ADDON[mode]],
                                  ["priority", MODE_ADDON[mode]],
                                  ["priority", "stream"]])
            q = P.quote({"game": g["name"], "service": "division",
                         "from": lad[a], "to": lad[b], "mode": mode,
                         "addons": pick})
            add = 0
            if "priority" in pick:
                add += c[4]
            if MODE_ADDON[mode] in pick:
                add += c[5]
            got = c[0] + add - c[1]
            if got != q["total"] or c[0] + add != q["subtotal"] or c[1] != q["discount"]:
                bad.append((g["slug"], lad[a], lad[b], mode, pick,
                            got, q["total"]))
    return bad


errs = verify()
if errs:
    for e in errs[:8]:
        print("MISMATCH %s %s -> %s %s %s: shop %s engine %s" % e)
    raise SystemExit("gen_data: %d priced orders disagree with pricing.quote()"
                     % len(errs))

path = os.path.join(HERE, "assets", "arena.json")
with open(path, "w") as f:
    json.dump(out, f, separators=(",", ":"))
print("wrote %s  (%d games, %.0f KB)  — %d orders re-checked against the engine"
      % (path, len(out["games"]), os.path.getsize(path) / 1024.0,
         140 * len(out["games"])))
for g in out["games"]:
    print("  %-20s %2d rungs %2d tiers  from $%-4d %2d boosters  %d reviews  %s"
          % (g["slug"], len(g["ladder"]), len(g["tiers"]), g["floor"],
             len(g["boosters"]), len(g["reviews"]),
             "".join(k[0] for k in ("wins", "placements", "coaching", "duo")
                     if g["offers"][k]).upper()))
