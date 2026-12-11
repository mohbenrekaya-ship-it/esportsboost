# The Arena shop — `design_handoff_arena_shop`, built

An explorable 3D storefront. You walk a third-person avatar round a neon arena,
up to one of six game booths, configure a boost at **the real prices**, and pay
at the cashier in the middle of the room.

It is an **experiment, parallel to the shop**, exactly as the handoff intends it
("a live A/B experiment alongside the classic shop"). Nothing in `site/` is
touched, nothing here is in the sitemap, and the page carries `noindex`.

```bash
python3 -I site/proto/arena/gen_data.py     # re-read the catalogue + prices
# then the `arena` entry in .claude/launch.json  →  http://localhost:4398
```

Re-run `gen_data.py` after **any** re-price, exactly as you would restart
`serve.py`: the prices are baked into `assets/arena.json` at generation time.

---

## What is real

Everything about the product, and that is the point of the build:

| | where it comes from |
| --- | --- |
| the six games, their ladders, every rung | `data.py` — the catalogue |
| every price, every ETA | `pricing.quote()`, precomputed per order |
| which products a booth sells | `offers_wins()` / `offers_placements()` / `offers_coaching()` / `offers_duo()` |
| the add-ons and what each costs | `D.ADDONS` + the engine's own per-add-on delta |
| coaching | `D.COACHES` × `D.COACH_PACKS`, the engine's booking branch |
| the "from $N" on every booth and pill | `service_floor()` |
| roster counts, reviews, the delivered feed | `D.BOOSTERS`, `D.REVIEWS`, `D.LIVE_FEED` |
| the rating and its distribution | `D.STATS`, `D.REVIEW_DIST` |

⚠ **The handoff's pricing formula is NOT used.** It ships one — *"Climb: Σ over
divisions from × (1 + tierIndex × 0.55)… Duo ×1.4, Priority ×1.2, Stream ×1.1"*
— and flags the whole lot as placeholder. It disagrees with the engine on every
figure: duo is ×1.55 here, priority is +15% and the screen share is **free**.

⚠ **No figure in this prototype is typed.** The handoff hard-codes `4.9`,
`12,400+`, `41 ORDERS CLOSED IN 24H` and a `97% SATISFIED` that nothing on this
site backs. They are read off `D.STATS` and passed into the scene as `copy` /
`brand`; `97% SATISFIED` is gone, because there is no such number to read.

## Putting it on esportsboost.com

Copy this folder to `dist/arena/` after a build and it is served at `/arena/`.
Two things decide whether that is safe, and both are switches rather than
guesses:

- ⚠ **`<meta name="esb-checkout">` IS THE ONE THAT MATTERS.** Empty, the arena
  keeps its own checkout — which mints an order number with `Math.random()`
  and does nothing else. Set to `/checkout.html`, the Checkout button instead
  writes the configuration into **`esb.order.v1`**, the key `app.js` already
  uses for this hand-off, and sends the buyer to the site's own checkout,
  where `payments.build_session()` re-prices the order server-side and refuses
  any total the page did not show. **The arena never touches money.** There is
  no host detection here on purpose: guessing is how a build ends up taking
  payments on a page that cannot.
  Verified end to end against a real build: Valorant Iron 1 → Platinum 1 quotes
  $42 from $50 in the arena and $42 from $50 at the checkout; Dota 2 quotes
  $72 on both. Same engine, so they cannot disagree.
- ⚠ **The order carries the configuration, never a price**, and **never the
  arena's mystery code**. That code is minted in this browser; the real engine
  only honours a token `mystery.py` issued, so passing it would either be
  ignored — the buyer meeting a higher price than the arena quoted — or
  rejected. The sitewide sale still applies on the other side. The arena's box
  has to move to real server-issued tokens before it can survive the hop.
- **One order at a time.** The site's checkout takes a single configuration
  and the arena cart can hold several, so the oldest row goes and the toast
  says how many stay behind. A cart that quietly loses three of four items is
  worse than one that cannot take them.
- ⚠ **The AI agents cannot work on esportsboost.com**, and the arena now
  admits it rather than pretending. They run on the artifact host's `sample`
  capability; there is no `window.claude` on your own domain. `S.ai.ready()`
  is asked at boot and, on a `null`, the "Ask {Name}" bars come off, the NPC
  pitch bubbles stop, and the cashier opens the CART instead of Nova's chat.
  The characters stay — they are good furniture — but nothing invites a
  conversation that cannot happen. Turning them back on means a server route
  (`POST /api/arena/agent`) calling the Anthropic API with the key server-side,
  which is what the handoff's own production note asks for.

## Tracking — ads and analytics

`build.py` now emits the arena itself (`emit_arena()`), which is what gives
the page the same tags every other page carries.

- ⚠ **The ad tags are INJECTED, never pasted.** `_gads_head()`,
  `_meta_pixel_head()`, `_meta_domain_verify()` and `_meta_pixel_noscript()`
  are the site's own, so the arena carries the real `AW-…` and the real pixel
  id and they cannot drift. The arena's HTML holds only `<!--ESB_TRACKING_*-->`
  markers; standing alone — this repo's preview, the published artifact — they
  stay comments and the page reports nowhere, which is correct.
- **Meta's InitiateCheckout and Purchase need nothing here.** The site fires
  InitiateCheckout on the CHECKOUT PAGE, deliberately not on a CTA click,
  "one place, every entry path" — and the arena's hand-off goes through that
  page, so it inherits both those and the CAPI server event for free.
- ⚠ **No extra Meta event is fired from the arena.** The site sends PageView,
  Lead, InitiateCheckout and Purchase; an arm that additionally fired
  ViewContent would bias the optimiser toward itself on tracking alone, which
  is the one way to win an A/B without being better.
- ⚠ **`configure` and `engage` are NOT pushed from the arena.** analytics.js
  detects a re-quote itself, by reading `window.esbState()` /
  `window.esbQuote()` and comparing signatures. So the arena PUBLISHES those
  two functions (in the site's own order shape, the same `siteOrder()` the
  checkout hand-off writes) and the SAME watcher measures both arms. Two
  definitions of "the visitor changed their mind" would be two numbers that
  cannot be compared, which is the one thing this experiment cannot afford.
- **`arena_enter` is the render receipt**, and the only new event name: added
  to `ALLOWED_EVENTS` in analytics.py and to `BRIDGE` in analytics.js. A
  `page_view` on /arena with no `arena_enter` behind it is a bounce on the
  intro or a browser that never got WebGL running, and `page_view` cannot tell
  those from a visitor who looked around. ⚠ **Restart the server after adding
  an event name** — `ALLOWED_EVENTS` is read by the running process, so a new
  one is silently dropped at `/api/collect` until it restarts.
- **`begin_checkout` fires BEFORE the navigation**, which is the site's own
  CRO rule: an event fired after the page starts unloading is the one that
  goes missing.
- Verified end to end on a real build. One session on `/arena/` stored:
  `page_view → arena_enter → view_item → engage → configure ×3 →
  begin_checkout`, then `page_view` on `/checkout.html`, with the full
  configuration (game, ranks, queue, region, total) riding on each event
  exactly as the classic shop's do.

## What is NOT real, and is blocking before this takes traffic

- ~~**The cart and the checkout are a demo.**~~ **Not any more — the arena
  takes the payment itself through Stripe.** See
  [The checkout, end to end](#the-checkout-end-to-end--what-stripe-actually-does-here)
  below. What is still missing is the multi-row order: the cart can hold
  several climbs and the site's checkout takes ONE configuration, so the
  oldest row is the one that is paid for and the pay step says so out loud.
- **The mystery box is minted in the browser** and kept in `localStorage`. On
  the live site a discount token is issued and validated **server-side**, one
  per customer, precisely because `D.PROMOS` ships to every browser in
  `data.js` — a static code is public the day it ships. See `mystery.py`.
- **The booster roster, the reviews and the delivered feed are placeholders**,
  with exactly the standing they have on the live site. Four feed rows, and
  nothing generates a fifth.
- ~~**No analytics.**~~ Wired — see *Tracking* above, and `firePurchase()` for
  the conversion at the end of it.

## Three decisions that are deliberate, and why

**1 · No publisher logos.** The handoff loads six marks from Wikimedia and says
itself that they belong to their publishers and must be self-hosted. This build
renders each game's **name**, in its own type and its own colour — the same line
`pay_marks()`, the Trustpilot star, the rank emblems and `art.wordmark()` all
hold. A paid experiment is the worst place to put somebody else's trademark.

**2 · A booth's colour is one number.** `hex_for(g["hue"])` — the game's own
`hue` from `data.py`, which the catalogue card's art wash already reads. The
handoff ships a per-title colour table; a second table drifts from the key art
the moment a game is re-tinted.

**3 · ⚠ The mystery box pays 20–35%, not the handoff's 10–20%, and the draw is
genuine.** Two separate reasons and both matter:

- A 10–20% card is **worthless here**. There is a standing 15% sale, discounts
  never stack and the engine takes the better of the two (`resolve_promo()`), so
  a 10% or a 14% card would change no price at all — the box would be a control
  that visibly does nothing. The rungs sit above the sale instead, against the
  live site's own mystery card (30%) and its follow-up (35%).
- **Naming a range is only honest under a real draw.** The live site's deck is
  flat 30%, which is why its copy may not mention odds, a range or luck, and
  why `test_copy_claims_no_odds` enforces that. This box really rolls, so
  "Win 20 to 35% off" is true. **Do not copy this card's wording back onto the
  live one.** Neither states a probability.

## How the price gets here

`gen_data.py` asks `pricing.quote()` for every order the shop can produce and
writes each one as six numbers:

```
[base, discount, days, etaIdx, aPriority, aModeAddon, addonBase]
subtotal = base + Σ(options)        total = subtotal − discount
```

That compression rests on two properties of the engine — the sitewide sale is
taken off the **boost alone**, and add-on money is additive — so the generator
walks 840 random orders back through `quote()` on every run and **fails rather
than write a file that disagrees with it**. There is deliberately no third
JavaScript mirror of the formula: `pricing.py` is authoritative, `app.js`
already mirrors it for the live shop, and a third copy is a third thing to keep
in step.

## The scene

`assets/scene.js` is the handoff's `shop-scene.js`, ported. Three changes:
three.js is **vendored** (r186, `assets/vendor/`) instead of pulled from esm.sh,
so the page works offline and makes no third-party request; every drawn string
and figure is passed in rather than written in; and a booth's abbreviation rides
on the game, so the catalogue decides what is on the ring. `assets/audio.js` is
the handoff's Web Audio synth, unchanged. The fonts are vendored too.

The UI layer is **not** ported — the handoff ships it on its own prototype
runtime (`support.js`, the `.dc.html`), which this repo does not use, so the
HUD, the sheets, the cart and the checkout are rebuilt in plain JS in
`assets/arena.js`.

## Known rough edges

- The avatar walks at 5 u/s and the ring is 19 units out, so crossing the room
  takes a few seconds. The dock pills and the minimap are the shortcut.
- WebGL is required. There is no 2D fallback yet; the intro degrades to a
  message and a link to the real shop, which is the handoff's own behaviour.
- `prefers-reduced-motion` turns bloom off and kills the CSS transitions. It
  does **not** stop the camera, because the camera is the navigation.
- The booth panel is one long scroll on the phone. The handoff draws it that
  way; it has not been measured against a real device.

## The phone layout (third handoff)

The handoff's call: mobile is a **different layout, not a scaled desktop**.

- ⚠ **MOVEMENT ON A PHONE IS TAP-A-PLACE, AND NOTHING ELSE.** No joystick, no
  jump button, and a tap on empty floor deliberately does nothing. A thumbstick
  asks a visitor to learn to drive before they can look at a price, and it
  takes the left 45% of the screen out of play for everything else; a walk that
  ends in the middle of the room is just a way to get lost. Drag anywhere is
  look; a tap on a booth, a person, a pitch bubble, a mystery box or a bottom
  tile is "take me there". `phone()` in scene.js is the one test, shared by the
  input model and the layout.
- **The start screen is the arena on top and the words on the floor.** The
  brand centres, the camera is pushed down by 20% of the viewport while the
  intro is up (`setViewShift`, the same control an open sheet uses) and
  released on enter, and a single bottom-up fade carries the copy. The three
  headline lines are each `nowrap` — a headline that wraps mid-sentence on a
  phone reads as a paragraph. The body is the first thing to go under 560px of
  height; the headline, the button and the rating are not.
- **The Trustpilot badge drops the review COUNT on the phone**, which is the
  handoff's call and also the safer half: the only count that may stand beside
  their name is the 229 actually on Trustpilot, never the 3,140-review corpus,
  and a line with no count cannot get that wrong. ⚠ The score beside a
  Trustpilot-branded badge should still come from Trustpilot's own profile —
  that remains open, as it is on the main site.
- **The top bar stands down while any sheet is open** (`data-panel` on
  `<html>`). A sheet takes 70% of a phone, and the chrome was competing with it
  over the sliver of arena left — which is the sliver the camera is trying to
  frame a booth in. The flag hangs off `paintPrompt()` because that is the one
  call every open and every close already makes, so no path can set the panel
  and forget the flag.
- **§8.3, the phone's booth sheet.** `min(430px, 56%)` instead of 70vh, a 2px
  top border in the game's colour, service chips as one scrolling row that
  never wraps, and the price and the button sharing the footer. Three things
  in it are decisions rather than measurements:
  - **The sheet header becomes the close button alone, floating ABOVE the
    sheet over the 3D.** The tile, the name and the sub-line are all on the
    booth screen two inches higher; what is needed down here is the way out,
    and it should not cost a whole row to say so. That needs
    `overflow: visible` on the sheet — the body clips itself, so nothing else
    escapes.
  - ⚠ **Extras become two 44px toggle chips, and the percentage on them is
    READ.** The handoff draws "Priority +20%" and "Stream +10%"; this engine
    charges **+15%** and **nothing at all**. A chip is small enough to look
    like decoration and is still a price. Both forms ride in the DOM — rows on
    the desktop, chips on the phone — and CSS picks one, so there is one state
    and no second renderer to drift.
- **The booth panel follows the handoff's desktop drawing**, and the phone
  inherits the same blocks (§8.3 asks for exactly that):
  - **ONE rank control per end, naming the whole rank**, the two side by side.
    It was a tier select beside a division select — two decisions for
    something a player holds as one ("Gold IV"), and four controls for a climb
    with two ends.
  - **A ladder bar under the climb card**: one segment per tier with the
    crossed span lit and the names under it. It is the only thing in the panel
    that shows the SHAPE of a climb rather than its endpoints, and it costs
    18px.
  - **Queue and region on one row** — the two choices that actually move the
    number.
  - **Extras are switches, not tick boxes.** The native input is still there
    and still what the keyboard toggles; it is just not drawn, and the focus
    ring moves to the switch. On the phone they stay the two 44px chips §8.3
    asks for.
  - **The reviews band is the handoff's**: the label left, the score and the
    count right, and each review its own card with "{name} · verified order"
    on the left and the climb on the right in the game's colour. ⚠ The FIGURES
    stay ours — 4.7 and the 3,140-review corpus, not the 4.9 · 3,120 drawn
    there — and the reviews themselves are still invented placeholders, so
    "verified order" is the site's own existing claim rather than a new one.
- **Nova's footer carries the cart and a way to pay** (§4) — "N items ·
  $total" and Checkout, above the input, only when the cart has something in
  it. She is the till; a player who has what they want should not have to ask
  her for a link to the thing she is standing behind. An expert gets no such
  row: the cart is not theirs, and "back to the configurator" is. Her avatar is
  a round portrait with an online dot rather than the square game tile the
  other sheets use.
  - **The figure leads and the delivery sits under it.** The money block is
    `column-reverse`: a buyer looking at a sticky footer is looking for the
    price.

## The AI sales agents (second handoff)

Nova behind the cashier counter and one expert per booth — Kai, Rin, Max, Juno,
Theo, Ivo — as 3D characters you can walk up to and click, with a chat panel
that can quote, add to cart, apply a code and open checkout.

- ⚠ **EVERY FIGURE THE AGENT MAY STATE IS READ FROM `arena.json`.** The handoff
  ships a "facts you may use" block and four of its numbers are wrong against
  this engine: Duo at **+40%** (it is +55%), Priority at **+20%** (it is +15%),
  the stream add-on at **+10%** (it is FREE, and the only thing on the site
  carrying a struck reference price), and "4.7/5 on Trustpilot by 13,280
  clients" (13,280 is the CLIENT count, and only the 229 reviews actually on
  Trustpilot may stand beside their name). Its mystery box is 10–20% where this
  shop pays 20–35%. The handoff's own rules say "always use tools for prices" —
  which is right, and not enough: **a facts block is exactly where a model
  reaches when no tool was called.** `facts()` in `agent.js` builds the whole
  block from the data, so a re-price moves it without anyone remembering to.
- **The tools run the real engine.** `quote_boost` and `add_to_cart` go through
  the same `quote()` the configurator does, so the agent and the panel cannot
  quote two prices for one order (checked: Iron IV → Gold IV is $65 from $76,
  3 days, on both). `cartRow()` is one builder shared by the Add button and the
  tool, so an agent-added row is the same object checkout already reads.
- ⚠ **A number is matched to its division's VALUE, never its POSITION.** League
  counts divisions DOWN (IV, III, II, I) and Valorant counts them UP (1, 2, 3),
  so taking the nth label resolved "gold 4" to **Gold I** — the top of the tier
  instead of the bottom, a four-division error in the direction that
  under-quotes the climb. `divValue()` reads roman and arabic alike. Tier names
  are matched longest-first, which is what stops "Grandmaster" resolving as
  "Master".
- **`open_checkout` does not yank the view.** The tool asks; the panel opens
  1.4s after the reply has rendered, so the player reads what was done before a
  payment screen takes the screen.
- **Every tool call leaves a receipt** under the message — "LoL · Iron IV →
  Gold IV · $65", "Applied ARENA30-X9K2 · −30%". An agent that says it added
  something and a cart that shows it added something are two different claims;
  the receipt is the one that can be checked.
- **It runs on the artifact's own `sample` capability**, declared on the
  artifact, so the published arena needs no server. `claude.use()` resolving
  `null` is a first-class path: the chat says it cannot reach anyone rather
  than appearing broken. In production this becomes a server route — never the
  API key in the client.
- **The characters take the GAME's colour**, not the handoff's separate
  per-agent palette: a second colour per game is the drift the catalogue note
  warns about. `EXPERTS` in agent.js is the one spelling of the names, read by
  both the name tag and the button.
- ⚠ **A Sprite cannot be raycast here** (the pointer raycaster carries no
  camera and throws), which is why every sprite in `scene.js` opts out of
  picking. The pitch bubble still has to be clickable, so an invisible plane
  sits where it does and takes the hit.
- ⚠ **The pitch bubble is DARK, and the handoff draws it WHITE.** White is
  the one thing that cannot survive this scene: the renderer runs an
  UnrealBloom pass, a full-white surface goes straight through its threshold,
  and the glow eats the dark text sitting on it — the card arrived as a
  glowing smear with the words barely in it. Every other readable surface in
  the arena is a dark ground with light type for exactly this reason. It is
  also ONE line now, with a dot in the agent's colour and a chevron, rather
  than a headline over a "TAP TO CHAT" sub-line: at the size a floating tag
  actually renders, two lines means neither is legible.
- **The gestures carry to 16 units; the bubble waits until 11.** The gestures
  are the arena looking alive from across the floor. The bubble is a message,
  and six of them on screen at once is noise rather than six invitations.
- **The pitch bubble hides while a panel is open** (`inputEnabled` is the
  proxy). A character pitching at you from behind an open chat is talking over
  itself.

## Changes after the first port

- **Add to cart walks you to the cashier** (the handoff's own `addToCart`): the
  panel closes, the toast says so, and 450 ms later `scene.goTo('checkout')`
  runs. Arriving opens the **cart**, not the pay form — `openZone('checkout')`
  in the handoff sets `cartOpen`, and the cart's footer is where Checkout
  lives. Landing a buyer in a payment form skips the one screen that says what
  they are paying for.
- ⚠ **Two bugs in the walk, and both failed silently.** A path whose last point
  sits against a collider never closes the final half-metre, so `pid` stayed
  null and the walk cancelled with the avatar standing at the counter and
  nothing opening; and a *waypoint* that could not be reached burned the 9 s
  budget and then cancelled the whole walk with the destination still in the
  route. Arrival is now anywhere inside `NEAR_R` — the same radius the
  proximity prompt uses, and the one `goInteract()` already treats as arrived —
  and an unreachable waypoint is abandoned after 4 s in favour of the real
  destination. This is load-bearing now that add-to-cart depends on the walk.
- **The mystery box has a chip in the top bar.** It was one pill at the end of a
  wrapping dock row, which put it alone on a third line at the bottom of the
  screen: present, and never found. The chip states the range, turns green with
  the percentage once the box is opened, and **walks you to the box** rather
  than opening it from across the map — opening it from the chrome would make
  the object in the arena decoration, and the walk is what makes it a place.
- **The intro no longer clips on a short window.** `align-items:flex-end` on a
  non-scrolling flex box cuts the TOP off anything taller than the viewport, so
  a wide-but-short window lost the first line of the H1 with no way to reach
  it. It is `margin-top:auto` with `overflow:auto` now, and the headline is
  capped against the viewport HEIGHT as well as its width.
- **The booth panel no longer lists boosters.** It carried a card naming three
  of them with their peak rank and win rate, which is an invented-people claim
  (see the roster note above) in a panel whose job is the price — and the
  panel header already says how many are free. `g.boosters` and `g.roster`
  still ship in `arena.json`; the header line reads `roster`, so putting a
  roster band back is one block.
- ⚠ **Three things silence Web Audio that have nothing to do with this code,
  and all three used to fail without a word.** The context would sit suspended
  while the sound pill went on saying SOUND ON over an arena making no noise.
  - **iOS routes Web Audio through the RINGER channel**, so the hardware silent
    switch mutes the whole arena. One silent `<audio>` element played on the
    same gesture moves the page to the media session, which the switch does not
    touch; `navigator.audioSession` (iOS 16.4+) is tried first.
  - **A cross-origin iframe only plays if the embedder delegates
    `allow="autoplay"`** — and the published artifact is one. A gesture inside
    the frame may or may not be enough, so `resume()` is retried on every later
    gesture until the context runs.
  - **Some browsers resume ASYNCHRONOUSLY**, so the state read straight after
    the click is still "suspended" and flips a moment later.
  `createAudio(onState)` reports it, the pill reads **TAP FOR SOUND** while the
  context is blocked, and tapping it tries again rather than toggling a mute
  nobody can hear. The one thing none of this can fix is an embedder that
  refuses autoplay outright — but then the pill says so instead of lying.
- **The bed ducks under the avatar's line**, the way a radio bed drops under a
  voice: to a quarter rather than to silence, because a hole where the room
  tone was is more noticeable than the music and draws attention to the edit
  instead of to what is being said. Down over 90ms, back over 800ms —
  asymmetric so the return is not an event of its own. Measured: 0.42 → 0.105
  within 150ms, held through the line, back at 0.42 by 1.5s.
- **The avatar says what it came for.** Picking a game puts a speech bubble
  over its head — "Let's boost my League of Legends rank" — as a Sprite
  parented to the avatar, so it follows the walk and faces the camera without
  projecting a world position into a DOM node every frame.
  - **It fires on the PICK, not on the panel opening.** By the time the booth
    panel is up, `setFocus()` has taken the camera onto the booth screen and the
    avatar — and anything over its head — is below the frame.
  - ⚠ **A sprite is sized in WORLD units**, so the bubble grew as the camera
    came in: at a focused booth it filled a third of the frame with its tail off
    the bottom. Its scale is divided by the camera's distance. It is also
    bottom-anchored in its canvas and wraps to two lines, broken at whichever
    space leaves the halves most even — a greedy fill leaves an orphan word on
    line two, and a growing bubble must not drag its tail off the head.
  - **It beeps while it talks** — one short triangle chirp per word, falling on
    the last, with a fixed wobble so the same line sounds the same twice and a
    few ms of drift per syllable so it is not a metronome.
  - ⚠ **A REAL VOICE WAS BUILT AND REMOVED (2026-12-09), AND THAT IS A STANDING
    DECISION.** `speechSynthesis` worked: a deliberately chosen voice (the bag
    includes Bad News, Boing and Zarvox, and the platform default is not
    reliably good), the bed ducked around it, and mute cancelled the utterance
    by hand since it is not on this graph. It still **sounded bad** on the
    device it was judged on, and that is the one thing no amount of code fixes
    — the voice belongs to the visitor's machine. Do not re-propose it. A real
    voice here means recorded lines, which means licensed voice talent and a
    per-game asset: a business decision, not a code change.
  ⚠ **The chirps shipped at the same level as the music and were therefore
  inaudible**, which read from outside as "there is no sound" and sent a long
  hunt after the browser, the iframe and the ringer switch before anyone
  measured the two against each other. The bed peaks at 0.043 at the master;
  the chirps peaked at 0.041, in the same register as its bell, for 50 ms each.
  An earlier reading had called them "19 dB over the bed" — taken 2.5 s into a
  10 s fade-in, against a bed at a quarter of its level. **Measure a voice
  against its bed AT REST, and not while either is ramping.** They are 0.24 now
  (≈0.12 at the master: ~9 dB over the bed, ~20 dB over it ducked) and 90 ms
  rather than 50 — most of a 50 ms exponential's energy is in its first 15 ms,
  which reads as a tick rather than a syllable.
  The pick and the arrival both route through `sayPick()`, which drops a repeat
  of the same game within 8s — otherwise clicking a dock pill says the line and
  the walk ending says it again.
- ⚠ **Three things silence Web Audio that have nothing to do with this code,
  and all three used to fail without a word.** The context would sit suspended
  while the sound pill went on saying SOUND ON over an arena making no noise.
  - **iOS routes Web Audio through the RINGER channel**, so the hardware silent
    switch mutes the whole arena. One silent `<audio>` element played on the
    same gesture moves the page to the media session, which the switch does not
    touch; `navigator.audioSession` (iOS 16.4+) is tried first.
  - **A cross-origin iframe only plays if the embedder delegates
    `allow="autoplay"`** — and the published artifact is one. A gesture inside
    the frame may or may not be enough, so `resume()` is retried on every later
    gesture until the context runs.
  - **Some browsers resume ASYNCHRONOUSLY**, so the state read straight after
    the click is still "suspended" and flips a moment later.
  `createAudio(onState)` reports it, the pill reads **TAP FOR SOUND** while the
  context is blocked, and tapping it tries again rather than toggling a mute
  nobody can hear. The one thing none of this can fix is an embedder that
  refuses autoplay outright — but then the pill says so instead of lying.
- **The bed ducks under the avatar's line**, the way a radio bed drops under a
  voice: to a quarter rather than to silence, because a hole where the room
  tone was is more noticeable than the music and draws attention to the edit
  instead of to what is being said. Down over 90ms, back over 800ms —
  asymmetric so the return is not an event of its own. Measured: 0.42 → 0.105
  within 150ms, held through the line, back at 0.42 by 1.5s.
- **The avatar says what it came for, out loud.** Picking a game puts a speech
  bubble over its head and speaks the same sentence — "Let's boost my League of
  Legends rank" — through the browser's own engine. Load-bearing:
  - **It fires on the PICK, not on the panel opening.** By the time the booth
    panel is up, `setFocus()` has taken the camera onto the booth screen and the
    avatar — and anything over its head — is below the frame.
  - ⚠ **A sprite is sized in WORLD units**, so the bubble grew as the camera
    came in: at a focused booth it filled a third of the frame with its tail off
    the bottom. Its scale is divided by the camera's distance. It is also
    bottom-anchored in its canvas and wraps to two lines, broken at whichever
    space leaves the halves most even — a greedy fill leaves an orphan word on
    line two, and a growing bubble must not drag its tail off the head.
  - ⚠ **`speechSynthesis` is a BAG of voices, not a voice.** macOS offers 180,
    including Bad News, Boing, Bubbles and Zarvox, and the platform default is
    not reliably a good one. So a voice is CHOSEN — known-good names first, then
    any local English one — and novelty names are refused outright, because an
    allow-list that misses on an unfamiliar platform must never fall through to
    Bahh. The device's own engine means nothing is shipped and nothing is
    licensed; vendoring recorded speech would raise the same question the
    publisher logos do.
  - ⚠ **The voice is NOT on this file's audio graph**, so the master gain cannot
    mute it and the duck cannot be driven by it. `setMuted` cancels the
    utterance by hand, and the duck is started from an estimate of the length
    and corrected on `onend`.
  - **The caption is the full game name because the voice says the full game
    name.** A caption that abbreviates what is being said is the one thing a
    caption may not do; the bubble wraps instead.
  - **Chirps are the fallback** where the device has no usable voice, or if an
    utterance errors mid-flight: one short triangle beep per word, falling on
    the last.
  ⚠ **Those chirps shipped at the same level as the music and were therefore
  inaudible**, which read from outside as "there is no sound" and sent a long
  hunt after the browser, the iframe and the ringer switch before anyone
  measured the two against each other. The bed peaks at 0.043 at the master;
  the chirps peaked at 0.041, in the same register as its bell, for 50 ms each.
  An earlier reading had called them "19 dB over the bed" — taken 2.5 s into a
  10 s fade-in, against a bed at a quarter of its level. **Measure a voice
  against its bed AT REST, and not while either is ramping.**
  The pick and the arrival both route through `sayPick()`, which drops a repeat
  of the same game within 8s — otherwise clicking a dock pill says the line and
  the walk ending says it again.
- ⚠ **Three things silence Web Audio that have nothing to do with this code,
  and all three used to fail without a word.** The context would sit suspended
  while the sound pill went on saying SOUND ON over an arena making no noise.
  - **iOS routes Web Audio through the RINGER channel**, so the hardware silent
    switch mutes the whole arena. One silent `<audio>` element played on the
    same gesture moves the page to the media session, which the switch does not
    touch; `navigator.audioSession` (iOS 16.4+) is tried first.
  - **A cross-origin iframe only plays if the embedder delegates
    `allow="autoplay"`** — and the published artifact is one. A gesture inside
    the frame may or may not be enough, so `resume()` is retried on every later
    gesture until the context runs.
  - **Some browsers resume ASYNCHRONOUSLY**, so the state read straight after
    the click is still "suspended" and flips a moment later.
  `createAudio(onState)` reports it, the pill reads **TAP FOR SOUND** while the
  context is blocked, and tapping it tries again rather than toggling a mute
  nobody can hear. The one thing none of this can fix is an embedder that
  refuses autoplay outright — but then the pill says so instead of lying.
- **The bed ducks under the avatar's line**, the way a radio bed drops under a
  voice: to a quarter rather than to silence, because a hole where the room
  tone was is more noticeable than the music and draws attention to the edit
  instead of to what is being said. Down over 90ms, back over 800ms —
  asymmetric so the return is not an event of its own. Measured: 0.42 → 0.105
  within 150ms, held through the line, back at 0.42 by 1.5s.
- **The avatar says what it came for.** Picking a game puts a speech bubble
  over its head — "Let's boost my League rank" — as a Sprite parented to the
  avatar, so it follows the walk and faces the camera without projecting a
  world position into a DOM node every frame. Three things in it are
  load-bearing:
  - **It fires on the PICK, not on the panel opening.** By the time the booth
    panel is up, `setFocus()` has taken the camera onto the booth screen and
    the avatar — and anything over its head — is below the frame.
  - ⚠ **A sprite is sized in WORLD units**, so it grew as the camera came in:
    at a focused booth it filled a third of the frame with its tail off the
    bottom. Its scale is divided by the camera's own distance, so it is the
    same size on screen wherever it is said.
  - **`say` is a third name per game**, written per slug in `gen_data.py`.
    `short` is a code ("LoL") and reads wrong in a sentence; `name` is too long
    for a bubble on half the catalogue. It is not derived from the first word
    either — that is right for League and Overwatch and wrong for Marvel
    Rivals and Teamfight Tactics.
  ⚠ **The chirps shipped at the same level as the music and were therefore
  inaudible**, which read from outside as "there is no sound" and sent a long
  hunt after the browser, the iframe and the ringer switch before anyone
  measured the two against each other. The bed peaks at 0.043 at the master;
  the chirps peaked at 0.041, in the same register as its bell, for 50 ms
  each. An earlier reading had called them "19 dB over the bed" — taken 2.5 s
  into a 10 s fade-in, against a bed at a quarter of its level. **Measure a
  voice against its bed AT REST, and not while either is ramping.** They are
  0.24 now (≈0.12 at the master: ~9 dB over the bed, ~20 dB over it ducked),
  90 ms rather than 50, with a gentler decay — most of a 50 ms exponential's
  energy is in its first 15 ms, which reads as a tick rather than a syllable.
  **It beeps while it talks** — one short triangle chirp per word, falling on
  the last, with a fixed wobble so the same line sounds the same twice and a
  few ms of drift per syllable so it is not a metronome. Deliberately **not**
  `speechSynthesis`: the voice is whatever the machine has, it ranges from
  charming to awful across platforms, it would talk over the ambient bed at a
  level nothing here controls, and the artifact sandbox promises nothing about
  it either way. Measured at the master, the run peaks 19 dB over the bed and
  lasts ~0.5s. ⚠ The no-Web-Audio stub at the top of `audio.js` has to carry
  every name the real engine does, or a browser without `AudioContext` throws
  on the first call to a missing one.
  The pick and the arrival both route through `sayPick()`, which drops a repeat
  of the same game within 8s — otherwise clicking a dock pill says the line and
  the walk ending says it again.
- ⚠ **The booth panel's footer had ~45px of dead black in it, and the cause was
  a missing margin reset.** `<p class="v">$54</p>` is 34px type, so it carried a
  34px default margin; nothing in `arena.css` resets `<p>` and every other one
  happens to set its own. The receipt is now a two-column grid — both labels on
  one row, the ETA and the total sharing a baseline on the next — which also
  retires the old two-bottom-aligned-columns layout that left the ETA floating
  opposite nothing. It gave about 90px back to the scrollable body.
- **The climb is one framed block** (`.climb`) rather than two label+control
  groups and a summary floating on a flat ground: both ends and the span they
  add up to are one decision. The controls and their hooks are unchanged — only
  the grouping. With that and a tighter body rhythm (22 → 17px between groups),
  the panel opens on five control groups where it used to show two.
- ⚠ **The ambient bed is quiet, continuous and non-repeating on purpose, and
  it replaced a 122 BPM arena techno track** with a kick, a snare, hats and a
  square arp. That track hurries somebody who is reading prices. Retail audio
  works the other way: a tempo under the resting pulse lengthens the visit, and
  consonant harmony with nothing percussive in it leaves the attention on the
  screen. Three properties, each load-bearing:
  - **Nothing retriggers.** The F pedal and both chord stacks are oscillators
    started once that run for the session; a chord change is the *silent* stack
    being retuned and then crossfaded in, equal-power, over eight seconds. There
    is no note to hear beginning and no bar line. The crossfade is
    `setValueCurveAtTime` over a sin/cos pair rather than two linear ramps,
    which lose ~3 dB in the middle and read as a breath — i.e. as a transition.
  - **Nothing loops.** Six chords held for 24–38s (no two of those share a
    factor), a bell figure that rotates every four chords, a bell period of
    9.3s and a filter breath of 53s. Four periods that do not divide into each
    other, so the combination does not come back round for over an hour.
  - **It sits low.** Measured at the master: 0.42 on the ambient bus is about
    −34 dBFS RMS. 0.2 was tried first and measured −40, which is under a phone
    speaker's floor in a room with anybody in it. The effects bus went back up
    to 0.62 to stay clearly above it.
  All six chords are in F and the pedal is F and its fifth, so the pedal is a
  common tone throughout and there is no modulation to get right; the bell plays
  chord DEGREES rather than fixed notes, so a figure is consonant under all six
  and the two layers never have to know about each other. It stays
  **synthesised** rather than a music file for the reason there are no publisher
  logos: a licensed track is somebody's, and an unlicensed one on a paid
  experiment is the same problem. The effects were re-voiced to match — except
  `coin` and `success`, which are the two moments that pay the player off.
- **`serve.py` turns caching off**, and that is not a nicety. `python3 -m
  http.server` answers 304 off `Last-Modified` and a browser holds a module for
  the session, so an edit to `scene.js` lands on disk, the page reloads, and the
  OLD file runs. There is no build step here, so nothing else catches it. It
  cost an afternoon once already.

## The agents on our own domain — `src/arena_agent.py`

Nova and the six game experts are real tool-using agents: they quote off the
same engine the booth does, put a row in the cart, apply a code and open
checkout. They reach Claude through `window.claude`, which exists on the
artifact host **and nowhere else** — so on esportsboost.com the arena asked at
boot, got nothing, and withdrew every invitation. No Ask bars, no pitch
bubbles, the cashier opening the cart instead of Nova. That is still the
behaviour whenever no transport answers, and it is deliberate: an invitation
that cannot be honoured is worse than none.

`POST /api/arena/agent` is the second transport. Both resolve to the same
shape — `sample(messages, {system, tools, modelTier}) → {text}` — so the
prompts and all five tools are written once and do not know which one they are
talking through. The host's own capability is tried first: on the artifact it
costs us nothing.

```
browser ──POST /api/arena/agent──► arena_agent.py ──► api.anthropic.com
   │                                                        │
   └──◄──── the reply verbatim, tool_use blocks and all ◄────┘
   │
   └─ runs the tools ITSELF, appends tool_result, posts again
```

- ⚠ **THE TOOL LOOP STAYS IN THE BROWSER.** Every tool mutates the arena — the
  cart, the configurator, the checkout — which lives in the page. A server
  running the loop would have to reach back into a tab it cannot see. So the
  endpoint forwards one turn, returns what the model said, and holds no
  conversation state at all; `httpSample()` in `agent.js` runs `execute()` and
  posts the results back. Statelessness is also what makes it safe on a
  function that freezes between calls.
- ⚠ **A tool that throws is reported BACK to the model, never killed.** "No
  such game. Use one of: league-of-legends, …" is something it recovers from by
  correcting itself; an exception would leave the player staring at a dead
  chat. Verified end to end against a stubbed route: a wrong game name, a
  missing `service` and a wrong field name each came back as a usable
  correction, and the fourth attempt put `Iron IV → Gold IV` in the cart at the
  engine's own $76 → $65.
- ⚠ **IT IS A PUBLIC ENDPOINT SPENDING OUR MONEY.** An unguarded proxy with a
  key behind it is free Claude for anybody who finds it, billed to us. Four
  things bound it and none is optional: a per-client rate limit (`MAX_TURNS`
  in `WINDOW`), caps on message count / length / tool count, `max_tokens`
  pinned in the module and never read from the body, and a system preamble we
  prepend that the caller cannot remove. The preamble is mitigation, not a
  wall — **the rate limit is what caps the bill**, so tune that before
  relaxing anything else.
- **`x-forwarded-for` is a LIST and the client is the FIRST entry.** Read the
  last and every visitor shares the edge's address, so one heavy user rate
  limits the whole site out of the till.
- **The rate limiter fails OPEN**, unlike the webhook's signature check. A
  store hiccup must not lock the shop's own customers out of the cashier; the
  cost of being wrong here is a few cents and there it is a free order.
- **A 429 is not "offline".** It is said plainly and the agents stay live —
  marking it offline would withdraw every Ask bar for the rest of the visit
  over something that clears itself in minutes.
- **Unconfigured degrades, never pretends.** No `ANTHROPIC_API_KEY` → the
  route answers 503, `GET` answers `{"ok": false}`, and the arena keeps the
  agents switched off. Same contract as the Stripe and SMTP seams.
- **The cart has its own way in** (`[data-ask-nova]`). The chat tab only
  appears once a conversation exists, and the only way to start one was to
  walk the avatar to the kiosk — so from the cart, where somebody actually has
  a question about their order, Nova was unreachable. Drawn only when
  `aiLive`, like every other Ask affordance.
- **Restart the server after touching this file** — the route lives in
  `serve.py`; `api/arena/agent.py` is the Vercel shell. Env: `ANTHROPIC_API_KEY`
  (required), `ARENA_AGENT_MODEL` (default `claude-haiku-5-5` — the client asks
  for the "quick" tier), `ARENA_AGENT_MAX_TURNS` (40), `ARENA_AGENT_WINDOW`
  (900).
- **Tests**: `python3 site/tests/test_arena_agent.py` — 32 of them, with the
  upstream call stubbed in every test that reaches it, so a run can never
  spend money or reach the API.


## The checkout, end to end — what Stripe actually does here

The arena takes the payment **in its own modal**, as the handoff draws it: the
buyer never leaves the room they bought in. What that means in code is one
POST and one redirect, and nothing about the card ever touches this page.

```
Pay  ──POST /api/checkout──►  payments.process_checkout()
                                 ├─ re-prices the order with pricing.quote()
                                 ├─ refuses any total this page did not show
                                 └─ Stripe Checkout Session ──► {url}
     ──location.href──────────►  checkout.stripe.com   (card, Apple Pay, Google Pay)
                                      │ paid                │ cancelled
     ◄──/arena?paid=cs_…─────────────┘                      └──►/arena?canceled=1
     ──GET /api/session?id=──►  Stripe's own payment_status ──► the DONE step
```

- ⚠ **NO CARD FIELD, AND THERE IS NOT GOING TO BE ONE.** Stripe collects the
  card on its own page. Inputs drawn here would be either theatre or, far
  worse, a real card number typed into a form that is not PCI anything. The
  three chips on the pay step name the methods the Session actually offers and
  are not controls.
- ⚠ **THE REDIRECT IS A STANDING DECISION (the owner's call, 2026-12-09), and
  it was taken against the alternative rather than by default.** The arena's
  own premise is that the buyer never leaves the room they bought in, and a
  redirect is the one moment they do — so the question is live and will be
  asked again. It was decided this way because hosted Checkout keeps the card
  out of our page entirely (no PCI scope), brings Apple Pay, Google Pay and
  Link with it for nothing, and reuses the ONE fulfilment path that already
  exists: the `client_total` guard, the webhook, the order row, the CAPI
  event. A second payment path is a second thing to keep in step with
  `pricing.py`, and the drift would show up as refused checkouts on good
  orders.

  **If it is ever revisited, the answer is `ui_mode: "embedded"`, not card
  fields of our own.** Stripe's embedded Checkout mounts Stripe's own iframe
  inside this modal: same Session, same guard, same webhook, same zero PCI
  scope, and the buyer stays in the room. What it costs is three entries in
  `vercel.json`'s CSP — `https://js.stripe.com` in `script-src`, and Stripe in
  `frame-src` and `connect-src`. `form-action 'self' https://checkout.stripe.com`
  is already there, which is what makes the redirect work today and is why
  that policy needed no change for this.
- ⚠ **THE AMOUNT IS NEVER SENT AS A PRICE.** `client_total` is the figure this
  page *showed*; the server recomputes the order and refuses to charge a total
  that disagrees. So a tampered body cannot lower the charge, and a drift
  between the arena's engine and `pricing.py` is a **refused checkout rather
  than a wrong one** — which is also why the mystery code has to be a token
  `mystery.py` itself issued (see `mintCode()`).
- ⚠ **`return_to` IS A KEY, NEVER A URL.** `payments.RETURN_PAIRS` is the
  allowlist and the server owns the destination. A path read from the request
  body would be an open redirect wearing our own domain, met at the single
  moment a buyer will follow any link they are given.
  `test_return_to_is_an_allowlist()` holds it.
- ⚠ **THE CART SURVIVES THE HOP, or paying is a one-way door.** Stripe
  Checkout is a navigation away and back: the page is torn down and re-booted,
  so an in-memory cart is gone by the time the buyer returns. On a **cancel**
  that means somebody who had second thoughts about the card comes back to an
  empty arena and has to build the whole order again — nobody does, they
  leave. `saveCart()` writes to **sessionStorage** (same tab, gone with it)
  and hangs off `pushCashier()`, which every cart change already calls.
- ⚠ **NOTHING IS "PAID" BECAUSE WE WERE REDIRECTED HERE.** `?paid=cs_…` is a
  URL and anyone can type it. The DONE step opens in a *confirming* state and
  only `GET /api/session` — Stripe's own `payment_status` — sets `S.paid`.
  Three other answers exist and each says something different: not settled yet
  (the cart is **kept**, the payment may still fail), an error from Stripe, and
  a network failure on the way back. ⚠ That last one must never say nothing was
  taken: the call that would have told us is the one that failed.
- **A cancel is not an error and must not read as one.** No payment was taken,
  the order is exactly where they left it, and the pay step reopens on it.
- ⚠ **`firePurchase()` IS THE CONVERSION, and it only exists because the arena
  stopped passing through `/checkout/success.html`.** That page fired the
  funnel's `purchase`, the Google Ads conversion and the Meta pixel Purchase;
  an arena order no longer reaches it, so without this block the arm carrying
  the traffic would report **every sale as a click that went nowhere**. It
  mirrors that page down to the field names, because the two arms of the A/B
  have to be comparable. The three things in it that are not cosmetic:
  confirmed-paid sessions only; `value` and `currency` travel as a **pair** or
  not at all (Meta reads a bare value against the ad account's own currency);
  and `eventID` is the **order id**, which is the same id `capi.py` sends from
  the webhook — so the server-side Purchase and this one are one sale. Break
  that and Ads Manager bids on revenue that does not exist.
  `<meta name="esb-gads-purchase">` is injected by `emit_arena()` the same way
  the mystery rate is, and the block is a no-op without it.
- **Fulfilment is the webhook's, not this page's.** `/api/webhook` writes the
  order row, sends the mail and fires the Meta CAPI event. This page only
  *reports* what Stripe already confirmed, so closing the tab on the receipt
  loses nothing.
- ⚠ **One known rough edge, left deliberately**: the CAPI event still reports
  `event_source_url` as `/checkout/success`, which an arena buyer never
  loaded. Dedupe is by `event_id` so nothing double-counts; it is an
  attribution-quality wart, and fixing it means carrying `return_to` through
  Stripe metadata.

### Running it locally

`site/proto/arena/serve.py` now serves the three routes the flow needs
(`POST /api/checkout`, `GET /api/session`, `POST /api/bingo`), delegated to
the **same** functions `site/serve.py` calls and reading the repo's own
`.env`. Before that, this server was static: the pay button posted to a route
that 404'd and every buyer got *"Could not reach payment"* — the prototype's
checkout was simply dead, in a way that looked like a bug in the arena.

```bash
python3 site/proto/arena/serve.py 4398     # says which Stripe key it found
```

⚠ It prints **TEST** or **LIVE** on startup, every time, because the
difference is one character in a file nobody opens and it is the difference
between a rehearsal and somebody's money. The **webhook is deliberately not
here** — it is Stripe calling us, it needs a public URL and a signature, and
fulfilment belongs to the real server. So a payment taken against this server
is confirmed on screen and goes no further.

The other way to run it is the real server after a build
(`python3 site/build.py && python3 site/serve.py 4321`, then `/arena` or `/`),
which is the only way to exercise the webhook — point the Stripe CLI at it.


## Entering the arena is a navigation, and Back walks out of it

The intro ("Walk the arena · Configure my boost") and the arena itself are one document, and entering
used to be a pure state flip: `intro.hidden = true`, no URL change. So the browser's **Back button
left the site** from the first thing anybody clicks — and on the homepage, where that intro carries
the headline, the copy, the rating and the legal links, there was no way back to any of it.

`enterArena(false)` now pushes a history entry and `popstate` undoes it.

- **The URL is derived, never written down.** The same document is served at `/` (the homepage) and
  at `/arena`, and under the proto's own `serve.py` at `/` alone — so a literal `"/arena"` would push
  a URL that 404s on reload in dev. From `/` it becomes `/arena`; from anywhere already under
  `/arena` it stays put, query included.
- ⚠ **`esbArena` on the history state is what tells in from out — never the path.** Because `/` and
  `/arena` both serve the arena, a path test would read a plain homepage visit as being inside it. A
  pop with no state is the entry that existed *before* the push, which is the intro.
- **`exitArena()` is the exact reverse, and it takes the overlays down first** (`closeModal()`, then
  `closeSheet()`, the order Escape uses). Leaving with a booth sheet or the cashier open would paint
  the intro *under* a panel quoting an order — the same two-things-at-once defect the paused order
  card was fixed for. Verified: open the League booth, press Back, and the panel is gone and the
  intro is whole.
- **Forward goes back in**, through `enterArena(true)` — so the arrow keys are symmetric and
  re-entering neither re-fires `arena_enter` nor restarts audio on a gesture the browser never saw.
- ⚠ **The audio context is created once per page** (`if (!S.audio)`). The arena can now be left and
  re-entered, and a second `createAudio()` would stack a context over the first — after which the
  "is it actually playing" check 900ms later would be reading the wrong one and the SOUND ON pill
  would go back to lying.
- **A Stripe return does not push.** `returnFromStripe()` calls `enterArena(true)`: the buyer is
  already at `/arena?paid=…` with a receipt, and an intro sitting behind it is not somewhere they
  asked to go.
