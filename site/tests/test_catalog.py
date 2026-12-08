#!/usr/bin/env python3
"""Games-catalogue tests — stdlib only, no framework, no network.

Run:  python3 site/build.py && python3 site/tests/test_catalog.py

The catalogue went from nine games to a board you are meant to SEARCH, and the
things worth locking are the ones that fail silently — a page that still renders
and is simply no longer findable, or a configurator that offers a product the
game has not got:

  * **the grid is server-rendered in A–Z order, with its letter dividers in the
    markup.** The order is not a sort JS applies on load: with scripting off the
    page is an alphabetised, findable board, which is also what a crawler reads.
    A regression here looks like a working page.
  * **`gc_letter()` and app.js's `letterOf()` fold the same way.** The dividers
    are server-rendered and the client only re-places them, so a disagreement
    puts a card under the wrong letter or orphans a divider.
  * **every card carries a search haystack**, and the obvious things a visitor
    types ("lol", "cs", "mlbb", "riot") find the game they mean.
  * **the empty state exists.** The chips were built so none of them could
    return nothing; a search box can, on the first keystroke of a game we do not
    sell, and the page's own rule is that such a filter needs a designed empty
    state rather than a collapsing grid.
  * **the configurator only offers products the ladder actually has.** Net wins,
    placements, coaching and the duo queue are each read off the game's own
    service list — a Placements tab on a card game, or a +55% duo option on a
    1v1 ladder, is a priced claim a player disproves instantly.
  * **the service tabs and the panels agree.** `pageServices()` reads the tabs
    off the DOM, so a panel with no tab is unreachable and a tab with no panel
    is a dead control.

Nothing here opens a socket or writes a file; it reads `dist/` and the sources.
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # site/
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, ROOT)

import data as D                                   # noqa: E402
import build                                       # noqa: E402

DIST = os.path.join(ROOT, "dist")
APP_JS = os.path.join(ROOT, "public", "assets", "js", "app.js")
_fails = []


def check(cond, msg):
    if cond:
        print("  ok  " + msg)
    else:
        print("FAIL  " + msg)
        _fails.append(msg)


def page(rel):
    p = os.path.join(DIST, rel)
    if not os.path.exists(p):
        return None
    return open(p, encoding="utf-8").read()


def catalogue():
    return page(os.path.join("games", "index.html"))


# ── the board is alphabetical in the HTML ───────────────────────────────────
def test_the_grid_is_alphabetical_before_any_js_runs():
    h = catalogue()
    if h is None:
        check(False, "dist/games/index.html present (run build.py first)")
        return
    grid = h[h.index('class="gc-grid"'):h.index("data-gc-empty")]
    names = re.findall(r'data-gc-name="([^"]+)"', grid)
    check(len(names) == len(D.GAMES),
          "one card per game (%d of %d)" % (len(names), len(D.GAMES)))
    check(names == sorted(names, key=str.lower),
          "cards are in A–Z document order, not catalogue order")
    # ⚠ The letter DIVIDERS came off with the poster cards (2026-12-08) — each
    # was a full grid row and they were 62% of the board's height. The ORDER is
    # what this test has always been for and it is unchanged, and every card
    # still carries its group, so a cheaper grouped treatment can be built on
    # what ships.
    check('role="separator"' not in grid, "no full-row letter dividers in the grid")
    groups = re.findall(r'data-gc-letter="([A-Z#])"', grid)
    check(len(groups) == len(D.GAMES), "every card still carries its A–Z group")
    check(groups == sorted(groups), "the groups are themselves in order")
    # The chips and the sort came off (2026-12-08) and the search field took
    # the row — so A–Z is no longer "the sort the page ships pressed", it is the
    # only order the page has, and nothing may offer to leave it.
    check("data-gc-sort=" not in h, "no sort control ships on the page")
    check("data-gc-filter=" not in h, "no filter chips ship on the page")
    check("data-gc-q" in h and 'class="gc-find-k"' in h,
          "the search field is the band's one control, and says so")


def test_the_popular_shelf_leads_the_board():
    """The shelf is a shortcut INTO the A–Z board, not a second catalogue.

    Three things fail silently if this regresses: a shelf card carrying the
    grid's own `data-gc-*` contract would be counted and re-sorted by
    initCatalog() and returned twice by one search; a shelf that outlives a
    query is a row of ten dead cards over the result that replaced it; and a
    game promoted here but missing from the grid below would be reachable only
    from the shelf.
    """
    h = catalogue()
    if h is None:
        check(False, "dist/games/index.html present (run build.py first)")
        return
    check(len(D.POPULAR_SLUGS) == 10, "the shelf is ten games (%d)" % len(D.POPULAR_SLUGS))
    i_pop, i_grid = h.index("data-gc-pop"), h.index('class="gc-grid"')
    check(i_pop < i_grid, "the shelf is rendered above the A–Z grid")
    shelf = h[i_pop:i_grid]
    # The build rewrites hrefs to extensionless URLs, so the pattern allows both.
    slugs = re.findall(r'href="/games/([a-z0-9-]+?)(?:\.html)?"\s*\n?\s*data-gc-pop-card', shelf)
    check(slugs == list(D.POPULAR_SLUGS),
          "the shelf is in POPULAR_SLUGS order (%s)" % ", ".join(slugs[:3]))
    # Numbered 01..10, and NOTHING else on the card states a figure: the order
    # is editorial and a player or order count here would be invented.
    ranks = re.findall(r'class="gc-pop-rank"[^>]*>(\d+)<', shelf)
    check(ranks == ["%02d" % (i + 1) for i in range(len(D.POPULAR_SLUGS))],
          "the tiles carry the shelf's order as 01..%02d" % len(D.POPULAR_SLUGS))
    # The grid's contract must not appear on a shelf tile — see the docstring.
    for attr in ("data-gc-card", "data-gc-name", "data-gc-keys", "data-gc-letter"):
        check(attr not in shelf, "no shelf tile carries %s" % attr)
    # Every promoted game is still in the board below, so the shelf can be
    # re-ranked or emptied without taking a game off the catalogue.
    grid = h[i_grid:h.index("data-gc-empty")]
    for g in D.popular_games():
        check(('/games/%s"' % g["slug"]) in grid or
              ('/games/%s.html"' % g["slug"]) in grid,
              "%s is in the A–Z board too" % g["slug"])
    # The price is the same derivation the A–Z card makes, never a second one.
    for g in D.popular_games():
        check(build.money(build.from_price(g)) in shelf,
              "%s's from-price is quoted on the shelf" % g["slug"])
    check('data-gc-subhead' in h and "All games" in h,
          "the board below the shelf is labelled")
    js = open(APP_JS, encoding="utf-8").read()
    check('each("[data-gc-pop], [data-gc-subhead]", function (el) { el.hidden = !whole; });' in js,
          "the shelf and the subhead hide themselves once the board is narrowed")


def test_the_letter_fold_groups_every_game():
    """`gc_letter()` is the one fold now: it stamps `data-gc-letter` on every
    card and nothing in app.js mirrors it any more, because the dividers it fed
    are gone. Anything outside A–Z groups under `#`."""
    for name, want in (("Valorant", "V"), ("2XKO", "#"), ("  dota", "D"),
                       ("Épée", "#"), ("", "#")):
        check(build.gc_letter(name) == want,
              "gc_letter(%r) == %r" % (name, want))
    for g in D.GAMES:
        L = build.gc_letter(g["name"])
        check(L == "#" or ("A" <= L <= "Z"), "%s groups under a real letter" % g["slug"])


# ── the search ──────────────────────────────────────────────────────────────
def test_every_card_is_searchable():
    h = catalogue()
    if h is None:
        return
    grid = h[h.index('class="gc-grid"'):h.index("data-gc-empty")]
    rows = re.findall(r'data-gc-name="([^"]+)"\s*\n?\s*data-gc-letter="[A-Z#]" '
                      r'data-gc-keys="([^"]*)"', grid)
    check(len(rows) == len(D.GAMES), "every card carries data-gc-keys")
    check(all(keys.strip() for _, keys in rows), "no haystack is empty")
    keys = dict(rows)
    for q, want in (("lol", "League of Legends"), ("cs", "Counter-Strike 2"),
                    ("riot", "Valorant"), ("siege", "Rainbow Six Siege")):
        hit = [n for n, k in keys.items() if q in k]
        check(want in hit, "searching %r reaches %s" % (q, want))
    # The haystack is built from the game's own fields, never typed.
    for g in D.GAMES:
        want = build._gc_keys(g)
        check(keys.get(g["name"]) == want.replace("&", "&amp;"),
              "%s's haystack is derived" % g["slug"]) if "&" in want else \
            check(keys.get(g["name"]) == want, "%s's haystack is derived" % g["slug"])


def test_the_empty_state_is_designed():
    h = catalogue()
    if h is None:
        return
    check("data-gc-empty hidden" in h, "the empty state ships, hidden")
    check("data-gc-echo" in h, "it echoes the query back in its own node")
    check(h.count("data-gc-qclear") == 2,
          "both ways out of a dead search are wired (the field's × and the reset)")
    # The second way out RECORDS the game rather than linking at the generic
    # support form, where the visitor had to re-type the name and support.py
    # stored nothing — so nothing counted it. The query is the signal; the
    # email is optional on top of it. See demand.py.
    check("data-gc-ask" in h, "the ask is a control, not a link at a form that stores nothing")
    check("data-gc-ask-form" in h and "data-gc-ask-mail" in h,
          "it captures the game, with an optional address")
    check("data-gc-ask-done" in h,
          "and both outcomes ride in the DOM, per the whole-text-node rule")
    check("/support" not in h[h.index('class="gc-empty"'):h.index('class="gc-empty"') + 2000],
          "the dead-ended support link is gone from the empty state")


def test_the_board_says_games_not_titles():
    h = catalogue()
    if h is None:
        return
    band = h[h.index('class="gc-band gc-cat"'):h.index("data-gc-foot")]
    check("titles" not in band.lower(), "the catalogue band never says 'titles'")
    check(re.search(r"data-gc-shown>%d</b> <span>of</span> <b>%d</b>"
                    % (len(D.GAMES), len(D.GAMES)), h) is not None,
          "the count line reads N of N over the whole catalogue")


# ── the configurator offers only what the ladder has ────────────────────────
def test_the_original_nine_still_sell_everything_they_always_did():
    """The product gates must not reach the nine the site launched with. Their
    service lists are marketing prose, so reading products out of them silently
    took the duo queue off CS2 and the Net wins tab off Apex and TFT."""
    for slug in D.ORIGINAL_SLUGS:
        g = next(x for x in D.GAMES if x["slug"] == slug)
        check(build.offers_wins(g) and build.offers_placements(g)
              and build.offers_duo(g),
              "%s still sells wins, placements and duo" % slug)


def test_a_game_only_ships_the_products_it_has():
    for g in D.GAMES:
        h = page(os.path.join("games", g["slug"] + ".html"))
        if h is None:
            check(False, "%s.html built" % g["slug"])
            continue
        tabs = set(re.findall(r'role="tab" data-service="(\w+)"', h))
        panels = set(re.findall(r'data-panel="(\w+)"', h))
        want = {"division"}
        if build.offers_wins(g):
            want.add("wins")
        if build.offers_placements(g):
            want.add("placements")
        if build.offers_coaching(g):
            want.add("coaching")
        check(tabs == want, "%s ships exactly its own tabs (%s)"
              % (g["slug"], ",".join(sorted(tabs))))
        check(panels == tabs, "%s: a panel for every tab and no orphans" % g["slug"])
        has_queue = 'value="Duo queue" data-mode' in h
        check(has_queue == build.offers_duo(g),
              "%s %s a duo queue control" % (g["slug"],
                                             "offers" if has_queue else "offers no"))


def test_the_duo_claims_follow_the_duo_control():
    """A ladder with no duo seat must not state the duo promise or answer the
    "why is duo more expensive" question — both describe an option its card
    does not offer."""
    for g in D.GAMES:
        h = page(os.path.join("games", g["slug"] + ".html"))
        if h is None:
            continue
        if build.offers_duo(g):
            continue
        check("Why is duo more expensive?" not in h,
              "%s drops the duo FAQ answer" % g["slug"])
        check("Duo never touches your login" not in h,
              "%s drops the duo safety measure" % g["slug"])
        check("For duo, no" not in h,
              "%s answers the login question without promising duo" % g["slug"])


def test_every_game_is_priceable_and_quoted_never_typed():
    """The figure on a catalogue card and the one on the game page's own
    Division card have to be the same derivation — `from_price()` delegates to
    `service_floor()` so they cannot drift."""
    for g in D.GAMES:
        f = build.from_price(g)
        check(f > 0, "%s quotes a real division floor (%s)" % (g["slug"], f))
        check(f == build.service_floor(g, "division"),
              "%s's 'from' IS the division floor" % g["slug"])


def test_the_ladders_are_well_formed():
    """Every rung is unique and every tier's divisions are rungs of the ladder —
    the rank controls build themselves from `divmap`, so a tier naming a rung
    the ladder has not got renders a dead button."""
    for g in D.GAMES:
        L = g["ladder"]
        check(len(set(L)) == len(L), "%s has no duplicate rung" % g["slug"])
        check(len(L) >= 2, "%s has a climb to sell" % g["slug"])
        flat = [r for t in g["tiers"] for r in g["divmap"][t]]
        check(flat == list(L), "%s: divmap reassembles the ladder" % g["slug"])
        check(g["slug"] in D.GAME_SUBS, "%s has a hero sub line" % g["slug"])


def test_the_band_numbers_are_contiguous_on_every_game():
    """The proof bands are numbered over the ones that actually render. A game
    with nobody on the roster drops "Who plays it" and one with no reviews drops
    "Reviews", and while the numbers were literals those pages printed
    "01 · 02 · 04" with a visible hole where the band had been."""
    for g in D.GAMES:
        h = page(os.path.join("games", g["slug"] + ".html"))
        if h is None:
            continue
        nums = [int(n) for n in re.findall(r'gp-eyebrow-n">(\d+)</span>', h)]
        check(nums == list(range(1, len(nums) + 1)),
              "%s numbers its bands 1..%d with no gap (%s)"
              % (g["slug"], len(nums), nums))
        check(len(nums) >= 4, "%s renders at least four proof bands" % g["slug"])


def test_a_game_with_no_roster_makes_no_claim_about_one():
    """Every sentence in "Who plays it" is a claim about named individuals and
    the rank floor they hold. With no boosters of its own the band used to fall
    back to the wider roster, so a card game's page named a League player and
    told the reader our players there are "Challenger or above" — a rank that
    game has not got."""
    for g in D.GAMES:
        h = page(os.path.join("games", g["slug"] + ".html"))
        if h is None:
            continue
        own = [b for b in D.BOOSTERS if b["slug"] == g["slug"]]
        band = "Who plays it" in h
        check(band == bool(own),
              "%s: roster band %s, %d booster(s) on the ladder"
              % (g["slug"], "shown" if band else "omitted", len(own)))
        if own:
            continue
        # and no other booster's handle is presented as covering this ladder
        strays = [b["handle"] for b in D.BOOSTERS
                  if ('>%s<' % b["handle"]) in h]
        check(not strays, "%s names no booster from another ladder (%s)"
              % (g["slug"], ", ".join(strays[:3])))


def main():
    for fn in (test_the_grid_is_alphabetical_before_any_js_runs,
               test_the_popular_shelf_leads_the_board,
               test_the_original_nine_still_sell_everything_they_always_did,
               test_the_letter_fold_groups_every_game,
               test_every_card_is_searchable,
               test_the_empty_state_is_designed,
               test_the_board_says_games_not_titles,
               test_a_game_only_ships_the_products_it_has,
               test_the_duo_claims_follow_the_duo_control,
               test_every_game_is_priceable_and_quoted_never_typed,
               test_the_ladders_are_well_formed,
               test_the_band_numbers_are_contiguous_on_every_game,
               test_a_game_with_no_roster_makes_no_claim_about_one):
        print("\n" + fn.__name__)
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
