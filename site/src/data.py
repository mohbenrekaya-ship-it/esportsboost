# -*- coding: utf-8 -*-
"""Single source of truth for the site.

Everything the pages render comes from here; the build also serialises the
subset the browser needs into assets/js/data.js, so client and server can
never drift apart.

⚠ CONTENT WARNING (carried over from the design handoff, do not ship as-is):
the game list beyond League of Legends, every statistic, the booster handles
and the reviews are PLACEHOLDERS. Wire STATS to Trustpilot / the orders table
/ the Discord widget and BOOSTERS to the real roster before launch.

That now covers a whole page per booster: BOOSTERS carries the ratings,
on-time rates, dispute counts, climb breakdowns and testimonials the profile
pages render, VETTING carries the funnel figures the boosters hero argues
from, and build.py's booster_history() derives a completed-orders table from
the booster's own ladder. All of it is invented. A profile reads like a
personnel record, which is exactly why none of it can go live unverified.
"""

import os as _os

# The public origin every absolute URL in the build is written against:
# canonical tags, og:url, the JSON-LD @id/url fields, the sitemap and the
# `Sitemap:` line in robots.txt. It MUST be the real origin in any build that
# gets deployed — a production deploy carrying `http://localhost:4321` tells
# every crawler that all 100+ pages are duplicates of an unreachable host, and
# the sitemap submitted to Search Console is 110 dead URLs.
#
# Set SITE_URL in the build environment (Vercel → Project → Environment
# Variables). Vercel also exports VERCEL_PROJECT_PRODUCTION_URL, so a deploy
# that forgets SITE_URL still builds against the right host rather than
# silently shipping localhost. The literal is only the local-preview default.
def _site_url():
    for key in ("SITE_URL", "PUBLIC_BASE_URL"):
        val = (_os.environ.get(key) or "").strip().rstrip("/")
        if val:
            return val if "://" in val else "https://" + val
    host = (_os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or "").strip().rstrip("/")
    if host:
        return host if "://" in host else "https://" + host
    return "http://localhost:4321"


SITE = _site_url()
BRAND = "eSports Boost"
YEAR = 2026

# ── The legal entity behind the brand ─────────────────────────────────────
# One postal address, in one place: the terms name it, the privacy policy names
# it as the data controller, the three legal pages print it, the footer carries
# it and the homepage's Organization JSON-LD asserts it. Same rule build.py's
# SUPPORT_EMAIL follows for the mailbox — a second literal is how a site comes
# to give two addresses, and on a legal page that is the one that gets noticed.
# The mailbox itself is NOT repeated here; it stays build.py's FOOT_EMAIL.
#
# ⚠ `number` and `registry` are EMPTY, and every line that would quote them is
# omitted while they are — the same gate rating_ld() puts on TRUSTPILOT_URL. If
# eSports Boost is a registered limited company, UK law (Companies Act 2006 s.82
# and the E-Commerce Regulations 2002 reg.6) requires the registered name, the
# company number and the place of registration to appear on the site: fill both
# in and the lines appear with no other change. Do not type a plausible number.
# A fabricated registration on a terms page is worse than a missing one.
COMPANY = {
    "name": BRAND,          # trading name until a registered name is confirmed
    "number": "",           # e.g. "12345678"
    "registry": "",         # e.g. "England and Wales"
    "street": "71-75 Shelton Street",
    "locality": "Covent Garden",
    "city": "London",
    "postcode": "WC2H 9JL",
    "country": "United Kingdom",
    "country_code": "GB",
}


def company_lines():
    """The postal address as its display lines — one per line of an envelope."""
    c = COMPANY
    return [c["street"],
            "%s, %s %s" % (c["locality"], c["city"], c["postcode"]),
            c["country"]]


def company_address(sep=", "):
    """The same address on one line, for prose and for structured data."""
    return sep.join(company_lines())


def company_registration():
    """"Registered in X, company number N" — or "" while either is unset.

    Callers render nothing at all when this is empty, rather than a half
    sentence: see the ⚠ on COMPANY.
    """
    c = COMPANY
    if not (c["number"] and c["registry"]):
        return ""
    return "Registered in %s, company number %s" % (c["registry"], c["number"])


PER_DIVISION = 20.08  # per-win / per-placement base; belongs in server-side pricing config
PER_STEP = 5.41       # per single division rung on the ladder (see subdivide() below)


class Ladder(list):
    """A flat rank ladder that also remembers the tier/division structure it
    was built from, so the UI can offer a two-step (tier → division) picker
    while pricing still runs on the flat per-rung list."""
    tiers = ()
    labels = ()
    apex = ()
    divs = None     # tier → its own ordered rungs, when the tiers do not divide alike


def subdivide(tiers, labels, apex=()):
    """Expand base rank tiers into their real in-game divisions.

    `labels` run low→high within a tier (e.g. Iron IV → Iron I); any tier in
    `apex` is a single LP/points-based rank and stays whole. Pricing is
    per-rung, so more rungs = finer granularity — see PER_STEP.
    """
    out = Ladder()
    out.tiers, out.labels, out.apex = list(tiers), list(labels), tuple(apex)
    for t in tiers:
        if t in apex:
            out.append(t)
        else:
            out.extend("%s %s" % (t, lab) for lab in labels)
    return out


def tiered(pairs):
    """Expand a ladder whose tiers do NOT all divide the same way.

    `pairs` is [(tier, [division labels low→high]), …]; a tier whose labels are
    None or empty is one whole rung — an apex rank that moves on points, stars
    or a leaderboard slot rather than on divisions.

    `subdivide()` stays the shape for the common case, where one `labels` list
    describes every tier. This exists because most of the wider catalogue is not
    that shape: Mobile Legends runs 3 · 3 · 4 · 5 · 5 · 5 before four star
    ranks, Pokémon Unite 3 · 4 · 5 · 5 · 5 before a points rating, and PUBG
    keeps Master and Survivor whole above six divided tiers. Flattening those to
    a bare list would price correctly and throw the tier → division picker away;
    forcing one `labels` list on them would invent divisions the game does not
    have, which is the one thing a rank control may not do.
    """
    out = Ladder()
    out.tiers = [t for t, _ in pairs]
    out.apex = tuple(t for t, labs in pairs if not labs)
    out.divs = {}
    for t, labs in pairs:
        names = [t] if not labs else ["%s %s" % (t, lab) for lab in labs]
        out.divs[t] = names
        out.extend(names)
    return out


# Who actually enforces the terms of service for each ladder. The game page's
# safety band names them ("Riot flags accounts on patterns…", "against Riot's
# terms of service"), because a named publisher is what makes the argument
# concrete — the generic SAFETY copy still covers every other page.
PUBLISHERS = {
    "league-of-legends": "Riot", "valorant": "Riot", "teamfight-tactics": "Riot",
    "counter-strike-2": "Valve", "dota-2": "Valve",
    "marvel-rivals": "NetEase", "overwatch-2": "Blizzard",
    "apex-legends": "EA", "rocket-league": "Psyonix",
    "battlefield-redsec": "EA",
    "brawl-stars": "Supercell",
    "brawlhalla": "Ubisoft",
    "call-of-duty": "Activision",
    "cod-mobile": "Activision",
    "clash-royale": "Supercell",
    "dead-by-daylight": "Behaviour Interactive",
    "deadlock": "Valve",
    "destiny-2": "Bungie",
    "ea-sports-fc": "EA",
    "for-honor": "Ubisoft",
    "fortnite": "Epic Games",
    "halo-infinite": "Microsoft",
    "hearthstone": "Blizzard",
    "heroes-of-the-storm": "Blizzard",
    "legends-of-runeterra": "Riot",
    "magic-arena": "Wizards of the Coast",
    "marvel-snap": "Second Dinner",
    "mobile-legends": "Moonton",
    "paladins": "Hi-Rez",
    "pokemon-tcg-pocket": "The Pokémon Company",
    "pokemon-unite": "The Pokémon Company",
    "pubg-mobile": "Krafton",
    "pubg": "Krafton",
    "rainbow-six-siege": "Ubisoft",
    "rocket-league-sideswipe": "Psyonix",
    "splitgate-2": "1047 Games",
    "starcraft-2": "Blizzard",
    "street-fighter-6": "Capcom",
    "tekken-8": "Bandai Namco",
    "the-finals": "Embark Studios",
    "wild-rift": "Riot",
}


def publisher(g):
    return PUBLISHERS.get(g["slug"], "The publisher")


def rung_days(g, rank):
    """Minimum days to deliver the single rung that LANDS on `rank`, or 0.

    A game may set `rung_days` where one rung of its ladder is not one rung of
    work — League's Master → Grandmaster and Valorant's Immortal 3 → Radiant are
    whole tier spans worth weeks, and the shared `DAYS_PER_RUNG` rate quotes them
    at about a day. The ETA is a contractual promise (the guarantee page pays a
    15% credit past it), so those rungs carry their own floor.

    Resolved against the tier the rank belongs to, exactly like a `prices` row,
    so one entry covers every division of a tier if one ever gains divisions.
    ⚠ Mirrored in app.js as `rungDays` — change one, change the other.
    """
    table = g.get("rung_days")
    if not table:
        return 0
    for tier, ranks in g["divmap"].items():
        if rank in ranks:
            return table.get(tier, 0)
    return 0


def _attach_structure(g):
    """Derive `tiers` (the ladder's main ranks) and `divmap` (tier → its
    ordered sub-ranks) for every game, including flat ladders like CS2 where
    each entry is its own tier with no divisions."""
    ld = g["ladder"]
    tiers = list(getattr(ld, "tiers", None) or ld)
    labels = list(getattr(ld, "labels", ()))
    apex = set(getattr(ld, "apex", ()))
    g["tiers"] = tiers
    # A `tiered()` ladder already knows its own divisions per tier — read them
    # rather than re-deriving, which cannot be done from one `labels` list.
    g["divmap"] = getattr(ld, "divs", None) or {
        t: ([t] if (t in apex or not labels) else ["%s %s" % (t, lab) for lab in labels])
        for t in tiers
    }


GAMES = [
    dict(
        name="League of Legends", slug="league-of-legends", short="LoL", tab="League", factor=1.0, hue=262,
        picks="Champions & roles",
        # source: support.riotgames.com ranked-tiers-divisions-and-queues +
        #   wiki.leagueoflegends.com Rank_(League_of_Legends): TEN tiers, Iron→Diamond
        #   with four divisions each and Master / Grandmaster / Challenger as one
        #   consolidated LP leaderboard — 31 rungs from Iron IV to Challenger.
        # ⚠ The ladder stopped at MASTER until 2026-12-08, which cut the two ranks every
        #   competitor headlines ("boost to Challenger") off the product entirely.
        ladder=subdivide(["Iron", "Bronze", "Silver", "Gold", "Platinum", "Emerald",
                          "Diamond", "Master", "Grandmaster", "Challenger"],
                         ["IV", "III", "II", "I"],
                         apex=("Master", "Grandmaster", "Challenger")),
        # ⚠ GRANDMASTER AND CHALLENGER ARE WHOLE-TIER SPANS, NOT DIVISIONS, and they are
        #   priced off the market rather than off this table's own ramp (set 2026-12-08).
        #   Every other row here is one division of LP; these two are the entire climb
        #   from one apex cutoff to the next, which is weeks of play, and continuing the
        #   ramp would have charged a fifth of what the work costs anywhere.
        #
        #   What the market quotes for exactly these two orders: eloascend.com NA solo
        #   lists Master → Grandmaster at $667.99 (3–5 weeks) and Grandmaster →
        #   Challenger at $1,226.99 (4–8 weeks); an older EpicNPC listing quotes Master →
        #   Grandmaster at $570. Those are the top end of a market whose spread on one
        #   Diamond division is $34–$125 across sellers, and this table sits mid-market
        #   for a single rung (Master at $46.33 against eloboostpremium's $35 per 100-LP
        #   division and rankforge's €113 for Master's first 100 LP). So both figures are
        #   set at ~60% of the top-end quote, which is where the rest of the table sits.
        #
        #   ⚠ THESE ARE STILL A BUSINESS CALL, not an arithmetic one, and unlike the rest
        #   of the table they buy a cutoff rather than a rank: Challenger is the region's
        #   top ~200 and it moves daily, so `note` says those orders are re-quoted before
        #   payment and the advertised figure is the floor, never the contract.
        prices={"Iron": 4.63, "Bronze": 6.18, "Silver": 6.95, "Gold": 9.27,
                "Platinum": 14.67, "Emerald": 23.17, "Diamond": 37.07, "Master": 46.33,
                "Grandmaster": 399.00, "Challenger": 749.00},
        # ⚠ The two apex rungs need a DAY floor as much as a price, and for the same
        # reason: they are tier spans, not divisions. `DAYS_PER_RUNG` quotes one rung at
        # about a day, which on a $637 Grandmaster → Challenger order is a promise the
        # guarantee page pays a 15% credit against — on every single one of them. The
        # sellers quoting these orders quote 3–5 weeks for Master → Grandmaster and 4–8
        # weeks for Grandmaster → Challenger, so these sit at the TOP of each band
        # rather than the middle: an ETA is a contract, and the cost of quoting it long
        # is a lost sale where the cost of quoting it short is a refund plus the work.
        rung_days={"Grandmaster": 28, "Challenger": 42},
        # Per-tier price of one net win (flat within a tier), keyed on the rank
        # the player is currently at. Present → the wins service prices off this
        # table instead of the shared per/climb formula, the same way `prices`
        # overrides the division formula. Mirrored in app.js as winPrices.
        # ⚠ A missing tier here prices that rank's win at ZERO, so every tier on the
        # ladder must appear. Grandmaster and Challenger are NOT the whole-tier spans the
        # division table carries — a net win is a net win at any rank — so they are set
        # from the one market source that prices all three apex ranks per win on the same
        # sheet: Master $15, Grandmaster $20, Challenger $25, i.e. 1 : 1.33 : 1.67. That
        # ratio is applied to this table's own Master figure rather than the seller's, so
        # the shape is the market's and the price level stays ours.
        win_prices={"Iron": 2.32, "Bronze": 2.32, "Silver": 3.09, "Gold": 3.86,
                    "Platinum": 6.18, "Emerald": 10.04, "Diamond": 15.44, "Master": 30.89,
                    "Grandmaster": 41.08, "Challenger": 51.59},
        # Per-tier price of one placement game, same shape as win_prices. Unranked
        # has no rank to read, so it prices at the ladder floor (Iron → 3).
        placement_prices={"Iron": 2.32, "Bronze": 2.32, "Silver": 3.09, "Gold": 3.86,
                          "Platinum": 6.18, "Emerald": 10.04, "Diamond": 15.44, "Master": 30.89,
                          "Grandmaster": 41.08, "Challenger": 51.59},
        services="Elo boost · placements · net wins · duo · coaching",
        regions=["North America", "Europe West", "EU Nordic & East", "Oceania"],
        blurb="Solo/duo and flex, across NA and EU. Your booster plays your account inside your "
              "normal hours with a regional VPN, or queues beside you in duo and never "
              "touches the login at all.",
        meta="LoL elo boost from Iron to Challenger. Live price before you sign in, "
             "verified boosters, pro-rated refunds. Solo or duo, every region.",
        note="Every division from Iron IV to Diamond I is on the ladder. Master, "
             "Grandmaster and Challenger share one LP leaderboard rather than "
             "divisions, and their cutoffs move daily — those orders are re-quoted "
             "before you pay.",
    ),
    dict(
        name="Valorant", slug="valorant", short="VAL", factor=1.15, hue=352,
        picks="Agents & roles",
        # Valorant ranks up on RR (Rank Rating), not LP, and its ladder queue is
        # "Competitive". The dashboard mock and the game page read these so the
        # Valorant order never says "LP" or "Ranked solo". LoL and the rest
        # default to LP / Ranked solo.
        rank_unit="RR", queue_name="Competitive",
        # source: pcgamer.com all-valorant-ranks-list + dotesports + esports.gg, all
        #   current: NINE named ranks, Iron→Immortal with THREE divisions each and
        #   Radiant alone on top — 25 rungs from Iron 1 to Radiant.
        # ⚠ Immortal was carried as a single apex rung and Radiant was absent until
        #   2026-12-08. Immortal 1 → Immortal 3 is real, orderable work, and Radiant is
        #   the rank the whole Valorant boosting market advertises.
        ladder=subdivide(["Iron", "Bronze", "Silver", "Gold", "Platinum", "Diamond",
                          "Ascendant", "Immortal", "Radiant"],
                         ["1", "2", "3"], apex=("Radiant",)),
        # ⚠ RADIANT IS A WHOLE-TIER SPAN, NOT A DIVISION — the climb from the Immortal 3
        #   floor to the region's Radiant cutoff, priced off the market rather than off
        #   this table's ramp (set 2026-12-08). The quotes for exactly that order run
        #   $280 (an old EpicNPC listing) · ~$355 (a European seller's per-RR sheet,
        #   200 RR → the 500 RR Radiant line) · $639.95 (ogedge, from Immortal 3) ·
        #   $790 (a flat-rate seller) · $1,100 (a marketplace listing), so the band is
        #   roughly $350–790 once the outliers are dropped.
        #
        #   The Immortal rows anchor it: a seller's per-RR sheet puts Immortal 3 at
        #   $0.66/RR, so one 100-RR Immortal division is ~$66 against this table's
        #   $77.22 — i.e. this shop is already a shade above market on the rung below.
        #   $499 therefore sits in the lower-middle of that band rather than at its top.
        #
        #   ⚠ A BUSINESS CALL, not arithmetic, and it buys a cutoff rather than a rank:
        #   Radiant is the top ~500 per region and moves daily, so `note` says the order
        #   is re-quoted before payment and this figure is the floor, never the contract.
        prices={"Iron": 3.09, "Bronze": 3.09, "Silver": 3.86, "Gold": 5.41,
                "Platinum": 6.95, "Diamond": 13.9, "Ascendant": 27.03, "Immortal": 77.22,
                "Radiant": 499.00},
        # ⚠ Same reasoning as League's: Radiant is a tier span, so the per-rung day rate
        # would quote a $424 order at about a day. The one seller publishing a delivery
        # time for Immortal 3 → Radiant quotes 10 days; this is set at 21 because that
        # seller is pricing a short RR push and the cutoff moves daily.
        rung_days={"Radiant": 21},
        # Per-tier price of one net win (flat within a tier), same shape as LoL's.
        # ⚠ Every tier on the ladder must appear here — a missing row prices that rank's
        # win at zero. Radiant is NOT the whole-tier span the division table carries: a
        # net win is a net win, and the one seller pricing both ranks per win on the same
        # sheet charges $11 at Immortal 3 and $22 at Radiant — a clean doubling, applied
        # to this table's own Immortal figure so the shape is the market's and the price
        # level stays ours.
        win_prices={"Iron": 2.32, "Bronze": 2.32, "Silver": 3.09, "Gold": 3.86,
                    "Platinum": 4.63, "Diamond": 7.73, "Ascendant": 11.59, "Immortal": 16.99,
                    "Radiant": 33.98},
        # Placements share the win table; unranked prices at the floor (Iron → 3).
        placement_prices={"Iron": 2.32, "Bronze": 2.32, "Silver": 3.09, "Gold": 3.86,
                          "Platinum": 4.63, "Diamond": 7.73, "Ascendant": 11.59, "Immortal": 16.99,
                          "Radiant": 33.98},
        services="Rank boost · placements · unrated wins · duo · coaching",
        regions=["North America", "Europe", "Asia", "Latin America"],
        # Same shape as League's: what is covered, then what actually happens to
        # the account — piloted play bounded by your hours and a regional VPN,
        # or duo, where the login is never handed over. The queue names and the
        # four regions are this game's own (`services` and `regions` above), not
        # League's copied across.
        blurb="Competitive and unrated, across NA and EU. Your booster plays "
              "your account inside your normal hours with a regional VPN, or queues beside "
              "you in duo and never touches the login at all.",
        meta="Valorant rank boost, Iron to Radiant. Transparent live pricing, duo or "
             "solo, agent pool on request.",
        note="Immortal carries its own three divisions; Radiant is the regional top "
             "500 and moves daily, so those runs are quoted per order. Act rank and "
             "episode resets shift the price; the quote is locked at checkout either "
             "way.",
    ),
    # ⚠ Premier is a CONTINUOUS CS Rating — Valve publishes no rung list at all. What
    # it draws is SEVEN colour bands, each exactly 5,000 wide: 0–4,999 grey,
    # 5,000–9,999 light blue, 10,000–14,999 blue, 15,000–19,999 purple,
    # 20,000–24,999 pink, 25,000–29,999 red, 30,000+ gold. (carrylord.com
    # premier-rating-colors-explained · counterstrikehub.com premier-rating-explained ·
    # tradeit.gg/blog/cs2-ranks, all current and agreeing. The rating appears after 10
    # wins and has no published cap.)
    #
    # The ladder this replaced was `5k, 10k, 13k, 15k, 17k, 19k, 21k, 25k, 30k`, and it
    # was wrong in both directions: it STARTED AT 5,000, above where a placed account
    # actually lands, so the median Premier player (~8,900) could not name their own
    # rating as a starting point; and four of its nine rungs — 13k, 17k, 19k, 21k — are
    # not a boundary of anything in the game.
    #
    # A rung is 1,000 points rather than a 5,000-point colour band, and that is the
    # market's unit, not a simplification: every Premier boost sold anywhere is priced
    # on the distance covered in thousands of rating. Pricing on the bands would make
    # the shortest orderable CS2 order a 5,000-point climb, which is most of a season.
    dict(
        name="Counter-Strike 2", slug="counter-strike-2", short="CS2", tab="CS2", factor=1.45, hue=32,
        picks="Roles & maps",
        # 1,000 → 30,000 in 1,000-point steps. 30,000 is the top band's floor and the
        # ceiling we advertise; the rating itself is uncapped, and anything past it is
        # quoted per order like every other open-ended apex on the site.
        ladder=["%dk" % n for n in range(1, 31)],
        services="Premier rating · Faceit levels · Wingman · wins",
        regions=["North America", "Europe", "South America", "Asia", "Oceania"],
        blurb="Premier CS Rating and Faceit levels, run by FPL-adjacent players. Anti-cheat "
              "safe patterns, no smurf stacking, no rating farm scripts.",
        meta="CS2 Premier rating and Faceit level boosting. Live price, verified players, "
             "refunds pro-rated to the rating actually gained.",
        note="Ratings are shown in thousands of CS Rating points, and one rung is 1,000 "
             "of them. Premier has no published ceiling — anything past 30k is quoted "
             "per order.",
    ),
    dict(
        name="Teamfight Tactics", slug="teamfight-tactics", short="TFT", tab="TFT", factor=0.8, hue=198,
        picks="Comps & augments",
        # source: support.riotgames.com teamfight-tactics-ranked-faq (official) — TFT
        #   uses League's own ten tiers, Iron→Diamond with four divisions and Master /
        #   Grandmaster / Challenger whole. ⚠ GRANDMASTER was missing until 2026-12-08,
        #   so the ladder jumped Master → Challenger, which no TFT player would read as
        #   anything but a mistake.
        ladder=subdivide(["Iron", "Bronze", "Silver", "Gold", "Platinum", "Emerald",
                          "Diamond", "Master", "Grandmaster", "Challenger"],
                         ["IV", "III", "II", "I"],
                         apex=("Master", "Grandmaster", "Challenger")),
        services="Rank boost · placements · double-up",
        regions=["North America", "Europe West", "EU Nordic & East", "Oceania", "Brazil", "Korea"],
        blurb="Set-current comp knowledge, not last patch's. Double-up runs are played with "
              "you, so the climb doubles as a lesson in tempo and econ.",
        meta="TFT rank boosting and double-up. Current-set comps, live pricing, no bots.",
        note="Ranked and Double Up share the ladder; Hyper Roll is quoted on request.",
    ),
    dict(
        name="Marvel Rivals", slug="marvel-rivals", short="RIV", tab="Rivals", factor=0.95, hue=8,
        picks="Heroes & roles",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Grandmaster",
                          "Celestial", "Eternity", "One Above All"],
                         ["III", "II", "I"], apex=("Eternity", "One Above All")),
        services="Rank boost · net wins · duo · coaching",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Role-locked or flexible, hero pool respected. Celestial and above are hand-"
              "matched to a booster who actually mains the roles you need covered.",
        meta="Marvel Rivals rank boost to Celestial, Eternity and One Above All. Live price, "
             "duo available.",
        note="One Above All is leaderboard-gated; those runs are quoted per order.",
    ),
    dict(
        name="Dota 2", slug="dota-2", short="DOTA", factor=1.25, hue=18,
        picks="Heroes & roles",
        ladder=subdivide(["Herald", "Guardian", "Crusader", "Archon", "Legend", "Ancient",
                          "Divine", "Immortal"],
                         ["1", "2", "3", "4", "5"], apex=("Immortal",)),
        services="MMR boost · calibration · net wins · duo",
        regions=["North America East", "North America West", "Europe West", "Europe East", "Southeast Asia", "China", "South America"],
        blurb="MMR by bracket, calibration runs, and behaviour-score-safe play. Immortal "
              "boosters queue in their own bracket, never above it.",
        meta="Dota 2 MMR boosting and calibration, Herald to Immortal. Transparent per-"
             "bracket pricing.",
        note="MMR ranges are approximate per medal; exact MMR targets are set at checkout.",
    ),
    dict(
        name="Apex Legends", slug="apex-legends", short="APEX", factor=1.1, hue=6,
        picks="Legends & playstyle",
        ladder=subdivide(["Rookie", "Bronze", "Silver", "Gold", "Platinum", "Diamond",
                          "Master", "Predator"],
                         ["IV", "III", "II", "I"], apex=("Master", "Predator")),
        services="Rank boost · badges · kills · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="RP climbs, 4K and 20-bomb badges, kill thresholds. Legend pool and playstyle "
              "matched so the account keeps looking like yours.",
        meta="Apex Legends rank boost and badge services, Rookie to Predator. Live pricing, "
             "duo queue available.",
        note="Predator is a moving cutoff; those orders are re-quoted daily before you pay.",
    ),
    dict(
        name="Overwatch 2", slug="overwatch-2", short="OW2", factor=0.9, hue=212,
        picks="Heroes & roles",
        # source: esports.gg overwatch-ranks-explained + senseos.gg/guides/overwatch +
        #   gametree.me/blog/overwatch-2-ranks, all current and agreeing: NINE tiers
        #   with five divisions each (5 lowest, 1 highest) — 45 rungs — and Top 500 is
        #   a leaderboard above Champion 1 rather than a tenth tier, so it is not a
        #   rung here for the same reason OW's own ranked screen does not show it as a
        #   rank you hold.
        # ⚠ TWO corrections, both made 2026-12-08. EMERALD was added to the live game
        #   between Platinum and Diamond on 2026-08-11 and was missing here, which also
        #   shifted every rank below Diamond by 500 SR. And CHAMPION was carried as a
        #   single apex rung when it divides like every tier under it.
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Emerald", "Diamond",
                          "Master", "Grandmaster", "Champion"],
                         ["5", "4", "3", "2", "1"]),
        services="Rank boost · placements · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Per-role SR, open queue or role queue. Your hero pool is respected — the "
              "profile shouldn't read like a different player when it's done.",
        meta="Overwatch 2 competitive rank boost, per role. Bronze to Champion, duo or "
             "solo, live price.",
        note="Each role is ranked separately; pick the role you want moved at checkout.",
    ),
    dict(
        name="Rocket League", slug="rocket-league", short="RL", factor=0.7, hue=222,
        picks="Playlist & playstyle",
        # source: epicgames.com help "What are Rocket League Competitive Ranks?"
        #   (official) + esports.gg rocket-league-ranking-system: Bronze→Grand Champion
        #   each hold THREE numbered sub-ranks (I, II, III), Supersonic Legend has none
        #   — 22 rungs. Each sub-rank is then four Divisions, which is a within-rung
        #   progress bar rather than an orderable step and is not modelled here.
        # ⚠ This ladder carried FOUR sub-ranks per tier until 2026-12-08, so it offered
        #   "Bronze IV", "Champion IV" and so on — ranks Rocket League has never had.
        #   The two top tiers were also abbreviated; Epic's names are Grand Champion and
        #   Supersonic Legend, which is what this build's own `meta` already said.
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Champion",
                          "Grand Champion", "Supersonic Legend"],
                         ["I", "II", "III"], apex=("Supersonic Legend",)),
        services="Rank boost · tournament wins · duo · coaching",
        regions=["North America East", "North America West", "Europe", "South America", "Oceania", "Asia"],
        blurb="1v1, 2v2 and 3v3 playlists, tournament wins, and duo sessions where the "
              "booster calls rotations live on voice.",
        meta="Rocket League rank boosting and tournament wins, Bronze to Supersonic Legend.",
        note="Each playlist has its own rank; the quote covers one playlist per order.",
    ),
]


# ── the wider catalogue ───────────────────────────────────────────────────
# The nine ladders above are the originals, and two of them (League, Valorant)
# carry hand-set per-tier price tables. Everything below is the catalogue
# expansion: the same shape, the same engine, no per-tier tables — each one
# prices off PER_STEP / PER_DIVISION × its own `factor`, exactly as the other
# seven originals do.
#
# ⚠ EVERY LADDER HERE WAS READ OFF A CURRENT SOURCE, NOT FROM MEMORY, and the
# source is recorded per game in the commit that added it. Ranks move: PUBG cut
# its divisions from five to four and added Crystal and Survivor in Season 36,
# Deadlock renamed Alchemist to Acolyte, Wild Rift added Sovereign above
# Challenger, and Tekken 8 dropped Tekken 7's seven Kyu ranks. A ladder is the
# one thing on a game page that every visitor already knows by heart, so a
# stale rung is not a typo — it is the page telling a player we do not play
# their game. **Re-read the publisher's own page before editing one.**
#
# What a game needs to be in here at all: an ORDERED competitive ladder the
# configurator can quote `from rank → to rank` against. Games whose boosting
# market is progression rather than rank (raids, keys, quest lines) are not
# here, because `quote()` has no service for them.
GAMES.extend([
    # source: ea.com redsec ranked-battle-royale-guide-overview + help.ea.com ranked-guide
    #   (both official): Rookie..Master x 5 divisions I..V (I lowest), promotion restarts at
    #   division I, Elite Top 250 above Master. Career Rank 5 to queue. Season 4 reset.
    dict(
        name="Battlefield REDSEC", slug="battlefield-redsec", short="RDSC", factor=0.9, hue=104,
        tab="REDSEC",
        picks="Classes & loadouts",
        ladder=subdivide(["Rookie", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master",
                         "Elite Top 250"],
                         ["I", "II", "III", "IV", "V"],
                         apex=("Elite Top 250",)),
        services="Rank boost · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Rookie to Master in Ranked Battle Royale, where rank points come from "
              "placement as much as from kills — and the per-match cap on kill points is why "
              "this climb is played for the win rather than for the feed.",
        meta="Battlefield REDSEC rank boost, Rookie to Master. Live pricing, ranked battle "
              "royale, duo available.",
        note="A promotion restarts you at division I of the next rank, and the Elite Top 250 "
              "is a live leaderboard above Master — those orders are quoted per order.",
    ),
    # source: trophycoach.com; boostroom.com; gameleap release notes
    dict(
        name="Brawl Stars", slug="brawl-stars", short="BS", factor=0.6, hue=48,
        picks="Brawlers & modes",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Diamond", "Mythic", "Legendary", "Masters", "Pro"],
                         ["I", "II", "III"],
                         apex=("Pro",)),
        services="Rank boost · net wins · duo",
        regions=["Europe", "North America", "Asia", "South America"],
        blurb="Bronze to Masters on the ranked ladder, drafted around the brawlers you "
              "actually have levelled. Played inside your normal hours, or in a duo where "
              "your account stays yours.",
        meta="Brawl Stars ranked boost, Bronze to Masters. Live pricing, draft and ban "
              "played properly, duo available.",
        note="Ranked opens at a thousand trophies, and Pro is a single rank above Masters "
              "III with no divisions of its own.",
    ),
    # source: si.com brawlhalla ranked-system + esports.net + dotesports: Tin..Platinum x5
    #   divisions, Diamond is one open band from 2000 Elo with no deranking out of it. ⚠ The
    #   Elo CUTOFFS disagree across sources and are deliberately never quoted here.
    dict(
        name="Brawlhalla", slug="brawlhalla", short="BH", factor=0.6, hue=50,
        picks="Legends & weapons",
        # ⚠ VALHALLAN IS A RANK, not a title — brawlhalla.com's own announcement is
        # headed "New Rank: Valhallan" and calls it "a brand new rank above Diamond".
        # What is separate is the permanent TITLE it grants, which survives demotion
        # where the rank itself is revoked at the daily reset. Carrying it is also
        # what makes this ladder consistent with the rest of the catalogue: Apex
        # Predator, PUBG Mobile's Conqueror and PUBG's Survivor are all live regional
        # cutoffs and all of them are rungs here.
        ladder=subdivide(["Tin", "Bronze", "Silver", "Gold", "Platinum", "Diamond",
                          "Valhallan"],
                         ["1", "2", "3", "4", "5"],
                         apex=("Diamond", "Valhallan")),
        services="Rank boost · placements · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Tin to Diamond in ranked, on the legends and weapons you actually play. "
              "Placements set the opening Elo and the climb runs from there rather than from "
              "a reset floor.",
        meta="Brawlhalla rank boost, Tin to Diamond. Live pricing, 1v1 or 2v2, duo "
              "available.",
        note="Diamond is one open band above 2000 Elo with no divisions and no "
             "deranking out of it. Valhallan sits above it as a regional cutoff — "
             "Diamond in 1v1 or 2v2, 100+ wins in the season and a top placing in "
             "your region — re-checked at every daily reset, so those orders are "
             "quoted per order.",
    ),
    # source: support.activision.com black-ops-7-ranked-play (official) + the G FUEL
    #   Black Ops 7 Season 2 ranked guide: Bronze→Iridescent each carry THREE sub-tiers
    #   (I, II, III) on an SR track, Iridescent opens at 10,000 SR, and Top 250 is the
    #   live leaderboard above it — 22 rungs.
    # ⚠ This shipped as eight FLAT ranks until 2026-12-08, so an order could only ever
    #   be quoted a whole tier at a time: there was no Gold II → Gold I, which is most
    #   of what a Ranked Play customer actually buys.
    dict(
        name="Call of Duty", slug="call-of-duty", short="COD", factor=1.1, hue=36,
        picks="Loadouts & roles",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Crimson",
                          "Iridescent", "Top 250"],
                         ["I", "II", "III"], apex=("Top 250",)),
        services="Ranked Play · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Ranked Play from Bronze to Iridescent on the current Black Ops season, played "
              "at your own skill division and never in a stack above it. SR moves per match, "
              "so a run is a real climb and not a one-night carry.",
        meta="Call of Duty Ranked Play boost, Bronze to Iridescent. Live pricing, SR per "
              "match, duo available.",
        note="Every rank below Top 250 carries three sub-tiers on an SR track; Top 250 "
             "is a live leaderboard rather than an SR threshold, so those orders are "
             "re-quoted daily.",
    ),
    # source: esports.gg codm ranked system + gamsgo 2026 + sportskeeda: 7 ranks, the first
    #   FOUR carry 5 subdivisions (I lowest), Master/Grandmaster/Legendary carry none. Reset
    #   every two battle passes. PocketGamer's 'three subdivisions' is stale.
    dict(
        name="Call of Duty: Mobile", slug="cod-mobile", short="CODM", factor=0.65, hue=40,
        tab="COD Mobile",
        picks="Loadouts & roles",
        ladder=subdivide(["Rookie", "Veteran", "Elite", "Pro", "Master", "Grandmaster", "Legendary"],
                         ["I", "II", "III", "IV", "V"],
                         apex=("Master", "Grandmaster", "Legendary")),
        services="Rank boost · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Middle East"],
        blurb="Rookie to Legendary on your own server, in multiplayer or battle royale, "
              "played on the loadouts you have unlocked. Points move per match, so the rank "
              "holds up after the order closes.",
        meta="Call of Duty Mobile rank boost, Rookie to Legendary. Live pricing, MP or BR, "
              "duo available.",
        note="Only the first four ranks carry subdivisions, and the ladder resets every two "
              "battle passes — a late-series order is quoted on what is left of it.",
    ),
    # source: supercell.com/clashroyale blog; support.clashroyale.com 49484907381019
    dict(
        name="Clash Royale", slug="clash-royale", short="CR", factor=0.65, hue=206,
        picks="Decks & win conditions",
        # ⚠ CHALLENGER I–III WERE REMOVED FROM THE GAME in Supercell's June 2025 update
        # and Ranked now starts at Master I — seven leagues, not ten. (supercell.com
        # clashroyale release-notes/june-update-2025 · support.clashroyale.com
        # 49484907381019 "Ranked" · clashroyale.fandom.com/wiki/Ranked.) They were still
        # on this ladder until 2026-12-08, so the shop's entry rank, its blurb, its meta
        # and the catalogue line all named three leagues that no longer exist. The mode
        # is called Ranked now, not Path of Legends.
        ladder=["Master I", "Master II", "Master III",
                "Champion", "Grand Champion", "Royal Champion", "Ultimate Champion"],
        services="Ranked · net wins",
        regions=["Europe", "North America", "Asia", "South America"],
        blurb="Master I to Ultimate Champion on Ranked, where card levels are "
              "capped per league and the deck has to be played rather than overlevelled. Your "
              "ladder, your deck, your account inside your normal hours.",
        meta="Clash Royale Ranked boost, Master I to Ultimate Champion. Live pricing, "
             "level-capped play, no bots.",
        note="Ranked caps card levels per league and is gated behind a Trophy Road "
             "requirement Supercell raises through the year, so a run is played on the "
             "cap rather than around it. Seasons reset everyone to Master I.",
    ),
    # source: deadbydaylight.wiki.gg/wiki/Grades + timesaver.gg (Patch 10.2.0, 2026-10-06):
    #   5 qualities x 4 levels = 20 grades, 85 pips for a full climb, reset on the 13th.
    dict(
        name="Dead by Daylight", slug="dead-by-daylight", short="DBD", factor=0.7, hue=330,
        picks="Killers & survivors",
        ladder=subdivide(["Ash", "Bronze", "Silver", "Gold", "Iridescent"],
                         ["IV", "III", "II", "I"]),
        services="Grade boost · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Ash to Iridescent on either side of the fog, killer or survivor, played on the "
              "perks you own. Pips come from the four emblems a trial scores, so a grade is "
              "earned on play rather than farmed off disconnects.",
        meta="Dead by Daylight grade boost, Ash to Iridescent. Live pricing, killer or "
              "survivor, duo available.",
        note="Grades reset on the thirteenth of every month and the hidden matchmaking "
              "rating is untouched by them, so a late-month order is quoted on what is left "
              "of the period.",
    ),
    # source: deadlock.wiki/Ranked; metabot.gg/deadlock/ranks; seemeta.com
    dict(
        name="Deadlock", slug="deadlock", short="DL", factor=1.05, hue=286,
        picks="Heroes & lanes",
        ladder=subdivide(["Initiate", "Seeker", "Acolyte", "Sentinel", "Mystic", "Ritualist", "Emissary",
                         "Oracle", "Phantom", "Ascendant", "Eternus"],
                         ["1", "2", "3", "4", "5", "6"]),
        services="Rank boost · net wins · duo · coaching",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Initiate to Eternus on the current beta season, with your lane and hero "
              "preferences respected. Every rank carries six subranks, so the quote follows "
              "the climb far more closely than a single medal would.",
        meta="Deadlock rank boost, Initiate to Eternus. Live pricing per subrank, "
              "calibration runs, duo available.",
        note="Obscurus is the uncalibrated placeholder shown before placements rather than a "
              "rank, so a fresh account is quoted as a calibration run.",
    ),
    # source: help.bungie.net 11269047447956-Crucible-Competitive-Divisions (official)
    dict(
        name="Destiny 2", slug="destiny-2", short="D2", factor=1.0, hue=228,
        picks="Loadouts & subclasses",
        ladder=subdivide(["Copper", "Bronze", "Silver", "Gold", "Platinum", "Adept", "Ascendant"],
                         ["III", "II", "I"]),
        services="Competitive boost · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Copper to Ascendant in the Competitive playlist, played on your own loadout "
              "and subclass. Your booster plays inside your normal hours, or joins the "
              "fireteam beside you and never touches the login.",
        meta="Destiny 2 Competitive boost, Copper to Ascendant. Live pricing, division "
              "rating, duo available.",
        note="Competitive Divisions replaced Glory, and holding Gold III or above asks for a "
              "weekly match — a paused order is quoted with that in mind.",
    ),
    # source: help.ea.com/help/ea-sports-fc/fc-ultimate-team-rivals (official);
    #   fifauteam.com
    dict(
        name="EA Sports FC", slug="ea-sports-fc", short="FC", factor=0.9, hue=120,
        tab="EA FC",
        picks="Squads & tactics",
        ladder=["Division 10", "Division 9", "Division 8", "Division 7", "Division 6", "Division 5",
               "Division 4", "Division 3", "Division 2", "Division 1", "Elite Division"],
        services="Division Rivals · net wins · coaching",
        regions=["Europe", "North America", "South America", "Asia"],
        blurb="Division 10 up to the Elite Division in Ultimate Team Rivals, played on your "
              "club with your own squad. Weekly rewards land on your account, and the run is "
              "paced so the points are banked before reset.",
        meta="EA Sports FC Division Rivals boost, Division 10 to Elite. Live pricing, weekly "
              "rewards banked, coaching available.",
        note="Rivals rewards reset weekly, so a run is paced to bank the points before the "
              "Thursday reset rather than across it.",
    ),
    # source: ubisoft.com for-honor ranked-faq + patch notes 2.71.1 (official): 7 ranks, 5
    #   divisions on the first five, Master/Grandmaster point-based leaderboards,
    #   Grandmaster = top 100 of Master. Season 0 from 2026-09-10.
    dict(
        name="For Honor", slug="for-honor", short="FH", factor=0.95, hue=24,
        picks="Heroes & factions",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grandmaster"],
                         ["V", "IV", "III", "II", "I"],
                         apex=("Master", "Grandmaster")),
        services="Rank boost · net wins · duo",
        regions=["North America", "Europe", "Asia"],
        blurb="Bronze to Diamond in Ranked Duel or Dominion, played on the hero and faction "
              "you actually run. Rank points move per match against your own division, so a "
              "run is a climb rather than a smurf.",
        meta="For Honor rank boost, Bronze to Diamond. Live pricing, Duel or Dominion, duo "
              "available.",
        note="Ranked opens at Reputation 5, and Master and Grandmaster are point-based "
              "leaderboards rather than divisions — Grandmaster is the top hundred in Master.",
    ),
    # source: epicgames.com help a24421350 (official); esports.gg; g2a.com
    dict(
        name="Fortnite", slug="fortnite", short="FN", factor=0.85, hue=276,
        picks="Modes & playstyle",
        # ⚠ ELITE AND CHAMPION GAINED THREE DIVISIONS EACH in update v40.20 (April
        # 2026); only Unreal is still a single rank, placed off the global leaderboard.
        # That took the ladder from 18 steps to 22, and it was still carrying 18 here
        # until 2026-12-08 — the four missing rungs are the top of the climb, which is
        # the half of the ladder anybody pays for.
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Elite",
                          "Champion", "Unreal"],
                         ["I", "II", "III"], apex=("Unreal",)),
        services="Rank boost · net wins · duo · coaching",
        regions=["North America East", "North America West", "Europe", "Brazil", "Asia", "Oceania",
                 "Middle East"],
        blurb="Bronze to Unreal across Battle Royale and Zero Build, on your own platform and "
              "region. Placement and eliminations both move the rating, so the climb is "
              "played properly rather than farmed off early drops.",
        meta="Fortnite ranked boost, Bronze to Unreal. Live pricing, Battle Royale or Zero "
              "Build, duo available.",
        note="Unreal is a single rank placed off the global leaderboard rather than a "
             "set of divisions, so those runs are quoted per order.",
    ),
    # source: shacknews 127802; windowscentral; sportskeeda
    dict(
        name="Halo Infinite", slug="halo-infinite", short="HALO", factor=0.9, hue=186,
        picks="Playlists & roles",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Onyx"],
                         ["I", "II", "III", "IV", "V", "VI"],
                         apex=("Onyx",)),
        services="CSR boost · placements · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Bronze to Onyx on Ranked Arena CSR, played on the playlist you actually queue. "
              "Your booster plays inside your normal hours, or drops into the fireteam beside "
              "you and never touches the login.",
        meta="Halo Infinite CSR boost, Bronze to Onyx. Live pricing, placement matches, duo "
              "available.",
        note="Ten placement matches set the starting CSR each season, and Onyx is one rank "
              "with no divisions under it.",
    ),
    # source: hearthstone.wiki.gg/wiki/Ranked_play; pcgamer new-hearthstone-ranking-system
    dict(
        name="Hearthstone", slug="hearthstone", short="HS", factor=0.7, hue=42,
        picks="Decks & classes",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Legend"],
                         ["10", "9", "8", "7", "6", "5", "4", "3", "2", "1"],
                         apex=("Legend",)),
        services="Rank boost · net wins",
        regions=["North America", "Europe", "Asia"],
        blurb="Bronze to Legend on the monthly ladder, in Standard or Wild, piloted on a deck "
              "you already own or one we bring. Rank floors are respected, so a run never "
              "costs you the star bonus you came in with.",
        meta="Hearthstone rank boost, Bronze to Legend. Live pricing, Standard or Wild, "
              "monthly season respected.",
        note="The ladder resets to Bronze 10 every month and each league holds its floors at "
              "ranks 10 and 5, so a late-month order is quoted on what is left of the season.",
    ),
    # source: heroesofthestorm.blizzard.com/game/ranked-play (official): Bronze..Diamond x 5
    #   divisions numbered 5 (lowest) to 1, Master shows accumulated rank points with no
    #   divisions, Grand Master is the regional leaderboard. Storm League needs 16 heroes at
    #   level 5 and account level 50; placement matches open the season.
    dict(
        name="Heroes of the Storm", slug="heroes-of-the-storm", short="HOTS", factor=0.75, hue=198,
        tab="HotS",
        picks="Heroes & roles",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grand Master"],
                         ["5", "4", "3", "2", "1"],
                         apex=("Master", "Grand Master")),
        services="Rank boost · placements · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Bronze to Master in Storm League, drafted around the heroes and roles you want "
              "covered. Played on your own account inside your normal hours, or beside you in "
              "a party where the login never changes hands.",
        meta="Heroes of the Storm rank boost, Bronze to Master. Live pricing, placement "
              "matches, duo available.",
        note="Divisions count down inside a tier (5 is the lowest), Master shows accumulated "
              "rank points rather than divisions, and Grand Master is the regional "
              "leaderboard.",
    ),
    # source: support.riotgames.com/en-us/legends-of-runeterra/gameplay/ranked-faq
    #   (official): 7 tiers, 4 divisions below Master, Master is one LP leaderboard. Starts
    #   at Iron IV. NOTE: LoR has NO Emerald — that is League's ladder.
    dict(
        name="Legends of Runeterra", slug="legends-of-runeterra", short="LOR", factor=0.7, hue=240,
        tab="Runeterra",
        picks="Decks & champions",
        ladder=subdivide(["Iron", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master"],
                         ["IV", "III", "II", "I"],
                         apex=("Master",)),
        services="Rank boost · net wins",
        regions=["North America", "Europe", "Asia"],
        blurb="Iron IV to Master on the standard ladder, played on a list from your own "
              "collection or one we build to it. Master is a single LP leaderboard, so those "
              "orders are quoted against the ladder as it stands.",
        meta="Legends of Runeterra rank boost, Iron to Master. Live pricing, your own "
              "collection, seasonal reset respected.",
        note="Every tier below Master carries four divisions and the ladder opens at Iron "
              "IV; Master itself has none and is ranked on LP.",
    ),
    # source: magic.wizards.com/en/news/mtg-arena/ranked-season (official); draftsim
    #   2026-03-11
    dict(
        name="Magic: The Gathering Arena", slug="magic-arena", short="MTGA", factor=0.75, hue=264,
        tab="MTG Arena",
        picks="Decks & formats",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Mythic"],
                         ["4", "3", "2", "1"],
                         apex=("Mythic",)),
        services="Rank boost · net wins",
        regions=["North America", "Europe", "Asia"],
        blurb="Bronze to Mythic on the Arena ladder, in Constructed or Limited, played on a "
              "list you own or one we build to your collection. Mythic is a percentile rather "
              "than a tier, so those orders are quoted against the ladder as it stands.",
        meta="MTG Arena rank boost, Bronze to Mythic. Live pricing, Constructed or Limited, "
              "monthly season respected.",
        note="Constructed and Limited are separate ladders with their own step costs, and "
              "Mythic is ranked by percentile rather than divisions.",
    ),
    # source: primagames matchmaking guide + dotesports: 12 named ranks over levels 1-100,
    #   Recruit 1 -> Infinite 100. Season soft reset drops an Infinite player to Vibranium.
    dict(
        name="Marvel Snap", slug="marvel-snap", short="SNAP", factor=0.6, hue=350,
        picks="Decks & cards",
        ladder=["Recruit", "Agent", "Iron", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Vibranium",
               "Omega", "Galactic", "Infinite"],
        services="Rank boost · net wins",
        regions=["North America", "Europe", "Asia"],
        blurb="Recruit to Infinite on the cube ladder, piloted on a deck from your own "
              "collection. Cubes are won by reading the snap rather than by playing more "
              "games, which is the whole reason this climb is worth handing over.",
        meta="Marvel Snap rank boost, Recruit to Infinite. Live pricing, your own "
              "collection, no bots.",
        note="Rank is a reward track and does not drive matchmaking — collection level does "
              "— and reaching Infinite drops you back to Vibranium at the season reset.",
    ),
    # source: esports.gg; dotesports.com/mobile-legends; mlbbhub.com/ranks
    dict(
        name="Mobile Legends: Bang Bang", slug="mobile-legends", short="MLBB", factor=0.75, hue=222,
        tab="MLBB",
        picks="Heroes & roles",
        ladder=tiered([("Warrior", ["III", "II", "I"]), ("Elite", ["III", "II", "I"]),
                          ("Master", ["IV", "III", "II", "I"]),
                          ("Grandmaster", ["V", "IV", "III", "II", "I"]),
                          ("Epic", ["V", "IV", "III", "II", "I"]),
                          ("Legend", ["V", "IV", "III", "II", "I"]), ("Mythic", None),
                          ("Mythical Honor", None), ("Mythical Glory", None),
                          ("Mythical Immortal", None)]),
        services="Rank boost · net wins · duo",
        regions=["Southeast Asia", "Europe", "North America", "South America"],
        blurb="Warrior through the Mythic ranks to Mythical Immortal, with your hero pool and "
              "role respected. Played on your own server inside your normal hours, or beside "
              "you in duo.",
        meta="Mobile Legends rank boost, Warrior to Mythical Immortal. Live pricing, star "
              "protection respected, duo available.",
        note="Mythic and above progress on stars rather than divisions — Honor opens at "
              "twenty-five, Glory at fifty and Immortal at one hundred.",
    ),
    # source: paladins.wiki Ranked (Ranked 2.0) + mein-mmo OB56: 7 tiers, 5 divisions on
    #   Bronze-Diamond at 100 TP each, Master and Grandmaster undivided, Grandmaster = the
    #   100 highest-TP players in Master. Qualifying matches set the first tier.
    dict(
        name="Paladins", slug="paladins", short="PAL", factor=0.8, hue=192,
        picks="Champions & roles",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grandmaster"],
                         ["V", "IV", "III", "II", "I"],
                         apex=("Master", "Grandmaster")),
        services="Rank boost · placements · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Bronze to Master on the ranked ladder, played on the champions and role you "
              "want covered. Trophy points move per match inside your own division, so the "
              "climb is played at your rank rather than above it.",
        meta="Paladins rank boost, Bronze to Master. Live pricing, qualifying matches, duo "
              "available.",
        note="Qualifying matches set your first tier, and Master and Grandmaster carry no "
              "divisions — Grandmaster is the hundred highest-TP players in Master.",
    ),
    # source: serebii.net/tcgpocket/rankedmatch + bulbapedia Ranked_match_(TCG_Pocket) +
    #   pokemon-zone: 17 ranks — Beginner / Poké Ball / Great Ball / Ultra Ball each 1-4,
    #   Master Ball single. No full-rank demotion inside a season; Ultra Ball and above drop
    #   two tiers between seasons. Master Ball's sub-ranks are leaderboard bands.
    dict(
        name="Pokémon TCG Pocket", slug="pokemon-tcg-pocket", short="PTCGP", factor=0.6, hue=12,
        tab="TCG Pocket",
        picks="Decks & cards",
        ladder=subdivide(["Beginner", "Poké Ball", "Great Ball", "Ultra Ball", "Master Ball"],
                         ["1", "2", "3", "4"],
                         apex=("Master Ball",)),
        services="Rank boost · net wins",
        regions=["North America", "Europe", "Asia"],
        blurb="Beginner to Master Ball on the ranked ladder, piloted on a deck from your own "
              "collection. Full ranks do not drop inside a season, so a run that reaches a "
              "rank keeps it until the reset.",
        meta="Pokémon TCG Pocket rank boost, Beginner to Master Ball. Live pricing, your own "
              "collection, season respected.",
        note="You cannot be demoted a full rank during a season, and Master Ball's own "
              "places are leaderboard bands rather than sub-ranks — those are quoted per "
              "order.",
    ),
    # source: serebii.net/pokemonunite/rankedbattle.shtml; dexerto; thegamer; afkgaming
    dict(
        name="Pokémon Unite", slug="pokemon-unite", short="UNITE", factor=0.7, hue=56,
        picks="Pokémon & roles",
        ladder=tiered([("Beginner", ["1", "2", "3"]), ("Great", ["1", "2", "3", "4"]),
                          ("Expert", ["1", "2", "3", "4", "5"]),
                          ("Veteran", ["1", "2", "3", "4", "5"]),
                          ("Ultra", ["1", "2", "3", "4", "5"]), ("Master", None)]),
        services="Rank boost · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Beginner to Master on the ranked ladder, played on the Pokémon and the lane "
              "you want covered. Master is a points rating rather than a class, so those "
              "orders are quoted against the rating you are aiming at.",
        meta="Pokémon Unite rank boost, Beginner to Master. Live pricing, role respected, "
              "duo available.",
        note="Master drops the class numbers for a points rating, so a Master order is "
              "quoted on the rating rather than on divisions.",
    ),
    # source: esports.net/wiki/guides/pubg-mobile-ranks; bluestacks; gamemarket.gg
    dict(
        name="PUBG Mobile", slug="pubg-mobile", short="PUBGM", factor=0.7, hue=28,
        picks="Maps & playstyle",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Crown", "Ace", "Ace Master",
                         "Ace Dominator", "Conqueror"],
                         ["V", "IV", "III", "II", "I"],
                         apex=("Ace", "Ace Master", "Ace Dominator", "Conqueror")),
        services="Rank boost · net wins · duo",
        regions=["Asia", "Europe", "North America", "South America", "Middle East"],
        blurb="Bronze to Conqueror on your own server, played on the maps and the perspective "
              "you queue. Promotion matches at the Ace tiers are played out rather than "
              "dodged.",
        meta="PUBG Mobile rank boost, Bronze to Conqueror. Live pricing, promotion matches "
              "played, duo available.",
        note="Conqueror is the top five hundred players on each server and the three Ace "
              "tiers are gated behind promotion matches, so those runs are quoted per order.",
    ),
    # source: pubg.com/en/news/8722 Dev Letter Ranked Revamp S36 + news/8725 Update 36.1 +
    #   news/9855 2026 roadmap (official): 5 divisions -> 4, Crystal added between Platinum
    #   and Diamond, Top 500 replaced by Survivor
    dict(
        name="PUBG: Battlegrounds", slug="pubg", short="PUBG", factor=0.95, hue=20,
        tab="PUBG",
        picks="Maps & playstyle",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Crystal", "Diamond", "Master", "Survivor"],
                         ["IV", "III", "II", "I"],
                         apex=("Master", "Survivor")),
        services="Rank boost · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Bronze to Master on the unified ranked ladder, played on your own region in "
              "the perspective you queue. RP is shared across duo and squad now, so a run "
              "moves one number rather than four.",
        meta="PUBG: Battlegrounds rank boost, Bronze to Master. Live pricing, unified RP, "
              "duo available.",
        note="Season 36 cut each tier to four divisions, added Crystal between Platinum and "
              "Diamond, and replaced the old Top 500 with Survivor — which is slot-limited "
              "per region and quoted per order.",
    ),
    # source: ubisoft.com ranked-30-update; esports.gg; hotspawn.com
    dict(
        name="Rainbow Six Siege", slug="rainbow-six-siege", short="R6", factor=1.2, hue=196,
        tab="Siege",
        picks="Operators & roles",
        ladder=subdivide(["Copper", "Bronze", "Silver", "Gold", "Platinum", "Emerald", "Diamond", "Champion"],
                         ["V", "IV", "III", "II", "I"]),
        services="Rank boost · placements · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Copper to Champion on Ranked 3.0, where the hidden MMR is gone and the RP on "
              "your profile is the rank you actually hold. Your booster plays inside your "
              "normal hours on your own region, or queues beside you and never touches the "
              "login at all.",
        meta="Rainbow Six Siege rank boost, Copper to Champion. Live price before you sign "
              "in, placement runs, duo available on every region.",
        note="Five placement matches set your starting rank each season, and Champion "
              "carries five divisions of its own since Ranked 3.0.",
    ),
    # source: touchtapplay / ginx.tv / ggrecon / pocketgamer: 7 ranks x 5 divisions
    #   ASCENDING (I lowest), top is Grand Champion V, NO Supersonic Legend. Epic's own help
    #   page lists only Bronze-Diamond and is incomplete. Playlists: Duel, Doubles, Hoops.
    dict(
        name="Rocket League Sideswipe", slug="rocket-league-sideswipe", short="RLSS", factor=0.55, hue=214,
        tab="Sideswipe",
        picks="Playlists & playstyle",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Champion", "Grand Champion"],
                         ["I", "II", "III", "IV", "V"]),
        services="Rank boost · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Bronze to Grand Champion on the mobile ladder, across Duel, Doubles and Hoops. "
              "Divisions count upward here, unlike the PC game, and each one is treated as "
              "its own rank.",
        meta="Rocket League Sideswipe rank boost, Bronze to Grand Champion. Live pricing, "
              "every playlist, duo available.",
        note="Divisions run upward (I is the lowest) and the ceiling is Grand Champion V — "
              "there is no Supersonic Legend on this ladder.",
    ),
    # source: support.splitgate.com Ranked-Arena (official): all ranks x 5 divisions I..V, I
    #   lowest; Champion and Top 100 carry none; 10 placement matches a season; Ranked Arena
    #   unlocks at 100k XP. ⚠ A guide calls the sixth tier 'Battle' — that is a translation
    #   of Proelium, which is the name the official page uses.
    dict(
        name="Splitgate 2", slug="splitgate-2", short="SG2", factor=0.85, hue=174,
        picks="Factions & loadouts",
        # support.splitgate.com Ranked Arena: "with the exception of Champion and Top
        # 100 rank, all ranks are divided into 5 divisions" — so Top 100 is one of the
        # game's own ranks rather than a board beside them, and it is carried for the
        # same reason Apex Predator and Conqueror are.
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Proelium",
                          "Champion", "Top 100"],
                         ["I", "II", "III", "IV", "V"],
                         apex=("Champion", "Top 100")),
        services="Rank boost · placements · net wins · duo",
        regions=["North America", "Europe", "Asia", "South America", "Oceania"],
        blurb="Bronze to Proelium in Ranked Arena, across Hot Zone, Firecracker and "
              "Splitball. Portals are the skill the rating actually measures, so the climb is "
              "played rather than out-aimed.",
        meta="Splitgate 2 rank boost, Bronze to Proelium. Live pricing, placement matches, "
              "duo available.",
        note="Divisions run upward (I is the lowest) and a season opens with ten placement "
              "matches; Champion and the top hundred carry no divisions.",
    ),
    # source: news.blizzard.com leagues-and-ladders-faq (official);
    #   starcraft2.com/news/20166423
    dict(
        name="StarCraft II", slug="starcraft-2", short="SC2", factor=1.1, hue=204,
        picks="Race & build orders",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grandmaster"],
                         ["3", "2", "1"],
                         apex=("Grandmaster",)),
        services="Ladder boost · placements · net wins · coaching",
        regions=["North America", "Europe", "Korea", "Asia"],
        blurb="Bronze to Grandmaster on the 1v1 ladder, played on your race and your build "
              "orders. Grandmaster is two hundred slots a region, so those runs are matched "
              "to a player who already holds one.",
        meta="StarCraft II ladder boost, Bronze to Grandmaster. Live pricing, placement "
              "matches, coaching available.",
        note="Five placement matches set the starting league, and Grandmaster is the top two "
              "hundred players per region rather than an MMR threshold.",
    ),
    # source: redbull.com street-fighter-6-ranked-system; hotspawn.com; esports.net
    dict(
        name="Street Fighter 6", slug="street-fighter-6", short="SF6", factor=1.0, hue=14,
        picks="Characters & matchups",
        ladder=subdivide(["Rookie", "Iron", "Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master"],
                         ["5", "4", "3", "2", "1"],
                         apex=("Master",)),
        services="Rank boost · net wins · coaching",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Rookie to Master in Ranked Match, on the character you actually play. Runs are "
              "played at your own LP rather than smurfed up from the floor, and the matchup "
              "work is the point — coaching is on the same page.",
        meta="Street Fighter 6 rank boost, Rookie to Master. Live pricing, per-character "
              "runs, coaching available.",
        note="Master replaces League Points with Master Rate, so Master-level orders are "
              "quoted against MR rather than divisions.",
    ),
    # source: gamepressure za6866; progameguides; destructoid; redbull.com
    dict(
        name="Tekken 8", slug="tekken-8", short="TK8", factor=1.0, hue=2,
        picks="Characters & matchups",
        ladder=["Beginner", "1st Dan", "2nd Dan", "Fighter", "Strategist", "Combatant", "Brawler", "Ranger",
               "Cavalry", "Warrior", "Assailant", "Dominator", "Vanquisher", "Destroyer",
               "Eliminator", "Garyu", "Shinryu", "Tenryu", "Mighty Ruler", "Flame Ruler",
               "Battle Ruler", "Fujin", "Raijin", "Kishin", "Bushin", "Tekken King",
               "Tekken Emperor", "Tekken God", "Tekken God Supreme", "God of Destruction",
               # ⚠ Season 2 added EIGHT ranks above God of Destruction — I–VII and
               # ∞ (Ouroboros) — and the patch notes say the climb past the base rank
               # gets significantly harder. They were left off the ladder and the
               # `note` sent them to a per-order quote, which is the right answer for
               # a price and the wrong one for a rank PICKER: a Tekken God Supreme
               # could not name the rank they were actually buying. 30 rungs → 38.
               "God of Destruction I", "God of Destruction II", "God of Destruction III",
               "God of Destruction IV", "God of Destruction V", "God of Destruction VI",
               "God of Destruction VII", "God of Destruction ∞"],
        services="Rank boost · net wins · coaching",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Beginner to God of Destruction in Ranked Match, on the character you actually "
              "play — ranks are per character, so the run is the one you asked for and not a "
              "different fighter's climb.",
        meta="Tekken 8 rank boost, Beginner to God of Destruction. Live pricing, per- "
              "character runs, coaching available.",
        note="Ranks are held per character. The eight God of Destruction ranks added "
             "in Season 2 climb on points that rise steeply, so those orders are "
             "re-quoted before you pay.",
    ),
    # source: id.embark.games faq/80-ranked-cashout (official); esports.gg; games.gg
    dict(
        name="The Finals", slug="the-finals", short="FNLS", factor=0.95, hue=166,
        picks="Builds & roles",
        ladder=subdivide(["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Ruby"],
                         ["4", "3", "2", "1"],
                         apex=("Ruby",)),
        services="Rank boost · tournament wins · duo",
        regions=["North America", "Europe", "Asia", "South America"],
        blurb="Bronze to Diamond through the ranked tournament, played as a full run rather "
              "than a single round. Build and role preferences are respected, and cashout "
              "play is what the rating actually rewards.",
        meta="The Finals rank boost, Bronze to Diamond. Live pricing, ranked tournament "
              "runs, duo available.",
        note="Ruby is the top five hundred players at season end and has no fixed Rank Score "
              "behind it, so those orders are quoted per order.",
    ),
    # source: support.riotgames.com/en-us/wild-rift/gameplay/ranked-marks (official)
    dict(
        name="Wild Rift", slug="wild-rift", short="WR", factor=0.8, hue=252,
        tab="Wild Rift",
        picks="Champions & roles",
        ladder=subdivide(["Iron", "Bronze", "Silver", "Gold", "Platinum", "Emerald", "Diamond", "Master",
                         "Grandmaster", "Challenger", "Sovereign"],
                         ["IV", "III", "II", "I"],
                         apex=("Master", "Grandmaster", "Challenger", "Sovereign")),
        services="Rank boost · placements · net wins · duo · coaching",
        regions=["North America", "Europe", "Asia", "Latin America", "Oceania"],
        blurb="Iron to Sovereign on the Wild Rift ladder, which is its own ranks and its own "
              "marks rather than a port of the PC ones. Played inside your normal hours on "
              "your own server, or in duo where the login never changes hands.",
        meta="Wild Rift rank boost, Iron to Sovereign. Live pricing, placements, duo and "
              "coaching on every server.",
        note="Master and above progress on ranked marks rather than divisions, and Sovereign "
              "sits above Challenger as the ladder's top rank.",
    ),
])

# ── the hero's one-line sub, per ladder ───────────────────────────────────
# The game hero was ported from the "Ladder card" handoff as a two-column
# layout whose left column carried a four-to-five-line paragraph; centred on the
# accounts shop's pattern it needs ONE line under the H1, the job `ac-hero-p`
# does there ("Ranked ready, full email access, no grind").
#
# These are the first clause of each `blurb` rather than new claims — the blurb
# stays, in full, as the paragraph the proof bands still read against. Written
# short because the line is centred at 62ch and has to survive French and German,
# both of which run longer. Every slug must have one; asserted below, because a
# game added without one would render a hero with a hole in it.
GAME_SUBS = {
    "league-of-legends": "Solo, duo and flex — across NA and EU.",
    "valorant": "Competitive and unrated — across NA and EU.",
    "marvel-rivals": "Role-locked or flexible, hero pool respected.",
    "teamfight-tactics": "Current-set comp knowledge, not last patch's.",
    "overwatch-2": "Per-role SR, open queue or role queue.",
    "rocket-league": "1v1, 2v2 and 3v3 playlists, and tournament wins.",
    "dota-2": "MMR by bracket, calibration, behaviour-score safe.",
    "apex-legends": "RP climbs, badges and kill thresholds.",
    "counter-strike-2": "Premier CS Rating and Faceit levels.",
    "battlefield-redsec": "Ranked Battle Royale, Rookie to Master.",
    "brawl-stars": "Ranked, Bronze to Pro.",
    "brawlhalla": "Ranked 1v1 and 2v2.",
    "call-of-duty": "Ranked Play, Bronze to Top 250.",
    "cod-mobile": "Ranked multiplayer and battle royale.",
    "clash-royale": "Ranked, Master I to Ultimate Champion.",
    "dead-by-daylight": "Grades, Ash to Iridescent.",
    "deadlock": "Initiate to Eternus, six subranks a rank.",
    "destiny-2": "Competitive Crucible, Copper to Ascendant.",
    "ea-sports-fc": "Division Rivals, Division 10 to Elite.",
    "for-honor": "Ranked Duel and Dominion.",
    "fortnite": "Ranked Battle Royale and Zero Build.",
    "halo-infinite": "CSR in Ranked Arena, Bronze to Onyx.",
    "hearthstone": "Standard or Wild, Bronze to Legend.",
    "heroes-of-the-storm": "Storm League, Bronze to Grand Master.",
    "legends-of-runeterra": "Ranked, Iron to Master.",
    "magic-arena": "Constructed or Limited, Bronze to Mythic.",
    "marvel-snap": "Ranked, Recruit to Infinite.",
    "mobile-legends": "Warrior to Mythical Immortal.",
    "paladins": "Ranked, Bronze to Grandmaster.",
    "pokemon-tcg-pocket": "Ranked, Beginner to Master Ball.",
    "pokemon-unite": "Ranked, Beginner to Master.",
    "pubg-mobile": "Ranked, Bronze to Conqueror.",
    "pubg": "Ranked, Bronze to Survivor.",
    "rainbow-six-siege": "Ranked 3.0 — your RP is your rank.",
    "rocket-league-sideswipe": "Duel, Doubles and Hoops.",
    "splitgate-2": "Ranked Arena, Bronze to Champion.",
    "starcraft-2": "1v1 ladder, Bronze to Grandmaster.",
    "street-fighter-6": "Ranked Match, Rookie to Master.",
    "tekken-8": "Ranked Match, Beginner to God of Destruction.",
    "the-finals": "Ranked tournaments, Bronze to Ruby.",
    "wild-rift": "Iron to Sovereign, on mobile.",
}


def game_sub(g):
    """The hero's one-line sub for this ladder."""
    return GAME_SUBS[g["slug"]]


assert all(g["slug"] in GAME_SUBS for g in GAMES), \
    "every game needs a GAME_SUBS line — the hero renders it under the H1: %s" % \
    [g["slug"] for g in GAMES if g["slug"] not in GAME_SUBS]


# Short region codes — full names read best in the game-page region SELECT, but
# the homepage Best Sellers band draws its regions as CHIPS, which truncate at
# phone width ("North A…"). buildRegions() in app.js falls back to these on the
# chips only (CSS picks short below 760px); anything not listed keeps its full
# name. Shipped as `regionShort` in client_data.
REGION_SHORT = {
    "North America": "NA",
    "North America East": "NA E",
    "North America West": "NA W",
    "Europe": "EU",
    "Europe West": "EUW",
    "EU Nordic & East": "EUNE",
    "Europe East": "EUE",
    "Oceania": "OCE",
    "Southeast Asia": "SEA",
    "China": "CN",
    "Latin America": "LATAM",
    "South America": "SA",
    "Brazil": "BR",
    "Korea": "KR",
}

# Site-wide display order (games index, footer, dropdowns, client data). Change
# this one list to re-rank the games everywhere. The homepage mosaic has its own
# hand-tuned layout — see TILE_ORDER.
# The nine originals keep their editorial order — they are the ladders with the
# roster, the price tables and the ad spend behind them, and this list is what
# the header menu, the footer and the homepage mosaic read off the top of. The
# rest follow alphabetically; `/games/` sorts A–Z by default regardless, which
# is where a visitor goes to find their own game.
# The nine the site launched with, named once so build.py can tell them apart
# from the wider catalogue. They are the ladders with the hand-set price tables,
# the roster and the ad spend behind them, and they SELL ALL FOUR PRODUCTS plus
# the duo queue, as they always have. ⚠ The per-game product gates in build.py
# (offers_wins / offers_placements / offers_duo) are deliberately NOT applied to
# these: their `services` strings were written as marketing prose rather than as
# a product manifest, so inferring from them took the duo control off CS2 — which
# sells duo — and the Net wins tab off Apex and TFT. Which products these nine
# sell is a business decision, not a side effect of a copy edit; narrow one by
# taking it off this list deliberately.
ORIGINAL_SLUGS = ("league-of-legends", "valorant", "marvel-rivals", "teamfight-tactics",
                  "overwatch-2", "rocket-league", "dota-2", "apex-legends",
                  "counter-strike-2")

_ORDER = list(ORIGINAL_SLUGS) + [
    "battlefield-redsec",
    "brawl-stars",
    "brawlhalla",
    "call-of-duty",
    "cod-mobile",
    "clash-royale",
    "dead-by-daylight",
    "deadlock",
    "destiny-2",
    "ea-sports-fc",
    "for-honor",
    "fortnite",
    "halo-infinite",
    "hearthstone",
    "heroes-of-the-storm",
    "legends-of-runeterra",
    "magic-arena",
    "marvel-snap",
    "mobile-legends",
    "paladins",
    "pokemon-tcg-pocket",
    "pokemon-unite",
    "pubg-mobile",
    "pubg",
    "rainbow-six-siege",
    "rocket-league-sideswipe",
    "splitgate-2",
    "starcraft-2",
    "street-fighter-6",
    "tekken-8",
    "the-finals",
    "wild-rift",
          ]
GAMES.sort(key=lambda g: _ORDER.index(g["slug"]))

for _g in GAMES:
    _attach_structure(_g)

# ── the popular shelf — the ten the catalogue leads with ──────────────────
# The catalogue is forty-one ladders A–Z, which is the right order for somebody
# who arrives knowing the game they play and the wrong one for everybody else:
# the first screen opened on Apex Legends and Battlefield REDSEC, and the games
# the shop actually runs on were four rows down behind the alphabet.
#
# ⚠ THIS ORDER IS EDITORIAL AND IT IS THE BUSINESS'S CALL, not a measurement.
# It is hand-ranked by how many people play the ladder, weighted toward the ones
# we can deliver on — nine of the ten are `ORIGINAL_SLUGS`, the games with the
# hand-set price tables, the roster and the ad spend behind them. Re-rank it by
# editing this tuple and nothing else; every surface reads it in order.
#
# Two properties keep it honest, and both are the reason there is no
# `popularity` field on a game:
#   · **Nothing on the page prints a figure beside a game.** A player count or
#     an order count here would be an invented statistic of exactly the kind the
#     warning at the top of this file is about — there is no source for one, and
#     a rank numeral over a hand-ordered shelf is a retail claim rather than a
#     measurement. The shelf states the order; it never states a number.
#   · **It is a shortcut into the same grid, not a second catalogue.** Every one
#     of these games is also in the A–Z board below it, so the shelf can fall to
#     zero games (or grow) without the catalogue losing anything.
# ⚠ Wild Rift is the one entry that is NOT an original: it is on the list on the
# owner's instruction and it has no boosters of its own, so its page ships no
# "Who plays it" band. Promoting a game the roster does not cover is an
# operational commitment — see the placeholder-data note in CLAUDE.md.
POPULAR_SLUGS = (
    "league-of-legends",
    "valorant",
    "marvel-rivals",
    "counter-strike-2",
    "teamfight-tactics",
    "wild-rift",
    "rocket-league",
    "overwatch-2",
    "apex-legends",
    "dota-2",
)

assert len(set(POPULAR_SLUGS)) == len(POPULAR_SLUGS), "a game is on the popular shelf twice"
assert all(s in {_g["slug"] for _g in GAMES} for s in POPULAR_SLUGS), \
    "the popular shelf names a game the catalogue does not sell"


def popular_games():
    """The popular shelf, in POPULAR_SLUGS order, as game records."""
    _by = {g["slug"]: g for g in GAMES}
    return [_by[s] for s in POPULAR_SLUGS]

# ── tier colours ──────────────────────────────────────────────────────────
# The rank marks in the order card are tinted by the tier they name, so the
# ladder reads as distance travelled and not just as two dropdowns. Named
# entries cover the metal tiers every game shares plus the apex tiers of the
# games that have their own; anything unnamed falls back to a positional ramp
# (cool grey at the floor → ember at the top), so a new game never needs a
# colour added here before it looks right.
#
# These are our own approximations on a dark ground, deliberately *not* lifted
# from the publishers' rank emblems — see the asset note in the handoff.
TIER_COLORS = {
    "Iron": "#8e8f94", "Bronze": "#b1764c", "Silver": "#a3adb8",
    "Gold": "#e0ac3e", "Platinum": "#4fb0aa", "Emerald": "#3fa06c",
    "Diamond": "#5f93de", "Master": "#a56fd0", "Grandmaster": "#e0574f",
    "Challenger": "#f0c674", "Ascendant": "#2fa88a", "Immortal": "#d24a5e",
    "Champion": "#7d6fe0", "Grand Champion": "#b45ad6", "Supersonic Legend": "#ff7a3d",
    "Radiant": "#ffe07a", "Predator": "#e0574f", "Rookie": "#8e8f94",
    # Rivals' apex tier sits one rung above Grandmaster and the positional ramp
    # lands both on near-identical reds — two marks a rung apart have to be
    # tellable apart at 24px, which is the whole point of colouring them.
    "Celestial": "#c8577a",
}

# Positional ramp for tiers with no named colour: L*-even stops from cool grey
# to ember, so any ladder length lands on a legible mark on the card ground.
_TIER_RAMP = ["#8e8f94", "#8f9ba8", "#6f9dc4", "#5f93de", "#7d84d8",
              "#a56fd0", "#d0699c", "#e0765a", "#f09a45", "#ffb046"]


def tier_color(game, tier):
    """Mark colour for one tier of one game. Named first, then the ramp."""
    if tier in TIER_COLORS:
        return TIER_COLORS[tier]
    tiers = game["tiers"]
    i = tiers.index(tier) if tier in tiers else 0
    span = max(1, len(tiers) - 1)
    return _TIER_RAMP[min(len(_TIER_RAMP) - 1,
                          round(i / span * (len(_TIER_RAMP) - 1)))]


def tier_colors(game):
    return {t: tier_color(game, t) for t in game["tiers"]}


def bundle_climbs(g):
    """Resolve this game's BUNDLES tier-pairs into concrete climbs.

    Each becomes `floorFrom` (the tier's division I — the cheapest start, so the
    advertised "from" price is a floor the order can only beat) → `target` (the
    upper tier's division IV). `defFrom` (division IV of the lower tier) is the
    default endpoint a click drops you on when your current division can't be
    kept. Skips any pair whose tiers a given game doesn't have, or that doesn't
    actually climb.
    """
    out = []
    dm = g.get("divmap") or {}
    ld = g["ladder"]
    for ft, tt, price in BUNDLES.get(g["name"], []):
        if ft not in dm or tt not in dm:
            continue
        floor_from, target, def_from = dm[ft][-1], dm[tt][0], dm[ft][0]
        if ld.index(target) <= ld.index(floor_from):
            continue
        out.append(dict(ft=ft, tt=tt, floorFrom=floor_from, target=target,
                        defFrom=def_from, price=price))
    return out


def active_bundle(g, from_rank, to_rank, idx):
    """The opt-in bundle climb (index `idx`), but only while the current climb
    still matches it: `from_rank` in the bundle's from-tier and `to_rank` equal
    to its target. Changing division keeps the match; changing tier or target
    drops it. Returns the climb dict, or None — the handoff's rule, enforced on
    both the server and the client."""
    if idx is None:
        return None
    climbs = bundle_climbs(g)
    try:
        b = climbs[int(idx)]
    except (TypeError, ValueError, IndexError):
        return None
    dm = g.get("divmap") or {}
    from_tier = next((t for t, ranks in dm.items() if from_rank in ranks), None)
    return b if (from_tier == b["ft"] and to_rank == b["target"]) else None


def bundle_price(g, from_rank, to_rank, idx):
    """The flat Solo price of a matching opt-in bundle, else None.

    Whole USD, set by hand in BUNDLES. The discount fraction the engine actually
    applies is derived from it against the full climb — `pricing.bundle_pct()`,
    which is where it lives because pricing this climb is pricing's job and
    data.py must not import it. See active_bundle().
    """
    b = active_bundle(g, from_rank, to_rank, idx)
    return b["price"] if b else None


# Notes are deliberately one line each: the order card draws them under the
# add-on name in an 11px row, and the handoff's layout budgets a single line
# there. A second line pushes the CTA below the fold — see CLAUDE.md.
# `label_sm` / `note_sm` are the phone's wording, where the order card is 358px
# wide and the long forms wrap to a second line — the handoff's mobile screen
# shortens exactly these two. Both variants ship in the DOM and CSS picks one,
# because i18n.js matches whole text nodes.
#
# Two of these are MODE-CONDITIONAL: `mode` names the queue an add-on belongs
# to, and exactly one of the pair is ever on offer — a solo order can buy
# "Solo only queue", a duo order "Play on your schedule". Neither is a thing the
# other queue can sell (a duo order is two players by definition; a solo order
# has nobody to hold a session slot for). Both ship in the DOM and one is
# hidden; the filter is addon_applies() below, mirrored in app.js, and the
# server re-applies it inside pricing.quote() so a payload naming the other
# queue's option is simply not charged for it. `champ` is free on every order,
# so it renders ticked and disabled — see addons_block() in build.py.
#
# THREE STATES, not two, and the third is what `was_pct` marks:
#   pct > 0                → a paid option. Ticked by the buyer, charged.
#   pct == 0, no was_pct   → an inclusion. Renders ticked AND disabled (`champ`),
#                            or not at all (`incl`, e.g. `offline`). Not a choice.
#   pct == 0, was_pct set  → FREE BUT OPTIONAL. Renders as a normal empty
#                            checkbox the buyer has to tick, carries its own id
#                            in state.addons like any paid option, and is
#                            charged nothing — `_addon_total()` on both sides
#                            skips a zero `pct`, so there is no path by which a
#                            crafted payload can make it cost money.
#
# `was_pct` is DISPLAY ONLY and is never summed into a total. It is the rate
# this option would carry if it were priced like the ones above it, and it is
# drawn struck through beside the "Free" — see addons_block() in build.py and
# `pricing.addon_list_price()`, which quotes it with the identical formula
# `_addon_total()` charges with, so the struck figure and a real charge could
# never be computed two different ways.
#
# ⚠ COMMERCIAL/LEGAL, not technical: a struck-through figure next to a price is
# read as a former or usual price, and this one has never been charged by us.
# pricing.quote() takes the sitewide discount off the boost alone precisely so
# its strikethrough is "never a grossed-up reference price" — this row is the
# one exception on the site, and it is a deliberate business call, not an
# oversight. If legal wants it airtight, the fix is the LABEL, not the number:
# see STREAM_WAS_NOTE below, which is the one string that frames what the struck
# figure refers to.
#
# ⚠ The two 12% rates are the retired "Live game stream" slot's percentage,
# carried over rather than measured. Confirm the real uplift for a restricted
# queue and for held session slots before launch, the same standing as BUNDLES.
ADDONS = [
    # Free but optional, and FIRST in the list — see _addons_sorted() in
    # build.py, which puts the zero-cost rows at the top so the block reads as
    # generous before it asks for money. 50% is the rate the option would carry
    # if it were priced: a booster streaming their screen is a booster playing
    # under observation for the whole order, which is the single biggest ask
    # made of them and is why every other site sells it or does not offer it.
    #
    # ⚠ The live half of this is NOT BUILT. watch_panel() renders real state
    # against one demo fixture; nothing asks Discord whether anyone is
    # streaming, and no order has a private channel behind it. See CLAUDE.md's
    # "Watch live" section for the seam (streams.py). Ops has to be able to
    # honour this on every game before the row ships to real traffic.
    dict(id="stream", label="Watch your booster play", pct=0.0, was_pct=0.50,
         note="Live screen share. Only site that gives it free.",
         note_sm="Live screen share, every game."),
    dict(id="priority", label="Priority order", pct=0.15,
         note="First in the claim queue, claimed in about 6 minutes.",
         note_sm="First in the claim queue, about 6 minutes."),
    dict(id="soloq", label="Solo only queue", pct=0.12, mode="Solo",
         note="Your booster plays alone, in ranked only — no parties.",
         note_sm="Plays alone, ranked only — no parties."),
    dict(id="schedule", label="Play on your schedule", pct=0.12, mode="Duo queue",
         note="Fixed session times, held for the whole order.",
         note_sm="Fixed times, held for the whole order."),
    # The one add-on whose NAME is per game — a Valorant order does not pick
    # champions. Each game carries its own wording in `picks`; this label is the
    # fallback for the surfaces that have no game in hand (analytics labels, a
    # stored order for a game that has since left the catalogue).
    # `incl` since the stream row took the card's third checkbox slot: the order
    # card's CTA has to clear the fold at 1440×900 and the budget is exactly
    # three rows (see addons_block() / ob_included() in build.py). This is an
    # always-on fact rather than a choice, so it loses the row and is STATED
    # instead — on the card by ob_included(), at checkout by its green strip —
    # which is the same trade `offline` below already made, and for the same
    # reason. Nothing about the price changes: it was never charged.
    dict(id="champ", label="Champions, agents & roles", pct=0.0, incl=True,
         note="Always free. Your booster plays the picks you choose.",
         # The phone drops the "always free" half — the price column beside it
         # already reads "Included" — and shortens the rest, because this row's
         # note column is ~30px narrower than the others (the "Included" chip is
         # wider than a "+$13") and the full sentence wraps there at 375px.
         note_sm="You choose the picks they play."),
    # `incl` keeps a row out of every picker: checkout states this one in its
    # own green strip, and a fourth row costs the order card the vertical budget
    # its CTA needs to clear the fold at 1440×900.
    dict(id="offline", label="Offline appearance", pct=0.0, incl=True,
         note="Always on. Friends see you offline for the whole order."),
]


# The one string that frames what the struck figure on the free-but-optional row
# refers to. It is the accessible name of that figure and the tooltip on it, and
# it is deliberately a constant rather than five literals: if legal decides a
# bare strikethrough reads as OUR former price, this is the single line that
# changes — "What this is worth" → "What other sites charge" is the whole fix,
# and the number, the markup and the layout all stay exactly as they are.
STREAM_WAS_NOTE = "What this is worth"

# The superlative in the `stream` note. ⚠ UNVERIFIED — "only site that gives it
# free" is a comparative advertising claim about every competitor at once, and it
# is falsifiable by one competitor offering the same thing. Kept as a constant so
# it can be softened ("Free here" / "Free on every order") without touching the
# add-on table. Same standing as the placeholder statistics: substantiate it or
# soften it before launch.
STREAM_CLAIM_VERIFIED = False

# ⚠ And here is where that flag is actually APPLIED, which it was not for the
# whole life of the row: the constant above said UNVERIFIED while the superlative
# shipped on every game page and at checkout, in all three languages, because
# nothing read it. `followup.py` gates its own version of the claim on this same
# flag; the add-on table did not, so the two disagreed about what we are willing
# to assert. While the flag is False the row states only what is checkable about
# OUR offer — `note_sm`, which is already the softened wording and is already
# translated in both `fr` and `de`, so this ships complete rather than dropping
# French and German readers back to English. Flipping the flag to True restores
# the comparative sentence with no other change, the way `rating_ld()` waits on
# TRUSTPILOT_URL.
def _soften_stream_claim():
    if STREAM_CLAIM_VERIFIED:
        return
    for addon in ADDONS:
        if addon["id"] == "stream" and addon.get("note_sm"):
            addon["note"] = addon["note_sm"]


_soften_stream_claim()


def addon_is_free_opt(addon):
    """Whether this add-on is free BUT still the buyer's choice.

    The discriminator is `was_pct`: it is the only thing separating a row that
    renders as an empty checkbox anyone may tick from an inclusion that renders
    ticked and disabled. Both have `pct == 0` and neither is ever charged.
    Mirrored by `isFreeOpt()` in app.js — change one, change the other."""
    return not addon.get("pct") and bool(addon.get("was_pct"))


def addon_applies(addon, mode):
    """Whether a mode-conditional add-on belongs on an order played in `mode`.

    An add-on with no `mode` key is on offer in both queues. The test is
    duo-or-not — the same one pricing.py makes for DUO_MULT — so any non-duo
    mode string (`"Solo"`, the legacy `"Piloted"`) reads as solo rather than
    silently dropping every solo add-on. Mirrored by `addonApplies()` in
    app.js: the server refuses to charge a total the page did not show, so the
    two filters agreeing is what keeps checkout from erroring on a valid order.
    """
    want = addon.get("mode")
    if not want:
        return True
    return (str(mode) == "Duo queue") == (want == "Duo queue")


def picks_label(game=None):
    """What the `champ` add-on is called on this game.

    League picks champions, Valorant agents, Dota and Overwatch heroes, Apex
    legends; CS2 and Rocket League have no character to pick at all and choose
    roles/maps and a playlist instead. One generic label naming three of the
    nine ("Champions, agents & roles") was the compromise, and it read as
    filler on eight pages. Each game carries its own in `picks`; a game without
    one falls back to the add-on's own label.
    """
    g = next((x for x in GAMES if x["name"] == game), None) if game else None
    return (g or {}).get("picks") or _ADDON_BY_ID["champ"]["label"]


def picks_noun(game=None):
    """The bare noun in `picks_label()` — "champions", "agents", "playlist" —
    for the sentences that name it mid-copy (the game page's FAQ). Derived from
    the label rather than stored beside it, so the two cannot drift."""
    return picks_label(game).split(" & ")[0].lower()


def addon_label(addon, game=None):
    """An add-on's name on this game. Only `champ` varies — see picks_label()."""
    return picks_label(game) if addon.get("id") == "champ" else addon["label"]


_ADDON_BY_ID = {a["id"]: a for a in ADDONS}

# ── Coaching — the fourth configurator product ─────────────────────────────
# ⚠ PLACEHOLDER, same standing as BOOSTERS/DEMO_ORDER: the four coaches, their
# rates, ratings and open slots are invented. Coaching is a booking flow, not a
# rank climb — it does not read the pricing ladder at all. Its price is
# `rate * pack.hours * (1 - pack.disc)` and nothing else (no duo, no add-ons, no
# sitewide promo), computed the same way in pricing.py and app.js.
#
# The tab renders only on games whose `services` string mentions "coaching"
# (LoL, Valorant, Marvel Rivals today), so a game we do not coach never offers
# it. Calendar and payment integration are unbuilt — see CLAUDE.md / the handoff.
COACHES = [
    dict(handle="renata", name="Renata", rating="5.0", role="Support main",
         rank="Challenger", rate=32),
    dict(handle="kpossan", name="Kossan", rating="4.9", role="Jungle · macro",
         rank="Grandmaster", rate=28),
    dict(handle="mireille", name="Mireille", rating="4.9", role="Mid · roams",
         rank="Master", rate=24),
    dict(handle="tavi", name="Tavi", rating="4.8", role="Top · matchups",
         rank="Master", rate=22),
]

# Hour packs: the only discount coaching ever carries. `disc` is a real, chosen
# rate reduction for buying more hours up front, not a placeholder percentage.
COACH_PACKS = [
    dict(hours=1, disc=0.0),
    dict(hours=3, disc=0.10),
    dict(hours=5, disc=0.18),
]

COACH_FOCUS = ["Laning", "Macro & rotations", "Champion pool", "VOD review"]

# First-session slots offered in the picker. Placeholder wording; a real booking
# calendar replaces this list.
COACH_SLOTS = ["Tonight, 20:00", "Tomorrow, 18:00", "Saturday, 15:00", "Sunday, 12:00"]

# ── Accounts — the fifth product, and the only one that is not a service ───
# A ready-made League account, delivered as credentials. It shares the shop, the
# checkout and the orders store with the four boosting products and nothing else:
# it does not touch the rank engine, the queue, the add-ons or the sitewide sale.
# Its price is the listing's figure plus the shard's own delta, and that is the
# whole formula — computed identically in pricing.py (`service == "account"`,
# through `account_price()`) and in app.js.
#
# ⚠ THE RISK ON THIS PRODUCT IS DIFFERENT IN KIND FROM BOOSTING, AND THE PAGE
# HAS TO SAY SO. Boosting breaks Riot's terms; buying and selling an account
# breaks a *specific* clause — an account is licensed to one person and is not
# transferable — and the sanction is the account, not a suspension the buyer
# rides out. Somebody who pays for a Diamond account and loses it has lost the
# thing itself. ACCOUNT_DISCLAIMER is written to that, in the register
# SAFETY["disclaimer"] set, and it is not to be softened: the whole argument of
# the guarantee page is that this site states the checkable thing.
#
# ⚠ STOCK IS A COUNT NOW, AND NOTHING DECREMENTS IT. The shop handoff prints a
# figure in four places — the promo bar's total, the server bar, each server
# card and each tier card — and the business took that trade knowingly. The one
# thing that keeps the four from contradicting each other is that THEY ARE ALL
# DERIVED FROM ONE TABLE, per the handoff's first structural rule:
#
#     ACCOUNTS[i]["stock"]            units of that listing at full supply
#     ACCOUNT_SERVERS[i]["share"]     EUW 1 · NA .72 · EUNE .38 · OCE .32
#     account_stock(a, region)        max(1, round(stock * share)), 0 if sold out
#     account_units_on(region)        Σ account_stock over every listing
#     account_stock_total()           Σ account_units_on over every server
#
# An earlier build of the same page authored a per-server stock by hand beside
# the per-listing one and the two disagreed on screen. Do not re-introduce a
# second figure: if real inventory arrives per (listing, shard), feed it in at
# `account_stock()` and the other three follow for free. Until a listing store
# exists (an eighth sibling of analytics/accounts/boosters/orders/carts/mystery/
# guides, operator-write and public-read, exactly the shape boosters.py has),
# these counts are hand-set and go stale the moment two people buy on one build,
# and fulfilment is manual: the webhook records the listing id and an operator
# hands over one set of credentials from stock.
#
# ⚠ THE PRICES ARE A BUSINESS CALL, and ⚠ `price` IS A TABLE, ONE ENTRY PER
# CURRENCY — not one figure converted. The business sets each market by hand:
# $199.90 and €89.90 are both the Diamond listing, and the ratio between them
# runs from 0.45 to 1.00 across the eleven, so there is no rate that produces
# one from the other and none is applied.
#
# This is unique to this product. Every boosting product is priced in USD and
# converted at `CHARGE_RATES`, so a €72 boost and a £62 boost are the same
# money. Two accounts at "39.90" are NOT — that is the point of the table.
#
# GBP deliberately mirrors EUR: the business's rule is "the UK in pounds,
# keeping the same values", so a British buyer sees £49.90 where a French one
# sees €49.90. Change one and decide about the other.
#
# `quote()` picks the row for the buyer's currency and marks the result
# `fixed=True`, which is what stops `charge_for()` and every money formatter
# multiplying it by a rate — see the ⚠ on `charge_for()`. Every code in
# `CHARGE_RATES` must have an entry, asserted at import: a currency the switcher
# offers with no row here would be charged the dollar figure.
#
# `was` is the ONE struck figure this product may carry and it is only
# defensible while it names a price the listing was actually sold at — nothing
# derives it. No listing carries one today: the invented one came off with this
# re-price, and it goes back only with a real prior price behind it.
ACCOUNT_GAME = "League of Legends"

# ⚠ FULL EMAIL ACCESS IS THE PAGE'S CENTRAL CLAIM and it is stated in four
# places by the shop's own copy — the hero's assurance row, the handover
# paragraph, FAQ "access" and the closing headline. It is not a constant,
# because each of those is written for where it sits. If any batch ever arrives
# login-only it does not go on this page: it is not the same product, it cannot
# carry the same warranty, and four separate sentences would become lies.

# ⚠ AN OPS COMMITMENT, not a description — and the largest one on the site. A
# year of replacement liability rides on every account sold, and a claim costs
# the whole acquisition price of a replacement. Same standing as SAFETY's
# measure notes and GUARANTEE's refund windows: falsifiable by a single bad
# order. It needs a claims process and a budget line behind it; if it cannot be
# held, cut the number rather than soften it.
ACCOUNT_WARRANTY_MONTHS = 12

# ⚠ PLACEHOLDER, and the one figure on the warranty card a buyer could ask us to
# prove. It is the count of replacement claims actually honoured — wire it to the
# orders store, or cut the line.
ACCOUNT_CLAIMS_HONOURED = 31

# The ToS admission. Verbatim, and not to be softened — see the block comment.
ACCOUNT_DISCLAIMER = (
    "Riot licenses an account to one person and does not permit it to be sold or "
    "transferred. Changing the email and the password on arrival is what makes a "
    "ban unlikely rather than impossible, and it is why we hand over the inbox "
    "instead of only the login. We replace anything actioned inside the warranty "
    "window — but we will not tell you the risk is zero, because it isn't."
)

# ── The four shards, and the one table every stock figure comes from ───────
# `region` names the shard in the League ladder's own words, so an account order
# can never advertise a server the site does not sell on (asserted below) and
# the shard that reaches fulfilment is the shard the boost flow uses. The two-
# or three-letter code the cards print is REGION_SHORT's, never a second table.
#
# `share` is this shard's supply relative to EUW; `delta` is what it adds to
# every listing's price. Both are hand-set business figures.
#
# ⚠ A DELTA IS A TABLE, ONE ENTRY PER CURRENCY — never one figure converted,
# for the same reason `price` is a table: these markets are set by hand and
# there is no rate between them. That question — "a discount in *which*
# currency?" — is why the delta field came off when the per-currency price
# table went in, and answering it is the whole cost of putting it back.
#
# ⚠ THE TWO EUROPEAN SHARDS ARE 5 CHEAPER, in each currency — the business's
# call (2026-09-08). It is 5 of each unit, not €5 converted three ways: €5,
# £5 and $5, which is how the price rows themselves are set. Europe West is
# the shard every European visitor is defaulted onto by `geo.py`, so this
# reaches most of the traffic the shop takes.
#
# What a delta does NOT touch: stock (that is `share`), the "Cheapest" badge
# (`account_badge()` needs the deltas to be EQUAL ACROSS LISTINGS within a
# shard, which a flat cut keeps — see the ⚠ there), and the region lock, which
# is the real reason step 1 exists at all.
ACCOUNT_EU_CUT = 5.0

# Flat, per currency. The keys must be exactly ACCOUNT_CURRENCIES — asserted
# below, because a currency missing a row here would silently be charged the
# undiscounted price on a shard advertising the cut.
_AC_EU_DELTA = dict(usd=-ACCOUNT_EU_CUT, eur=-ACCOUNT_EU_CUT, gbp=-ACCOUNT_EU_CUT)
_AC_NO_DELTA = dict(usd=0.0, eur=0.0, gbp=0.0)

ACCOUNT_SERVERS = [
    dict(region="Europe West", share=1.00, delta=_AC_EU_DELTA),
    dict(region="North America", share=0.72, delta=_AC_NO_DELTA),
    dict(region="EU Nordic & East", share=0.38, delta=_AC_EU_DELTA),
    dict(region="Oceania", share=0.32, delta=_AC_NO_DELTA),
]

# ⚠ The currencies the price table must cover, and it MUST equal
# `pricing.CHARGE_RATES`. It is written out here rather than imported because
# pricing.py imports this module, not the other way round — so the two are held
# together by `test_fx_rate_mirror()` instead, which fails if either moves. A
# code in CHARGE_RATES with no row here is a market charged the dollar figure
# with the wrong symbol in front of it.
ACCOUNT_CURRENCIES = {"usd", "eur", "gbp"}

# The row an unknown or missing currency falls back to. Never a conversion —
# there is no rate between the rows.
ACCOUNT_BASE_CUR = "usd"

ACCOUNT_REGIONS = [s["region"] for s in ACCOUNT_SERVERS]
_ACCOUNT_SERVER_BY_REGION = {s["region"]: s for s in ACCOUNT_SERVERS}

# Unranked is not a rung of any ladder, so it has no entry in TIER_COLORS and
# needs one here. Every other tier reads `tier_color()` — the site's one colour
# table, the same one the live feed, the rank plates and the checkout climb line
# resolve against. A second hex list per page is how two marks for one rank end
# up different colours.
ACCOUNT_UNRANKED_COLOR = "#8fa2b8"

# What actually arrives, stated once and rendered on the page and in the order
# mail, so the two cannot describe two different products.
ACCOUNT_DELIVERY = [
    ("envelope", False, "Credentials by email",
     "Login, password and the original inbox with its recovery details, sent to "
     "the address you check out with."),
    ("clock", True, "Instant Delivery",
     "Sent the moment the payment clears, with no queue and nobody to wait "
     "for."),
    ("shield-check", True, "Replaced for %d months" % ACCOUNT_WARRANTY_MONTHS,
     "If it is recovered or actioned inside the window you get another of the "
     "same rank, or the money back."),
    ("eye-off", True, "Never resold",
     "A listing leaves this page the moment its last unit is sold. One buyer "
     "per account."),
]

# ── The catalogue ──────────────────────────────────────────────────────────
# One entry per listing. `tier` is the rank band and the colour key; `kind` is
# the filter key and is derived, not typed. `shape` picks the rank mark's
# geometry — three unranked variants share a tier and must not share a mark.
#
# ⚠ `be` HAS THREE SHAPES and each one is a different claim:
#   0            the essence is RANDOM, not absent — the stock is levelled in
#                batches and the leftover varies per account, so any single
#                figure would be one we cannot hold. The card says so.
#   (lo, hi)     a BAND we can hold on every unit of that listing. It is a band
#                rather than a number for the same reason the MMR row is: the
#                figure moves per account and a point value would be false
#                precision on ten of the eleven.
#   an int       one exact figure. Nothing carries one today; the branch is kept
#                because a sourced batch could.
# `account_be_random()` and `account_be_band()` are the discriminators and the
# tier card is their only reader.
#
# `champs` is on UNRANKED listings only, where the champion pool is usually the
# product — a smurf is bought to queue on. A ranked listing shows its MMR band
# there instead: the pool is not why anybody buys Diamond.
#
# ⚠ AN UNRANKED LISTING NEEDS A POOL **OR** A BAND, not both and never neither.
# The spec row is one row and the two are alternatives: `lol-unranked-luxury`
# unlocks NO champions and sells 30–60K essence instead, so it carries the band
# and no `champs`, and its row says the pool is empty on purpose. A listing with
# neither would draw a five-row card in a rail of six-row ones, which is what
# the assert below catches.
#
# There is deliberately NO description. It was the old board's card paragraph;
# the shop's card is emblem, name, six feature rows, price and CTA, and a
# listing detail page is explicitly not designed.
#
# There is deliberately NO `level`. It came off the card on the business's
# instruction — an unranked listing states its champion pool and nothing else
# there — and nothing else rendered it, so nothing stores it.
# `note` is the card's LAST row and every listing carries one. It was always an
# amber caution — the handoff's rule is that six identical green ticks read as
# marketing and the amber line is what makes the rest credible.
#
# ⚠ All three unranked listings now say "Ranked ready" there — a POSITIVE sentence in
# the row the handoff designed as a caution — and it keeps the amber mark
# anyway, on the owner's call: the glyph stays in the same place on every card
# in the rail. So on those two the mark is punctuation rather than a warning.
# The alternative (a green tick on a good claim) was built and taken out; if it
# returns it returns for the whole rail, not per listing.
#
# ⚠ Every price, stock figure, level, champion count and essence figure below is
# invented, exactly like BOOSTERS and REVIEW_DIST. Replace with the real stock
# sheet before this page takes traffic.
ACCOUNTS = [
    dict(id="lol-unranked-basic", name="Unranked · Basic", tier="Unranked",
         shape="ring1", price=dict(usd=49.90, eur=24.90, gbp=24.90),
         champs=20, be=0, hours=100, stock=34,
         badge="", season=False,
         note="Ranked ready",),
    dict(id="lol-unranked-premium", name="Unranked · Premium", tier="Unranked",
         shape="ring2", price=dict(usd=59.90, eur=34.90, gbp=34.90),
         champs=50, be=0, hours=150, stock=24,
         badge="Best seller", season=False,
         note="Ranked ready",),
    # The one listing sold on its ESSENCE rather than its champion pool: it
    # unlocks nothing and hands the buyer 30–60K to spend as they like. So it
    # carries a `be` RANGE and no `champs` at all — see the ⚠ above.
    dict(id="lol-unranked-luxury", name="Unranked · Luxury", tier="Unranked",
         # ⚠ The figures the business set are the SHARD prices, not these rows:
         # $62.90 on North America and €29.90 on Europe West. NA carries no
         # delta so its row is the dollar figure as given, and the two European
         # shards are ACCOUNT_EU_CUT (5) cheaper — so the euro ROW is 34.90 and
         # renders as €29.90 where it was asked for. GBP mirrors EUR, the
         # standing rule. Re-derive both from the shard price if the cut moves.
         shape="ring3", price=dict(usd=62.90, eur=34.90, gbp=34.90),
         be=(30000, 60000), hours=150, stock=14,
         badge="", season=False,
         # ⚠ "Ranked ready" on a listing that unlocks NO champions, which is
         # the owner's explicit call (2026-09-10) after being told the rest of
         # this comment. Riot requires 20 champions OWNED to queue ranked, so at
         # handover this account cannot — the 30–60K essence buys the 20 in a
         # few minutes, but the buyer has to spend it first. The row said
         # "Ranked at 20 champions" for one revision. Recorded rather than
         # argued again: it is a standing decision, not an oversight, and the
         # support ticket it produces is "I cannot queue ranked".
         note="Ranked ready",),
    dict(id="lol-iron", name="Iron", tier="Iron",
         shape="diamond", price=dict(usd=84.90, eur=49.90, gbp=49.90),
         be=0, hours=120, stock=18,
         badge="", season=True,
         note="Previous season rewards",),
    dict(id="lol-bronze", name="Bronze", tier="Bronze",
         shape="triangle", price=dict(usd=69.90, eur=49.90, gbp=49.90),
         be=0, hours=200, stock=16,
         badge="", season=True,
         note="Previous season rewards",),
    dict(id="lol-silver", name="Silver", tier="Silver",
         shape="pentagon", price=dict(usd=72.90, eur=52.90, gbp=52.90),
         be=0, hours=300, stock=15,
         badge="", season=True,
         note="Previous season rewards",),
    dict(id="lol-gold", name="Gold", tier="Gold",
         # ⚠ The euro/sterling rows sit 10 under the dollar one, and they are
         # set against SILVER rather than against this listing: Silver's euro
         # row is 52.90, so anything under that puts a higher rank below a lower
         # one and `test_account_prices_climb_with_rank()` reports it. 54.90
         # clears Silver and stays under Platinum's 59.90. Re-check both
         # neighbours if any of the three moves.
         shape="hexagon", price=dict(usd=84.90, eur=54.90, gbp=54.90),
         be=0, hours=450, stock=13,
         badge="", season=True,
         note="Previous season rewards",),
    dict(id="lol-platinum", name="Platinum", tier="Platinum",
         shape="octagon", price=dict(usd=109.90, eur=59.90, gbp=59.90),
         be=0,
         hours=650, stock=11, badge="", season=True,
         note="Previous season rewards",),
    # ⚠ NOT in the business's price list — the only listing still carrying a
    # figure nobody chose. €74.90 sits in the Platinum→Diamond gap so the ladder
    # stays ordered; replace it with the real number.
    dict(id="lol-emerald", name="Emerald", tier="Emerald",
         shape="kite", price=dict(usd=149.90, eur=74.90, gbp=74.90),
         be=0, hours=900, stock=12,
         badge="", season=True,
         note="Previous season rewards",),
    dict(id="lol-diamond", name="Diamond", tier="Diamond",
         shape="facet", price=dict(usd=219.90, eur=89.90, gbp=89.90),
         be=0, hours=1300, stock=11,
         badge="", season=True,
         note="Previous season rewards",),
    dict(id="lol-master", name="Master", tier="Master",
         shape="star", price=dict(usd=309.90, eur=189.90, gbp=189.90),
         be=0, hours=2500, stock=10,
         badge="", season=True,
         note="Previous season rewards",),
]

# The filter, in the order the bar draws it. Derived from the catalogue rather
# than typed, so a filter can never return an empty carousel — the rule the
# games catalogue's four chips already follow. `all` can never return nothing
# and neither of the other two can return everything, which is the handoff's
# own test for whether a filter means anything.
ACCOUNT_KINDS = [
    ("all", "All tiers", "Everything in stock"),
    ("unranked", "Unranked", "Smurfs, placements unplayed"),
    ("ranked", "Ranked", "Iron to Master — previous season rewards included"),
]

_ACCOUNT_BY_ID = {a["id"]: a for a in ACCOUNTS}


# Cheapest on the BASE row. The rows are hand-set per market and their order is
# not guaranteed to match, so the badge is resolved against one of them rather
# than flickering between currencies — see the ⚠ below the assert block.
_CHEAPEST_ID = (min(ACCOUNTS, key=lambda a: a["price"][ACCOUNT_BASE_CUR])["id"]
                if ACCOUNTS else "")


def account_badge(a):
    """The card's badge.

    ⚠ "Cheapest" is COMPUTED, never authored. It is a factual claim about the
    whole board, and an authored one goes false the moment anything is
    re-priced — which is exactly what happened the first time these prices
    moved: a $29.90 smurf kept the badge over a $27.99 Iron. The shard deltas
    are the same on every listing, so the cheapest listing is the cheapest on
    all four shards and this is one computation.

    The other three badges — "Best seller", "On offer", "Low stock" — are
    editorial calls and stay authored. `account_badge` is the ONE reader, so
    build.py never sees the raw field."""
    if a["id"] == _CHEAPEST_ID:
        return "Cheapest"
    return a["badge"]


# The MMR band a ranked listing is sold as, and the ONE place the mapping lives.
# It is a band rather than a number because the site does not have the figure —
# Riot does not expose MMR, so any digit here would be invented, and a band is
# what the account is actually sourced against.
#
# ⚠ Unranked listings have NO band and get their level instead. An account whose
# placements are unplayed has no rank MMR to state, and putting "High MMR" on a
# smurf would be a claim about a number that does not exist yet — the amber row
# on those cards says "Placements not played" three lines below it.
ACCOUNT_MMR = {"Iron": "Low MMR", "Bronze": "Low MMR", "Silver": "Standard MMR"}
ACCOUNT_MMR_DEFAULT = "High MMR"


def account_mmr(a):
    """The card's MMR row, or "" on an unranked listing."""
    if account_kind(a) == "unranked":
        return ""
    return ACCOUNT_MMR.get(a["tier"], ACCOUNT_MMR_DEFAULT)


def account_spec(a):
    """The card's third feature row, as (template, *figures).

    One row, two shapes. A ranked listing states its MMR band; an unranked one
    states its level and champion pool, which is what a smurf is actually bought
    on. Returned as a template so build.py can emit it as ONE text node with
    `{}` placeholders — French and German both move the figures, and a
    `<b>`-per-number split would impose English word order on the row.
    """
    mmr = account_mmr(a)
    if mmr:
        return (mmr,)
    # An unranked listing with no pool is the essence account: it states that
    # the pool is empty ON PURPOSE, which is the whole point of the band in the
    # row above it. Without this the card would be one row short of every other
    # card on the rail.
    if not a.get("champs"):
        return ("No champions",)
    return ("{}+ champions", a["champs"])


# ── The per-hour row ───────────────────────────────────────────────────────
# The card's seventh feature row: what the account costs against the play it
# stands in for. It is the argument `CATALOG`-style FAQ copy already makes in
# prose — the price tracks the hours behind the account — moved to where the
# buyer is actually comparing two listings.
#
# ⚠ `hours` IS AN ESTIMATE OF THE BUYER'S OWN PLAY TIME, and it is invented,
# exactly like every price and stock figure on this page. Replace it with a real
# figure before this page takes serious traffic.
#
# ⚠ IT IS DELIBERATELY NOT DERIVED FROM THE BOOSTING ENGINE, and that is worth
# knowing before someone "fixes" it to reuse `pricing.play_hours()`: that
# function answers how long a BOOSTER takes — about 56 hours to Gold on the
# current ETA schedule — where a normal player takes several hundred. Quoting our
# own ETA here would understate the buyer's time by five to ten times and produce
# a per-hour figure that argues AGAINST the sale.
#
# ⚠ THE CLAIM IS COMPUTED, NEVER AUTHORED — `account_badge()`'s rule, for the
# same reason: these prices moved four times in one day, and a typed
# "$0.42/hour" would have gone stale three times over.
ACCOUNT_PER_HOUR_CEIL = 1.0


def account_hours(a):
    """Hours of play this listing stands in for. See the ⚠ above."""
    return int(a.get("hours") or 0)


def account_per_hour(a, region="", currency=""):
    """What one hour of that play costs at this listing's price on this shard.

    Shard- and currency-aware for the same reason every other figure on the card
    is: Basic is $49.90 on North America and €24.90 on Europe West, which are
    two different per-hour rates for one account."""
    hrs = account_hours(a)
    if not hrs:
        return 0.0
    return account_price(a, region, currency) / hrs


def account_per_hour_holds(a):
    """Whether the under-the-ceiling claim is true on EVERY shard and in EVERY
    currency this listing can be sold in.

    All of them, not the reference shard: the row is one sentence on a card that
    re-prices when the visitor changes server or currency, so a claim true in
    dollars on North America and false in euros on Europe West would be a lie to
    exactly the readers it was not checked against."""
    if not account_hours(a):
        return False
    return all(account_per_hour(a, s["region"], c) < ACCOUNT_PER_HOUR_CEIL
               for s in ACCOUNT_SERVERS for c in ACCOUNT_CURRENCIES)


def account_be_band(a):
    """`(lo, hi)` when this listing states a BAND of blue essence, else None.

    A band is what a batch we actually source can promise: the leftover essence
    moves per account, so the honest claim is the range every unit clears, not a
    point value. Kept separate from the random case because they are different
    claims — one says "we cannot tell you", the other says "at least this much".
    """
    be = a.get("be")
    return (int(be[0]), int(be[1])) if isinstance(be, (tuple, list)) and len(be) == 2 else None


def account_be_random(a):
    """Whether this listing's blue essence varies per account with no band we
    can state. See the ⚠ on the catalogue: most of the stock is levelled in
    batches and the leftover is not a figure we can hold, so the card says so
    instead of printing one."""
    if account_be_band(a):
        return False
    return not int(a.get("be") or 0)


def account_kind(a):
    """`unranked` or `ranked` — derived from the tier, never a second field."""
    return "unranked" if a["tier"] == "Unranked" else "ranked"


def accounts_of_kind(kind):
    return [a for a in ACCOUNTS
            if kind == "all" or account_kind(a) == kind]


def account(aid):
    """One listing by id, or None. The one lookup — pricing.py, payments.py and
    build.py all read the catalogue through it."""
    return _ACCOUNT_BY_ID.get(str(aid or "").strip())


def account_server(region):
    """The shard record for a region name, or None. EUW is the reference shard:
    its share is 1 and its delta 0, so a listing's own `price` is the EUW price."""
    return _ACCOUNT_SERVER_BY_REGION.get(str(region or "").strip())


def account_code(region):
    """EUW / NA / EUNE / OCE — REGION_SHORT's, never a second table."""
    return REGION_SHORT.get(region, region)


def account_stock(a, region):
    """Units of one listing on one shard. The ONE stock derivation; the promo
    bar, the server cards, the server bar and the tier cards all reduce to it,
    which is what stops the four figures on this page contradicting each other.

    A sold-out listing stays at zero on every shard — `max(1, …)` must not
    resurrect it, which is the one way this rounding goes wrong."""
    units = int(a.get("stock") or 0)
    if units <= 0:
        return 0
    sv = account_server(region)
    if not sv:
        return 0
    return max(1, round(units * sv["share"]))


def account_units_on(region):
    return sum(account_stock(a, region) for a in ACCOUNTS)


def account_stock_total():
    """The figure the promo bar quotes. Every unit on every shard."""
    return sum(account_units_on(s["region"]) for s in ACCOUNT_SERVERS)


def account_ships_to(a, region):
    """Whether a listing can be bought on a shard. An empty region means "no
    preference" and matches anything with stock somewhere."""
    if not region:
        return any(account_stock(a, s["region"]) for s in ACCOUNT_SERVERS)
    return account_stock(a, region) > 0


def accounts_in_stock(region=""):
    return [a for a in ACCOUNTS if account_ships_to(a, region)]


def account_cur(currency=""):
    """The price table's key for a currency code, falling back to the base.

    ⚠ The fallback is what keeps an unknown or missing currency on the DOLLAR
    row rather than on whatever happens to be first. It is never a conversion:
    there is no rate between these rows."""
    cur = str(currency or "").strip().lower()
    return cur if cur in ACCOUNT_CURRENCIES else ACCOUNT_BASE_CUR


def account_delta(region, currency=""):
    """What this shard adds to every listing's price, in one currency.

    Zero on a shard with no delta and on a region this shop does not sell on —
    an unknown region is never an error here, because `account_pick()` has
    already clamped the one that reaches a charge."""
    sv = next((x for x in ACCOUNT_SERVERS if x["region"] == region), None)
    return float((sv or {}).get("delta", {}).get(account_cur(currency), 0.0))


def account_price(a, region="", currency=""):
    """What this listing costs on one shard in one currency — a row of its own
    table plus that shard's delta, never a conversion. Mirrored by
    pricing.account_price() (what the server actually charges) and by
    `accountPrice()` in app.js.

    ⚠ THE SHARD IS A PRICE INPUT AGAIN (2026-09-08): the two European shards
    are 5 cheaper. Every caller that renders or charges a price has to pass the
    region it is talking about, or it quotes the reference shard's figure on a
    shard that does not charge it. `account_pick()` clamps the region before
    this is ever reached on a charge, which is what stops a body naming an
    unsold shard from buying at a made-up price."""
    return round(float(a["price"][account_cur(currency)])
                 + account_delta(region, currency), 2)


def account_price_table(a, region=""):
    """The listing's whole price table on one shard — one row per currency, the
    shape `money_multi()` ships into the DOM and `accountPriceTable()` mirrors.

    Built rather than stored, so a delta cannot be applied to one currency and
    forgotten on another."""
    return {c: account_price(a, region, c) for c in ACCOUNT_CURRENCIES}


def account_was(a, currency=""):
    """The struck figure, or 0. Per currency like the price it strikes."""
    was = a.get("was")
    return float(was[account_cur(currency)]) if was else 0.0


def account_floor(currency=""):
    """The cheapest account anyone can actually buy, in one currency — what the
    hero and the nav quote as "from $NN".

    It reads stock, so a sold-out cheap listing can never advertise a price
    nobody can pay — and it is a minimum over (listing, SHARD) pairs, not over
    listings, because the two European shards charge 5 less. A figure taken off
    the reference shard alone would be a "from" price the shop beats."""
    return min((account_price(a, s["region"], currency)
                for a in ACCOUNTS for s in ACCOUNT_SERVERS
                if account_stock(a, s["region"])), default=0)


def account_shard_floor(region, currency=""):
    """The same, on one shard — the "from $NN" on a server card."""
    live = [a for a in ACCOUNTS if account_stock(a, region)]
    return min((account_price(a, region, currency) for a in live), default=0)


def account_tier_color(a):
    """The rank mark's colour. Every ranked tier reads `tier_color()` — the
    site's ONE colour table, so an account's Gold mark is the same Gold the
    live feed, the rank plates and the checkout climb line draw. Unranked is
    not a rung of any ladder and is the only entry that needs its own value."""
    if a["tier"] == "Unranked":
        return ACCOUNT_UNRANKED_COLOR
    lol = next((g for g in GAMES if g["name"] == ACCOUNT_GAME), None)
    return tier_color(lol, a["tier"]) if lol else ACCOUNT_UNRANKED_COLOR


# The catalogue has to describe something the shop actually sells, so every
# shard is checked against the League ladder at import — the same rule WR_FLOOR
# follows. A shard League is not sold on would put a server card on this page
# quoting a region no booster covers and no order can be fulfilled on.
assert any(g["name"] == ACCOUNT_GAME for g in GAMES), \
    "ACCOUNT_GAME must name a game in GAMES"
_ACC_REGIONS = set(next(g for g in GAMES if g["name"] == ACCOUNT_GAME)["regions"])
assert set(ACCOUNT_REGIONS) <= _ACC_REGIONS, \
    "an account shard names a region %s is not sold on" % ACCOUNT_GAME
assert len(_ACCOUNT_BY_ID) == len(ACCOUNTS), "duplicate account id"
assert {s["region"] for s in ACCOUNT_SERVERS} == set(ACCOUNT_REGIONS), \
    "duplicate account shard"
_ACCOUNT_FIELDS = {"id", "name", "tier", "shape", "price", "be",
                   "stock", "badge", "season", "note"}
for _a in ACCOUNTS:
    # Every field, on every listing. A missing one does not raise on its own —
    # `stock` reads through .get() and silently becomes 0, so the listing goes
    # sold out on all four shards and the board quietly shrinks. A stray
    # trailing comment ate three fields once; this is what catches the next one.
    assert _ACCOUNT_FIELDS <= set(_a), \
        "account %s is missing %s" % (_a.get("id"), sorted(_ACCOUNT_FIELDS - set(_a)))
    assert _a["tier"] == "Unranked" or _a["tier"] in TIER_COLORS, \
        "account %s names a tier with no colour" % _a["id"]
    # Every currency the switcher offers needs a row, or that market is charged
    # the dollar figure with a euro sign in front of it.
    assert set(_a["price"]) == ACCOUNT_CURRENCIES, \
        "account %s prices %s, needs exactly %s" % (
            _a["id"], sorted(_a["price"]), sorted(ACCOUNT_CURRENCIES))
    assert all(float(v) > 0 for v in _a["price"].values()), \
        "account %s needs a price in every currency" % _a["id"]
    assert not _a.get("was") or all(
        _a["was"][c] > _a["price"][c] for c in ACCOUNT_CURRENCIES), \
        "account %s has a struck price under what it charges" % _a["id"]
    assert _a["note"], "account %s has no caution row" % _a["id"]
    # ⚠ THE PER-HOUR ROW IS ON EVERY CARD OR ON NONE, so this is fatal rather
    # than a row that quietly drops itself: every listing draws the same seven
    # rows, and one card short is a ragged rail. It fires when a re-price lifts a
    # listing over ACCOUNT_PER_HOUR_CEIL on ANY shard in ANY currency — which is
    # the moment the sentence stops being true, and is exactly when somebody
    # should be told rather than left to ship it. The fix is the `hours` estimate
    # or the price, not the assert.
    assert account_per_hour_holds(_a), (
        "account %s costs %.2f/hour at worst, over the %.2f the card claims — "
        "re-check its `hours` estimate or its price"
        % (_a["id"],
           max(account_per_hour(_a, _s["region"], _c)
               for _s in ACCOUNT_SERVERS for _c in ACCOUNT_CURRENCIES),
           ACCOUNT_PER_HOUR_CEIL))
    # A ranked listing must not carry a champion count (it has no row to show it
    # in). An unranked one needs a pool OR an essence band — the spec row is one
    # row and the two are alternatives, and a listing with neither would draw a
    # five-row card in a rail of six-row ones.
    if account_kind(_a) == "unranked":
        assert _a.get("champs") or account_be_band(_a), \
            ("unranked account %s needs a champion pool or an essence band — "
             "one of them is its spec row" % _a["id"])
    else:
        assert "champs" not in _a, \
            "account %s is ranked and should not carry a champion count" % _a["id"]
    # A band is a claim about every unit sold, so it has to be a real one.
    _band = account_be_band(_a)
    if _band:
        assert 0 < _band[0] < _band[1], \
            "account %s states an essence band that is not a range" % _a["id"]
# The three unranked listings share a tier and so a colour; a shared MARK would
# make them one product on the shelf.
assert len({a["shape"] for a in ACCOUNTS}) == len(ACCOUNTS), \
    "two listings draw the same rank mark"
assert not any(a["badge"] == "Cheapest" for a in ACCOUNTS), \
    "'Cheapest' is computed by account_badge(), never authored — see the ⚠ there"
# ⚠ A SHARD DELTA IS A TABLE, and every currency needs a row: a code missing
# here would be charged the undiscounted figure on a shard whose own card
# advertises the cut, which is the display-says-one-thing-charge-says-another
# failure `test_account_shown_equals_charged_to_the_cent()` exists to stop.
for _sv in ACCOUNT_SERVERS:
    assert set(_sv["delta"]) == ACCOUNT_CURRENCIES, \
        "shard %s deltas %s, needs exactly %s" % (
            _sv["region"], sorted(_sv["delta"]), sorted(ACCOUNT_CURRENCIES))
    # A delta that takes any listing to zero or below would put a free account
    # on the board — and, on the checkout re-quote, a Stripe session for 0.
    for _a in ACCOUNTS:
        assert all(account_price(_a, _sv["region"], _c) > 0
                   for _c in ACCOUNT_CURRENCIES), \
            "shard %s prices %s at or below zero" % (_sv["region"], _a["id"])
# `account_badge()` computes "Cheapest" ONCE for the whole board rather than per
# shard, which is only sound while every listing on a shard moves by the same
# delta. A per-listing delta would need that badge computed per shard too.
for _sv in ACCOUNT_SERVERS:
    assert len({round(account_price(_a, _sv["region"]) - _a["price"][ACCOUNT_BASE_CUR], 2)
                for _a in ACCOUNTS}) == 1, \
        "shard %s moves its listings by different amounts — see account_badge()" % _sv["region"]
# Neither half of the filter may be empty, or the bar offers a control that
# returns nothing. Both halves non-empty also means neither can return all 11.
assert accounts_of_kind("unranked") and accounts_of_kind("ranked"), \
    "the tier filter has an empty half"


# ── The handover, band 01 ─────────────────────────────────────────────────
# Four steps with the time each happens at. Step 03 is the one that matters and
# is deliberately an instruction rather than a promise: changing the email is
# what turns a delivered login into an owned account, and it is the single
# action the warranty assumes was taken.
ACCOUNT_STEPS = [
    ("01", "Minute 0", "Pay for the account you picked",
     "No account needed on our side. Card or wallet, and the price on the card "
     "is the price."),
    ("02", "Instant Delivery", "Credentials arrive by email",
     "Login, password, and the original inbox with its recovery details. Sent "
     "to the address you paid with."),
    ("03", "First 10 min", "Change the email and the password",
     "Do this before your first game. A walkthrough is in the same email, and "
     "support will do it with you in Discord if you would rather."),
    ("04", "Covered %d months" % ACCOUNT_WARRANTY_MONTHS,
     "Play — and if it ever breaks, we replace it",
     "Anything actioned inside the window is swapped for an account of the same "
     "rank, or refunded. One claim per account, no interrogation."),
]

# What lands in the inbox. The list is what makes "full email access" checkable
# rather than a slogan — each row names a thing the buyer can look for.
ACCOUNT_INCLUDED = [
    ("gamepad", "The game login",
     "Username and password, tested minutes before it is sent."),
    ("envelope", "The original email inbox",
     "Address, password and recovery answers — this is what makes it yours."),
    ("list", "A change-it-now walkthrough",
     "Four steps to lock the account to you, with screenshots."),
    ("file", "The full account sheet",
     "Champions, skins, essence, honour level and match history at handover."),
    ("shield-check", "A %d-month warranty note" % ACCOUNT_WARRANTY_MONTHS,
     "Your order id is the claim — nothing to register."),
]

# ── Why ours, band 02 ─────────────────────────────────────────────────────
# ⚠ Each proof line is a commitment falsifiable by one order, the same standing
# as SAFETY["measures"]'s notes. "No scripts, no bots" is only true while
# sourcing is controlled; the claims figure needs the orders store behind it.
ACCOUNT_TRUST = [
    ("user-focus", "Provenance", "Played by a person",
     "Every account was levelled by a booster on our roster, in normal hours, on "
     "a regional connection. The match history reads like a player because it "
     "was one.",
     "No scripts, no bots, ever"),
    ("lock-key", "Ownership", "The inbox comes with it",
     "A login without its email is a rental — the seller can pull it back "
     "whenever they like. Ours ship with the original inbox and its recovery "
     "details.",
     "Yours to lock in 10 minutes"),
    ("undo", "Warranty", "Replaced for a year",
     "If the account is actioned within %d months we send an equivalent one. "
     "One claim per account, no interrogation, no restocking fee."
     % ACCOUNT_WARRANTY_MONTHS,
     "%d claims honoured last year" % ACCOUNT_CLAIMS_HONOURED),
]

# ── Buyers, band 03 ───────────────────────────────────────────────────────
# ⚠ INVENTED, exactly like REVIEWS and BOOSTERS. Each is tagged with what was
# bought because that tag is the whole argument of the band — a review with no
# purchase behind it proves nothing. The score beside them is the SITE's one
# rating (STATS["trustpilot"]); this page does not get a second one.
ACCOUNT_REVIEWS = [
    ("Marek K.", "4 days ago", "Gold · EUW", 5,
     "Email came with it, changed both in about five minutes with the guide. "
     "Match history looks like a real account, which is the bit I was worried "
     "about."),
    ("Dee R.", "1 week ago", "Unranked premium · NA", 5,
     "Ordered at 2am and the credentials were in my inbox before I closed the "
     "tab. 50 champions is more than my main has."),
    ("Tomas V.", "2 weeks ago", "Diamond · EUW", 5,
     "Expensive, and worth it — the honour level and season rewards were exactly "
     "as listed. Support walked me through the email change on Discord."),
]


# The accounts FAQ. ⚠ THE IDS ARE A PUBLIC CONTRACT, like GUARANTEE["faq"]'s:
# support links people at `/accounts.html#faq-<id>` and checkout deep-links
# `#faq-warranty`, so renaming one breaks the links in old tickets.
#
# Three of these contradict the sale on purpose, and they are why the page is
# credible: the ToS answer, the refund answer, and the one that sends a buyer to
# a boost instead when a boost is the better purchase. Removing them is the
# single easiest way to make this page worthless.
ACCOUNT_FAQ = [
    ("access", "Do I get the email as well as the login?",
     "Yes, on every account. You receive the game login and the original inbox with its "
     "password and recovery details, which is the difference between owning an account and "
     "renting one. Change both on arrival and nobody — including us — can take it back. We "
     "do not sell accounts we cannot hand over completely."),
    ("tos", "Can the account be banned for this?",
     "Buying an account is against Riot's terms of service, so the honest answer is that the "
     "risk is not zero. What reduces it is provenance and hygiene: every account was "
     "hand-levelled by a person rather than botted, and changing the email and password in "
     "the first ten minutes removes the only trail back to the sale. Anything actioned "
     "within {months} months is replaced free."),
    ("warranty", "What happens if it is recovered or banned?",
     "Inside {months} months of delivery you get another account of the same rank, or the "
     "money back, your choice. One claim per account, no interrogation and no restocking "
     "fee. The claim is your order id — there is nothing to register."),
    ("price", "Why is a Diamond account so much more than a smurf?",
     "A level 30 unranked takes a booster a couple of days. A Diamond account is weeks of "
     "ranked games at a rank where losses are expensive, plus the skins and rewards that "
     "accumulate on the way. The price tracks the hours behind the account, not the label "
     "on it."),
    ("division", "Can I pick the exact division?",
     "No. A listing names a tier and you get what is in stock the day you order, inside it. "
     "We do not know which division it will be when you buy, so we do not print one we "
     "might not have — everything else on the card is exact."),
    ("region", "Can I change server after buying?",
     "No — and it is why the server is the first thing we ask. Riot does sell a transfer "
     "service, but we do not offer transfers and an account's rank history does not follow "
     "it cleanly. Pick the region you actually queue on."),
    ("refund", "Can I get a refund if I change my mind?",
     "Before the credentials are sent, yes — in full, no questions. Once they have been sent "
     "we cannot refund, because you have had access to the account and we cannot un-know the "
     "password. That is the trade for instant delivery, and it is why the listing shows every "
     "stat before you buy."),
    # The answer that argues against the sale. It stays.
    ("or-boost", "Should I buy an account or a boost?",
     "If you want to keep your own name, your skins and your match history, buy the boost — "
     "it is the same rank on the account you already play. An account makes sense when you "
     "want a second one to queue on, or a clean shard to start on. If you are choosing "
     "between them on price alone, the boost is usually the better purchase."),
]

# ── Bundles — one-click popular climbs ─────────────────────────────────────
# Each entry is a (from-tier, to-tier) pair naming a common two-tier jump.
# Clicking a card configures that exact climb (from-tier IV → to-tier IV) on the
# Division boost tab; the price shown is the LIVE quote for that climb through
# the shared engine, so it can never advertise a number the checkout won't
# honour, and the sitewide sale is the only discount in play.
#
# Honest deviation from the handoff, which prices bundles at an invented 22–35%
# "bundle discount" on top of the sale. We keep one discount (the sale), so the
# strip is a shortcut to a popular climb rather than a fabricated deeper cut —
# the site's standing rule that a shown discount must be one the order really
# gets. Introduce a real bundle-only discount by adding a promo code and reading
# it here first. Games without an entry show no strip.
#
# Each entry is (from-tier, to-tier, PRICE IN WHOLE USD). The price is the flat
# figure a Solo order pays for that bundle, set by hand — not a percentage of
# anything. The "−N%" pill and the struck price are DERIVED from it against the
# full climb (pricing.bundle_pct), so the badge can never claim a cut the order
# doesn't get, and re-pricing a bundle is one number in one place.
#
# It used to be a discount fraction, and the percentages were the invented 22–35%
# ramp the handoff shipped. Storing the price instead is what let the League set
# be priced against the thing that actually matters: **applying a bundle must
# never cost more than not applying it.** A bundle is a flat price across its
# whole from-tier (see bundle_climbs), so it has to sit under the CHEAPEST normal
# order in that tier — the climb from the tier's top division, at the sitewide
# sale. Price a bundle above that line and the card offers a saving that charges
# a penalty, which is what four of League's six and five of Valorant's six did.
# test_pricing.py asserts the line for every bundle on every game.
#
# ⚠ These figures are a business call: the League set is priced, the other games
# still carry the handoff's ramp converted to the same money it was already
# charging. Confirm each is the real bundle offer before launch.
#
# All nine games carry a set, so no game page is missing the strip.
#
# One rule holds across all nine and should survive re-tuning: **the top rank of a
# ladder is never a bundle target.** Predator, Challenger, Immortal, One Above All,
# Supersonic Legend, Champion, Challenger (LoL) and 30k are leaderboard- or cutoff-gated, and
# every game's own `note` says those orders are quoted per order — which is exactly
# what a fixed advertised bundle price cannot be. Lower apex ranks with a fixed
# threshold (Apex's Master) are fine.
BUNDLES = {
    # League is the reworked set: bundles are BIG orders only, and the discount
    # scales with the size of the climb, so a bigger order earns a bigger cut. From
    # any division of the starting tier up to division IV of the target tier. The
    # floor is THREE tiers in one climb through the low/mid ranks — but at the high
    # ranks a two-tier climb (Platinum → Diamond) is already an expensive order and
    # a three-tier one would land on Master, so two tiers is enough there. None
    # targets Master (LP/leaderboard-gated — the top-rank rule above).
    # PRICED BY HAND. Bundles are BIG orders only, and each price sits $1–4 under
    # the cheapest normal order in its from-tier (that tier's top division, at the
    # sitewide sale), so opting in is a saving from every division and never a
    # penalty. From any division of the starting tier up to division IV of the
    # target. The floor is THREE tiers in one climb through the low/mid ranks —
    # at the high ranks a two-tier climb (Platinum → Diamond) is already an
    # expensive order and a three-tier one would land on Master. None targets
    # Master (LP/leaderboard-gated — the top-rank rule above).
    "League of Legends": [
        ("Iron", "Gold", 51),         # 3 tiers · full $89  · cheapest normal $62
        ("Bronze", "Platinum", 67),   # 3 tiers · full $115 · cheapest normal $80
        ("Silver", "Emerald", 100),   # 3 tiers · full $164 · cheapest normal $119
        ("Platinum", "Diamond", 109),  # 2 tiers · full $204 · cheapest normal $130
        ("Bronze", "Diamond", 211),   # 5 tiers · full $320 · cheapest normal $253
        ("Iron", "Diamond", 235),     # 6 tiers · full $343 · cheapest normal $278
    ],
    "Valorant": [
        ("Iron", "Silver", 15), ("Bronze", "Gold", 17), ("Silver", "Platinum", 22),
        ("Gold", "Platinum", 11), ("Platinum", "Diamond", 18), ("Diamond", "Ascendant", 35),
    ],
    "Teamfight Tactics": [
        ("Iron", "Silver", 28), ("Bronze", "Gold", 29), ("Silver", "Platinum", 32),
        ("Gold", "Platinum", 17), ("Platinum", "Emerald", 20), ("Emerald", "Diamond", 20),
    ],
    "Marvel Rivals": [
        ("Bronze", "Gold", 25), ("Silver", "Platinum", 24), ("Gold", "Diamond", 27),
        ("Platinum", "Diamond", 14), ("Diamond", "Grandmaster", 15),
        ("Grandmaster", "Celestial", 16),
    ],
    "Overwatch 2": [
        ("Bronze", "Gold", 39), ("Silver", "Platinum", 43), ("Gold", "Diamond", 49),
        ("Platinum", "Diamond", 27), ("Diamond", "Master", 30),
        ("Master", "Grandmaster", 33),
    ],
    "Rocket League": [
        ("Bronze", "Gold", 24), ("Silver", "Platinum", 25), ("Gold", "Diamond", 28),
        ("Platinum", "Diamond", 15), ("Diamond", "Champion", 17),
        ("Champion", "Grand Champion", 17),
    ],
    "Dota 2": [
        ("Herald", "Crusader", 55), ("Guardian", "Archon", 59), ("Crusader", "Legend", 68),
        ("Archon", "Legend", 38), ("Legend", "Ancient", 42), ("Ancient", "Divine", 45),
    ],
    "Apex Legends": [
        ("Rookie", "Silver", 38), ("Bronze", "Gold", 40), ("Silver", "Platinum", 45),
        ("Gold", "Platinum", 24), ("Platinum", "Diamond", 27), ("Diamond", "Master", 28),
    ],
    # Flat rating ladder — every rung is its own tier, so a bundle names two exact
    # CS Rating checkpoints rather than "any division of". bundle_strip() reads the
    # divmap and drops the "from any division" line for exactly this case.
    "Counter-Strike 2": [
        ("5k", "13k", 11), ("10k", "15k", 11), ("13k", "17k", 11),
        ("15k", "19k", 11), ("17k", "21k", 11), ("19k", "25k", 11),
    ],
}

# ── placeholder statistics ────────────────────────────────────────────────
# `trustpilot` and `reviews` are not written here — they are computed from
# REVIEW_DIST just below, which is the one place the rating lives.
STATS = dict(
    # People, not orders. "92,400 boosts delivered" was the kind of figure a
    # visitor discounts on sight; a client count is smaller, checkable against
    # the roster and the review total, and is what the hero now leads with.
    # Every label that reads it takes the number from here, so the site cannot
    # quote two different sizes of itself — guarantee_row()'s rating line, the
    # game-page stat row, the safety plate and the reviews H1.
    #
    # Four of those say "clients"; the reviews H1 alone says "customers" and
    # rounds to "13K" (page_reviews()'s _round_k). That was an explicit call —
    # the figure is the same one and moves with this key, only the word and the
    # precision differ. If the wording is ever unified, that H1 is the only
    # thing to change, and "customers" comes out of i18n.js's two dictionaries.
    clients="13,280",
    discord="3,000", median_claim="18 min",
    online=34, free_now=25, reply="3m 40s",
    # Footer line under the delivery feed. Counts the whole 24h window, not the
    # four rows above it — the feed is capped, the figure is not.
    closed_24h="41",
)

# ── the rating, and the only place it is written ──────────────────────────
# ⚠ Placeholder like everything else in this block: an invented count of
# reviews per star, not the review table.
#
# The site asserts this rating in five places — the reviews page's H1, its
# summary card, its distribution filter, the Trustpilot badge, and the checkout
# summary — and the reviews page draws three of them within one screen of each
# other. So none of them is typed: these counts are the only figures, the
# percentages are computed from them, and the average and the total below are
# too. Replace this dict with the real corpus and all five move together.
#
# Note what is NOT here: the reviews the page actually prints. REVIEWS below is
# a 58-entry sample of these 3,140 — the distribution describes the corpus, the
# feed shows a slice of it, and the count line on the page says which.
# Averages to exactly 4.7 across 3,140 reviews. The rating is NOT written
# anywhere else — it is computed from this table below, because /reviews.html
# draws the distribution as something a sceptic is invited to check the average
# against. Typing "4.7" into STATS while this still averaged 4.8 would make that
# page contradict itself on its own subject; to move the rating, move these.
REVIEW_DIST = {5: 2444, 4: 540, 3: 94, 2: 34, 1: 28}

_RATED = sum(REVIEW_DIST.values())
STATS["reviews"] = "{:,}".format(_RATED) if _RATED else ""
STATS["trustpilot"] = ("%.1f / 5" % (sum(s * n for s, n in REVIEW_DIST.items()) / _RATED)
                       if _RATED else "")

# How many of those reviews are ON TRUSTPILOT. The corpus above is Trustpilot
# *plus* the order-page rating, deduplicated — the reviews page says so in its
# standfirst — so the two counts are not interchangeable, and only this one may
# stand next to Trustpilot's name and logo. Every line that reads "N reviews on
# Trustpilot" takes it from here. The reviews page's own count line ("Showing
# N of M reviews") is a third figure again — it counts the feed, not the corpus
# and not this. Three sizes, three sources, none of them typed. The page's H1
# quotes none of them: it names the client base (STATS["clients"]).
#
# ⚠ The SCORE beside it is still computed from the whole corpus, not from these
# 229 — the two will not be the same number once the real profile is wired.
# When TRUSTPILOT_URL names our profile, the score shown on a Trustpilot-branded
# badge has to come from that profile too, or the badge attributes our own
# average to them. Placeholder until then, same standing as REVIEW_DIST.
_TP_RATED = 229
STATS["trustpilot_reviews"] = "{:,}".format(_TP_RATED) if _TP_RATED else ""

# ── the roster ────────────────────────────────────────────────────────────
# `slug` names the game in GAMES: the roster chip renders that game's `short`,
# so a booster can never advertise a ladder the catalogue doesn't sell, and the
# chip can't drift from the game page it sits beside. `queue` is the source of
# truth for availability — "free" (the literal string) is what the free/busy
# status pill reads, everything else is an order count.
#
# `tier` is the peak's rank tier, written out rather than parsed off the front
# of `peak`. The roster table and the profile header tint their mark with
# tier_color(game, tier), so this has to be a rank that colour table resolves —
# a rung of that game's ladder, or a named apex above it (a peak is a career
# high, not something you can order, so Challenger is legal on a LoL ladder
# that stops selling at Master). The handoff parses the first word of the peak
# string and says outright that production should carry the field; this is it.
#
# `wr_n` is the same figure as `wr`, as an int, because the roster's win-rate
# bar is positional (normalised across WR_FLOOR..85) and a page that argues it
# doesn't self-report cannot render its one comparable figure off a string.
#
# ⚠ Every handle, figure and rank below is a PLACEHOLDER (see top of file) —
# including everything the profile pages render: `since`, `role`, `rating`,
# `ontime`, `disputes`, `reviews_n`, `climbs` and `review`.
WR_FLOOR = 62   # the win-rate floor the boosters page states out loud. Asserted
                # against every wr_n at import: a roster row under the floor
                # would contradict the headline three inches above it.

BOOSTERS = [
    # ── League of Legends ──────────────────────────────────────────────────
    dict(handle="vantaa", slug="league-of-legends", region="EUW", hue=20,
         peak="Challenger 1042 LP", tier="Challenger", wr_n=78, queue="1 order",
         orders=214, role="Mid lane", since="Mar 2023",
         rating="4.9", ontime="98%", disputes="0",
         review=("Played my champs, kept to evenings like I asked, and finished two days "
                 "early. Second order with him.", "MK", 5.0, 3)),
    dict(handle="korrin", slug="league-of-legends", region="EUW", hue=34,
         peak="Challenger 1180 LP", tier="Challenger", wr_n=79, queue="free",
         orders=241, role="Jungle", since="Feb 2022",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="adze", slug="league-of-legends", region="NA", hue=46,
         peak="Challenger 990 LP", tier="Challenger", wr_n=77, queue="free",
         orders=176, role="ADC", since="Apr 2023",
         rating="4.9", ontime="99%", disputes="0"),
    dict(handle="ilva", slug="league-of-legends", region="EUW", hue=320,
         peak="Challenger 1055 LP", tier="Challenger", wr_n=76, queue="free",
         orders=205, role="Support", since="Jun 2022",
         rating="5.0", ontime="99%", disputes="0"),
    dict(handle="odain", slug="league-of-legends", region="NA", hue=12,
         peak="Challenger 1010 LP", tier="Challenger", wr_n=75, queue="free",
         orders=189, role="Top", since="Dec 2022",
         rating="4.8", ontime="96%", disputes="1"),
    dict(handle="lysander", slug="league-of-legends", region="EUW", hue=262,
         peak="Grandmaster 720 LP", tier="Grandmaster", wr_n=75, queue="1 order",
         orders=198, role="Mid lane", since="Jul 2022",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="veyra", slug="league-of-legends", region="EUW", hue=300,
         peak="Grandmaster 705 LP", tier="Grandmaster", wr_n=74, queue="free",
         orders=167, role="Mid lane", since="May 2023",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="tenzo", slug="league-of-legends", region="EUW", hue=58,
         peak="Grandmaster 640 LP", tier="Grandmaster", wr_n=73, queue="free",
         orders=152, role="Top", since="Mar 2023",
         rating="4.7", ontime="95%", disputes="1"),
    dict(handle="quill", slug="league-of-legends", region="EUW", hue=140,
         peak="Grandmaster 660 LP", tier="Grandmaster", wr_n=73, queue="free",
         orders=158, role="Jungle", since="Nov 2022",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="sova_lt", slug="league-of-legends", region="EUNE", hue=228,
         peak="Master 480 LP", tier="Master", wr_n=71, queue="free",
         orders=134, role="Support", since="Sep 2023",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="calder", slug="league-of-legends", region="NA", hue=94,
         peak="Master 520 LP", tier="Master", wr_n=70, queue="1 order",
         orders=118, role="Jungle", since="Jan 2024",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="arven", slug="league-of-legends", region="NA", hue=246,
         peak="Master 500 LP", tier="Master", wr_n=70, queue="free",
         orders=112, role="Mid lane", since="Mar 2024",
         rating="4.8", ontime="98%", disputes="0"),
    dict(handle="eiro", slug="league-of-legends", region="EUW", hue=184,
         peak="Master 515 LP", tier="Master", wr_n=69, queue="free",
         orders=103, role="Jungle", since="Jun 2024",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="kestrel_9", slug="league-of-legends", region="EUNE", hue=274,
         peak="Master 445 LP", tier="Master", wr_n=68, queue="free",
         orders=87, role="ADC", since="Apr 2024",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="tarn", slug="league-of-legends", region="EUW", hue=352,
         peak="Master 470 LP", tier="Master", wr_n=66, queue="2 orders",
         orders=92, role="Top", since="Jan 2025",
         rating="4.7", ontime="94%", disputes="0"),
    dict(handle="kasai", slug="league-of-legends", region="OCE", hue=170,
         peak="Challenger 905 LP", tier="Challenger", wr_n=75, queue="free",
         orders=138, role="Jungle", since="Aug 2023",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="mako_oce", slug="league-of-legends", region="OCE", hue=88,
         peak="Grandmaster 690 LP", tier="Grandmaster", wr_n=72, queue="free",
         orders=121, role="Mid lane", since="Oct 2023",
         rating="4.8", ontime="97%", disputes="0"),

    # ── Valorant ───────────────────────────────────────────────────────────
    dict(handle="kx_reid", slug="valorant", region="NA", hue=352,
         peak="Radiant #211", tier="Immortal", wr_n=74, queue="free",
         orders=168, role="Duelist", since="Aug 2022",
         rating="4.9", ontime="97%", disputes="0",
         review=("Asked for Jett and Raze only and that's exactly what the match history "
                 "shows. Four days, no drama.", "TV", 5.0, 6)),
    dict(handle="nyx_ro", slug="valorant", region="EU", hue=6,
         peak="Radiant #144", tier="Radiant", wr_n=76, queue="free",
         orders=187, role="Initiator", since="Jan 2023",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="wren", slug="valorant", region="NA", hue=160,
         peak="Radiant 700 RR", tier="Radiant", wr_n=75, queue="free",
         orders=171, role="Sentinel", since="Dec 2022",
         rating="4.8", ontime="96%", disputes="1"),
    dict(handle="sculp", slug="valorant", region="NA", hue=42,
         peak="Radiant 720 RR", tier="Radiant", wr_n=74, queue="1 order",
         orders=154, role="Sentinel", since="Aug 2022",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="sennet", slug="valorant", region="EU", hue=214,
         peak="Radiant #221", tier="Radiant", wr_n=74, queue="free",
         orders=158, role="Controller", since="Sep 2022",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="tovi", slug="valorant", region="NA", hue=78,
         peak="Radiant 655 RR", tier="Radiant", wr_n=73, queue="2 orders",
         orders=141, role="Duelist", since="Jun 2022",
         rating="4.7", ontime="95%", disputes="1"),
    dict(handle="petrichor", slug="valorant", region="EU", hue=280,
         peak="Radiant 610 RR", tier="Immortal", wr_n=72, queue="free",
         orders=88, role="Controller", since="Nov 2023",
         rating="4.9", ontime="98%", disputes="0",
         review=("Duo runs with voice — I actually learned the smokes instead of just "
                 "getting the rank.", "SN", 5.0, 4)),
    dict(handle="estra", slug="valorant", region="EU", hue=330,
         peak="Radiant 635 RR", tier="Radiant", wr_n=71, queue="free",
         orders=124, role="Sentinel", since="Aug 2023",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="drev", slug="valorant", region="EU", hue=256,
         peak="Immortal 3 · 480 RR", tier="Immortal", wr_n=71, queue="free",
         orders=128, role="Controller", since="Oct 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="rilke", slug="valorant", region="NA", hue=16,
         peak="Immortal 3 · 505 RR", tier="Immortal", wr_n=70, queue="1 order",
         orders=119, role="Controller", since="Nov 2023",
         rating="4.7", ontime="94%", disputes="1"),
    dict(handle="laska", slug="valorant", region="EU", hue=100,
         peak="Immortal 3 · 410 RR", tier="Immortal", wr_n=69, queue="free",
         orders=106, role="Sentinel", since="Feb 2024",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="kova", slug="valorant", region="EU", hue=204,
         peak="Immortal 3 · 460 RR", tier="Immortal", wr_n=68, queue="free",
         orders=97, role="Duelist", since="Mar 2024",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="hollo", slug="valorant", region="NA", hue=236,
         peak="Immortal 3 · 440 RR", tier="Immortal", wr_n=66, queue="free",
         orders=79, role="Controller", since="Jun 2024",
         rating="4.7", ontime="94%", disputes="0"),
    dict(handle="renji_v", slug="valorant", region="Asia", hue=190,
         peak="Immortal 3 · 470 RR", tier="Immortal", wr_n=71, queue="free",
         orders=104, role="Duelist", since="Sep 2023",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="solano_v", slug="valorant", region="LATAM", hue=22,
         peak="Immortal 2 · 380 RR", tier="Immortal", wr_n=69, queue="free",
         orders=86, role="Initiator", since="Dec 2023",
         rating="4.7", ontime="96%", disputes="0"),

    # ── the other seven ladders ────────────────────────────────────────────
    # One booster covers one game, and `slug` is what the roster chip reads —
    # so a booster can never advertise a ladder the catalogue doesn't sell.
    dict(handle="sable", slug="counter-strike-2", region="EU", hue=32,
         peak="FPL, 27k Premier", peak_full="FPL · 27k Premier · EU", tier="30k",
         wr_n=71, queue="2 orders", orders=141, role="AWP", since="Jan 2022",
         rating="4.8", ontime="96%", disputes="1",
         review=("Rating went up in a straight line, no forty-hour days that get you "
                 "flagged. Worth the wait for a slot.", "JD", 4.8, 5)),
    dict(handle="dvor", slug="counter-strike-2", region="NA", hue=48,
         peak="FPL-C, 25k Premier", peak_full="FPL-C · 25k Premier · NA", tier="25k",
         wr_n=69, queue="free", orders=108, role="IGL", since="Mar 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="krios", slug="counter-strike-2", region="EU", hue=14,
         peak="FPL, 26k Premier", peak_full="FPL · 26k Premier · EU", tier="30k",
         wr_n=72, queue="free", orders=167, role="Rifler", since="Aug 2021",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="talo", slug="counter-strike-2", region="NA", hue=204,
         peak="FPL-C, 24k Premier", peak_full="FPL-C · 24k Premier · NA", tier="25k",
         wr_n=68, queue="1 order", orders=124, role="Entry", since="Feb 2023",
         rating="4.7", ontime="95%", disputes="1"),
    # Rivals, not LoL: orvo delivers the Marvel Rivals order in LIVE_FEED below,
    # and a roster that calls the same person a League booster contradicts the
    # feed two columns away.
    dict(handle="orvo", slug="marvel-rivals", region="NA", hue=210,
         peak="Grandmaster 640 LP", tier="Grandmaster", wr_n=69, queue="free",
         orders=97, role="Vanguard", since="Feb 2025",
         rating="4.9", ontime="99%", disputes="0",
         review=("Kept to my hero pool and still closed it in three days. The stream "
                 "add-on is worth it with him.", "RP", 5.0, 2)),
    dict(handle="kaisen", slug="marvel-rivals", region="EU", hue=344,
         peak="Celestial 410 LP", tier="Celestial", wr_n=71, queue="free",
         orders=118, role="Strategist", since="Jan 2025",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="vellum", slug="marvel-rivals", region="EU", hue=280,
         peak="Eternity 300 LP", tier="Eternity", wr_n=72, queue="1 order",
         orders=142, role="Duelist", since="Dec 2024",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="sunder", slug="marvel-rivals", region="NA", hue=40,
         peak="Celestial 520 LP", tier="Celestial", wr_n=70, queue="free",
         orders=109, role="Duelist", since="Jan 2025",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="nine", slug="dota-2", region="SEA", hue=16,
         peak="Immortal 8.4k", tier="Immortal", wr_n=73, queue="1 order",
         orders=203, role="Mid / carry", since="Jun 2021",
         rating="4.8", ontime="95%", disputes="1",
         review=("Behaviour score untouched and the MMR stuck. He plays the bracket, "
                 "not the smurf.", "AL", 5.0, 8)),
    dict(handle="obrun", slug="dota-2", region="EU West", hue=136,
         peak="Divine 5", tier="Divine", wr_n=66, queue="1 order",
         orders=91, role="Offlane", since="Sep 2023",
         rating="4.6", ontime="93%", disputes="0"),
    dict(handle="veya", slug="dota-2", region="EU East", hue=286,
         peak="Immortal 7.1k", tier="Immortal", wr_n=71, queue="free",
         orders=156, role="Carry", since="Mar 2022",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="rurik", slug="dota-2", region="NA", hue=100,
         peak="Immortal 6.6k", tier="Immortal", wr_n=69, queue="2 orders",
         orders=118, role="Support", since="Nov 2022",
         rating="4.7", ontime="95%", disputes="0"),
    # TFT has no head-to-head win: its equivalent metric is the top-4 rate, so
    # the row prints that and `wr_n` is the figure inside its own string. Both
    # sides of the column have to say the same number — the bar is normalised on
    # one span, and a label that disagrees with the bar is the "win rate is
    # comparable" fix undone.
    dict(handle="mera", slug="teamfight-tactics", region="EUW", hue=196,
         peak="Challenger 980 LP", tier="Challenger", wr="Top-4 68%", wr_n=68,
         queue="free", orders=76, role="Flex / tempo", since="Apr 2024",
         rating="4.9", ontime="99%", disputes="0",
         review=("Current-set comps, not last patch's. Double-up runs were the best part.",
                 "EO", 5.0, 1)),
    dict(handle="vior", slug="teamfight-tactics", region="KR", hue=160,
         peak="Challenger 1010 LP", tier="Challenger", wr="Top-4 69%", wr_n=69,
         queue="free", orders=134, role="Flex / tempo", since="Oct 2023",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="octa", slug="teamfight-tactics", region="NA", hue=20,
         peak="Challenger 940 LP", tier="Challenger", wr="Top-4 66%", wr_n=66,
         queue="1 order", orders=88, role="Fast 8", since="Jul 2024",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="pyra_tft", slug="teamfight-tactics", region="EUW", hue=318,
         peak="Master 410 LP", tier="Master", wr="Top-4 64%", wr_n=64,
         queue="free", orders=61, role="Reroll", since="Feb 2025",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="cobalt_ix", slug="overwatch-2", region="NA", hue=212,
         peak="Champion, 4520 SR", peak_full="Champion 4520 SR · NA", tier="Champion",
         wr_n=70, queue="1 order", orders=132, role="Main tank", since="Sep 2022",
         rating="4.7", ontime="94%", disputes="1",
         review=("Tank rank only, exactly as ordered, and the profile still looks like "
                 "mine afterwards.", "BR", 4.5, 7)),
    dict(handle="volk", slug="overwatch-2", region="NA", hue=24,
         peak="Champion, 4460 SR", peak_full="Champion 4460 SR · NA", tier="Champion",
         wr_n=72, queue="1 order", orders=147, role="Flex support", since="Jul 2022",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="rhyme", slug="overwatch-2", region="EU", hue=190,
         peak="Grandmaster, 4200 SR", peak_full="Grandmaster 4200 SR · EU", tier="Grandmaster",
         wr_n=68, queue="free", orders=101, role="Hitscan", since="Apr 2023",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="ilse", slug="overwatch-2", region="EU", hue=300,
         peak="Grandmaster, 4050 SR", peak_full="Grandmaster 4050 SR · EU", tier="Grandmaster",
         wr_n=66, queue="2 orders", orders=79, role="Off-tank", since="Jan 2024",
         rating="4.6", ontime="94%", disputes="1"),
    dict(handle="halden", slug="rocket-league", region="EU", hue=224,
         peak="SSL 1885 MMR", tier="Supersonic Legend", wr_n=76, queue="free",
         orders=119, role="2v2 / 3v3", since="May 2021",
         rating="4.9", ontime="98%", disputes="0",
         review=("Called rotations on voice the whole way up. I can hold the rank he "
                 "left me at, which is the point.", "FK", 5.0, 3)),
    dict(handle="dain", slug="rocket-league", region="NA", hue=140,
         peak="SSL 1820 MMR", tier="Supersonic Legend", wr_n=74, queue="free",
         orders=133, role="1v1 / 2v2", since="Jun 2022",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="mox_rl", slug="rocket-league", region="NA", hue=30,
         peak="SSL 1795 MMR", tier="Supersonic Legend", wr_n=71, queue="free",
         orders=112, role="3v3", since="Nov 2021",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="quor", slug="rocket-league", region="EU", hue=260,
         peak="GC3 1610 MMR", tier="Grand Champion", wr_n=68, queue="1 order",
         orders=96, role="2v2 / 3v3", since="Mar 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="tsuro", slug="apex-legends", region="EU", hue=6,
         peak="Predator #740", tier="Predator", wr_n=68, queue="2 orders",
         orders=64, role="Fragger", since="Oct 2024",
         rating="4.8", ontime="96%", disputes="0",
         review=("Badge order, delivered in two days with the clips to prove it.",
                 "MT", 5.0, 9)),
    dict(handle="rev_apex", slug="apex-legends", region="NA", hue=8,
         peak="Predator #610", tier="Predator", wr_n=70, queue="free",
         orders=97, role="IGL", since="Feb 2024",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="kryo", slug="apex-legends", region="EU", hue=210,
         peak="Predator #920", tier="Predator", wr_n=67, queue="1 order",
         orders=72, role="Fragger", since="Sep 2024",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="wisp_ax", slug="apex-legends", region="NA", hue=48,
         peak="Master, 41k RP", tier="Master", wr_n=66, queue="free",
         orders=58, role="Support / recon", since="Jan 2025",
         rating="4.7", ontime="94%", disputes="0"),

    # ── added roster — LoL & Valorant, EUW/EU + NA ─────────────────────────
    # PLACEHOLDER like the rest of this block (see the warning at the top of the
    # file): invented handles, ranks and figures. wr_n stays at or above WR_FLOOR.
    dict(handle="riven_ka", slug="league-of-legends", region="EUW", hue=284,
         peak="Challenger 1015 LP", tier="Challenger", wr_n=79, queue="free",
         orders=188, role="Mid lane", since="Feb 2023",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="faelan", slug="league-of-legends", region="NA", hue=118,
         peak="Grandmaster 700 LP", tier="Grandmaster", wr_n=74, queue="free",
         orders=142, role="Jungle", since="May 2023",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="otto_lux", slug="league-of-legends", region="EUW", hue=42,
         peak="Master 505 LP", tier="Master", wr_n=70, queue="1 order",
         orders=104, role="Support", since="Sep 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="vex_adc", slug="league-of-legends", region="NA", hue=350,
         peak="Challenger 985 LP", tier="Challenger", wr_n=77, queue="free",
         orders=173, role="ADC", since="Mar 2023",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="sylric", slug="league-of-legends", region="EUW", hue=200,
         peak="Grandmaster 660 LP", tier="Grandmaster", wr_n=73, queue="free",
         orders=131, role="Top", since="Jul 2023",
         rating="4.8", ontime="96%", disputes="1"),
    dict(handle="mireille", slug="league-of-legends", region="EUW", hue=312,
         peak="Master 470 LP", tier="Master", wr_n=69, queue="free",
         orders=98, role="Mid lane", since="Nov 2023",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="kaelo", slug="league-of-legends", region="NA", hue=88,
         peak="Master 445 LP", tier="Master", wr_n=66, queue="free",
         orders=71, role="Jungle", since="Feb 2024",
         rating="4.6", ontime="94%", disputes="0"),
    dict(handle="north_lol", slug="league-of-legends", region="NA", hue=222,
         peak="Grandmaster 640 LP", tier="Grandmaster", wr_n=72, queue="2 orders",
         orders=126, role="Top", since="Aug 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="avel", slug="league-of-legends", region="EUW", hue=160,
         peak="Challenger 1030 LP", tier="Challenger", wr_n=78, queue="free",
         orders=181, role="Jungle", since="Apr 2023",
         rating="4.9", ontime="99%", disputes="0"),
    dict(handle="ryse_ttv", slug="league-of-legends", region="EUW", hue=18,
         peak="Master 520 LP", tier="Master", wr_n=68, queue="1 order",
         orders=89, role="ADC", since="Jan 2024",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="dove", slug="league-of-legends", region="NA", hue=268,
         peak="Master 480 LP", tier="Master", wr_n=71, queue="free",
         orders=112, role="Support", since="Oct 2023",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="kilian", slug="league-of-legends", region="EUW", hue=74,
         peak="Grandmaster 685 LP", tier="Grandmaster", wr_n=75, queue="free",
         orders=149, role="Mid lane", since="Jun 2023",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="settmain", slug="league-of-legends", region="NA", hue=8,
         peak="Master 460 LP", tier="Master", wr_n=67, queue="free",
         orders=83, role="Top", since="Mar 2024",
         rating="4.6", ontime="94%", disputes="1"),
    dict(handle="yuna_lol", slug="league-of-legends", region="EUW", hue=330,
         peak="Challenger 995 LP", tier="Challenger", wr_n=76, queue="free",
         orders=167, role="Mid lane", since="May 2023",
         rating="4.9", ontime="98%", disputes="0"),

    dict(handle="reyna_x", slug="valorant", region="NA", hue=6,
         peak="Radiant #188", tier="Radiant", wr_n=76, queue="free",
         orders=176, role="Duelist", since="Feb 2023",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="cirq", slug="valorant", region="EU", hue=210,
         peak="Immortal 3 · 470 RR", tier="Immortal", wr_n=70, queue="free",
         orders=101, role="Sentinel", since="Sep 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="veto", slug="valorant", region="NA", hue=150,
         peak="Radiant #241", tier="Radiant", wr_n=74, queue="free",
         orders=158, role="Initiator", since="Apr 2023",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="mila_v", slug="valorant", region="EU", hue=286,
         peak="Radiant 610 RR", tier="Radiant", wr_n=73, queue="free",
         orders=139, role="Controller", since="Jun 2023",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="gale_v", slug="valorant", region="NA", hue=34,
         peak="Immortal 3 · 505 RR", tier="Immortal", wr_n=68, queue="1 order",
         orders=94, role="Duelist", since="Dec 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="sero", slug="valorant", region="EU", hue=192,
         peak="Radiant #276", tier="Radiant", wr_n=75, queue="free",
         orders=161, role="Initiator", since="Mar 2023",
         rating="4.9", ontime="98%", disputes="0"),
    dict(handle="nova_k", slug="valorant", region="NA", hue=98,
         peak="Immortal 3 · 430 RR", tier="Immortal", wr_n=67, queue="free",
         orders=79, role="Sentinel", since="Feb 2024",
         rating="4.6", ontime="94%", disputes="0"),
    dict(handle="brimm", slug="valorant", region="EU", hue=246,
         peak="Immortal 3 · 455 RR", tier="Immortal", wr_n=69, queue="free",
         orders=97, role="Controller", since="Nov 2023",
         rating="4.7", ontime="95%", disputes="0"),
    dict(handle="zeke_v", slug="valorant", region="NA", hue=356,
         peak="Radiant 655 RR", tier="Radiant", wr_n=72, queue="2 orders",
         orders=133, role="Duelist", since="Jul 2023",
         rating="4.7", ontime="95%", disputes="1"),
    dict(handle="lyric", slug="valorant", region="EU", hue=126,
         peak="Radiant #302", tier="Radiant", wr_n=74, queue="free",
         orders=147, role="Initiator", since="May 2023",
         rating="4.8", ontime="97%", disputes="0"),
    dict(handle="sova_na", slug="valorant", region="NA", hue=180,
         peak="Immortal 3 · 410 RR", tier="Immortal", wr_n=66, queue="free",
         orders=72, role="Initiator", since="Mar 2024",
         rating="4.6", ontime="94%", disputes="0"),
    dict(handle="kaya_v", slug="valorant", region="EU", hue=64,
         peak="Immortal 3 · 490 RR", tier="Immortal", wr_n=71, queue="free",
         orders=113, role="Sentinel", since="Aug 2023",
         rating="4.8", ontime="96%", disputes="0"),
    dict(handle="flux_v", slug="valorant", region="NA", hue=320,
         peak="Radiant #144", tier="Radiant", wr_n=77, queue="free",
         orders=182, role="Duelist", since="Jan 2023",
         rating="4.9", ontime="99%", disputes="0"),
    dict(handle="echo_v", slug="valorant", region="EU", hue=228,
         peak="Immortal 3 · 445 RR", tier="Immortal", wr_n=68, queue="1 order",
         orders=91, role="Controller", since="Dec 2023",
         rating="4.7", ontime="95%", disputes="0"),
]

# The page states a floor out loud; a row under it would make the page argue
# against itself. Cheaper to fail the build than to ship the contradiction.
for _b in BOOSTERS:
    assert _b["wr_n"] >= WR_FLOOR, (
        "%s is under the %d%% floor the boosters page states" % (_b["handle"], WR_FLOOR))
assert len({_b["handle"] for _b in BOOSTERS}) == len(BOOSTERS), "duplicate booster handle"

# The two roster figures the whole site quotes are COUNTED, not typed. They used
# to be hand-written and disagreed with the list underneath them the moment a
# booster was added — "34 on the board" over ten rows. Everything that says a
# number of boosters (the utility bar, the order card's "N of M free now", the
# rail's "All N boosters", the roster footer) reads these two, so counting them
# is what keeps that one claim true everywhere at once.
STATS["online"] = len(BOOSTERS)
STATS["free_now"] = sum(1 for _b in BOOSTERS if _b["queue"] == "free")

# ── booster avatars: a gaming glyph, not an initial ───────────────────────────
# The rail, the roster board and the track-order card all draw a booster inside
# the availability ring. That used to be the first letter of the handle, which
# on a 38px row reads as a placeholder and puts nine near-identical grey letters
# down one column. Each booster now gets one of these marks instead, tinted with
# their own `hue` — the same hue art.avatar() paints their profile portrait
# with, so the small avatar and the big one belong to the same person.
#
# Load-bearing:
#   * Every name here MUST be a key of build.py's `_ICONS` — build.py asserts it,
#     because a missing glyph would render an empty ring rather than fail.
#   * The pick is a pure function of the handle so the server-rendered row and
#     the one app.js draws from /api/boosters agree. `boosters.py` puts the
#     resolved name in its payload; the client never re-derives it.
#   * Availability stays the loud signal. `face_tint()` caps saturation well
#     under the ring's green/amber so a booster whose hue lands near either can
#     never be misread as a status colour — the rim and the pill own that.
FACE_GLYPHS = (
    "gamepad", "joystick", "dpad", "d20", "skull", "rocket", "flame", "potion",
    "crown", "sword", "knight", "shield-chevron", "trophy", "crosshair",
    "target", "bolt", "headset",
)


def _fnv(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h


def face_glyph(handle):
    """Which glyph this handle wears."""
    return FACE_GLYPHS[_fnv(handle) % len(FACE_GLYPHS)]


def face_tint(handle, hue=None):
    """The glyph's colour and the plate behind it, from the booster's own hue.

    `hue` is optional because the roster store's `clean_booster()` does not
    require one: a row that arrives without it would otherwise hand every such
    booster the same hue-0 red, which is the column of identical avatars this
    replaces. Falls back to a hue off the handle, so a face is always theirs.
    """
    try:
        hue = int(hue)
    except (TypeError, ValueError):
        hue = None
    if hue is None:
        hue = (_fnv(handle) >> 8) % 360
    return ("hsl(%d 40%% 68%%)" % hue, "hsl(%d 26%% 14%%)" % hue)

# ── the vetting funnel (boosters hero) ────────────────────────────────────
# The right rail of the boosters page: the evidence for the H1's claim, in the
# shape of last month's intake. It replaced a card that previewed the same five
# rows as the table 300px below it.
#
# ⚠ These three figures are CLAIMS, not decoration — same status as STATS.
# Wire them to the applications queue before launch, and if the real numbers
# are less flattering ship the real numbers: the entire argument of this page
# is that it doesn't self-report. The three rule lines under them restate
# commitments the hero paragraph already makes; a fourth line means writing the
# sentence that backs it into the paragraph first.
VETTING = dict(
    title="How someone gets on this page",
    window="30 days",
    steps=[
        ("1,840", "applied last month"),
        ("96", "trialled live on our account — five games, watched"),
        ("11", "added to the board"),
    ],
    rules=[
        ("chart-up", "%d%% win-rate floor, checked monthly" % WR_FLOOR),
        ("plug", "Ranks read from the game API"),
        ("camera", "Trial games recorded and reviewed"),
    ],
    # The application channel, stated as a strip rather than a card: on this
    # page Discord is a supporting detail, not a headline offer. Four fragments
    # rather than one sentence because the member count sits in the middle of
    # it and i18n.js matches whole text nodes — build.py assembles them around
    # the figure's own <b>.
    strip=("Applications open in the", "Discord", "queue", "players in there."),
    strip_cta="Join",
)

# ── v2 "Ashfall" page content ─────────────────────────────────────────────
HERO = dict(
    kicker="",   # empty hides the slot entirely — build.py drops the element
    line1="The rank is yours.",
    line2="The grind isn't.",
    # Three facts in the order a buyer meets them: what it costs, how fast
    # someone real picks it up, and what happens if nobody does. The claim time
    # is read from STATS rather than typed — it is the same figure the order
    # card, the stat row and the support page quote, and a hand-typed copy of it
    # here is how the site ends up advertising two different speeds.
    lede="Know your exact price in seconds. A verified booster claims your order in "
         "about %s — and until one does, every cent is refundable."
         % STATS["median_claim"].replace(" min", " minutes"),
)

# ── home-hero booster spotlight ───────────────────────────────────────────
# The right column of the home hero (design_handoff_home_hero). It used to be
# floating text on the gradient; it is now the same card shell as every other
# module on the site, so it needs a booster to be about.
#
# `handle` names one of BOOSTERS above — the name, the order count and the
# portrait are all read off that entry, so this card can never disagree with
# the roster panel or the boosters page about the same person. Only the two
# labelled figures are written here: the handoff splits one dot-separated
# string ("Challenger 1042 LP · 78% WR · EUW") into two figures with their own
# labels, and peak_full is written differently per game ("Radiant #211",
# "FPL · 27k Premier · EU"), so there is no split rule to derive.
#
# A handle that is not on the roster hides the card — the handoff's fallback
# for a month with no qualifying booster is no card, never an empty one.
#
# `cta` is the label WITHOUT the handle — build.py appends it in its own <b>,
# the way the profile page's own "Order with vantaa" button does. i18n.js
# matches whole text nodes, so baking the name into the sentence meant every
# change of `handle` needed a new fr and de string; as a fragment it is one
# key that already exists and the handle stays data.
SPOTLIGHT = dict(
    handle="vantaa",
    eyebrow="This month's #1",
    # (figure, label, label suffix) — the suffix is data (a region), kept out
    # of the label's own text node so the label still translates.
    stats=[("1042 LP", "Challenger", ""), ("78%", "Win rate", "EUW")],
    cta="Order with",
    # Left blank: build.py points it at that handle's game configurator with
    # the booster attached (?booster=<handle>), so the destination follows
    # SPOTLIGHT["handle"] and matches what the button says it does.
    href="",
)

# ── Discount codes ─────────────────────────────────────────────────────────
# The single source of truth for every code the site honours. `pricing.py`
# resolves against this and applies the discount to the *charged* amount, so a
# code advertised here always works at checkout — never advertise one that
# isn't in this dict.
#
#   pct   fraction off the computed price (0.15 = 15% off)
#   label appears as the discount line item in the order summary
#   auto  True → applied to every order with nothing to type
#   ends  ISO date shown to the buyer; purely informational, not enforced
#
# Only one code applies to an order — discounts never stack. A typed code
# replaces the auto promo when it is worth more, and is otherwise ignored, so a
# buyer can never make their price worse by entering one.
PROMOS = {
    # ⚠ The label and the date are PUBLIC COPY and they go stale on their own:
    # this read "Summer sale … ends 30 Sep" on 29 Oct, a month after its own
    # window closed, on every page of the site. Both are dictionary KEYS in
    # i18n.js ("Winter sale" and the whole string "ends 31 Jan", built by
    # PROMO below), so changing either without changing fr/de there ships the
    # bar in English to French and German readers. There is no test for it.
    "SPLIT15": dict(pct=0.15, label="Winter sale", auto=True, ends="31 Jan"),
    # Affiliate and win-back codes go here, e.g.
    # "COMEBACK20": dict(pct=0.20, label="Welcome back", auto=False, ends=""),
}

# ── Top-bar promo slot ─────────────────────────────────────────────────────
# The left cell of the utility bar on every page. Every part of it — label,
# percentage, code, end date — is read off the auto promo above, so the bar can
# never advertise a discount the checkout doesn't honour.
#
# PROMO_TEXT is the lead-in only ("<label> — <pct> off with code"): build.py
# renders the code and the end date as their own spans so it can highlight the
# code and mute the date. Set PROMO_TEXT="" to hide the slot; `href` (optional)
# makes the line a link.
PROMO_TEXT = "%s — %s off with code"
PROMO_HREF = "/games/"


def auto_promo():
    """The code applied to every order with nothing to type, or (None, None).
    First `auto` entry wins — keep at most one."""
    for code, p in PROMOS.items():
        if p.get("auto"):
            return code, p
    return None, None


def promo_pct_label(p):
    return "%g%%" % round(p["pct"] * 100, 2)


_AUTO_CODE, _AUTO = auto_promo()
_HAS_PROMO = bool(_AUTO and PROMO_TEXT)
PROMO = dict(
    tag=("-" + promo_pct_label(_AUTO)) if _HAS_PROMO else "",
    text=(PROMO_TEXT % (_AUTO.get("label", "Sale"), promo_pct_label(_AUTO))) if _HAS_PROMO else "",
    code=_AUTO_CODE if _HAS_PROMO else "",
    ends=("ends %s" % _AUTO["ends"]) if (_HAS_PROMO and _AUTO.get("ends")) else "",
    href=PROMO_HREF,
)

# ── Trustpilot ─────────────────────────────────────────────────────────────
# eSports Boost's OWN Trustpilot profile. Left empty on purpose: the badge used
# to link to trustpilot.com/review/lolepicshop.com — a different brand name than
# the one on the page — which CRO-AUDIT #3 flags as reading like a copied
# template or a scam at the highest-intent moment in the funnel.
#
# While this is empty the badge still renders, showing the rating and review
# count, but as plain text with nothing to click. Set it to the real profile and
# every badge on the site becomes a link again, in one place.
TRUSTPILOT_URL = ""

# Read off STATS, never typed. These four lines used to carry their own copies
# of the figures — so moving the rating in REVIEW_DIST left the marquee still
# scrolling the old one past the reader, which is the "one set of numbers"
# rule broken in the most visible way available.
MARQUEE = [
    "%s clients" % STATS["clients"],
    # The Trustpilot count, not the corpus count — this line names them.
    "%s on Trustpilot — %s reviews" % (STATS["trustpilot"], STATS["trustpilot_reviews"]),
    "Most orders claimed within %s" % STATS["median_claim"],
    "%s players in the Discord" % STATS["discord"],
]

# ── delivered-today feed ──────────────────────────────────────────────────
# ⚠ PLACEHOLDER, like everything else in this block: these are four invented
# orders, not the orders table. Nothing here generates traffic — build.py
# renders exactly these rows and app.js only re-labels their clocks, so the
# feed can never show a delivery that did not happen.
#
# Wire to the real source by replacing this list with the last N closed orders
# and giving each row `ts` (epoch seconds, UTC) instead of `mins`; build.py and
# app.js both prefer `ts` when it is present. Keep the list capped — the footer
# figure (STATS["closed_24h"]) carries the rest.
#
#   slug     the game in GAMES — supplies the name, and the ladder the tier
#            marks take their colour from, so the feed and the game page can
#            never tint the same rank differently
#   initial  the lettermark. Chosen, not derived: Counter-Strike 2 is "C" and
#            Marvel Rivals is "R"
#   frm/to   (tier, division) — the tier must be a rung of that game's ladder,
#            because that is what tier_color() resolves against. Division is
#            what the mark prints; "" falls back to the tier's first 2 letters
#   rating   MMR-based ladders (CS2 Premier): the mark prints the rating number
#            in a wide mark and the tier name is written out beside it instead
#   mins     minutes before now. Only a placeholder stand-in for `ts`
LIVE_FEED = [
    dict(slug="league-of-legends", initial="L", region="EUW",
         frm=("Platinum", "II"), to=("Diamond", "IV"), mins=2, booster="vantaa"),
    dict(slug="valorant", initial="V", region="NA",
         frm=("Silver", "3"), to=("Ascendant", "1"), mins=14, booster="kx_reid"),
    dict(slug="counter-strike-2", initial="C", region="EU", rating="Premier",
         frm=("13k", "13,400"), to=("19k", "19,100"), mins=38, booster="sable"),
    dict(slug="marvel-rivals", initial="R", region="NA",
         frm=("Grandmaster", ""), to=("Celestial", ""), mins=60, booster="orvo"),
]

# ⚠ Marketing claims about your own operations — legal review before shipping.
#
# `body` is signed-off copy and must not be edited or split. `callout` and
# `mechanisms` restate it as scannable proof beside the prose — they are
# labels for claims the paragraphs already make, never new claims. Adding a
# fifth mechanism means adding the sentence that backs it to `body` first.
SAFETY = dict(
    title="Why this doesn't get you banned",
    body=[
        "Anti-cheat looks for software, not skill. Every solo order runs behind an enterprise "
        "VPN matched to your region, the booster mirrors your sensitivity and crosshair, and "
        "sessions are scheduled inside the hours you normally play — so the activity pattern on "
        "the account never changes. Duo orders never touch your login at all.",
        "If a boost triggers an account review, support files the appeal and the order is refunded "
        "in full while it runs. Your name, email and payment details are never shared with the "
        "booster.",
    ],
    callout=("97%", "Client satisfaction rate"),
    # (glyph, stroke?, label) — same shape as build.py's DASHBOARD_CHIPS.
    # "globe" is a filled glyph; the other three are linework.
    mechanisms=[
        ("globe", False, "VPN matched to your region"),
        ("crosshair", True, "Your sensitivity and crosshair"),
        ("clock", True, "Played in your normal hours"),
        ("eye-off", True, "Offline the whole order"),
    ],
    # The same list again, with a note per row and the fifth mechanism `body`
    # already backs ("Duo orders never touch your login at all"). The homepage
    # gets `mechanisms` — four labels beside the prose; the guarantee page gets
    # this — prose for readers, list for scanners, per the handoff.
    #
    # ⚠ The NOTES are the one place here that says more than `body` does. Each
    # is an operational commitment falsifiable by a single bad order, and the
    # handoff flags them as needing ops sign-off before launch: confirm the VPN
    # estate really is enterprise (not consumer, not datacentre IP), that
    # settings are mirrored then restored, and that the checkout play-window is
    # actually honoured in scheduling. If one isn't true, cut that note — the
    # name alone still works, and it is `body` that carries the argument.
    measures=[
        ("globe", False, "Enterprise VPN, matched to your region",
         "Not a consumer VPN and not a datacentre IP — the login location never changes."),
        ("crosshair", True, "Your sensitivity and crosshair",
         "The booster mirrors your settings before the first game."),
        ("clock", True, "Played inside your normal hours",
         "You set the window at checkout; sessions are scheduled inside it."),
        ("eye-off", True, "Offline appearance, whole order",
         "Friends see you offline until the order closes."),
        ("users", True, "Duo never touches your login",
         "You play your own account. Nobody signs in but you."),
    ],
    # Verbatim, and not to be softened: a page arguing for honesty cannot bury
    # the one paragraph that admits the risk is not zero. Rendered as a framed
    # plate on /guarantee.html so it reads as placed rather than left over.
    disclaimer=("Boosting is against the terms of service of every game listed here. We reduce "
                "the risk as far as it can be reduced and we will not pretend it is zero, "
                "because it isn't — any competitor telling you otherwise is lying to you."),
    link=("Read the full safety policy", "/guarantee.html"),
)

# ── Discord card (right rail) ─────────────────────────────────────────────
# The headline counts the same STATS["discord"] the stat band does. The mark is
# deliberately a generic chat glyph, not Discord's logo — same trademark rule
# as the payment marks and the Trustpilot star.
# The real invite. Every "join the Discord" control on the site resolves to this
# one constant — the homepage card, the boosters-page application strip and the
# support page's invite button — so the server can be moved in one edit rather
# than by hunting three hardcoded links. It is the one external destination the
# site owns, so unlike the socials it is a real URL and not a placeholder.
DISCORD_URL = "https://discord.gg/zxHxzz46ST"

DISCORD = dict(
    label="Free to join",
    body="Free VOD reviews on Sundays, scrim pickups, and the booster application queue.",
    cta="Join the server",
    href=DISCORD_URL,
)

# Mosaic: the six titles that get a tile, plus their span. Order mirrors the
# first six of GAMES so the homepage sorts games the same way the games index
# does; the remaining three fold into the "+ 3 more" cell. The spans are
# positional (big first tile, two wide tiles) — reassign by slot, not by game.
TILE_ORDER = [
    ("league-of-legends", "tile-span-2x2 tile-big"),
    ("valorant", "tile-span-2"),
    ("marvel-rivals", ""),
    ("teamfight-tactics", ""),
    ("overwatch-2", "tile-span-2"),
    ("dota-2", ""),
]

# ⚠ Placeholder reviews — invented, not real customer testimony (see top of file).
# At least six per game so every game page fills its reviews grid. The League of
# Legends block stays first so the homepage feed reads LoL, as designed.
#
# Four entries are rated below four, and they are load-bearing: /reviews.html
# says out loud that nothing is filtered by score, offers a "3★ or less" filter
# and a "Lowest rated" sort, and an empty result behind either of those reads as
# suppression — the exact thing the sentence denies. One of them (the League 3★)
# sits inside the first twelve so the default feed is not a wall of fives. Keep
# that property when this list is replaced by the real corpus.
#
# They complain about delay, silence and a booster swap, never about a ban or a
# stolen account: an invented review must not allege a harm the service claims
# never happens.
REVIEWS = [
    # ── League of Legends ──────────────────────────────────────────────────
    dict(rank="Gold IV → Platinum II", game="LoL · EUW",
         text="Booster took it in two evenings and left notes on what I was doing wrong in my "
              "own replays. Didn't expect that part."),
    dict(rank="Silver II → Gold I", game="LoL · EUNE",
         text="First boost I've ordered where the price on the calculator was exactly what came "
              "off my card. No upsell after."),
    dict(rank="Platinum IV → Diamond IV", game="LoL · NA",
         text="Duo queue, voice on, and he called every rotation. Felt like a coaching block I "
              "happened to win LP in."),
    dict(rank="Bronze I → Silver I", game="LoL · BR",
         text="Offline appearance the whole time, so none of my friends pinged me about it. "
              "Account still reads like mine."),
    dict(rank="Emerald III → Diamond II", game="LoL · EUW",
         text="Paused it for a weekend because I wanted to play, and it was back on the board "
              "within minutes when I un-paused."),
    dict(rank="Gold III → Platinum IV", game="LoL · EUW", stars=3,
         text="Sat unclaimed for two days after I paid and I had to chase it in Discord. Quick "
              "once someone picked it up, but I'd already asked for the refund by then."),
    dict(rank="Diamond IV → Master", game="LoL · KR",
         text="They queued in my normal evening hours on a regional VPN. No login change, no "
              "weird IP flags, no drama."),
    # ── Valorant ───────────────────────────────────────────────────────────
    dict(rank="Silver 2 → Gold 3", game="Valorant · EU",
         text="Loaded my own crosshair and sens before the first game. Match history looks like "
              "I actually played it."),
    dict(rank="Bronze 3 → Silver 2", game="Valorant · NA",
         text="Duo the whole way, voice on, no drama. Paused it twice because I wanted to play "
              "and it was free within ten minutes both times."),
    dict(rank="Gold 1 → Platinum 2", game="Valorant · AP",
         text="Asked for a specific agent pool so it stayed plausible. Every game was on Jett "
              "or Raze like I requested."),
    dict(rank="Platinum 3 → Diamond 1", game="Valorant · BR",
         text="Booster was clearly Radiant-level. Watched two of the games on the stream link "
              "and it wasn't close."),
    dict(rank="Diamond 2 → Ascendant 1", game="Valorant · EU", stars=4,
         text="Ran past the ETA by a day and they refunded the difference before I even opened "
              "a ticket about it."),
    dict(rank="Ascendant 3 → Immortal 1", game="Valorant · KR",
         text="Third order with the same booster now. He knows my setup and it just gets done "
              "on the nights I book."),
    # ── Counter-Strike 2 ───────────────────────────────────────────────────
    dict(rank="13k → 19k Premier", game="CS2 · EU", stars=4,
         text="Price on the calculator was the price I paid. That's the only reason I came back "
              "a third time."),
    dict(rank="10k → 15k Premier", game="CS2 · NA",
         text="No smurf stacking, no rating farm scripts. Just clean Premier games in my own "
              "region, spread over a week."),
    dict(rank="15k → 21k Premier", game="CS2 · EU",
         text="FPL-adjacent player took it. You can tell from the demos — the aim and the calls "
              "are a different tier."),
    dict(rank="5k → 13k Premier", game="CS2 · SA",
         text="Booked it low expecting a mess and it was the smoothest order I've had. Updated "
              "after every session."),
    dict(rank="17k → 25k Premier", game="CS2 · Asia",
         text="Anti-cheat-safe patterns the whole way, no bans, no overwatch flags. Rating "
              "stuck after the boost ended."),
    dict(rank="Faceit 6 → Faceit 9", game="CS2 · EU", stars=4,
         text="Refund was pro-rated to the levels I actually gained when one match went sideways. "
              "Fair about it, no argument."),
    dict(rank="13k → 17k Premier", game="CS2 · EU", stars=2,
         text="The second booster finished it, but the first one dropped it after two days and "
              "nobody told me — I found out by opening a ticket. The refund was fair. The "
              "silence wasn't."),
    # ── Teamfight Tactics ──────────────────────────────────────────────────
    dict(rank="10 placement games", game="TFT · EUW",
         text="Placements came back Diamond IV. Ordered at 1am, claimed before I woke up."),
    dict(rank="Gold II → Platinum I", game="TFT · NA",
         text="Current-set comps, not last patch's. You could see them playing the actual meta "
              "in the match history."),
    dict(rank="Silver III → Gold I", game="TFT · EUNE",
         text="Double-up run played with me, so it doubled as a lesson on econ and when to roll. "
              "Worth it just for that."),
    dict(rank="Platinum I → Diamond III", game="TFT · BR",
         text="No bots, no scripted play. Real games, real tempo, and the LP graph moved the "
              "way you'd expect from a human."),
    dict(rank="Emerald II → Diamond I", game="TFT · EUW",
         text="Cheapest of the games I've boosted and it still came with per-session updates. "
              "Didn't feel like a budget service."),
    dict(rank="Diamond III → Master", game="TFT · KR",
         text="Booster was Challenger on the ladder and it showed in the positioning. Clean "
              "climb, no losing streaks parked on my account."),
    # ── Marvel Rivals ──────────────────────────────────────────────────────
    dict(rank="Bronze → Platinum", game="Marvel Rivals · EU",
         text="Long climb, updated after every session, and I could see the match history live. "
              "No surprises anywhere."),
    dict(rank="Silver II → Gold I", game="Marvel Rivals · NA",
         text="Hero pool respected — they stuck to the roles I actually play, so the profile "
              "didn't turn into someone else's."),
    dict(rank="Gold I → Platinum II", game="Marvel Rivals · Asia",
         text="Duo queue with voice and the booster called the whole fight every round. Learned "
              "more than the rank was worth."),
    dict(rank="Platinum III → Diamond II", game="Marvel Rivals · SA",
         text="Booked role-locked support and that's exactly what I got. Every game, no flexing "
              "onto DPS to pad the win rate."),
    dict(rank="Diamond II → Grandmaster", game="Marvel Rivals · EU",
         text="Price locked at checkout even though I ordered right before a season reset. Didn't "
              "move a cent after."),
    dict(rank="Gold III → Platinum I", game="Marvel Rivals · EU", stars=3,
         text="Got the rank, didn't get the role. I booked support only and half the games are "
              "on a duelist, so the profile doesn't read like mine any more."),
    dict(rank="Grandmaster III → Celestial", game="Marvel Rivals · NA",
         text="Celestial push was hand-matched to someone who mains my roles. Felt like the "
              "account was in the right hands the whole time."),
    # ── Dota 2 ─────────────────────────────────────────────────────────────
    dict(rank="Archon 3 → Legend 2", game="Dota 2 · SEA", stars=4,
         text="Behaviour score untouched, no reports, no weird hours. They played my usual "
              "evening slot and that was that."),
    dict(rank="Crusader 1 → Archon 4", game="Dota 2 · EU West",
         text="MMR came in right where the bracket estimate said it would. No overshoot, no "
              "surprise recalibration afterwards."),
    dict(rank="Legend 4 → Ancient 2", game="Dota 2 · US East",
         text="Calibration run played my signature heroes so the profile stayed believable. "
              "Nobody in my stack noticed a thing."),
    dict(rank="Guardian 2 → Crusader 3", game="Dota 2 · SA",
         text="Started low and nervous about it, but the updates after every session kept me in "
              "the loop the whole way up."),
    dict(rank="Ancient 3 → Divine 1", game="Dota 2 · EU East",
         text="Immortal booster who stayed in my bracket the whole time, never queued above it. "
              "Exactly what the page promised."),
    dict(rank="Divine 2 → Immortal", game="Dota 2 · China",
         text="Duo the last stretch and the rotations he called were a different game entirely. "
              "Behaviour score actually went up."),
    dict(rank="Legend 1 → Ancient 1", game="Dota 2 · EU West", stars=1,
         text="Four days, no progress, then they cancelled it on me. Full refund the same day, "
              "which is the only thing that went right. Nothing was delivered."),
    # ── Apex Legends ───────────────────────────────────────────────────────
    dict(rank="Gold → Diamond", game="Apex · NA",
         text="Refund on the last two divisions when they ran past the ETA, without me having "
              "to chase it. Rare."),
    dict(rank="Silver IV → Gold II", game="Apex · EU",
         text="Legend pool matched to mine, so the account still looks like I play it. No "
              "off-meta picks I'd never touch."),
    dict(rank="Platinum II → Diamond III", game="Apex · Asia",
         text="Duo queue on voice and the booster carried the IGL calls the whole time. Climbed "
              "and learned rotations at once."),
    dict(rank="20-bomb + 4K badge", game="Apex · NA",
         text="Booked both badges on one legend and they landed inside three sessions. Match "
              "history backs it up cleanly."),
    dict(rank="Diamond III → Master", game="Apex · SA",
         text="Re-quoted daily on the way to Master because Pred was moving, and the number "
              "never jumped after I paid."),
    dict(rank="Gold II → Platinum I", game="Apex · Oceania",
         text="OCE booster in my own region, no cross-region ping weirdness. Played my normal "
              "hours and kept me posted."),
    # ── Overwatch 2 ────────────────────────────────────────────────────────
    dict(rank="Platinum → Diamond", game="Overwatch 2 · EU",
         text="Asked for support only and that's what I got. Profile still looks like mine, "
              "which was the whole point."),
    dict(rank="Gold 3 → Platinum 1", game="Overwatch 2 · NA",
         text="Per-role SR moved on exactly the role I booked and left the others alone. Clean, "
              "no collateral on my tank rank."),
    dict(rank="Silver 2 → Gold 2", game="Overwatch 2 · Asia",
         text="Hero pool respected the whole way. It doesn't read like a different player logged "
              "in, which is why I paid for that."),
    dict(rank="Diamond 4 → Master 5", game="Overwatch 2 · EU",
         text="Duo queue, voice on, and the shot-calling alone was worth the add-on. Won more "
              "than I expected to."),
    dict(rank="Master 3 → Grandmaster 4", game="Overwatch 2 · NA",
         text="Booster was Champion on the DPS role and it showed. No lost streaks parked on the "
              "account while I wasn't watching."),
    dict(rank="Bronze → Platinum", game="Overwatch 2 · SA",
         text="Big jump and they updated after every block of games. Watched a couple on the "
              "stream link — all legit."),
    # ── Rocket League ──────────────────────────────────────────────────────
    dict(rank="Champion → Grand Champion", game="Rocket League · EU",
         text="Booster called rotations on voice the whole duo run. Honestly worth it for the "
              "coaching alone."),
    dict(rank="Gold II → Platinum I", game="Rocket League · NA East",
         text="One playlist, quoted per order like the note said, and the price never moved. "
              "Exactly the 2v2 rank I booked."),
    dict(rank="Silver III → Gold II", game="Rocket League · SAM",
         text="Started low expecting a bot farm and got real games instead. MMR held after the "
              "order finished."),
    dict(rank="Platinum I → Diamond II", game="Rocket League · NA West",
         text="Duo sessions in my own region, no lag, and the rotation callouts stuck with me "
              "well past the boost."),
    dict(rank="Diamond III → Champion I", game="Rocket League · EU",
         text="Paused mid-order for a tournament I wanted to play myself, un-paused after, and "
              "it picked straight back up."),
    dict(rank="Grand Champion I → Supersonic Legend", game="Rocket League · Oceania",
         text="SSL push handled by someone clearly at that level. Mechanics in the replays are "
              "nowhere near mine — in a good way."),
]

# Every review card carries a rating and a date. Both are placeholder like the
# copy above.
#
# `stars` defaults to 5 and is spelled out above only on the reviews that read
# as a four — a wall of identical five-star cards reads as fabricated, which is
# the opposite of what the section is for. `days` is how long ago the order
# closed; build.py turns it into a real date, so the feed ages with the build
# instead of freezing on whatever month it was written in. Newest first, one
# day apart, in the order the list is written.
# ⚠ Reviewer display names are INVENTED, exactly like the review copy above and
# the fifty booster profiles — a first name and a surname initial, assigned
# deterministically by position so a rebuild never reshuffles who said what. The
# game pages draw them beside an initials avatar. They must be replaced with the
# real corpus (or dropped) before launch, along with everything else in this
# block; see the placeholder warning at the top of this file.
_REVIEW_NAMES = (
    "Marek K.", "Dee R.", "Tomas V.", "Ilias B.", "Sanne D.", "Rafa M.",
    "Jonas L.", "Priya N.", "Emre A.", "Nils P.", "Owen T.", "Kaisa H.",
    "Bruno S.", "Lena F.", "Arto V.", "Mateo G.", "Yusuf C.", "Nora W.",
    "Pavel Z.", "Iris K.",
)


def _initials(name):
    """"Marek K." → "MK". Two letters at most; the avatar is 26px."""
    parts = [p for p in str(name).replace(".", " ").split() if p]
    return "".join(p[0].upper() for p in parts[:2]) or "?"


for _i, _r in enumerate(REVIEWS):
    _r.setdefault("stars", 5)
    _r.setdefault("days", _i + 1)
    _r.setdefault("by", _REVIEW_NAMES[_i % len(_REVIEW_NAMES)])
    _r.setdefault("initials", _initials(_r["by"]))


# ── roster: the derived half ──────────────────────────────────────────────
# Fifty boosters written out longhand would be a thousand lines of fields that
# repeat a pattern, and every one of them a place for the roster to contradict
# itself. Only the irreducible facts about a person are typed above; everything
# below is computed from them, so it cannot drift:
#
#   game / peak_full   the game's own `short` and the booster's region
#   wr                 the same figure as wr_n (TFT writes its own, see mera)
#   reviews_n          orders × the sampled review rate
#   climbs             the four ladder bands below their peak, splitting
#                      `orders` — so the profile's "Climbs delivered" card and
#                      its completed-orders table are made of the same climbs,
#                      and the card's counts add up to the stat card above it
#   review             one of this game's REVIEWS entries, picked by handle
#
# Deriving the testimonial is deliberate: the alternative is fifty *more*
# invented quotes, and these are already the site's placeholder reviews. It
# stays a placeholder either way — see the warning at the top of this file.
_BOOSTER_BY_SLUG = {g["slug"]: g for g in GAMES}

# 187 reviews against 214 delivered orders — the ratio the hand-written pair
# implied, kept so the derived figure reproduces it exactly.
_REVIEW_RATE = 187 / 214

# Descending share of a booster's orders across the four bands they work. The
# last band takes the remainder, so the four always sum to `orders` exactly.
_BAND_SHARE = (0.332, 0.294, 0.224)


def _handle_seed(handle, salt=0):
    h = 2166136261
    for c in "%s#%d" % (handle, salt):
        h = (h * 16777619 + ord(c)) & 0xFFFFFFFF
    return h


def _climb_bands(g, b):
    """The rank bands a booster actually works: the four rungs below their peak.

    A peak is a career high, so the bands END at it — a Challenger player sells
    the climbs up to Master, not the ones above their own rank. A peak above
    the ladder we sell (Challenger on a League ladder that stops at Master)
    lands on the top of the ladder, which is the same thing.
    """
    tiers = g["tiers"]
    hi = tiers.index(b["tier"]) if b["tier"] in tiers else len(tiers) - 1
    hi = max(1, hi)
    pairs = [("%s → %s" % (tiers[i], tiers[i + 1])) for i in range(max(0, hi - 4), hi)]
    if not pairs:
        return []
    total, out, spent = b["orders"], [], 0
    for i, name in enumerate(pairs[:-1]):
        n = max(1, round(total * _BAND_SHARE[min(i, len(_BAND_SHARE) - 1)]))
        out.append((name, n))
        spent += n
    out.append((pairs[-1], max(1, total - spent)))
    return out


def _pick_review(b):
    """One of this game's placeholder reviews, as (text, initials, stars, days).

    Same pool the reviews page draws from, matched on the booster's own game so
    a League profile never quotes a Valorant order. No game copy → no card:
    review_card_rail() drops it rather than rendering an empty one.

    Four stars and up, which is not score-filtering in the sense /reviews.html
    denies — that page shows every one of these. It is attribution: the low
    fixtures are complaints about an order changing hands or never being
    claimed, so printing one on a named booster's profile as *their* latest
    review invents a specific accusation against a specific person.
    """
    g = _BOOSTER_BY_SLUG.get(b["slug"])
    if not g:
        return None
    token = g["short"].lower()
    pool = [r for r in REVIEWS
            if r["stars"] >= 4
            and r["game"].split(" · ")[0].strip().lower() in (token, g["name"].lower())]
    if not pool:
        return None
    seed = _handle_seed(b["handle"])
    r = pool[seed % len(pool)]
    letters = [c for c in b["handle"].upper() if c.isalpha()][:2] or ["B"]
    return (r["text"], "".join(letters), float(r["stars"]), 1 + seed % 9)


for _b in BOOSTERS:
    _g = _BOOSTER_BY_SLUG.get(_b["slug"])
    _b.setdefault("wr", "%d%%" % _b["wr_n"])
    if _g:
        _b.setdefault("game", "%s · %s" % (_g["short"], _b["region"]))
        _b.setdefault("peak_full", "%s · %s" % (_b["peak"], _b["region"]))
        _b.setdefault("climbs", _climb_bands(_g, _b))
    _b.setdefault("reviews_n", max(1, round(_b["orders"] * _REVIEW_RATE)))
    if not _b.get("review"):
        _b["review"] = _pick_review(_b)
    assert sum(n for _, n in _b["climbs"]) == _b["orders"], (
        "%s: climb bands must add up to the order count the stat card shows" % _b["handle"])


STEPS = [
    ("01", "Configure and pay",
     "Ranks, mode, champion or agent preferences, offline appear, scheduled hours. "
     "The price never changes after checkout."),
    ("02", "A booster claims it, usually inside 20 minutes",
     "You see their rank, region, win rate and current queue before they start. "
     "Swap them once, free, no reason needed."),
    ("03", "Track every match, pause any time",
     "Match history, LP graph and chat in one dashboard. Pause from the dashboard and "
     "the account is yours again in minutes."),
]

# (glyph, stroke?, kicker, title, body, proof) — the three promises, twice:
# bare kicker/title/body in the `cards-3` shell on /games/ and the game pages,
# and with the icon tile and the proof line on /guarantee.html, which is where
# the handoff draws them. One entry per promise so the two can never disagree.
#
# The proof line is the card's receipt: a single checkable fact under a claim.
# Support's is read off STATS["reply"] rather than typed — the handoff's own
# "Median first reply 4 minutes" is flagged there as an invented figure, and
# this site already measures one.
GUARANTEES = [
    ("shield-check", True, "Guarantee", "Finished or refunded",
     "Every order ends in the rank you paid for or the money back for the part that never "
     "arrived. There is no third outcome.",
     "Refunded in full until a booster claims it"),
    ("ghost", False, "Privacy", "Nobody sees your name",
     "Boosters get a rank, a server and your play window. Your name, email and payment "
     "details never reach them, and the order needs no account.",
     "Card details stay with Stripe"),
    ("headset", True, "Support", "Answered in minutes, not days",
     "One thread per order, staffed around the clock. If an account review lands, support "
     "files the appeal for you rather than pointing you at a form.",
     "Median first reply %s" % STATS["reply"]),
]

# ── /guarantee.html — the refund policy itself ────────────────────────────
# ⚠ POLICY TEXT, not marketing copy. Every number below is a commitment the
# business is held to: 5 business days to refund, 24 hours to an automatic
# refund on an unclaimed order, 15% credit past the ETA, and the pro-rata rule.
# Legal review before shipping, and version this block rather than editing it
# in place — the checkout page's refund line must stay word-for-word with it.
#
# `{n}` in a stat label marks the one figure inside the sentence: build.py
# splits there and wraps the number in its own node, so the words around it
# stay whole translatable text nodes (see CLAUDE.md's i18n rule).
GUARANTEE = dict(
    stats=[
        ("5 days", "Refunds land back on the original payment method, no ticket needed", ""),
        ("24 hrs", "Unclaimed after payment? Refunded in full, automatically", ""),
    ],
    # (glyph, stroke?, stage, title, body). The order is the order an order
    # moves through — before a booster claims it, mid-climb, past the ETA — and
    # the first card takes the accent border because it is where most refunds
    # land. Reordering these breaks the argument.
    cases=[
        ("undo", True, "Before a booster claims it", "100% back, no reason asked",
         "One button in the order page. The money is back on the original payment method "
         "within 5 business days, and nobody will email you to ask why."),
        ("pie", True, "Started but unfinished", "Pro-rated on what wasn't delivered",
         "Divisions not climbed and wins not won are refunded at the same rate you paid for "
         "them. Gold → Diamond stopped at Platinum returns the Platinum → Diamond portion, "
         "calculated by the same formula that quoted you."),
        ("bell", True, "Past the ETA", "Your choice, and we tell you first",
         "If an order runs past its delivery window we message you before you notice: keep "
         "going with a 15% credit, swap the booster, or take the unfinished portion back."),
    ],
    # (id, question, answer). The id is a deep-link target — support sends
    # people to a specific answer ("see the ban question"), so these are a
    # public contract: rename one and the links in old tickets stop landing.
    #
    # ⚠ Three answers contradict the sales pitch on purpose: don't queue ranked
    # alongside an unpaused solo order, naming a booster means a slower start,
    # and the ToS risk is real. They are why the page is credible. Keep them.
    #
    # `{duo}` is filled from pricing.DUO_MULT in build.py — data.py cannot
    # import pricing (pricing imports data), and a typed percentage here would
    # drift from the formula the way the handoff's "35%" already has.
    faq=[
        ("play-along", "Can I play my own account while an order runs?",
         "Yes, and it costs nothing. Pause the order from the order page and the booster "
         "stops at the end of the current game; unpause and it resumes the same night if a "
         "slot is open. Playing ranked yourself while a solo order is unpaused is the one "
         "thing to avoid — two people queuing the same account is what looks abnormal, not "
         "the boost."),
        ("review-or-ban", "What happens if my account gets a review or a ban?",
         "Support files the appeal for you and the order is refunded in full while it runs, "
         "so you are never paying for an account you cannot use. Boosting still breaks every "
         "listed game's terms of service — the risk is reduced as far as it can be, not removed."),
        ("password-and-settings", "Will the booster change my password or my settings?",
         "No. Login details are used to sign in and nothing else — no password changes, no "
         "email changes, no purchases, no rune or loadout edits beyond the champions and "
         "roles you asked for. Sensitivity and crosshair are mirrored to yours, then "
         "restored. Change your password once the order closes anyway; the order page tells "
         "you when."),
        ("price", "How is the price calculated, and can it change after I pay?",
         "The price is per division crossed, so a longer climb costs more per step than a "
         "short one. It is fixed at checkout: the number on the button is the number "
         "charged, and nothing is added later. Duo adds {duo}% because the booster carries a "
         "second player, and add-ons are priced individually before you pay."),
        ("no-account", "Do I have to make an account to order?",
         "No. Orders are created against your email and you get a one-click link to follow "
         "them. Set a password afterwards if you want the dashboard to remember your orders; "
         "skip it and the link still works. Your name, email and card details are never "
         "shared with the booster."),
        ("named-booster", "Can I pick a specific booster?",
         "Yes — name one at checkout from their profile and the order waits for them instead "
         "of going to the open board. That means a slower start, so we show their current "
         "queue and slots before you commit. Leave it open and the first free booster in "
         "your bracket claims it, usually inside %s." % STATS["median_claim"]),
    ],
    # The handoff's FAQ intro claims the six are "ranked by volume over the last
    # 90 days" and flags it as invented. This order is editorial, so the
    # sentence says so instead of borrowing authority it hasn't got.
    faq_note=("The six support answers most. If yours isn't here, the thread on your order "
              "reaches a person, not a bot."),
)

# (icon, title, body) — same shape as SAFETY["mechanisms"]: the glyph belongs
# with the line it labels, so a reordered list can't hand a claim the wrong
# icon. Every one of these is a promise the shipped dashboard is held to — if
# pause takes an hour rather than minutes, this copy changes.
DASHBOARD_POINTS = [
    ("list-search", "Match-by-match history",
     "Every game your booster plays, with the LP swing, KDA and replay link."),
    ("pause-circle", "Pause on one click",
     "Want to play tonight? Pause, and the account is free within minutes."),
    ("chat", "Chat with the booster, not a queue",
     "Ask for a champion pool, a schedule, or a swap. Support reads the same thread."),
]

# ── The demo order ─────────────────────────────────────────────────────────
# One invented order, rendered twice: as the dashboard mock on the homepage and
# as the resolved order on /demo.html. It lives here rather than in either page
# because the homepage section links straight at the demo page — a buyer who
# follows "Open the demo dashboard" has to land on the same ESB-3F92K1, with the
# same five games on it, or the mock stops being evidence of anything.
#
# Same standing as STATS and REVIEWS: a placeholder, not a real order. Which is
# why the page it fills is called Demo and both renderings carry an "Example"
# pill — an order code on a page called "Track my order" reads as *your* order.
#
# Deliberately NOT stored here, because build.py derives them and they must stay
# true if these ranks move: the completion percentage (ladder distance covered),
# the days left, the W-L record, the price, and the timeline's live event.
DEMO_ORDER = dict(
    id="ESB-3F92K1",
    game="League of Legends", region="EUW", mode="Solo", booster="vantaa",
    start=("Gold", "IV"),            # where the order was bought
    at=("Platinum", "II"), lp=62,    # where the booster has got to
    target=("Diamond", "IV"),
    games=38, lp_net=412,
    # LP across the order: 13 authored points on the chart's 104-unit box, where
    # 94 is the baseline and smaller is higher. A dip early, then the climb.
    # Hand-plotted to match the story above — re-plot them if it changes.
    chart=(88, 82, 90, 74, 77, 62, 55, 64, 44, 35, 40, 22, 12),
    # The last five games, newest first. `when` is minutes ago. `champ` is the
    # tint of the portrait slot, not a tier colour: Riot's champion art is
    # licensed, so the slot ships as an abstract marker sized for a real 30px
    # portrait to drop into.
    matches=[
        dict(result="Win",  kda="11 / 2 / 9", lp="+24", when=21,  champ="#b1764c"),
        dict(result="Win",  kda="7 / 4 / 14", lp="+22", when=58,  champ="#a37ad6"),
        dict(result="Loss", kda="3 / 6 / 7",  lp="−18", when=64,  champ="#5f93de"),
        dict(result="Win",  kda="15 / 3 / 5", lp="+25", when=120, champ="#3fa06c"),
        dict(result="Win",  kda="9 / 1 / 11", lp="+21", when=181, champ="#4fb0aa"),
    ],
    # ── the order-details rail (design_handoff_track_order) ────────────────
    # Add-ons are ADDONS ids, not typed labels, and build.py prices the order
    # with them — a details row naming an upsell the quote didn't charge for is
    # the same class of bug as a hand-typed price.
    addons=("champ",),
    window="Evenings",
    # Timeline, oldest last. The live event on top is NOT stored: build.py
    # derives it from `at` and the newest match, so the first row can never
    # contradict the card beside it. `milestones` are the rank rows below it,
    # newest first — the rank is separate from the wording so it can be drawn
    # as a tier mark and the sentence around it stays translatable.
    milestones=[("Platinum", "IV", "Yesterday, 23:10")],
    claimed="4 Aug, 21:32", claim_lag=11,   # minutes between payment and claim
    placed="4 Aug, 21:21", paid_on="4 Aug",
)

# ── Per-game demo orders for the game page's "While it runs" mock ───────────
# The homepage and /demo.html render DEMO_ORDER (a League order). The game page's
# "02 While it runs" band renders the order for THE GAME BEING VIEWED, so a
# Valorant page shows a Valorant climb in RR, not a League climb in LP. Any game
# without an entry falls back to DEMO_ORDER — same as before. These are the same
# kind of placeholder as DEMO_ORDER: an invented order drawn as a product shot.
# build.py derives pct / days / record / price / timeline from the ranks, exactly
# as it does for DEMO_ORDER; unit ("RR") and queue ("Competitive") come off the
# game. Ranks must be rungs of that game's ladder.
GAME_DEMOS = {
    "Valorant": dict(
        id="ESB-7K21RA",
        game="Valorant", region="EU", mode="Solo", booster="orvo",
        start=("Gold", "1"),
        at=("Platinum", "2"), lp=64,        # RR within the current act
        target=("Diamond", "1"),
        games=41, lp_net=305,               # net RR across the order
        chart=(90, 84, 92, 78, 80, 66, 58, 67, 47, 38, 43, 26, 14),
        # Valorant match records: agent-tint slot, KDA, RR swing per game.
        matches=[
            dict(result="Win",  kda="22 / 14 / 6", lp="+24", when=18,  champ="#d05a5a"),
            dict(result="Win",  kda="18 / 11 / 8", lp="+21", when=52,  champ="#4fa3c7"),
            dict(result="Loss", kda="9 / 16 / 4",  lp="−17", when=61,  champ="#7a6cd6"),
            dict(result="Win",  kda="25 / 12 / 7", lp="+26", when=115, champ="#4fb07a"),
            dict(result="Win",  kda="16 / 9 / 11", lp="+20", when=174, champ="#c79a4f"),
        ],
    ),
}

# ── /games/ — the catalogue page — design_handoff_games_page ───────────────
# The two pieces of copy that page owns: the four service explainers (band 01)
# and the five questions asked about the catalogue rather than about one title
# (band 04). Everything else on it — prices, counts, the roster, the Discord
# size, the reply time — is read off the catalogue, the pricing engine, BOOSTERS
# or STATS by build.py. The handoff's own nine "from" prices, nine order counts,
# 78-booster figure and "3,000 in the Discord" are flagged there as invented, and
# this site already computes every one of them.
#
# `{...}` markers are figures build.py substitutes so no number is typed here:
#   {cap}   the units cap (pricing.UNIT_MAX)      {n}      titles in the catalogue
#   {coach} titles with coaching                  {cheap}  cheapest title, {cp} its price
#   {code}  the auto promo code, {pct} its cut    {dear}   dearest title,  {dp} its price
#   {lo}–{hi}  the bundle discount range
CATALOG_SERVICES = [
    ("chart-up", "Division boost",
     "Two ranks, one price. Your booster climbs from where you are to where you want to "
     "be, and the number never moves after checkout.",
     "You know the rank you want"),
    ("plus", "Net wins",
     "Priced per win above your losses, {cap} to an order. A short push when you are close "
     "and do not want to commit to a full climb.",
     "You are one division short"),
    ("target", "Placements",
     "We play up to {cap} of your season games, on a ranked account or a fresh one. The "
     "rank you land is the rank you keep.",
     "The season just reset"),
    ("monitor", "Coaching",
     "An hour with a coach from the roster, live on Discord, screen shared and recorded for "
     "you to keep. Live on {coach} of the {n} games.",
     "You want to climb it yourself"),
]

# ⚠ Two answers below are commitments, not descriptions, and each is falsifiable
# by a single order: that a booster plays exactly one game, and that there is no
# cross-game bundle. The second is a structural claim — if sales ever wants a
# cross-game discount, this answer has to change first (the handoff says so too).
# ⚠ The word is GAMES, never "titles" — the owner's own word for a catalogue
# entry. The translations already said jeux/Spiele; the English had been missed
# in six places and was finished on 2026-12-08. The ids keep "titles" in them
# because #faq-<id> is a public contract and renaming one breaks old tickets.
# Ids are a public contract: support links people at #faq-<id>, so renaming one
# breaks the links in old tickets.
CATALOG_FAQ = [
    ("titles", "Are these all the games you cover?",
     "These {n} are the ones with a live board and enough boosters to claim an order "
     "quickly. We take one-off requests on other games in Discord, but there is no page "
     "and no instant price for them — if the queue cannot claim it, we say so rather than "
     "take the money."),
    ("price-differs", "Why is {cheap} cheaper than {dear}?",
     "A division is not the same amount of work in every game. Ladders are different "
     "lengths, matches are different lengths, and one rung near the top of a ladder can "
     "cost several near the bottom of another. Each game carries its own multiplier, and "
     "it is on screen before you sign in: the cheapest single division is {cp} on {cheap} "
     "and {dp} on {dear}."),
    ("one-game", "Does one booster cover several games?",
     "No. Everyone on the board plays exactly one game, and their profile carries the peak "
     "rank, the win rate, the on-time record and the orders they have delivered on it. "
     "Somebody claiming three ladders at once is somebody we did not hire."),
    ("two-titles", "Can I order two games at once?",
     "Yes, as two orders — each gets its own booster, price and dashboard. There is no "
     "cross-game bundle, because a discount spanning two boosters would be paying one of "
     "them less."),
    # `{oneof}` is the "and the bundle is the deeper cut" clause. build.py only
    # The bundle half of this answer came off with the bundles (2026-09-09); the
    # never-stack rule it states is still the one resolve_promo() enforces for a
    # typed code, a recovery token and a mystery card alike.
    ("sale", "Do prices change during a sale?",
     "{code} takes {pct} off the whole catalogue with nothing to type — every game, every "
     "service, nothing to enter. There is only ever one discount on an order: a code you type "
     "replaces it rather than adding to it, so you always pay the better of the two, never both."),
]

FAQ = [
    ("Do I need an account to see the price?",
     "No. The calculator is on every page and needs nothing from you. You only enter an "
     "email at checkout, and only so we can send you the order link."),
    ("Can I check out without creating an account?",
     "Yes. Email, then payment. We create the order under that address and email you a "
     "one-click link to follow it. Set a password later if you want one, or never."),
    ("Is my account safe?",
     "Your booster connects through a VPN in your region, appears offline, and plays inside "
     "your normal hours. We never ask for a Riot/Steam/Blizzard recovery email, never change "
     "your password, and never queue with other customers' accounts."),
    ("What if I want to play while the boost is running?",
     "Pause it from the dashboard. The account is free within minutes and the timer stops. "
     "Resume when you're done."),
    ("What exactly is refunded, and when?",
     "In full, no questions, until a booster claims the order. After that, pro-rated on the "
     "part that hasn't been delivered — divisions not climbed, wins not won. Refunds are "
     "issued to the original payment method within 5 business days."),
    ("Solo or duo — which should I pick?",
     "Solo is faster and cheaper: the booster plays alone. Duo means you play every game "
     "with them, nobody logs into your account, and it costs 55% more for the extra time."),
    ("How fast will someone start?",
     "Median time to a claimed order last month was 18 minutes. Priority queue takes that "
     "down to about 6. If nobody claims it within 24 hours, you get a full refund "
     "automatically — you don't have to ask."),
    ("Which payment methods do you take?",
     "Cards, Apple Pay and Google Pay, all handled securely by Stripe. Crypto is coming soon. "
     "The card statement reads as a neutral merchant name, not the service."),
]

# ── /support — design_handoff_support ──────────────────────────────────────
# The contact page's content: two channels, a triage form, and a six-item FAQ.
# Kept next to GUARANTEE because their FAQs overlap (refunds, pausing, playing
# during an order) and MUST NOT diverge — same facts, different words for a
# different reader. If a policy number moves in GUARANTEE, move it here too.
#
# Two deliberate honesty edits vs the handoff, same standing as the placeholder
# note at the top of this file:
#   · the hero runs TWO stats, not three. The handoff's third, "91% closed on
#     the first reply", has no source, and its own note says to measure it or
#     drop the row. Both figures here are read from STATS, so they can't drift.
#   · the status pill is wired to the real FOOT_SUPPORT_ONLINE seam in build.py
#     rather than hard-coding a headcount ("6 on shift, EU and NA") — an
#     invented rota number of a kind nothing else on the site carries. If it
#     cannot be a live read-out, build.py degrades it to the reply time.
#
# ⚠ Two lines below are commitments this page invents and ops must confirm
# before launch (the handoff flags both): the free booster swap ("once per
# order, at no charge") in the swap FAQ, and — softened here already — the
# "we won't act on a message that contains one" password line. Where one isn't
# operationally true, cut it rather than soften it further.
SUPPORT = dict(
    # Hero stat list — (STATS key, label). The figure is read from STATS so the
    # page can't quote a different reply time or Discord size than the rest of
    # the site. Two, not three; see the note above.
    stats=[
        ("reply", "Median first reply last month"),
        ("discord", "Players in the Discord"),
    ],
    # "What to put in it" — four rows that cut a round trip out of every ticket.
    # (icon, name, note). Row 4 is the point of the list — keep it.
    include=[
        ("hash", "The order number",
         "Anything starting ESB-. It skips triage and lands with the person on that order."),
        ("target", "What you expected",
         "The rank, the date, the thing the checkout said you were buying."),
        ("image-square", "What actually happened",
         "Screenshots beat descriptions. Paste them straight into the thread."),
        ("lock-key", "Nothing else",
         "No passwords, no 2FA codes. Support will never ask for one, and won't act on a "
         "message that contains one."),
    ],
    # Topic chips. (label, needs_order, placeholder). Choosing a topic sets the
    # message placeholder — the cheapest triage on the page — and shows the
    # order-number field for the three order-related topics. Changing topic must
    # not clear what has been typed; only the placeholder changes.
    topics=[
        ("Order issue", True,
         "What the order was meant to do, and what it did instead."),
        ("Refund", True,
         "What you want refunded and why. We read the order before replying, so you can "
         "keep it short."),
        ("Booster swap", True,
         "Which order, and whether you want a reason on the record. You do not have to "
         "give one."),
        ("Before I buy", False,
         "Ask anything. Pre-sales questions sit in the same queue as everything else."),
        ("Something else", False,
         "What's going on?"),
    ],
    # Six answers, ordered by ticket volume — the first two are the majority of
    # contacts and both resolve without a human. (id, question, answer). The ids
    # are deep-link targets (support links people at a specific answer), so they
    # are a public contract: renaming one breaks the links in old tickets.
    faq=[
        ("find-order", "Where is my order? I never made an account.",
         "You do not need one. Guest orders are tracked by the link we emailed when you "
         "paid — it never expires and works on any device. Lost it? Open the order lookup, "
         "enter the address you paid with, and we send it again."),
        ("unclaimed", "Nobody has claimed my order yet.",
         "Median claim time is %s, and most of the rest go within the hour. If nothing has "
         "claimed it 24 hours after payment, the order refunds itself automatically — no "
         "ticket, no asking. Writing in before that does not move it up the board."
         % STATS["median_claim"]),
        ("refund", "Can I get a refund?",
         "In full, any time before a booster claims it. After that it is pro-rated on what "
         "has not been delivered — you keep the divisions already climbed and get the rest "
         "back. Money lands on the original payment method within 5 business days."),
        ("swap", "Can I swap to a different booster?",
         "Yes, once per order, at no charge. Ask in the order thread. The order goes back "
         "on the board and is usually re-claimed the same day; if you would rather not say "
         "why, do not — we do not ask."),
        ("play-during", "Can I play on my account while an order is running?",
         "Pause it first, from the order page. Pausing is free and resumes the same night "
         "if a slot is open. What you should not do is queue ranked alongside an unpaused "
         "solo order — two people on one account in the same queue is the fastest way to "
         "get flagged."),
        ("past-eta", "My order is past the delivery estimate.",
         "A 15% credit applies automatically once an order runs past its window, and it "
         "shows on the order page without anyone having to ask. If it is badly over, write "
         "in and we will move it to a booster who is free."),
    ],
)

LEGAL_UPDATED = "10 August 2026"


# ── the free guides landing (lead capture) ────────────────────────────────
# design_handoff_free_guides. The only page whose success metric is a list, not
# an order: two free PDFs (a League field guide and a Valorant field guide) in
# exchange for an email. Both guides are ticked by default — the second costs
# nothing to give and the card selection is a game-preference signal to store
# with the address.
#
# ⚠ PLACEHOLDER like everything else invented in this file (see top). Blocking
# for launch, specifically:
#   · the download counts, the reader rating and the three reader quotes are
#     invented; keep the delivered-boosts figure and the Trustpilot average in
#     step with STATS above, they are the same claims;
#   · every author's rank and role is invented. The names obey the site's
#     roster rule — a booster plays exactly ONE game — so the League authors are
#     League handles and the Valorant authors are Valorant handles, and none is
#     listed under two games. In production this list reads from the one roster
#     source that also feeds BOOSTERS and the profile pages;
#   · the SIX League chapter titles describe a guide that does not exist yet.
#     The Valorant guide is real (six chapters, six drills). The hero says "12
#     chapters + 12 drills" — that is 6+6 twice; do not let the count drift from
#     the artifact.
GUIDES = dict(
    # Hero stat row + reader band. Figures ride in their own nodes in build.py.
    stats=dict(downloads="14,200", chapters=12, drills=12, rating="4.8", readers="1,100"),
    # Spine colours are each guide's identity, reused on the chapter badges,
    # author tags and review tags. `key` keys the toc below and the client state.
    items=[
        dict(key="lol", game="League of Legends", short="League", initial="L",
             title="The League field guide", cover_title="Win the lane you already won.",
             note="Iron to Diamond · wave control, roams, objectives", accent="#5f93de"),
        dict(key="val", game="Valorant", short="Valorant", initial="V",
             title="The Valorant field guide", cover_title="Stop losing rounds you already won.",
             note="Iron to Ascendant · crosshair, economy, retakes", accent="#c8577a"),
    ],
    # Six chapters each, every one ending in a drill. ⚠ the League six are titles
    # for an unwritten guide.
    toc=dict(
        lol=[
            ("01", "Wave control", "Freeze, slow-push, crash — and which one the minute demands."),
            ("02", "Trading, not fighting", "Why the lane is won by who spends time better, not who hits harder."),
            ("03", "Roams that pay", "The three windows where leaving lane gains more than it costs."),
            ("04", "Objectives as maths", "Dragon, herald and the setup that starts 40 seconds early."),
            ("05", "Six habits that cap your rank", "Each with the tell you can spot in your own replays."),
            ("06", "The climb plan", "Twelve ranked games a week, structured."),
        ],
        val=[
            ("01", "Crosshair placement", "Where the dot sits before you peek, not after."),
            ("02", "Economy you can trust", "When to force, when to save, and why the half-buy loses."),
            ("03", "Retakes and the four-second rule", "Most retakes are lost before anyone shoots."),
            ("04", "Utility that buys space", "Smokes and flashes as currency."),
            ("05", "Six habits that cap your rank", "Each with the tell you can spot in your own VODs."),
            ("06", "The climb plan", "Twelve ranked games a week, structured."),
        ],
    ),
    # Seven authors across two games. `game` is "League" or "Valorant" — it tints
    # the tag and must not put one handle under both.
    authors=[
        dict(name="vantaa", initial="V", meta="Challenger 1042 LP · Mid", game="League"),
        dict(name="kirona", initial="K", meta="Grandmaster 604 LP · Jungle", game="League"),
        dict(name="draeg", initial="D", meta="Master 388 LP · Top", game="League"),
        dict(name="calla", initial="C", meta="Radiant 412 RR · Duelist", game="Valorant"),
        dict(name="nyx", initial="N", meta="Immortal 3 · Controller", game="Valorant"),
        dict(name="perko", initial="P", meta="Immortal 2 · Sentinel", game="Valorant"),
        dict(name="tovi", initial="T", meta="Radiant 388 RR · Initiator", game="Valorant"),
    ],
    # ⚠ Invented reader testimonials. `game` tints the tag so both audiences see
    # themselves.
    quotes=[
        dict(name="Marek K.", initials="MK", rank="Gold 2 → Platinum 3", game="Valorant",
             body="The economy chapter alone was worth it. I was force-buying every second round and "
                  "losing the round after. Stopped doing that and climbed a full rank in three weeks."),
        dict(name="Dee R.", initials="DR", rank="Silver II → Gold IV", game="League",
             body="The wave control chapter rewired how I think about lane. I had been shoving every "
                  "wave without knowing why, and the freeze section explained what that was costing me."),
        dict(name="Tomas V.", initials="TV", rank="Platinum 1 → Diamond 2", game="Valorant",
             body="The six habits chapter called me out on three of them. Uncomfortable read, which is "
                  "probably the point."),
    ],
    # Five, single-open. Q1 answers motive (the objection on a page asking for
    # data is "why is this free", not price); Q2 answers the take-both question
    # the two-guide format creates. ids are stable deep-link anchors.
    faq=[
        ("free", "Is it actually free, or free-ish?",
         "Free. There is no card, no trial, and no upsell inside either PDF. We publish them "
         "because a player who improves is a player who stays in the game, and some of them buy a "
         "boost or a coaching hour later. That is the whole business case."),
        ("both", "Can I take both?",
         "Yes, and most people do — both are ticked by default. They arrive as two attachments in "
         "one email, so taking the second one costs you nothing extra, not even another form."),
        ("email", "What do you do with my email?",
         "Send you the guides. If you tick the box, one email a month with new guides and patch "
         "notes. We never sell or rent the list, and one click unsubscribes — the link is in every "
         "email, not buried in a preference centre."),
        ("rank", "What rank are these written for?",
         "Iron through Diamond for League, Iron through Ascendant for Valorant. The early chapters "
         "do most of the work at lower ranks; the habit and objective chapters matter more once you "
         "are past Platinum."),
        ("need-boost", "Do I need to buy boosting to use them?",
         "No, and neither guide mentions our services beyond one line on the last page. If you would "
         "rather someone else did the climbing, that is a different page on this site — this one is "
         "for doing it yourself."),
    ],
)
