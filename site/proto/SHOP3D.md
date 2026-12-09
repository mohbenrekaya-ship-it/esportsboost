# The 3D shop — the interactive order screen

The idea: a virtual shop for gamers, where the fun and the sale are the SAME act.
Decided with the owner 2026-12-08. Not built yet — this is the brief.

## The one principle

**The enjoyment sits ON the path to the order, never beside it.** No mini-game, no
wheel, no world to wander before you may buy. The thing the visitor already has to
do — set their current rank, set their target, see the price — IS the 3D screen.
A detour entertains and then sends them to paperwork; the mystery card was a mild
version of that and is switched off.

## Scope: ONE screen, not a walkable floor

A single 3D order screen that routes into the pricing engine and checkout that
already exist. Not a space you move around: movement means collision, mobile
controls, several characters, weeks of work, and it is where these projects die.
The existing pages stay untouched, so this cannot break the shop.

## ⚠ The characters are ORIGINAL. Never League champions.

Riot's champions are copyrighted characters, and this is a paid shop for a service
that breaks Riot's terms — a takedown, and in Meta ads a risk to the AD ACCOUNT,
not just the asset. Same line the films already hold (no gameplay, no champion art,
our own winged orb instead of tier emblems). Start with ONE rim-lit figure of our
own, backlit and low-fidelity on purpose — a silhouette reads as a character at a
fraction of the cost. A cast we own is also the site's own argument: real people
play your account.

## What it reuses (this is a port, not a start from zero)

- `site/tools/films/_batch3/stage3d.py` — the lit stage: ember key (`--ember-lit`),
  diamond rim, fog, sky sphere, embers, deterministic `hash(i, seed)`.
- `site/tools/films/_batch5/scenes3d.py` — `ladder` (rungs igniting bottom to top),
  `meter` (a column filling, going over the top), `roster` (a ring of players, one
  lifting out). The ladder scene IS this screen's geometry.
- `three.module.js`, already vendored per film project. CSP is `script-src 'self'`
  — self-hosting it needs no `vercel.json` change and no CDN.
- `pricing.quote()` for every figure. The 3D layer never owns a price.
- `?booster=<handle>` already carries a named booster into the configurator and
  already charges nothing extra.
- `/api/boosters` for live free/busy, so the figure's availability is a real fact.

## The interaction

Two draggable handles on a vertical tier track — the same two-handle contract
`data-rail` already uses on the Best Sellers band. Drag the top handle up: the
rungs between ignite one by one, the price counts with it, the ETA follows. Hover
a rung and it brightens and names itself. Camera parallax on pointer move. The
figure stands at the base of the track, idle, rim brightening as the climb grows.
One ember button: "Start the climb" → the existing checkout, price already set.

Clamp the end the user touched and never move the other one — Bronze IV → Bronze III
must stay orderable. Same rule as every other rank control on the site.

## Fail-safe, or it is a conversion risk rather than a test

No WebGL, a low-power device, a crawler, `prefers-reduced-motion` → serve today's
page. The 3D screen is an enhancement on a shop that already works server-rendered,
exactly as `initAccounts()` and `initOrderStep()` are. Budget: interactive under
~2.5s on a mid Android, assets under ~2.5MB, because most paid traffic is a phone
at 375px.

## How we will know if it works

It cannot be judged by before/after on paid traffic. There is no split-test seam in
the build today — no variant assignment anywhere in `build.py`, `app.js` or
`serve.py`. Build it first: a bucket cookie at the edge in `middleware.js` (already
fronting every document request), shipped into the analytics beacon as a dimension,
one breakdown in `insights.py`. A day's work, and it makes every future idea
answerable instead of a matter of taste.
