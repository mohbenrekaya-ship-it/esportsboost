# -*- coding: utf-8 -*-
"""Read-only: dumps the REAL ladders + price matrices for the 3D shop.

Four games, one per corner of the shop, in the order D.POPULAR_SLUGS ranks
them — that tuple is the business's own editorial ranking, so the shop's
corners are not a fresh opinion about what matters.

Touches nothing in the live site. Re-run after any re-price:
    python3 -I site/proto/shop3d/gen_data.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))

import data as D          # noqa: E402
import pricing as P       # noqa: E402

SLUGS = list(D.POPULAR_SLUGS[:4])
BY = {g["slug"]: g for g in D.GAMES}


def one(slug):
    g = BY[slug]
    ladder = list(g["ladder"])
    tiers = []
    for t in list(g["tiers"]):
        ranks = g["divmap"].get(t, [t])
        idx = [ladder.index(r) for r in ranks if r in ladder]
        if idx:
            tiers.append({"name": t, "color": D.tier_color(g, t), "rungs": idx})

    # the options this queue offers, and what each costs ON this order. Taken
    # as the engine's own delta rather than re-derived: an add-on is a
    # percentage of the UNROUNDED boost, so mirroring it off the rounded
    # figure is a dollar out, which is a refused checkout on a valid order.
    PAID = [a["id"] for a in D.ADDONS if a["pct"] and not a.get("incl")]

    grid = {}
    for mode in ("Solo", "Duo queue"):
        rows = []
        for a in range(len(ladder)):
            row = []
            for b in range(len(ladder)):
                if b <= a:
                    row.append(None)
                    continue
                q = P.quote({"game": g["name"], "service": "division",
                             "from": ladder[a], "to": ladder[b],
                             "mode": mode, "addons": []})
                if q.get("invalid"):
                    row.append(None)
                    continue
                ac = {}
                for aid in PAID:
                    if not D.addon_applies(D.ADDON_BY_ID[aid] if hasattr(D, "ADDON_BY_ID")
                                           else P.ADDON[aid], mode):
                        continue
                    qa = P.quote({"game": g["name"], "service": "division",
                                  "from": ladder[a], "to": ladder[b],
                                  "mode": mode, "addons": [aid]})
                    ac[aid] = qa["addons"]
                row.append({
                    "t": q["total"], "s": q["subtotal"], "d": q["discount"],
                    "b": q["base"], "ac": ac,
                    "days": q["days"], "eta": q["eta"]})
            rows.append(row)
        grid[mode] = rows

    # the cheapest single rung on this ladder — the "from $N" on its sign,
    # quoted by the engine exactly as ladder_strip() does it
    floor = min(r["t"] for row in grid["Solo"] for r in row if r)

    roster = [b for b in D.BOOSTERS if b.get("slug") == slug]
    free = [b for b in roster if b.get("queue") == "free"]
    boosters = [{
        "handle": b["handle"], "peak": b["peak"], "tier": b.get("tier", ""),
        "wr": b["wr"], "orders": b["orders"], "rating": b["rating"],
        "region": b.get("region", ""), "hue": b.get("hue", 20),
    } for b in (free or roster)]

    # the division labels inside each tier, so the picker can be two plain
    # dropdowns instead of a gesture nobody discovers
    for t in tiers:
        t["labels"] = [ladder[i][len(t["name"]):].strip() or t["name"] for i in t["rungs"]]

    return {
        "slug": slug, "name": g["name"], "short": g["short"],
        "regions": list(g["regions"]), "services": g.get("services", ""),
        "note": g.get("note", ""),
        "hue": g["hue"], "blurb": g.get("blurb", ""),
        "ladder": ladder, "tiers": tiers, "grid": grid, "floor": floor,
        "boosters": boosters,
        "roster": {"free": len(free), "all": len(roster)},
        # a flat rating ladder (CS2 Premier) has one tier per rung, so its
        # sign cannot print them all — the renderer thins them out
        "flat": len(tiers) > 12,
    }


q0 = P.quote({"game": BY[SLUGS[0]]["name"], "service": "division",
              "from": BY[SLUGS[0]]["ladder"][0], "to": BY[SLUGS[0]]["ladder"][1],
              "mode": "Solo", "addons": []})

# the items a customer can pick up at the counter. `champ` and `offline` are
# included in every order and are never drawn as a choice — they are stated.
ADDONS = [{
    "id": a["id"], "name": a["label"], "note": a.get("note", ""),
    "pct": a["pct"], "was_pct": a.get("was_pct") or 0,
    "mode": a.get("mode") or "", "incl": bool(a.get("incl")),
} for a in D.ADDONS]

out = {
    "games": [one(s) for s in SLUGS],
    "addons": ADDONS,
    # the shop's own signage: every figure read, never typed
    "stats": {
        "rating": D.STATS["trustpilot"], "reviews": D.STATS["trustpilot_reviews"],
        "clients": D.STATS["clients"], "closed24": D.STATS["closed_24h"],
        "claim": D.STATS["median_claim"], "reply": D.STATS["reply"],
    },
    "guarantees": [{"kicker": g[2], "title": g[3], "body": g[4]} for g in D.GUARANTEES],
    "duo_mult": P.DUO_MULT,
    "promo": {"code": q0.get("promo_code", ""), "pct": q0.get("promo_pct", 0)},
    "roster": {"free": sum(1 for b in D.BOOSTERS if b.get("queue") == "free"),
               "all": len(D.BOOSTERS)},
}

path = os.path.join(HERE, "assets", "shop.json")
with open(path, "w") as f:
    json.dump(out, f, separators=(",", ":"))
print("wrote %s  (%d games, %.0f KB)" % (
    path, len(out["games"]), os.path.getsize(path) / 1024.0))
for g in out["games"]:
    print("  %-20s %2d rungs  %2d tiers  from $%d  %d boosters" % (
        g["slug"], len(g["ladder"]), len(g["tiers"]), g["floor"], len(g["boosters"])))
