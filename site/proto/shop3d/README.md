# The 3D shop — four corners, one game each

A shop floor you arrive at, with four counters. Each counter is a GAME, with a
hero of our own behind it as the vendor.

⚠ **The 3D is the SCENE. The controls are ordinary.** The first build made the
rank picker a 3D crystal you dragged — a hidden gesture nobody discovers and
nobody can work on a trackpad. Ranks are now two labelled dropdowns (tier +
division) an end, in a panel that also shows the climb, the queue, the server,
the price, what it was, the saving, the delivery time, what is included and the
payment methods. The crystals are a READOUT of what the dropdowns say; tapping
one takes you to its dropdown. Do not put a gesture back in front of the order.

    python3 -m http.server 4399 --directory site/proto/shop3d
    open http://localhost:4399/

## It does not touch the live site

Nothing here is imported by `build.py`, `app.js` or `site.css`, and nothing in
`site/` imports anything here. `gen_data.py` only READS the engine. Delete this
folder and the shop is exactly as it was.

## The four corners

League of Legends · Valorant · Marvel Rivals · Counter-Strike 2 — the first four
of `D.POPULAR_SLUGS`, which is the business's own editorial ranking, so the
corners are not a fresh opinion about what matters.

## ⚠ The vendors are OURS

League champions, Valorant agents, Marvel heroes and CS operators are publisher
IP, and this is a paid shop for a service that breaks those publishers' terms —
the same line the ad films hold. Each vendor is built from primitives to the
GENRE of its corner (a caster with a staff, a visored operative, a caped figure,
a helmeted operator) and tinted with that game's own `hue` from `data.py`.

## The store way, not the website way

* **The options are objects on the counter** — a lens (watch your booster play,
  free), chevrons (priority order), a padlock (solo only queue) or a dial (play
  on your schedule). Pick one up and it lifts, lights and joins the receipt.
  The queue decides which of the last two is on the counter, exactly as the
  live site's mode-conditional pair does.
* **The proof is signage on the stall wall** — the rating and its review count,
  customers served, and the money-back promise — not a list in a sidebar.
* **Each counter is a stall** with its own side walls, so the one you walked up
  to is the one you are looking at.
* ⚠ **An option's cost is READ from the engine, never re-derived.** An add-on is
  a percentage of the UNROUNDED boost, so computing it from the rounded figure
  on screen is a dollar out — which on the live site is `client_total` refusing
  a valid order. `ac` in each price cell is the engine's own delta per option.
  Verified: boost + priority + solo queue − sale = $94, which is what
  `pricing.quote()` charges for that order.

## What is real

* **Every price, saving and ETA**, dumped from `pricing.quote()` for all four
  ladders × both queues. CS2 quotes its real Premier ratings (5k → 16k), Rivals
  its real tiers (Silver II → Grandmaster III).
* **Every ladder**, its tiers and their colours, from `data.py`'s `tier_color()`.
* **One climb per game.** Ranks never carry across ladders — the same rule
  `esb.order.g.<slug>` keeps on the live site.
* **Each counter's own boosters.** A counter shows a booster of ITS game or none
  at all; it never borrows another ladder's roster, which is the rule
  `page_game()` keeps. Tap the vendor for the next one on shift.
* **Clamp the end you touched**, never the other one.
* **The vendor greets you** when you walk up, their head follows your pointer,
  and they carry their corner's colour. Tap them for the next booster on shift.
* **The fallback.** No WebGL or `prefers-reduced-motion` and the flat picker —
  game, from, to — is the shop. It still sells.

## What is still a prop

* **The hand-off.** "Start the climb" writes the real `esb.order.*` records, but
  from this port it is a different origin, so it only lands once the page sits
  on the site.
* **The roster is a snapshot** baked in at generation time; the live one is
  `/api/boosters`.
* **No accounts and no coaching counter** yet — four corners are four games.

## Known rough edges

* The vendor's name card can overlap the vendor at some window sizes.
* The vendors are silhouettes, not characters — no faces, no animation beyond
  an idle and a look-up.
* Nothing is keyboard-reachable except the flat picker and ↑/↓ at a counter.
* 171 KB of price matrix and 647 KB of three.js, neither measured on a real
  mid-range phone.
