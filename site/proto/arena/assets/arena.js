/* ─────────────────────────────────────────────────────────────────────────
   eSports Boost — Arena shop (prototype)

   The UI layer of `design_handoff_arena_shop`. The handoff ships its own
   prototype runtime (`support.js`, the `.dc.html`) which this repo does not
   port — the v2 handoff note says so outright — so the HUD, the sheets, the
   cart and the checkout are rebuilt here in plain JS, the way the rest of
   this build is written: one state object, one render pass, and every figure
   derived from one source.

   ⚠ WHAT IS REAL AND WHAT IS NOT
   Real: the catalogue, every ladder and rung, every price, every ETA, the
   add-ons and what they cost, the roster counts, the reviews and the
   delivered feed. All of it comes out of `assets/arena.json`, which
   `gen_data.py` writes by asking `pricing.quote()` — so this shop cannot
   quote a figure the real checkout would refuse. The handoff's own pricing
   formula ("Duo ×1.4, Priority ×1.2, Stream ×1.1") is NOT used; it is
   flagged placeholder there and it disagrees with the engine.
   Not real: the cart and the checkout are a demo and take no payment, and
   the mystery box's code is minted in this browser. See README.md.
   ───────────────────────────────────────────────────────────────────────── */
import { createShop } from "./scene.js";
import { createAudio } from "./audio.js";
import { createAgent, EXPERTS } from "./agent.js";

const $ = (s, r) => (r || document).querySelector(s);
const el = (tag, cls, html) => {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (html != null) n.innerHTML = html;
  return n;
};
const esc = (s) => String(s == null ? "" : s)
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
  .replace(/"/g, "&quot;");

/* Every price on the page goes through one formatter. The CRO audit's rule —
   never a bare "$9.6" — and the reason the real shop has `usd()`. */
const FMT = new Intl.NumberFormat("en-US", {
  style: "currency", currency: "USD", maximumFractionDigits: 0,
});
const money = (n) => FMT.format(Math.max(0, Math.round(n || 0)));

/* ── state ───────────────────────────────────────────────────────────────
   The order being configured at a booth, plus the shop around it. `cart` is
   the only thing that outlives a booth visit. */
const S = {
  data: null, scene: null, audio: null,
  started: false, loading: true, error: "",
  near: null, heading: null,
  sheet: null,              // "booth" | "cart" | "reviews" | "chat"
  agent: "checkout",        // which agent the chat panel is talking to
  chats: {},                // per agent: [{role, text, receipts}]
  chatBusy: false,
  cashTab: "chat",          // Nova's panel: "chat" | "cart"
  boothBack: null,          // the config to restore behind "back to configurator"
  modal: null,              // "checkout" | "mystery"
  gi: 0,                    // which booth the sheet is configuring
  svc: "division",
  from: 0, to: 0, n: 3, unranked: false,
  mode: "Solo", region: "",
  addons: new Set(),
  coach: 0, pack: 1,
  cart: [], promo: "", promoPct: 0, promoCode: "", promoMsg: "", promoOk: false,
  promoInfo: false,   // the sitewide sale was typed in: confirm, never re-apply
  revTab: "reviews",
  checkout: 0, email: "", discord: "", emailErr: "", pay: "card", orderId: "",
  paying: false, payErr: "", payNote: "", minting: false, bingoToken: "",
  /* back from Stripe. `paid` is a CONFIRMED session — set only from
     /api/session's own answer, never from the fact that we were redirected
     here, because the success URL is just a URL and anyone can type it. */
  confirming: false, paid: null,
  /* embedded Checkout: the session's client_secret once the server has made
     one, and the mounted instance so it can be torn down on Back. */
  clientSecret: "", embed: null, mounting: false,
  muted: false,
  mystery: null,            // {pct, code} once the box is opened
  rolling: false, rollN: 0,
  toastT: 0,
};

const CHECKOUT_HREF = (document.querySelector('meta[name="esb-checkout"]') || {}).content || "";

/* ⚠ LIVE means the real shop's API is behind this page, so the arena's own
   checkout CHARGES rather than pretends: it posts to `/api/checkout`, which
   re-prices the order server-side and hands back a Stripe Checkout URL. No
   card field is ever drawn here — Stripe collects the card on its own page,
   exactly as the site's checkout does. Set by the <meta>, never detected.

   The site's REAL mystery rate, shipped by build.py. The arena's own deck
   draws 20–35%, which is fine on a page that only pretends; against the real
   engine a card quoting 35% builds a total `process_checkout()` refuses on
   its `client_total` guard. So when the API is live the box pays exactly what
   the engine issues — and the card then states ONE figure with no range and
   no odds, which is the rule the live site's own copy already follows. */
const LIVE = !!CHECKOUT_HREF;
const BINGO_PCT = +((document.querySelector('meta[name="esb-bingo-pct"]') || {}).content || 0);

/* ⚠ The deck. The handoff draws 10–20% off, which on this shop is WORTHLESS:
   there is a standing 15% sale (`D.promo`), discounts never stack, and the
   engine takes the better of the two — so a 10% or 14% card would change no
   price at all and the box would be a dead control. The rungs are set above
   the sale instead, against the live site's own mystery card (30%) and its
   follow-up (35%).

   ⚠ And the draw is GENUINE, which is the only thing that makes naming a
   range honest. The live site's deck is flat 30% and its copy therefore may
   not mention odds, a range or luck — `test_copy_claims_no_odds` enforces
   exactly that. Do not copy this card's wording back onto that one. Nothing
   here states a probability either way. */
/* ⚠ The fallback deck is what the arena standing ALONE pays — the proto
   server, the published artifact — where no meta tag has been injected. It
   was [20, 25, 30, 35], the handoff's weighted table, whose top rung is now
   above the 20% cap the business set on 2026-12-09. A demo that advertises a
   figure the shop will not honour is the one thing this deck may not do, so
   it is the cap, flat, exactly as the live site's is. */
const DECK = BINGO_PCT ? [BINGO_PCT] : [20];
const FLAT = DECK.length === 1;   // one rung: name the figure, never a range
const MYSTERY_LOW = Math.min(...DECK), MYSTERY_HIGH = Math.max(...DECK);
const BOX_KEY = "esb-arena-box";

/* ⚠ THE CART HAS TO SURVIVE THE HOP TO STRIPE, or paying is a one-way door.
   Stripe Checkout is a navigation away and back: the page is torn down and
   re-booted, so an in-memory cart is gone by the time the buyer returns —
   and on a CANCEL that means someone who had second thoughts about the card
   comes back to an empty arena and has to configure the whole order again.
   Nobody does; they leave.

   sessionStorage, not local: the hop is same-tab, so it survives exactly as
   long as it has to and a closed tab takes the cart with it. A cart that
   outlived the browser would be a different decision — it means quoting a
   price that may have moved — and this is not the place to take it.

   PEND_KEY is what we knew at the moment of leaving: the order id the server
   minted and the address it goes to. It is the fallback the DONE screen
   reads when /api/session cannot be reached, so a buyer whose connection
   drops on the way back is still told their order number. */
const CART_KEY = "esb-arena-cart";
const PEND_KEY = "esb-arena-pending";

const MODE_ADDON = { "Solo": "soloq", "Duo queue": "schedule" };
const SVC_NAME = {
  division: "Climb", wins: "Net wins",
  placements: "Placements", coaching: "Coaching",
};

const isMobile = () => window.innerWidth <= 1000;
// One sentence, two devices: there is no Enter key on a phone.
const EMPTY_HINT = () => isMobile()
  ? "Walk up to any game booth and tap it to configure a boost."
  : "Walk up to any game booth and press Enter to configure a boost.";
const G = () => S.data.games[S.gi];
const addonById = (id) => S.data.addons.find((a) => a.id === id);

/* ── the quote ───────────────────────────────────────────────────────────
   Reads a precomputed cell and adds the options. Nothing here derives a
   price: `[base, discount, days, etaIdx, aPriority, aModeAddon]` all came out
   of `pricing.quote()`, and gen_data.py re-checks 840 orders against the
   engine on every run, including the two properties this function depends on
   (the sale is taken off the boost alone, and add-on money is additive). */
function cellFor(st) {
  const g = S.data.games[st.gi], m = st.mode;
  if (st.svc === "coaching") return null;
  if (st.svc === "division") {
    const row = g.grid[m][st.from];
    return row ? row[st.to] : null;
  }
  if (st.svc === "wins") {
    const u = g.units.wins && g.units.wins[m];
    return u ? u[st.from][st.n - 1] : null;
  }
  if (st.svc === "placements") {
    if (st.unranked) return g.unranked ? g.unranked[m][st.n - 1] : null;
    const u = g.units.placements && g.units.placements[m];
    return u ? u[st.from][st.n - 1] : null;
  }
  return null;
}

function quote(st) {
  st = st || S;
  const g = S.data.games[st.gi];
  if (st.svc === "coaching") {
    const c = S.data.coach.grid[st.coach][st.pack];
    /* Coaching is a booking, not a climb: the engine's own branch returns
       before the sitewide sale and before the add-ons, so neither the promo
       nor the mystery code may touch it. Only the pack discount. */
    return {
      /* ⚠ Whole dollars, and never a negative saving. A coach on a half-
         dollar rate has an unrounded list price (27.5) under a rounded total
         (28), which printed "$28  Save $0" on a single hour. The struck
         figure is rebuilt from the total so the row always adds up. */
      ok: true, total: c[0], discount: Math.max(0, Math.round(c[2])),
      subtotal: c[0] + Math.max(0, Math.round(c[2])),
      addons: 0, lines: [], eta: S.data.coach.etas[c[4]],
      promoPct: 0,
      title: S.data.coach.packs[st.pack].hours + "h with "
             + S.data.coach.coaches[st.coach].name,
    };
  }
  const c = cellFor(st);
  if (!c) return { ok: false, total: 0, eta: "—", title: "—" };

  let add = 0;
  const lines = [];
  const take = (id, cost) => {
    if (!st.addons.has(id)) return;
    add += cost;
    lines.push({ id, name: addonById(id).name, cost });
  };
  take("priority", c[4]);
  take(MODE_ADDON[st.mode], c[5]);
  // the free-but-optional screen share: carried on the order and charged
  // nothing, exactly as `_addon_total()` skips a zero pct on both sides
  if (st.addons.has("stream")) lines.push({ id: "stream", name: addonById("stream").name, cost: 0 });

  const base = c[0];
  /* Never stack, best wins — `pricing.resolve_promo()`'s rule. The cell's own
     discount IS the sitewide sale; a bigger offer replaces it rather than
     adding to it. */
  const salePct = S.data.promo.pct || 0;
  const pct = Math.max(salePct, st.promoPct || 0);
  const discount = pct > salePct ? Math.round(base * pct) : c[1];
  const subtotal = base + add;
  return {
    ok: true, base, addons: add, lines, subtotal,
    discount, total: subtotal - discount,
    /* ⚠ The cell's OWN sale discount, carried out so a cart row can keep it.
       `discount` above is what this order costs RIGHT NOW, which depends on
       a promo that can be withdrawn later; this one is the figure the engine
       charges when no promo applies, and it never moves. See rowPrice(). */
    saleDiscount: c[1],
    eta: g.etas[c[3]], days: c[2],
    promoPct: pct,
    promoCode: pct > salePct ? st.promoCode : S.data.promo.code,
    title: orderTitle(st),
  };
}

function orderTitle(st) {
  const g = S.data.games[st.gi];
  if (st.svc === "division") return g.ladder[st.from] + " → " + g.ladder[st.to];
  if (st.svc === "wins") return st.n + (st.n === 1 ? " net win" : " net wins");
  if (st.svc === "placements") {
    return st.n + (st.n === 1 ? " placement game" : " placement games")
      + (st.unranked ? " · unranked" : "");
  }
  return S.data.coach.packs[st.pack].hours + "h coaching";
}

/* the tier a rung belongs to, and the rung's own division label */
function tierOf(g, idx) {
  for (const t of g.tiers) if (t.rungs.indexOf(idx) >= 0) return t;
  return g.tiers[0];
}

/* ── services a booth offers ─────────────────────────────────────────────
   Read off the game, never assumed: `offers_wins()` / `offers_placements()` /
   `offers_coaching()` decided this server-side, so a booth never prices a
   product its ladder has not got. */
function services(g) {
  const out = ["division"];
  if (g.offers.wins) out.push("wins");
  if (g.offers.placements) out.push("placements");
  if (g.offers.coaching) out.push("coaching");
  return out;
}

/* ── boot ────────────────────────────────────────────────────────────────── */
const stage = $("[data-stage]");
const intro = $("[data-intro]");
const hud = $("[data-hud]");
const sheetEl = $("[data-sheet]");
const modalEl = $("[data-modal]");
const scrim = $("[data-scrim]");

/* The intro's loader. Each call marks a REAL stage finished (the data, the
   3D engine, the fonts, the scene, the shaders) — the bar never moves on a
   timer, so a load that stalls shows as a bar that stopped. Only ever
   forwards, and a no-op once the button is live. */
function progress(pct) {
  const sp = $("[data-splash]");
  if (sp && !sp.classList.contains("is-done")) {
    const was = parseFloat(sp.style.getPropertyValue("--sp")) || 0;
    if (pct > was) {
      sp.style.setProperty("--sp", pct + "%");
      const b = sp.querySelector("[data-splash-pct]");
      if (b) b.textContent = Math.round(pct) + "%";
    }
  }
  const go = $("[data-enter]");
  if (!go || !go.disabled) return;
  const now = parseFloat(go.style.getPropertyValue("--p")) || 0;
  if (pct <= now) return;
  go.style.setProperty("--p", pct + "%");
  const n = go.querySelector("[data-load-pct]");
  if (n) n.textContent = Math.round(pct) + "%";
}

/* The intro's "Supported games" row — one chip per game in the catalogue,
   wearing the game's ABBREVIATION (`short`: LoL, VAL, TFT…) and its own
   colour as a dot, the owner's call over the full wordmarks: six short
   codes read in one line on a phone where six logos took two. The full name
   is still the accessible label and the tooltip. */
/* What players actually call them, where that differs from the catalogue's
   three-letter `short` (the owner's wording: "LOL, VALO, TFT"). Anything not
   listed falls back to `short`, so a new game is never blank. */
const INTRO_ABBR = { "valorant": "VALO", "marvel-rivals": "RIVALS" };
function introGames() {
  const box = $("[data-intro-games]"), row = $("[data-intro-games-row]");
  if (!box || !row) return;
  row.innerHTML = S.data.games.map((g) =>
    '<span class="intro-game" title="' + esc(g.name) + '" aria-label="' + esc(g.name)
    + '" style="--gc:' + esc(g.color) + '"><i aria-hidden="true"></i>' + esc(INTRO_ABBR[g.slug] || g.short)
    + "</span>").join("");
  box.hidden = false;
}

/* Lift the loading screen. Called on BOTH ways out of boot() — ready and
   failed — because a splash left up over the error is a page with no way
   forward. Removed from the tree after the fade so it can never take a tap. */
function splashDone() {
  const sp = $("[data-splash]");
  if (!sp || sp.classList.contains("is-done")) return;
  sp.classList.add("is-done");
  setTimeout(() => sp.remove(), 700);
}

async function boot() {
  progress(10);
  try {
    const r = await fetch("./assets/arena.json", { cache: "no-cache" });
    if (!r.ok) throw new Error("arena.json " + r.status);
    S.data = await r.json();
  } catch (e) {
    return fail("the shop data did not load (" + e.message + ")");
  }
  const D = S.data;
  document.documentElement.style.setProperty("--acc", D.accent);
  document.documentElement.style.setProperty("--acc-lit", D.accentLit);
  /* The trust mark. Both figures are read: `rating` is the score, and
     `tpReviews` is the part of the corpus that is on Trustpilot — the only
     count that may stand beside their name, per the same rule the reviews
     sheet follows. ⚠ The five green tiles are a PLACEHOLDER for the licensed
     Trustpilot asset, the same standing as the game marks and the payment
     marks: swap before launch. */
  const star = '<svg viewBox="0 0 20 20" aria-hidden="true"><path fill="#fff" '
    + 'd="M10 2.6 12.1 7.6 17.5 8 13.4 11.5 14.7 16.8 10 13.9 5.3 16.8 6.6 11.5 2.5 8 7.9 7.6Z"/></svg>';
  /* ⚠ The COUNT is deliberately not drawn — the score is the whole line.
     The only count that may stand beside Trustpilot's name is the 229
     actually on Trustpilot, never the 3,140-review corpus, and a line with
     no count cannot get that wrong at all. `tpReviews` stays in the data for
     the sheet that does publish it. */
  $("[data-trust]").innerHTML = '<span class="tp-stars" aria-hidden="true">'
    + star.repeat(5) + "</span><b>" + esc(D.stats.rating.split("/")[0].trim())
    + '</b><i class="tp-name"><span class="tp-on">on</span> Trustpilot</i>';
  S.region = G().regions[0];
  S.to = Math.min(G().ladder.length - 1, 12);
  drawDockHint();
  paintTop();
  introGames();
  progress(22);

  try {
    S.scene = await createShop({
      onProgress: progress,
      container: stage,
      minimap: $("[data-minimap]"),
      accent: D.accent,
      bloom: !matchMedia("(prefers-reduced-motion: reduce)").matches,
      games: D.games.map((g, i) => ({
        id: g.slug, name: g.name, color: g.color,
        from: g.floor, letter: g.name[0], abbr: g.short, short: g.short,
        // the expert who stands at this booth, for the name tag over its head
        expert: EXPERTS[g.slug] || g.short,
      })),
      nova: { name: "Nova", role: "Cashier" },
      // ⚠ Every one of these is READ. The handoff types "4.9", "12,400+",
      // "41 ORDERS CLOSED IN 24H" and a "97% SATISFIED" that no figure here
      // backs at all; these come off D.STATS through gen_data.py.
      brand: { score: D.stats.rating.split("/")[0].trim(), clients: D.stats.clients },
      copy: {
        reviewsHead: "PLAYER REVIEWS",
        deliveredHead: "DELIVERED TODAY",
        trustLine: "★ " + D.stats.rating + " · " + D.stats.reviews + " REVIEWS",
        closedLine: D.stats.closed24 + " ORDERS CLOSED IN 24H",
        mysteryTag: "MYSTERY BOX · " + (FLAT ? DECK[0] + "% OFF"
          : MYSTERY_LOW + "–" + MYSTERY_HIGH + "% OFF"),
        wallTitle: "PLAYER REVIEWS",
        wallMeta: D.stats.reviews + " REVIEWS · " + D.stats.clients + " CLIENTS",
        cashierHead: "CASHIER · SECURE CHECKOUT",
        claimLine: "A booster usually claims your order in about "
                   + D.stats.claim.replace(" min", " minutes") + ".",
        emptyCart: "YOUR CART IS EMPTY",
        emptyHint: EMPTY_HINT(),
      },
      jumbo: jumboReviews(),
      feed: D.feed.map((f) => ({
        g: gameBySlug(f.slug).short, c: gameBySlug(f.slug).color,
        a: f.frm.join(" "), b: f.to.join(" "),
        who: f.booster, reg: f.region, ago: f.mins + " min ago",
      })),
      onNear: onNear, onInteract: onInteract, onWalkEnd: onWalkEnd,
      onStep: () => S.audio && S.audio.step(),
      onJump: () => S.audio && S.audio.jump(),
    });
  } catch (e) {
    return fail(e && e.message ? e.message : String(e));
  }
  S.scene.setInputEnabled(false);
  S.loading = false;
  const go = $("[data-enter]");
  go.disabled = false;
  go.removeAttribute("aria-busy");
  go.textContent = "Configure my boost";
  splashDone();
  paintDock();
  restoreBox();
  /* ⚠ BEFORE the return is read, and in this order. A cancel reopens the pay
     step ON the cart it was abandoned with, so the cart has to be back in
     memory first; a success clears that same cart once Stripe confirms it. */
  restoreCart();
  introView();
  publishForAnalytics();
  returnFromStripe();

  /* The agents. Everything they are allowed to SAY is built from this same
     `D` — see the ⚠ at the top of agent.js for why that is not optional. */
  S.ai = createAgent({
    data: D,
    money: money,
    quote: quote,
    orderTitle: (st) => orderTitle(st),
    blankState: () => ({ gi: 0, svc: "division", from: 0, to: 0, n: 3, unranked: false,
      mode: "Solo", region: "", addons: new Set(), coach: 0, pack: 1,
      promoPct: S.promoPct }),
    currentRegion: (g) => (g.regions.indexOf(S.region) >= 0 ? S.region : ""),
    mysteryLow: MYSTERY_LOW, mysteryHigh: MYSTERY_HIGH,
    mysteryCode: () => (S.mystery ? S.mystery.code : ""),
    cart: () => {
      const t = cartTotals();
      return { items: S.cart, sub: t.sub, disc: t.disc, total: t.total };
    },
    /* Returns the row it replaced, or null, so the agent can SAY that the
       order it just added took the place of another one. */
    addItem: (st, q) => {
      const had = putInCart(st, q);
      S.audio && S.audio.coin();
      S.scene.burst(S.data.games[st.gi].color);
      paintTop(); pushCashier();
      return had ? had.game + " · " + had.title : "";
    },
    cartMax: 1,
    // the cashier's priced upsells, for Nova's greeting — see cartUpsells()
    upsells: () => cartUpsells(),
    removeItem: (i) => { S.cart.splice(i, 1); paintTop(); pushCashier(); },
    applyCode: (code) => {
      const want = String(code || "").trim().toUpperCase();
      if (!S.mystery) return { ok: false, msg: "The player has no code yet. The mystery box in "
        + "the arena gives one." };
      if (want && want !== S.mystery.code) return { ok: false, msg: "That code is not valid." };
      S.promoPct = S.mystery.pct / 100;
      S.promoCode = S.mystery.code; S.promo = S.mystery.code; S.promoOk = true;
      S.promoMsg = S.mystery.pct + "% off applied to every boost in the cart.";
      paintTop(); pushCashier();
      return { ok: true, code: S.mystery.code, pct: S.mystery.pct };
    },
    /* ⚠ The agent does not OPEN checkout itself. It asks, and the panel opens
       1.4s after the reply has rendered — so the player reads what was done
       before a payment screen takes the view. A tool that yanked the UI out
       from under the sentence explaining it is how an agent loses trust. */
    openCheckout: () => {
      clearTimeout(S.coT);
      S.coT = setTimeout(() => { if (S.cart.length) openCheckout(); }, 1400);
    },
  });

  /* ⚠ Find out whether the agents can actually reach anyone, and say nothing
     if they cannot. On this prototype's own host they can; on
     esportsboost.com there is no `window.claude` at all, so without this the
     live site would show six characters waving and offering to chat, and
     every one of them would answer "I can't get online from here". An
     invitation that cannot be honoured is worse than no invitation. Rendered
     optimistically and withdrawn on the answer, because `use()` is allowed to
     take a while and a dead panel for a second beats no panel for everyone. */
  S.ai.ready().then((ok) => {
    S.aiLive = !!ok;
    S.scene.setAgentsLive(S.aiLive);
    if (!S.aiLive && S.sheet === "chat") openSheet("cart");
    else if (S.sheet === "booth") renderSheet();
  });
}

function gameBySlug(slug) {
  return S.data.games.find((g) => g.slug === slug) || S.data.games[0];
}

/* The jumbotron and the reviews wall read one review per ladder, so the
   board is this catalogue's own proof and not one game's. */
function jumboReviews() {
  const out = [];
  S.data.games.forEach((g) => {
    const r = g.reviews[0];
    if (!r) return;
    out.push({ q: r.text, g: g.name, c: g.color, climb: r.rank,
               reg: String(r.where).split("·").pop().trim(),
               d: r.days <= 1 ? "yesterday" : r.days + " days ago" });
  });
  return out;
}

function fail(msg) {
  S.error = msg;
  splashDone();
  S.loading = false;
  const e = $("[data-intro-err]");
  e.textContent = "The 3D arena couldn't load: " + msg;
  e.hidden = false;
  const go = $("[data-enter]");
  go.textContent = "Use the classic shop";
  go.removeAttribute("aria-busy");
  go.disabled = false;
  go.onclick = () => (location.href = S.data ? S.data.classic : "/games/");
}

/* The dock's own hint. The handoff writes a different sentence per device
   because the instruction is different — there are no arrow keys on a phone. */
function drawDockHint() {
  const n = document.querySelector("[data-dock-hint]");
  if (!n) return;
  n.innerHTML = isMobile()
    ? "<b>Tap your game below</b> and you'll walk there"
    : "<b>Click your game below</b> or walk to its booth with the arrow keys"
      + "<kbd>←</kbd><kbd>↑</kbd><kbd>↓</kbd><kbd>→</kbd>";
}

/* ── entering ────────────────────────────────────────────────────────────── */
addEventListener("resize", () => { if (!S.started) introView(); });

/* On a phone the start screen is the arena in the top half and the words in
   the bottom half, so the camera is pushed down behind the copy while the
   intro is up. `setViewShift` is the same control the open sheet uses. */
function introView() {
  if (!S.scene || S.started) return;
  S.scene.setViewShift(0, isMobile() ? -innerHeight * 0.2 : 0);
}

$("[data-enter]").addEventListener("click", () => enterArena(false));

/* ⚠ ONE definition of "the arena was entered", because the return from
   Stripe enters it too — a buyer who has just paid may not be dropped back
   on "Walk the arena · Configure my boost" with their receipt behind it.

   `returning` suppresses two things and only two. The `arena_enter` event,
   because that is a render receipt for the INTRO being dismissed and
   counting a payment return as one would inflate the arm's own denominator
   against the classic shop it is being compared with. And the audio, which
   browsers only start on a real gesture — a redirect is not one, the context
   would come back suspended, and the pill would sit there claiming SOUND ON
   over silence. The sound button is the way back in, exactly as it is when a
   phone's ringer switch blocks it. */
function enterArena(returning) {
  if (S.loading || S.error || S.started) return;
  S.started = true;
  if (!returning) {
    track("arena_enter");
    /* ⚠ Entering the arena is a NAVIGATION as far as the visitor is concerned:
       the intro is the page they were reading and the arena replaces it whole.
       Without a history entry the browser's Back button leaves the SITE from
       the first thing anyone clicks, which is the one control every visitor
       trusts to undo a step. So the step gets an entry, and `popstate` below
       undoes it — the arena is then a place you can walk out of.
       The URL is derived rather than written down: the same document is served
       at `/` (the homepage) and at `/arena`, and in the proto's own dev server
       at `/` alone, so pushing a literal "/arena" would put a URL that 404s on
       reload into the dev history. From the homepage it becomes /arena; from
       anywhere already under /arena it stays put. */
    try {
      history.pushState({ esbArena: 1 }, "",
        /^\/arena(\/|$)/.test(location.pathname) ? location.pathname + location.search
                                                 : "/arena");
    } catch (e) { /* history blocked (sandboxed frame): entering still works */ }
  }
  S.scene.setViewShift(0, 0);
  intro.hidden = true;
  hud.hidden = false;
  $("[data-jump]").hidden = true;
  S.scene.start();
  S.scene.setInputEnabled(true);
  // audio starts here and nowhere earlier — browsers only allow it on a gesture
  if (returning) { paintAll(); return; }
  try {
    /* The callback is how a BLOCKED context becomes visible. A cross-origin
       frame without `allow="autoplay"`, and an iPhone whose ringer switch is
       off, both leave the context suspended — and the pill used to go on
       claiming SOUND ON over an arena that makes no noise at all. */
    /* Guarded because the arena can now be LEFT and re-entered: a second
       createAudio() would open a second context over the first, and the
       "is it actually playing" check below would then be reading the wrong
       one. The sound button owns muting; this owns existence. */
    if (!S.audio) S.audio = createAudio(() => paintTop());
    S.audio.start();
    if (S.muted) S.audio.setMuted(true);
    /* Say so if it did not take. A browser that refuses is a browser that
       refuses — but an arena that is silently mute and claims otherwise is a
       bug report nobody can act on. */
    setTimeout(() => {
      if (S.audio && !S.audio.active()) {
        toast("Sound is blocked here — tap the sound button to turn it on.", 7, false);
        paintTop();
      }
    }, 900);
  } catch (e) { /* no Web Audio: the arena is still playable */ }
  paintAll();
}

/* The exact reverse of enterArena, and the reason it is a function rather than
   two lines in the popstate handler: leaving with a booth sheet or the cashier
   open would paint the intro UNDER a panel quoting an order, which is the
   two-things-at-once defect the paused order card was fixed for. Overlays come
   down first, in the same order Escape takes them down. */
function exitArena() {
  if (!S.started) return;
  if (S.modal) closeModal();
  if (S.sheet) closeSheet();
  S.started = false;
  intro.hidden = false;
  hud.hidden = true;
  $("[data-jump]").hidden = true;
  S.scene.setInputEnabled(false);
  S.scene.setFocus(null);
  introView();
  paintAll();
}

/* Back out of the arena, and forward back into it. `esbArena` on the state is
   what tells the two apart — never the URL, because the same document answers
   at `/` and at `/arena` and a path test would read a homepage visit as being
   inside the arena. A pop with no state is the entry that existed BEFORE the
   push, which is the intro. */
addEventListener("popstate", (e) => {
  const inArena = !!(e.state && e.state.esbArena);
  if (!inArena && S.started) exitArena();
  else if (inArena && !S.started) enterArena(true);
});

/* ── proximity + interaction ─────────────────────────────────────────────── */
function onNear(id) {
  S.near = id;
  if (id) S.heading = null;
  paintPrompt();
  paintDock();
}

/* ⚠ THE WALK MAY NOT BE THE ONLY WAY IN. A booth, the cashier and the box all
   open on ARRIVAL, and arrival is paced by the frame rate: a phone that draws
   the arena slowly — or a tab the browser has throttled — walked for half a
   minute, or never arrived, and the order form simply did not open. That is
   somebody who tapped their game and got nothing. The walk gets a deadline in
   real time; past it, the thing they asked for opens where they stand. */
const WALK_MAX = 9000;
function walkTo(id) {
  S.scene.goTo(id);
  clearTimeout(S.walkT);
  S.walkT = setTimeout(() => {
    if (!S.scene || !S.scene.pending || S.scene.pending() !== id) return;
    if (S.sheet || S.modal) return;          // they are busy with something else
    S.scene.stopWalk();
    onInteract(id);
  }, WALK_MAX);
}

/* A walk the player steers out of, or one that gives up short of its booth,
   used to leave the dock saying "HEADING THERE…" with that game lit for as
   long as they wandered. The heading is only true while the walk is. */
function onWalkEnd() {
  if (!S.heading) return;
  S.heading = null;
  paintDock();
}

function onInteract(id) {
  if (!id) return;
  S.heading = null;             // arrived: nothing is being headed to any more
  if (/^chat:/.test(id)) return openChat(id, false);
  if (id === "checkout") track("arena_cashier");
  // the cashier IS Nova: arriving at the counter opens her, with the cart
  // one tab away. The top-bar Cart pill still goes straight to the cart.
  if (id === "checkout") return S.aiLive === false ? openSheet("cart") : openChat("checkout", false);
  if (id === "reviews") return openSheet("reviews");
  if (/^mystery/.test(id)) return openMystery();
  const i = S.data.games.findIndex((g) => g.slug === id);
  if (i >= 0) { track("arena_booth", { game: S.data.games[i].name }); sayPick(id); openBooth(i); }
}

/* ── the sheet ───────────────────────────────────────────────────────────── */
function openBooth(i) {
  S.boothSeen = true;           // from here on the state is a chosen order
  const was = S.gi;
  S.gi = i;
  S.rankNote = "";
  if (was !== i || S.sheet !== "booth") resetOrder();
  openSheet("booth");
  const q0 = quote();
  if (q0.ok) track("view_item", itemParams(S, q0));
  S.scene.setFocus(G().slug);
}

/* The avatar says what it came for, at the moment the game is picked. `say`
   is the game's SPOKEN name, which is neither `short` (a code — "LoL") nor
   `name` (too long for a bubble on half the catalogue); gen_data.py writes it
   per slug. */
let saidSlug = "", saidAt = 0;
function sayPick(slug) {
  const g = S.data.games.find((x) => x.slug === slug);
  if (!g) return;
  /* Both the pick and the arrival go through here — clicking a dock pill
     says the line, then the walk ends and the booth opens, which would say it
     again four seconds later. One line per game per trip. */
  const now = Date.now();
  if (slug === saidSlug && now - saidAt < 8000) return;
  saidSlug = slug; saidAt = now;
  /* The FULL name, not `say`'s short form: the bubble wraps to two lines now,
     and a caption that abbreviates what the voice is saying is the one thing
     a caption may not do. */
  const line = "Let's boost my " + g.name + " rank";
  S.scene.say(line);
  S.audio && S.audio.speak(line);
}

function resetOrder() {
  const g = G();
  const svcs = services(g);
  if (svcs.indexOf(S.svc) < 0) S.svc = "division";
  S.from = 0;
  S.to = Math.min(g.ladder.length - 1, 12);
  S.unranked = false;
  if (!g.offers.duo) S.mode = "Solo";
  if (g.regions.indexOf(S.region) < 0) S.region = g.regions[0];
  // ⚠ The screen share is free-but-OPTIONAL and ships unticked — the live
  // site's documented default, which `test_free_optional_addons()` locks.
  // Pre-ticking it here would sell an option the order does not carry.
  S.addons = new Set();
}

function openSheet(which) {
  S.sheet = which;
  S.modal = null;
  sheetEl.hidden = false;
  S.scene.setInputEnabled(false);
  // on a phone the sheet covers most of the arena: let the scene idle so
  // the form, not the 3D behind it, gets the frame budget (see scene.js)
  if (S.scene.setQuiet) S.scene.setQuiet(isMobile());
  S.audio && S.audio.open();
  renderSheet();
  shiftView();
  paintPrompt();
  paintDock();
}

function closeSheet() {
  S.sheet = null;
  sheetEl.hidden = true;
  // keepPlace() keys on this, so a closed sheet must not look like the same
  // one still open — otherwise re-opening the same booth restores a scroll
  // position from a visit the reader has finished with.
  sheetEl.dataset.kind = "";
  if (!S.modal) S.scene.setInputEnabled(true);
  S.scene.setFocus(null);
  S.scene.setViewShift(0, 0);
  if (S.scene.setQuiet) S.scene.setQuiet(false);
  S.audio && S.audio.close();
  paintAll();
}

/* The camera frames the booth screen in whatever room the sheet leaves. The
   shift is MEASURED off the sheet, not written down: it is a vw-capped
   `min()` on desktop and a vh-capped one on the phone, so a constant would be
   wrong at most widths. Same reasoning as the real shop's `--mb-h`. */
function shiftView() {
  if (!S.scene) return;
  if (!S.sheet) return S.scene.setViewShift(0, 0);
  const r = sheetEl.getBoundingClientRect();
  if (isMobile()) S.scene.setViewShift(0, r.height / 2);
  else S.scene.setViewShift(r.width / 2 + 16, 0);
}
addEventListener("resize", () => {
  shiftView();
  drawDockHint();
  $("[data-jump]").hidden = true;
});

/* ── render: the sheet ───────────────────────────────────────────────────── */
function renderSheet() {
  if (!S.sheet) return;
  if (S.sheet === "booth") return renderBooth();
  if (S.sheet === "cart") return renderCart();
  if (S.sheet === "reviews") return renderReviews();
  if (S.sheet === "chat") return renderChat();
}

/* ── a re-render must not move the form ──────────────────────────────────
   ⚠ EVERY CONTROL IN THE SHEET CALLS renderSheet(), WHICH REWRITES THE WHOLE
   PANEL. Setting innerHTML destroys the scroll container and the focused
   node along with it, so picking Solo, ticking an extra or changing the
   service threw the reader back to the top of the form — on the one surface
   where they are part-way through configuring an order, and worst on a phone
   where the extras are a scroll and a half down. Re-rendering the whole
   panel is the right trade for a form this small; losing the reader's place
   while doing it is not.

   `preventScroll` on the restored focus is not optional: focusing a node
   scrolls it into view by default, which would undo the scrollTop we just
   put back.

   The place is kept only when the SAME panel is being redrawn. Opening a
   different sheet, or a different modal step, is a new thing to read and
   belongs at the top. */
function ctlKey(n) {
  if (!n || !n.attributes) return null;
  const bits = [];
  for (let i = 0; i < n.attributes.length; i++) {
    const a = n.attributes[i];
    if (a.name.indexOf("data-") !== 0) continue;
    bits.push("[" + a.name + '="'
      + String(a.value).replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '"]');
  }
  return bits.length ? n.tagName.toLowerCase() + bits.join("") : null;
}

function keepPlace(scroller, write, find) {
  const act = document.activeElement;
  const top = scroller ? scroller.scrollTop : 0;
  const key = scroller && act && scroller.contains(act) ? ctlKey(act) : null;
  write();
  const next = find ? find() : scroller;
  if (!next) return;
  if (top) next.scrollTop = top;
  if (key) {
    const n = next.querySelector(key);
    if (n && !opensOnFocus(n)) n.focus({ preventScroll: true });
  }
}

/* ⚠ On a touch device, focusing a <select> OPENS its picker and focusing a
   text field raises the keyboard. Picking a rank fires `change`, the sheet
   re-renders, and restoring focus to the new select re-opened the iOS picker
   the reader had just closed — so every rank pick asked twice. Those
   controls get their scroll place back, never their focus, on a coarse
   pointer; a keyboard user on desktop still keeps theirs. */
function opensOnFocus(n) {
  const coarse = window.matchMedia && matchMedia("(pointer: coarse)").matches;
  if (!coarse) return false;
  const t = n.tagName;
  return t === "SELECT" || t === "TEXTAREA"
    || (t === "INPUT" && !/^(checkbox|radio|button|submit)$/i.test(n.type));
}

function sheetShell(color, tile, title, sub, body, foot) {
  const kind = S.sheet || "";
  const same = sheetEl.dataset.kind === kind;
  sheetEl.style.setProperty("--gc", color);
  // which sheet this is, so the phone layout can differ per kind
  sheetEl.dataset.kind = kind;
  const html =
    '<i class="sheet-bar"></i>'
    + '<div class="sheet-head">'
    + (tile ? '<span class="sheet-tile">' + esc(tile) + "</span>" : "")
    + '<div class="sheet-tt"><h2 class="sheet-h">' + esc(title) + "</h2>"
    + '<p class="sheet-sub">' + esc(sub) + "</p></div>"
    + '<button class="sheet-x" data-close aria-label="Close">✕</button></div>'
    + '<div class="sheet-body">' + body + "</div>"
    + (foot ? '<div class="sheet-foot">' + foot + "</div>" : "");
  keepPlace(same ? $(".sheet-body", sheetEl) : null,
            () => { sheetEl.innerHTML = html; },
            () => $(".sheet-body", sheetEl));
  $("[data-close]", sheetEl).addEventListener("click", closeSheet);
  scrollHint($(".sheet-body", sheetEl));
}

/* ⚠ Marks a scrollable body so CSS can fade its bottom edge, and clears the
   mark at the end of the scroll. Set from JS rather than in the markup,
   because whether this body overflows depends on the window height, the game
   and how many extras its ladder ships — a fade over a list that already
   fits points at nothing, which is the same reason the site's own
   `initScrollHints()` measures instead of guessing.

   `ro` is what makes it survive the panel's own content changing underneath
   it: switching service tab, toggling an extra and the rank row growing a
   second line all change the height without any scroll happening. */
function scrollHint(el) {
  if (!el) return;
  const mark = () => {
    const more = el.scrollHeight - el.clientHeight - el.scrollTop > 6;
    if (more) el.dataset.more = "1"; else delete el.dataset.more;
  };
  el.addEventListener("scroll", mark, { passive: true });
  if (window.ResizeObserver) {
    const ro = new ResizeObserver(mark);
    ro.observe(el);
    [...el.children].forEach((c) => ro.observe(c));
  }
  mark();
  requestAnimationFrame(mark);   // after layout, when fonts and art have landed
}

function renderBooth() {
  const g = G(), q = quote();
  const svcs = services(g);
  const ex = S.ai.infoFor("chat:" + g.slug);
  const askable = S.aiLive !== false;
  /* The expert sits at the TOP of the panel, above the first control: the
     player who needs help needs it before they start guessing at ranks, not
     after they have filled the form in. It snapshots the configuration so
     "back to configurator" returns the exact order, not a fresh default. */
  let b = askable
    ? '<button class="ch-ask" data-ask style="--gc:' + esc(g.color) + '">'
      + '<i class="ch-ask-av">' + esc(ex.initial) + "</i>"
      + '<span><b>Not sure what to pick? Ask ' + esc(ex.name) + "</b>"
      + "<s>" + esc(g.short) + " expert · online now</s></span>"
      + '<em>Chat →</em></button>'
    : "";

  // service
  b += '<div><p class="lab">Service</p><div class="chips">'
    + svcs.map((s) => '<button class="chip" data-svc="' + s + '" aria-pressed="'
        + (S.svc === s) + '">' + esc(SVC_NAME[s]) + "</button>").join("")
    + "</div></div>";

  if (S.svc === "division") {
    /* The two ends and the climb they add up to are one decision, so they
       are one framed block rather than three stacked label+control groups on
       a flat ground. Same controls, same hooks — it is the grouping that
       changed. */
    b += '<div class="climb">'
      + '<div class="two"><div><p class="lab">You are here</p>' + rankPicker("from")
      + '</div><div class="to-end"><p class="lab lab-to">You want to be</p>'
      + rankPicker("to") + "</div></div>"
      /* ⚠ The two ends are NOT equal and must not look it. The rank the
         player is buying is the target — it is the whole reason the panel is
         open — and drawn in the same weight and colour as the rank they are
         leaving it read as a range, with the eye landing on whichever came
         first. The target takes the accent; the start is stepped back to
         muted. Same call the site's own card makes with `.ob-rank-target`. */
      + (S.rankNote ? '<p class="ranknote" role="status">' + esc(S.rankNote) + "</p>" : "")
      + '<div class="climbsum"><b><span class="cs-from">' + esc(g.ladder[S.from])
      + '</span><i class="climb-arr">→</i><span class="cs-to">' + esc(g.ladder[S.to])
      + "</span>"
      + ''
      + '</b><s>' + (S.to - S.from) + " " + (S.to - S.from === 1 ? "division" : "divisions")
      + "</s></div>" + ladderBar() + "</div>";
  } else if (S.svc === "coaching") {
    b += '<div><p class="lab">Coach</p><div class="chips">'
      + S.data.coach.coaches.map((c, i) => '<button class="chip" data-coach="' + i
          + '" aria-pressed="' + (S.coach === i) + '">' + esc(c.name) + "</button>").join("")
      + "</div><p class=\"unitnote\">"
      + esc(S.data.coach.coaches[S.coach].rank + " · " + S.data.coach.coaches[S.coach].role
            + " · " + money(S.data.coach.coaches[S.coach].rate) + "/hour")
      + "</p></div>";
    b += '<div><p class="lab">How long</p><div class="chips">'
      + S.data.coach.packs.map((p, i) => '<button class="chip" data-pack="' + i
          + '" aria-pressed="' + (S.pack === i) + '">' + p.hours
          + (p.hours === 1 ? " hour" : " hours")
          + (p.disc ? " · −" + Math.round(p.disc * 100) + "%" : "") + "</button>").join("")
      + "</div></div>";
  } else {
    if (S.svc === "placements") {
      b += '<div><p class="lab">Where you are</p><div class="seg">'
        + '<button data-ranked="0" aria-pressed="' + (!S.unranked) + '">I have a rank</button>'
        + '<button data-ranked="1" aria-pressed="' + (S.unranked) + '">Unranked</button>'
        + "</div></div>";
    }
    if (!(S.svc === "placements" && S.unranked)) {
      b += '<div><p class="lab">Current rank</p>' + rankPicker("from") + "</div>";
    }
    const unit = quote({ ...S, n: 1 });
    b += '<div><p class="lab">How many</p><div class="units">'
      + Array.from({ length: S.data.unitMax }, (_, k) =>
        '<button class="unit" data-n="' + (k + 1) + '" aria-pressed="'
        + (S.n === k + 1) + '">' + (k + 1) + "</button>").join("")
      + '</div><p class="unitnote"><b>' + esc(money(unit.total)) + "</b> per "
      + (S.svc === "wins" ? "win" : "game") + " at this rank</p></div>";
  }

  // queue + region
  if (S.svc !== "coaching") {
    // the two choices that move the number, side by side (the handoff's row)
    const regionBlock = '<div><p class="lab">Region</p>'
      + '<div class="field"><select data-region aria-label="Region">'
      + g.regions.map((r) => '<option' + (r === S.region ? " selected" : "") + ">"
          + esc(r) + "</option>").join("")
      + "</select></div></div>";
    if (g.offers.duo) {
      /* ⚠ THE EXPLANATION IS UNDER THE ROW, NOT INSIDE THE BUTTON, AND THAT IS
         A MEASUREMENT RATHER THAN A PREFERENCE. The seg is one cell of a
         two-up grid in a 420px sheet, so each button is **89px** wide — and
         "They play alone", set inside it, wrapped to two lines and ran out of
         a 44px button, while Duo's one-line "+55%" sat beside it. Two buttons
         in one control disagreeing about their own height is the tell.
         No size fixes it: at 89px there is no sentence worth writing.

         So the button carries only what has to be read AT the choice — the
         name, and Duo's delta, which must stay visible before it is picked —
         and the sentence moves under the whole row, where it has the sheet's
         full width and can say something truer than "alone". It describes the
         SELECTED mode, so it is one line rather than two competing ones.

         The delta is read off `duoMult`, never typed: the handoff's own
         "+40%" is wrong against this engine. */
      const duoPct = Math.round((S.data.duoMult - 1) * 100);
      b += '<div class="qrow"><div class="two">'
        + '<div><p class="lab">How it\'s played</p><div class="seg">'
        + '<button data-mode="Solo" aria-pressed="' + (S.mode === "Solo")
        + '">Solo</button>'
        + '<button data-mode="Duo queue" aria-pressed="' + (S.mode === "Duo queue")
        + '">Duo<em>+' + duoPct + "%</em></button></div></div>" + regionBlock
        + '</div><p class="segnote">'
        + (S.mode === "Solo"
            ? "Your booster plays alone on your account."
            : "You play every game in a party with your booster.")
        + "</p></div>";
    } else b += regionBlock;

    // extras — the REAL add-ons, with the REAL percentages
    const live = S.data.addons.filter((a) =>
      !a.incl && (!a.mode || a.mode === S.mode));
    b += '<div><p class="lab">Extras</p>'
      + live.map((a) => {
        const c = cellFor(S);
        const cost = !c ? 0
          : a.id === "priority" ? c[4] : a.id === MODE_ADDON[S.mode] ? c[5] : 0;
        const free = a.pct === 0;
        // the struck reference price is a percentage of the UNROUNDED boost,
        // which is the figure the engine's own `addon_list_price()` uses
        const was = free && a.wasPct && c
          ? '<span class="was">' + esc(money(c[6] * a.wasPct)) + "</span>" : "";
        /* a switch rather than a checkbox: the handoff's control, and the
           one that reads as "on/off" rather than "tick to agree" */
        return '<label class="opt' + (free ? " opt-free" : "") + '">'
          + '<input type="checkbox" data-addon="' + a.id + '"'
          + (S.addons.has(a.id) ? " checked" : "") + ">"
          + '<span class="on"><span class="nm">' + esc(a.name)
          + (free ? '<i class="flag">FREE</i>' : "")
          + '</span><span class="nt">' + esc(a.note) + "</span></span>"
          + '<span class="pr">' + was + (free ? "+$0" : "+" + esc(money(cost)))
          + '</span><i class="sw" aria-hidden="true"></i></label>';
      }).join("")
      /* The phone gets the same add-ons as two 44px toggle chips. ⚠ The
         percentage on a chip is READ (`a.pct`), not typed: the handoff draws
         "Priority +20%" and "Stream +10%" and this engine charges +15% and
         nothing at all. A chip is small enough to look like decoration and is
         still a price. */
      + '<div class="opt-chips">' + live.map((a) => {
        const on = S.addons.has(a.id);
        const tag = a.pct === 0 ? "FREE" : "+" + Math.round(a.pct * 100) + "%";
        /* ⚠ Only the ON state is drawn. A chip that is not selected does not
           need a grey pill announcing it — the border, the ground and
           `aria-pressed` already say so three ways, and the word was the
           loudest thing on an unselected row, reading as a disabled control
           rather than an offer. The selected chip keeps its mark, because
           that one is a confirmation rather than a label. */
        return '<button class="opt-chip" data-addon-chip="' + a.id + '" aria-pressed="'
          + on + '"><b>' + esc(a.name) + "</b><s>" + tag + "</s>"
          + (on ? '<i>\u25cf ON</i>' : "") + "</button>";
      }).join("") + "</div>"
      + "</div>";

    // what every order carries anyway — stated, never drawn as a choice
    b += '<div><p class="lab">What\'s included</p><ul class="incl">'
      + S.data.addons.filter((a) => a.incl)
        .map((a) => "<li>" + esc(a.name) + " — " + esc(a.note) + "</li>").join("")
      + S.data.inline.map((t) => "<li>" + esc(t) + "</li>").join("")
      + "</ul></div>";
  }

  // the ladder's own reviews, never another ladder's
  if (g.reviews.length) {
    /* The handoff's header: the label on the left, the score and the count on
       the right. ⚠ The figures stay OURS — 4.7 and the 3,140-review corpus,
       not the 4.9 · 3,120 drawn there — and the count beside a bare star row
       is the corpus, which is what the average is computed over. */
    b += '<div class="proof"><div class="proof-top"><h3>Player reviews</h3>'
      + '<span><i>★★★★★</i><b>' + esc(S.data.stats.rating.split("/")[0].trim())
      + "</b> · " + esc(S.data.stats.reviews) + "</span></div>"
      + g.reviews.slice(0, 2).map((r) => '<div class="rv"><p>"' + esc(r.text) + '"</p>'
        + '<span class="rv-m"><s>' + esc(r.by) + " · verified order</s>"
        + "<b>" + esc(r.rank) + "</b></span></div>").join("")
      + "</div>";
  }
  /* Two label cells over two value cells, sharing one baseline. It was two
     stacked columns bottom-aligned against each other, which left the ETA
     floating opposite nothing and — with no margin reset on a 34px <p> — put
     ~45px of dead ground between "Total" and the figure under it. */
  const foot = '<div class="money">'
    + '<p class="k">Delivered in</p><p class="k kr">Total</p>'
    + '<p class="e">' + esc(q.eta) + "</p>"
    + '<p class="vrow">'
    + (q.discount ? '<span class="cutp">' + esc(money(q.subtotal))
        + '</span><span class="save">Save ' + esc(money(q.discount)) + "</span>" : "")
    + '<b class="v">' + esc(money(q.total)) + "</b></p></div>"
    + '<button class="btn" data-add' + (q.ok ? "" : " disabled") + ">Add to cart</button>"
    + '<p class="foot-note"><i>★ ' + esc(S.data.stats.rating) + "</i> from "
    + esc(S.data.stats.reviews) + " reviews · " + esc(S.data.guarantees[0].proof) + "</p>";

  sheetShell(g.color, g.name[0], g.name,
    "From " + money(g.floor) + " · " + g.roster.free
    + (g.roster.free === 1 ? " booster free now" : " boosters free now"), b, foot);
  wireBooth();
  // the booth's own screen reads the same quote the panel does, so the two
  // can never show two prices — and it names what is being configured, since
  // "YOUR DESIRED RANK" over a coaching booking is about something else
  S.scene.setBoothClimb(g.slug, q.ok ? {
    label: S.svc === "division" ? "YOUR DESIRED RANK"
      : S.svc === "coaching" ? "YOUR SESSION" : "YOUR ORDER",
    goal: S.svc === "division" ? g.ladder[S.to] : orderTitle(S),
    eta: q.eta,
  } : null);
}

/* ONE control per end, naming the whole rank — the handoff's desktop panel.
   It was a tier select beside a division select, which is two decisions for
   something a player holds in their head as one ("Gold IV"), and four
   controls on screen for a climb that has two ends. The ladder is at most a
   few dozen rungs, so a plain list of them is shorter to use than a pair. */
function rankPicker(end) {
  const g = G(), idx = end === "to" ? S.to : S.from;
  return '<div class="field"><select data-rank="' + end + '" aria-label="'
    + (end === "to" ? "Target rank" : "Current rank") + '">'
    + g.ladder.map((name, i) => '<option value="' + i + '"'
        + (i === idx ? " selected" : "") + ">" + esc(name) + "</option>").join("")
    + "</select></div>";
}

/* The ladder, as the handoff draws it: one segment per tier with the crossed
   span lit, and the tier names under it. It is the one thing in the panel
   that shows the SHAPE of the climb rather than its endpoints. */
function ladderBar() {
  const g = G(), lo = Math.min(S.from, S.to), hi = Math.max(S.from, S.to);
  return '<div class="lad">'
    + g.tiers.map((t) => {
        const a = t.rungs[0], b = t.rungs[t.rungs.length - 1];
        const on = b >= lo && a <= hi;         // this tier is crossed
        const here = S.from >= a && S.from <= b;
        return '<i class="lad-seg' + (on ? " on" : "") + (here ? " at" : "") + '"></i>';
      }).join("")
    + "</div><div class='lad-caps'>"
    + g.tiers.map((t) => {
        const a = t.rungs[0], b = t.rungs[t.rungs.length - 1];
        const on = b >= lo && a <= hi;
        return "<i" + (on ? ' class="on"' : "") + ">"
          + esc(t.name.length > 5 ? t.name.slice(0, 4) : t.name) + "</i>";
      }).join("")
    + "</div>";
}

/* The target is clamped above the current rank and never moves it. The
   CURRENT rank is the opposite case, and it used to be clamped under the
   target too: a Platinum player opening the panel on Iron IV → Gold IV picked
   "Platinum II" and was silently snapped back to Silver I, with no way to say
   where they are without first moving the other control (the owner's report,
   2026-12-11). Where somebody IS is a fact, so it is taken as given and the
   target follows it up by one tier's worth of rungs. */
function setEnd(end, idx) {
  const g = G(), last = g.ladder.length - 1;
  idx = Math.max(0, Math.min(last, idx));
  S.rankNote = "";
  if (S.svc !== "division") { S.from = idx; return; }
  if (end === "to") {
    S.to = Math.max(S.from + 1, idx);
    if (S.to !== idx) S.rankNote = "Your desired rank must be higher than your current rank.";
    return;
  }
  S.from = Math.min(last - 1, idx);
  if (S.from !== idx) S.rankNote = g.ladder[last] + " is the top of the ladder, so we set your current rank to " + g.ladder[S.from] + ".";
  if (S.to <= S.from) {
    const tier = (g.tiers || []).find((t) => t.rungs.indexOf(S.from) >= 0);
    S.to = Math.min(last, S.from + (tier ? tier.rungs.length : 1));
    if (!S.rankNote) S.rankNote = "Your desired rank must be higher than your current rank.";
  }
}

function wireBooth() {
  const on = (sel, ev, fn) => sheetEl.querySelectorAll(sel).forEach((n) =>
    n.addEventListener(ev, fn));

  on("[data-svc]", "click", (e) => {
    S.svc = e.currentTarget.dataset.svc;
    S.rankNote = "";
    /* ⚠ Net wins and Placements let the rank be the TOP rung (a Challenger
       buys wins too); a climb cannot start there. Coming back to Climb from
       one of them left from = to = the last rung: "— $0", a dead Add button,
       and the next target pick ran off the end of the ladder. The start is
       pulled back inside the ladder first, then the target put above it. */
    if (S.svc === "division") {
      const last = G().ladder.length - 1;
      S.from = Math.max(0, Math.min(last - 1, S.from));
      if (S.to <= S.from || S.to > last) S.to = S.from + 1;
    }
    blip(); renderSheet();
  });
  on("[data-rank]", "change", (e) => {
    setEnd(e.currentTarget.dataset.rank, parseInt(e.currentTarget.value, 10));
    blip(); renderSheet();
  });
  on("[data-n]", "click", (e) => { S.n = +e.currentTarget.dataset.n; blip(); renderSheet(); });
  on("[data-ranked]", "click", (e) => {
    S.unranked = e.currentTarget.dataset.ranked === "1"; blip(); renderSheet();
  });
  on("[data-mode]", "click", (e) => {
    S.mode = e.currentTarget.dataset.mode;
    /* The queue owns its add-ons: the other queue's option is dropped rather
       than left on an order the server would not bill for. */
    Object.values(MODE_ADDON).forEach((id) => { if (id !== MODE_ADDON[S.mode]) S.addons.delete(id); });
    blip(); renderSheet();
  });
  on("[data-coach]", "click", (e) => { S.coach = +e.currentTarget.dataset.coach; blip(); renderSheet(); });
  on("[data-pack]", "click", (e) => { S.pack = +e.currentTarget.dataset.pack; blip(); renderSheet(); });
  on("[data-region]", "change", (e) => { S.region = e.currentTarget.value; renderSheet(); });
  on("[data-addon]", "change", (e) => {
    const id = e.currentTarget.dataset.addon;
    if (e.currentTarget.checked) S.addons.add(id); else S.addons.delete(id);
    blip(); renderSheet();
  });
  on("[data-addon-chip]", "click", (e) => {
    const id = e.currentTarget.dataset.addonChip;
    if (S.addons.has(id)) S.addons.delete(id); else S.addons.add(id);
    blip(); renderSheet();
  });
  const ask = $("[data-ask]", sheetEl);
  if (ask) ask.addEventListener("click", () => { blip(); openChat("chat:" + G().slug, true); });
  const add = $("[data-add]", sheetEl);
  if (add) add.addEventListener("click", addToCart);
}

const blip = () => S.audio && S.audio.blip();

/* ── the funnel ──────────────────────────────────────────────────────────
   The arena reports through the SITE's own pipeline: a dataLayer push, which
   `analytics.js` mirrors into /api/collect, exactly as app.js does. One
   definition of the funnel and one store, so /ops compares the two arms
   rather than two pipelines that drifted.

   ⚠ The event NAMES and the payload shape are app.js's deliberately. The
   whole point of this build is an A/B against the classic shop, and two arms
   reporting different events cannot be compared at all. It is also why no
   extra Meta event is fired here: the site sends PageView, Lead,
   InitiateCheckout and Purchase, and an arm that additionally fired
   ViewContent would skew the optimiser toward itself on tracking alone.
   InitiateCheckout and Purchase are not this page's job either — they fire on
   the real checkout and success pages, which the hand-off goes through. */
function track(event, params) {
  try {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event }, params || {}));
  } catch (e) { /* tracking must never break the shop */ }
}

function itemParams(st, q) {
  const g = S.data.games[st.gi];
  return {
    currency: "USD", value: q.total,
    items: [{
      item_id: g.slug, item_name: g.name, item_category: st.svc,
      item_variant: q.title, price: q.total, quantity: 1,
    }],
  };
}

/* ⚠ `configure` and `engage` are NOT pushed from here, and `add_to_cart` is
   not bridged by the site at all. analytics.js detects a re-quote ITSELF, by
   reading `window.esbState()` / `window.esbQuote()` every time a control is
   touched and comparing signatures — deliberately watching the contract
   rather than app.js's internals. So the arena publishes the same two
   functions instead of inventing a second definition of "the visitor changed
   their mind", and the SAME watcher then measures both arms of the A/B. A
   second definition would be two numbers that are not comparable, which is
   the one thing this experiment cannot afford.

   The state is handed over in the SITE's shape — the same `siteOrder()` the
   checkout hand-off writes — because that is what analytics.js reads. */
/* ⚠ THE ORDER REPORTED IS THE ONE IN PLAY, NOT ALWAYS THE BOOTH'S. On a
   booth it is the form being configured. Everywhere else — the cashier, a
   chat — it is the CART: an order an expert added, or an extra taken at the
   till, never touches the booth state, so reporting `S` there filed a
   Valorant order with two extras as the default League climb with none,
   and /ops showed the wrong game for the whole back half of the visit. */
function orderInPlay() {
  const it = S.cart[0];
  return (S.sheet === "booth" || !it) ? null : it;
}
/* Before a booth has been opened and with nothing in the cart there IS no
   order: the state holds the arena's default climb, which the visitor never
   chose. Reporting it stamped "League Iron IV → Gold IV" on the first steps
   of a visit that went straight to Valorant. */
function noOrderYet() { return !S.cart.length && !S.boothSeen && S.sheet !== "booth"; }
function publishForAnalytics() {
  window.esbState = () => {
    if (noOrderYet()) return null;
    const it = orderInPlay();
    return it ? it.order : siteOrder(S);
  };
  // analytics.js only ever calls this with the state above; the argument is
  // accepted and ignored rather than trusted, since this engine prices from
  // the arena's own state object
  window.esbQuote = () => {
    if (noOrderYet()) return null;
    const it = orderInPlay();
    if (it) return { total: rowPrice(it).total, summary: it.title, invalid: false };
    const q = quote();
    return { total: q.total, summary: q.title, invalid: !q.ok };
  };
}

/* ── cart ────────────────────────────────────────────────────────────────── */
/* ONE row builder. The Add button and the agent's add_to_cart tool both come
   through here, so a row the agent put in the cart is the same object the
   receipt, the kiosk and checkout already know how to read. */
/* ── the hand-off to the real shop ───────────────────────────────────────
   ⚠ THE ARENA MUST NEVER TAKE MONEY. Its own checkout mints an order number
   with Math.random() and does nothing else — fine for a prototype on its own
   page, a shop that loses orders anywhere near a card field. On the real
   domain the cart hands off instead: it writes the configuration (never a
   price) into `esb.order.v1`, the key `app.js` already uses for exactly this,
   and sends the buyer to the site's own checkout, where
   `payments.build_session()` re-prices the order server-side and refuses any
   total the page did not show.

   So every row carries the order in the REAL site's own shape, built here
   where the state is, rather than reconstructed later from a title string. */
function siteOrder(st) {
  const g = S.data.games[st.gi];
  return {
    game: g.name,
    service: st.svc,
    from: g.ladder[st.from], to: g.ladder[st.to],
    mode: st.mode,
    wins: st.svc === "wins" ? st.n : 3,
    placements: st.svc === "placements" ? st.n : 3,
    unranked: !!st.unranked,
    region: st.region,
    // the player picked a server in the arena, so it is their choice and the
    // site's geo default must not move it
    regionPicked: true,
    addons: [...st.addons],
    /* ⚠ The arena's mystery code is NOT passed. It is minted in this browser
       (see the README) and the real engine only honours a token its own
       `mystery.py` issued — passing it would either be ignored, so the buyer
       meets a higher price than the arena quoted, or rejected outright. The
       sitewide sale still applies on the other side; the arena's own box has
       to move to real tokens before it can survive this hop. */
    promo: "",
    bundle: null,
    coach: st.coach, pack: st.pack, focus: [0], slot: "",
    account: "", booster: "",
  };
}

function cartRow(st, q) {
  const g = S.data.games[st.gi];
  return {
    order: siteOrder(st),
    slug: g.slug, game: g.name, color: g.color, short: g.short,
    svc: st.svc, title: q.title,
    meta: [st.svc === "coaching" ? null : st.mode,
           st.svc === "coaching" ? null : (g.regions.indexOf(st.region) >= 0 ? st.region : null),
           ...q.lines.map((l) => l.name)].filter(Boolean).join(" · "),
    base: q.base || 0, addons: q.addons, lines: q.lines,
    total: q.total, subtotal: q.subtotal, discount: q.discount,
    // what this row costs with no promo on it — see rowPrice()
    saleDisc: q.saleDiscount,
    eta: q.eta, coaching: st.svc === "coaching",
  };
}

/* ⚠ THE CART HOLDS ONE ORDER, AND IT IS A LIMIT OF THE CHECKOUT RATHER THAN
   A PREFERENCE. `/api/checkout` takes a single CONFIGURATION and re-prices it
   server-side; there is no multi-item charge to send it. The cart accepted any
   number and `payRow()` quietly paid for the OLDEST — so the cart sheet
   advertised "3 items" over a combined total, the agent happily added a
   fourth, and the buyer first learned which one was actually being bought at
   step 2 of checkout, after typing their email. A cart that cannot charge what
   it shows is worse than one that holds a single order and says so.

   Adding over a full cart REPLACES, and every caller says what it replaced.
   Refusing would make "Add to cart" a dead button at the moment it is pressed,
   which is the one thing a primary action may not be; replacing without a word
   would lose a configuration the player built. */
function putInCart(st, q) {
  const had = S.cart[0] || null;
  S.cart = [cartRow(st, q)];
  // one event for every way an order lands in the cart — the booth's Add,
  // an agent's add_to_cart and an extra taken at the till all come through here
  track("arena_cart", { game: S.data.games[st.gi].name, addon: [...st.addons].join(",") });
  return had;
}

function addToCart() {
  const g = G(), q = quote();
  if (!q.ok) return;
  const had = putInCart(S, q);
  track("add_to_cart", itemParams(S, q));
  S.audio && S.audio.coin();
  S.scene.burst(g.color);
  toast((had
      ? "Swapped " + had.short + " · " + had.title + " for "
      : "Added ")
    + g.short + " · " + q.title + ". Walking you to the cashier\u2026");
  pushCashier();
  closeSheet();
  /* closeSheet() repaints, so the heading is set after it or the dock would
     not say where the avatar is going. */
  S.heading = "checkout";
  paintTop(); paintDock();
  clearTimeout(S.goT);
  S.goT = setTimeout(() => S.scene && walkTo("checkout"), 450);
}

function cartTotals() {
  /* Recomputed from each line's own base so a code applied after the fact
     re-prices every item the same way the engine would, and coaching is left
     alone — its branch never took the sale and must not take this either. */
  const salePct = S.data.promo.pct || 0;
  const pct = Math.max(salePct, S.promoPct || 0);
  let sub = 0, disc = 0;
  S.cart.forEach((it) => {
    sub += it.subtotal;
    if (it.coaching) { disc += it.discount; return; }
    // same rule as rowPrice(): never the figure the row was added with
    disc += pct > salePct ? Math.round(it.base * pct) : saleDiscOf(it, salePct);
  });
  return { sub, disc, total: sub - disc, pct };
}

function renderCart() {
  const t = cartTotals();
  /* ⚠ THE TAB BAR WAS BUILT AND THROWN AWAY. This read `let b = …cashTabs…`
     and then BOTH branches below reassigned `b`, so the "Chat with Nova |
     Cart" switcher never rendered in the cart — and `wireCashTabs()` was
     never called here either, so even if it had, nothing would have
     listened. A player who talked to Nova and then opened the Cart tab had
     no way back to the conversation except the "Ask Nova" row further down.
     Held in its own const and prepended once the body exists. */
  /* The test is whether a CONVERSATION exists, not which tab was last
     pressed: opening the cart from the top bar after talking to Nova is
     exactly when somebody wants the way back, and keying on `cashTab` hid
     the bar in that case. `cashTabs("cart")` marks the pressed state from
     its argument, so the bar is right whatever `cashTab` happens to hold. */
  const tabs = S.chats.checkout ? cashTabs("cart") : "";
  let b;
  if (!S.cart.length) {
    b = '<div class="empty"><b>Nothing here yet</b><span>' + esc(EMPTY_HINT())
      + "</span></div>";
  } else {
    b = S.cart.map((it, i) => '<div class="ci" style="--gc:' + it.color + '">'
      + '<i class="ci-bar"></i><div class="ci-b">'
      + '<span class="ci-g">' + esc(it.game) + "</span>"
      + '<p class="ci-t">' + esc(it.title) + "</p>"
      + '<span class="ci-m">' + esc(it.meta || SVC_NAME[it.svc]) + "</span></div>"
      + '<div class="ci-r"><div class="ci-p">' + esc(money(it.subtotal)) + "</div>"
      + '<button class="ci-x" data-rm="' + i + '">Remove</button></div></div>').join("");
  }
  b = tabs + b;
  /* ⚠ A way INTO the cashier's chat from the cart. The tab above only
     appears once a conversation exists, and the only way to start one was to
     walk the avatar all the way to the kiosk — so from the cart, which is
     where somebody actually has a question about their order, Nova was
     unreachable. Drawn only when the agents can really answer (`aiLive`),
     the same rule that governs every other Ask affordance on the page: an
     invitation that cannot be honoured is worse than none. */
  if (S.aiLive !== false) {
    b += '<button class="ask-nova" data-ask-nova>'
      + '<span class="ask-av" aria-hidden="true">N</span>'
      + '<span class="ask-tx"><b>Ask Nova</b>'
      + "<i>" + esc(S.cart.length
          ? "Questions about this order? She can change it for you."
          : "Tell her your game and rank — she'll price it and add it here.")
      + "</i></span><span class=\"ask-go\" aria-hidden=\"true\">→</span></button>";
  }
  b += '<div><p class="lab">Discount code</p><div class="promo">'
    + '<input type="text" data-promo value="' + esc(S.promo)
    + '" placeholder="Enter a code" autocomplete="off" spellcheck="false">'
    + "<button data-apply>Apply</button></div>"
    + (S.promoMsg ? '<p class="promo-msg ' + (S.promoOk || S.promoInfo ? "ok" : "no") + '">'
        + esc(S.promoMsg) + "</p>" : "")
    + "</div>";

  const foot = '<div class="rows">'
    + "<div><span>Subtotal</span><span>" + esc(money(t.sub)) + "</span></div>"
    /* A coaching booking takes neither the sale nor a card: its only
       reduction is the pack's own, and naming a code beside it printed
       "ARENA20 · −20%" over a 10% figure. */
    + (t.disc ? '<div class="dsc"><span>' + (S.cart[0] && S.cart[0].coaching
        ? "Pack discount"
        : esc(t.pct > (S.data.promo.pct || 0)
          ? S.promoCode : S.data.promo.code) + " · −" + Math.round(t.pct * 100) + "%")
        + "</span><span>−" + esc(money(t.disc)) + "</span></div>" : "")
    + '<div class="tot"><span>Total, tax included</span><b>' + esc(money(t.total))
    + "</b></div></div>"
    + '<button class="btn" data-go-pay' + (S.cart.length ? "" : " disabled")
    + ">Checkout</button>";

  /* The limit is stated HERE, where the buyer is looking at their order,
     rather than at step 2 of checkout after they have typed their email —
     which is where the cart used to break the news that only one of its
     rows was being paid for. "1 item" was true and told them nothing. */
  sheetShell(S.data.accent, "", "Your cart",
    S.cart.length ? "One order at a time" : "Empty", b, foot);
  wireCashTabs();   // never called here, so the tabs were inert as well as absent
  sheetEl.querySelectorAll("[data-rm]").forEach((n) => n.addEventListener("click", (e) => {
    S.cart.splice(+e.currentTarget.dataset.rm, 1);
    S.audio && S.audio.close();
    paintTop(); pushCashier(); renderCart();
  }));
  const inp = $("[data-promo]", sheetEl);
  const apply = () => {
    const code = (inp.value || "").trim();
    S.promo = code;
    /* The code is matched against the one this browser was actually issued.
       ⚠ In production the token is minted and validated SERVER-side, one per
       customer — `D.PROMOS` ships to every browser in data.js, so a static
       code would be public the day it shipped. */
    S.promoInfo = false;
    const sale = (S.data.promo.code || "").toUpperCase();
    if (S.mystery && code.toUpperCase() === S.mystery.code) {
      S.promoPct = S.mystery.pct / 100;
      S.promoCode = S.mystery.code;
      S.promoOk = true;
      S.promoMsg = S.mystery.pct + "% off applied to every boost in the cart.";
      S.audio && S.audio.success();
    } else if (sale && code.toUpperCase() === sale) {
      /* ⚠ The shop was REFUSING ITS OWN ADVERTISED CODE. The sitewide sale is
         already in every price, and the cart's own discount row prints the
         code — so a buyer reads "SPLIT15 · −15%", types it into the box two
         inches below, and is told it isn't valid. That reads as a broken
         shop at the exact moment somebody is looking for a reason to trust
         it, and it is the one message here a customer is guaranteed to see.
         It is confirmed instead, and nothing is re-applied: stacking it on
         itself would double a discount the engine only grants once.
         ⚠ `promoOk` stays FALSE on purpose — it is what `mintCode()` reads to
         decide whether to spend a mystery token at checkout, and the sale is
         not one. `promoInfo` carries the green styling and nothing else. */
      S.promoPct = 0; S.promoCode = ""; S.promoOk = false;
      S.promoInfo = true;
      S.promoMsg = code.toUpperCase() + " is already applied \u2014 it is in your total.";
      S.audio && S.audio.success();
    } else {
      S.promoPct = 0; S.promoCode = ""; S.promoOk = false;
      S.promoMsg = code ? "That code isn't valid." : "Enter a code first.";
      S.audio && S.audio.error();
    }
    /* ⚠ A CARD ALREADY WON IS NOT FORFEITED BY TYPING SOMETHING ELSE. Both
       branches above zero the discount, which is right when there is nothing
       better to fall back to — but a buyer holding the box's card who typed
       the advertised sale code (or mistyped anything) watched their total go
       UP, from the card's rate to the sale's. The card stays applied, and
       the line says which of the two is in the price. */
    if (S.mystery && !S.promoOk) {
      S.promoPct = S.mystery.pct / 100;
      S.promoCode = S.mystery.code;
      S.promoOk = true;
      if (S.promoInfo) {
        S.promoMsg = "Your " + S.mystery.pct + "% card beats " + code.toUpperCase()
          + ", so the card stays applied.";
      } else {
        S.promoInfo = false;
        S.promoMsg = (code ? "That code isn't valid. " : "") + "Your "
          + S.mystery.pct + "% card is still applied.";
      }
    }
    paintTop(); pushCashier(); renderCart();
  };
  $("[data-apply]", sheetEl).addEventListener("click", apply);
  const nova = $("[data-ask-nova]", sheetEl);
  if (nova) nova.addEventListener("click", () => {
    S.audio && S.audio.blip();
    openChat("checkout");
  });
  inp.addEventListener("keydown", (e) => { if (e.key === "Enter") apply(); });
  const pay = $("[data-go-pay]", sheetEl);
  if (pay) pay.addEventListener("click", () => { closeSheet(); openCheckout(); });
}

/* ── reviews ─────────────────────────────────────────────────────────────── */
function renderReviews() {
  const D = S.data;
  const total = Object.values(D.dist).reduce((a, b) => a + b, 0);
  let b = '<div class="tabs">'
    + '<button data-tab="reviews" aria-selected="' + (S.revTab === "reviews")
    + '">Reviews</button>'
    + '<button data-tab="delivered" aria-selected="' + (S.revTab === "delivered")
    + '">Delivered boosts</button></div>';

  if (S.revTab === "reviews") {
    b += '<div class="dist">' + [5, 4, 3, 2, 1].map((k) => {
      const n = D.dist[k] || 0, p = total ? (n / total) * 100 : 0;
      return '<div class="dist-row' + (k <= 3 ? " low" : "") + '">'
        + "<span>" + k + "★</span>"
        + '<span class="dist-bar"><i style="width:' + p.toFixed(1) + '%"></i></span>'
        + "<span>" + p.toFixed(0) + "%</span></div>";
    }).join("") + "</div>";
    const all = [];
    D.games.forEach((g) => g.reviews.forEach((r) => all.push([g, r])));
    b += all.slice(0, 12).map(([g, r]) => '<div class="rv" style="--gc:' + g.color + '">'
      + '<span style="color:var(--acc)">' + "★".repeat(r.stars)
      + '<span style="color:var(--muted)">' + "★".repeat(5 - r.stars) + "</span></span>"
      + '<p>"' + esc(r.text) + '"</p>'
      + "<span>" + esc(r.by + " · " + r.rank + " · " + r.where) + " · VERIFIED</span></div>").join("");
  } else {
    b += '<p class="lab">' + esc(D.stats.closed24) + " orders closed in the last 24 hours</p>"
      + D.feed.map((f) => {
        const g = gameBySlug(f.slug);
        return '<div class="dl" style="--gc:' + g.color + '"><i class="dl-bar"></i><div>'
          + "<span>" + esc(g.short + " · " + f.region) + " · " + f.mins + " min ago</span>"
          + "<b>" + esc(f.frm.join(" ") + " → " + f.to.join(" ")) + "</b>"
          + "<span>Booster " + esc(f.booster) + ' · <i class="ok">✓ Delivered</i></span>'
          + "</div></div>";
      }).join("")
      /* ⚠ Four rows, and nothing generates a fifth — `D.LIVE_FEED` is a
         placeholder with the same standing as the homepage feed's. */
      + '<p class="note">These four are the feed the site ships today. A real one '
      + "reads the orders table.</p>";
  }

  sheetShell(S.data.accent, "", "What players say",
    /* ⚠ The score is the average over the WHOLE corpus, which is what
       `D.stats.reviews` counts; `tpReviews` is the part of it that is on
       Trustpilot, and only that figure may stand next to their name. The
       handoff writes "4.7 / 5 TRUSTPILOT · 13,280 CLIENTS", which attributes
       our average to them. */
    "★ " + D.stats.rating.split("/")[0].trim() + " · " + D.stats.reviews
    + " reviews · " + D.stats.tpReviews + " on Trustpilot", b, "");
  sheetEl.querySelectorAll("[data-tab]").forEach((n) => n.addEventListener("click", (e) => {
    S.revTab = e.currentTarget.dataset.tab;
    S.audio && S.audio.blip();
    renderReviews();
  }));
}


/* ⚠ THE NETWORKS' OWN MARKS, IN THEIR OWN COLOURS — ported from build.py's
   `pay_marks()` rather than redrawn, so the arena's pay step and the classic
   checkout show one set of marks. Three grey words told the buyer nothing at
   the moment they are deciding whether this shop can take their card.

   Two caveats carried over from `pay_marks()` and still true here:
   **these are simplified marks, not the released artwork** — the schemes
   require their logos be used unmodified from the brand kit (Stripe ships all
   of them), so swap before launch; and a mark shown is a method promised, so
   this row must stay in step with what the Stripe session actually offers. */
const PAY_MARK = {
  visa: '<svg style="display:inline-block;vertical-align:-3px;flex:none" width="26" height="17" viewBox="0 0 26 17" aria-hidden="true" focusable="false"><rect width="26" height="17" rx="3" fill="#fff"/><text x="13" y="12.3" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="8.6" font-weight="700" font-style="italic" fill="#1434CB" textLength="19" lengthAdjust="spacingAndGlyphs">VISA</text></svg>',
  mastercard: '<svg style="display:inline-block;vertical-align:-3px;flex:none" width="26" height="17" viewBox="0 0 26 17" aria-hidden="true" focusable="false"><rect width="26" height="17" rx="3" fill="#fff"/><circle cx="10.4" cy="8.5" r="5" fill="#EB001B"/><circle cx="15.6" cy="8.5" r="5" fill="#F79E1B"/><path d="M13 4.45A5 5 0 0 1 13 12.55 5 5 0 0 1 13 4.45Z" fill="#FF5F00"/></svg>',
  amex: '<svg style="display:inline-block;vertical-align:-3px;flex:none" width="26" height="17" viewBox="0 0 26 17" aria-hidden="true" focusable="false"><rect width="26" height="17" rx="3" fill="#006FCF"/><text x="13" y="11.4" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="6.4" font-weight="700" fill="#fff" textLength="18" lengthAdjust="spacingAndGlyphs">AMEX</text></svg>',
  discover: '<svg style="display:inline-block;vertical-align:-3px;flex:none" width="26" height="17" viewBox="0 0 26 17" aria-hidden="true" focusable="false"><rect width="26" height="17" rx="3" fill="#fff"/><text x="11" y="10.2" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-size="4.6" font-weight="700" fill="#231F20" textLength="16" lengthAdjust="spacingAndGlyphs">DISCOVER</text><circle cx="21.4" cy="8.5" r="2.7" fill="#F76B1C"/></svg>',
  apple: '<svg style="display:inline-block;vertical-align:-3px;flex:none" width="13" height="15" viewBox="0 0 13 15" aria-hidden="true" focusable="false"><path fill="#fff" d="M10.94 7.9c-.01-1.4 1.14-2.06 1.19-2.1-.65-.94-1.65-1.07-2.01-1.08-.86-.09-1.68.5-2.11.5-.43 0-1.1-.49-1.81-.47-.94.01-1.8.54-2.28 1.37-.97 1.68-.25 4.17.7 5.53.46.67 1.01 1.42 1.73 1.39.69-.03.96-.45 1.79-.45.83 0 1.08.45 1.81.44.75-.01 1.22-.68 1.68-1.35.53-.78.74-1.52.76-1.56-.02-.01-1.46-.56-1.47-2.21ZM9.55 3.36c.38-.46.64-1.1.57-1.74-.55.02-1.21.37-1.61.83-.35.4-.66 1.06-.58 1.69.61.05 1.24-.31 1.62-.78Z"/></svg>',
  google: '<svg style="display:inline-block;vertical-align:-3px;flex:none" width="14" height="14" viewBox="0 0 18 18" aria-hidden="true" focusable="false"><path fill="#4285F4" d="M17.64 9.2c0-.64-.06-1.25-.16-1.84H9v3.48h4.84a4.14 4.14 0 0 1-1.8 2.72v2.26h2.92c1.7-1.57 2.68-3.88 2.68-6.62Z"/><path fill="#34A853" d="M9 18c2.43 0 4.47-.8 5.96-2.18l-2.92-2.26c-.81.54-1.84.86-3.04.86-2.34 0-4.32-1.58-5.03-3.7H.96v2.33A9 9 0 0 0 9 18Z"/><path fill="#FBBC05" d="M3.97 10.71a5.4 5.4 0 0 1 0-3.42V4.96H.96a9 9 0 0 0 0 8.08l3.01-2.33Z"/><path fill="#EA4335" d="M9 3.58c1.32 0 2.5.45 3.44 1.35l2.58-2.58C13.46.89 11.43 0 9 0A9 9 0 0 0 .96 4.96l3.01 2.33C4.68 5.17 6.66 3.58 9 3.58Z"/></svg>',
};

/* The row. Card leads with the three networks behind one label, because the
   buyer picks "card" and Stripe picks the network; the two wallets stand
   alone because choosing one IS the decision. */
function payChips() {
  const chip = (inner, label) =>
    '<span class="chip" style="display:inline-flex;align-items:center;gap:6px">'
    + inner + '<span>' + label + '</span></span>';
  return '<div class="chips mf">'
    + chip(PAY_MARK.visa + PAY_MARK.mastercard + PAY_MARK.amex + PAY_MARK.discover,
           "Card")
    + chip(PAY_MARK.apple, "Apple&nbsp;Pay")
    + chip(PAY_MARK.google, "Google&nbsp;Pay")
    + "</div>";
}

/* ── checkout (demo) ─────────────────────────────────────────────────────── */
/* Where the real shop's checkout lives. Set by a <meta> so the copy that
   runs on its own (the prototype, the artifact) can clear it and keep the
   demo, while the copy served from esportsboost.com hands off for real.
   There is no detection here on purpose: guessing the host is how a build
   ends up taking money on a page that cannot. */
/* CHECKOUT_HREF / LIVE / BINGO_PCT are declared at the top of the file:
   the mystery deck reads BINGO_PCT and is evaluated long before this point. */

function openCheckout() {
  if (!S.cart.length) return openSheet("cart");
  /* The checkout happens HERE, in the arena, as the handoff draws it — the
     buyer never leaves the room they bought in. On the live site step 2 hands
     off to Stripe rather than to another page of ours. */
  S.checkout = 1;
  // a note is about ONE trip to the till; an old "your order is still here"
  // must not sit on the pay step of a later, unrelated visit to it
  S.payErr = ""; S.payNote = "";
  track("arena_review");
  openModal();
}

/* The anonymous analytics session id, read and never created here. It rides
   beside an address in the stores that hold one, so /ops can show the email
   on that session's timeline — the analytics events never carry it. */
function sessId() {
  try { return (JSON.parse(localStorage.getItem("esb.sess.v1") || "null") || {}).id || ""; }
  catch (e) { return ""; }
}

/* The email step was passed: record the address against the order, QUIETLY.
   ⚠ `quiet` keeps this row out of the recovery mail — that mail links to the
   classic checkout, which cannot rebuild an arena cart. Fire-and-forget: a
   failed capture must never be something the buyer notices. */
function captureLead() {
  const it = payRow();
  if (!LIVE || !it || !it.order) return;
  try {
    fetch("/api/cart", {
      method: "POST", headers: { "Content-Type": "application/json" }, keepalive: true,
      body: JSON.stringify(Object.assign({}, it.order, {
        email: S.email.trim(), quiet: 1, session: sessId(), cur: "usd",
        tz: Intl.DateTimeFormat().resolvedOptions().timeZone || "",
        lang: navigator.language || "",
      })),
    }).catch(() => {});
  } catch (e) { /* best-effort */ }
}

/* One order at a time: the site's checkout takes a single CONFIGURATION, and
   the arena's cart can hold several. Rather than invent a multi-item charge,
   the oldest row is the one that is paid for and the rest stay in the arena —
   said out loud on the pay step, because a cart that quietly drops three of
   four rows is worse than one that says it can only take the first. */
function payRow() { return S.cart[0] || null; }

/* ⚠ A row stores the total it had when it was ADDED, and the discount can
   move after that — a code applied from the cart, or a mint that came back
   "spent" and took one away. `cartTotals()` already re-prices the whole cart
   from each line's own base for exactly this reason; this is that same
   arithmetic for ONE row, because what gets charged is one row. Reading
   `it.total` here would quote a stale figure and, worse, send it as
   `client_total` — a refused checkout on a perfectly good order. */
/* ⚠ WHAT A ROW WAS PRICED WITH WHEN IT WAS ADDED MAY NOT DECIDE WHAT IT
   COSTS NOW. `it.discount` is the figure that applied at add time, and a
   mystery card can be withdrawn after that — the mint answers "spent" for an
   inbox that already used its one card, and `mintCode()` drops the rate and
   says so on the pay step.

   This fell back to `it.discount` whenever the live promo did not BEAT the
   sale, which is exactly the case a withdrawn card lands in. So the note read
   "the 15% sale applies instead" over a receipt still charging the card's
   20%, the server re-priced at the sale, and `client_total` refused the
   order. It reached production.

   `saleDisc` is the cell's own sale discount, kept on the row at add time, so
   the sale case reads an authority rather than a leftover. A row restored
   from a build before that field existed falls back to the same arithmetic
   the cell was built with — verified identical for every one of the 10,086
   cells in the catalogue — so a cart in flight across a deploy is never
   mispriced either. */
function saleDiscOf(it, salePct) {
  return typeof it.saleDisc === "number"
    ? it.saleDisc : Math.round((it.base || 0) * salePct);
}

function rowPrice(it) {
  const salePct = S.data.promo.pct || 0;
  const pct = Math.max(salePct, S.promoPct || 0);
  const disc = it.coaching ? it.discount
    : (pct > salePct ? Math.round(it.base * pct) : saleDiscOf(it, salePct));
  return { subtotal: it.subtotal, discount: disc, total: it.subtotal - disc };
}

/* ⚠ THE AMOUNT IS NEVER SENT AS A PRICE. `client_total` is the figure this
   page SHOWED, and the server recomputes the order and refuses to charge a
   total that disagrees — so a tampered body cannot lower the charge, and a
   drift between the arena's engine and pricing.py is a refused checkout
   rather than a wrong one. That guard is also why the mystery code has to be
   a token the server itself issued: see mintCode(). */
function payBody(it) {
  return Object.assign({}, it.order, {
    client_total: rowPrice(it).total,
    currency: "USD",
    email: S.email.trim(),
    /* The real mystery token, when the player has one. Only the TOKEN travels;
       the percentage is resolved server-side against mystery.py's own store,
       so a crafted body buys nothing. */
    bingo: S.bingoToken || "",
    cart: "", promo: "", hours: "", notes: "",
    fbp: cookieVal("_fbp"), fbc: cookieVal("_fbc"),
    /* ⚠ A KEY, never a URL. The server owns the destination and only
       recognises the screens this build serves (`payments.RETURN_PAIRS`) —
       a path sent from here would be an open redirect on our own domain,
       met at the one moment a buyer will follow any link they are given.
       The arena is served at BOTH "/" and "/arena" from one document, so
       the key says which address this copy is actually at; coming back to
       the other would work, and would also mean a buyer who entered at the
       homepage finishes somewhere they have never seen. */
    return_to: RETURN_KEY,
  });
}

const RETURN_KEY = location.pathname.indexOf("/arena") === 0 ? "arena" : "home";

function cookieVal(name) {
  try {
    const all = ("; " + document.cookie).split("; " + name + "=");
    return all.length === 2 ? (all.pop().split(";").shift() || "") : "";
  } catch (e) { return ""; }
}

/* ⚠ The arena's box awards BINGO_PCT, the engine's own rate — but a rate is
   not a discount: only a token mystery.py minted is, and it is minted against
   an INBOX, one per address ever. So the code becomes real here, at the email
   step, which is the first moment there is an address to mint it against.

   Three answers, and the middle one is why this is not just a nicety: an
   address that already spent its card gets nothing, and the arena has to drop
   the discount and re-quote BEFORE showing a total, or the pay step quotes a
   figure the server will refuse. */
function mintCode() {
  if (!LIVE || !S.promoOk || S.bingoToken) return Promise.resolve();
  return fetch("/api/bingo", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: S.email.trim(), session: sessId() }),
  }).then((r) => r.json().then((d) => ({ status: r.status, body: d })))
    .then((res) => {
      const d = res.body || {};
      if (res.status === 200 && d.ok && d.token) {
        S.bingoToken = d.token;
        const was = S.promoPct;
        S.promoPct = (d.pct || BINGO_PCT / 100);
        S.promoCode = d.code || S.promoCode;
        /* ⚠ SAY SO IF THE RATE MOVED. The engine's answer is the authority
           and it overwrites whatever the card was showing — so a buyer who
           had a stale card in their browser watches the total go UP between
           the cart and the pay step. Silently, that reads as the shop
           quietly withdrawing a discount at the till, which is the single
           worst moment to lose trust. (`restoreBox()` clamps the obvious
           case; this covers every other way the two can part company.) */
        if (was > S.promoPct + 0.0001) {
          S.payNote = "Your card pays "
            + Math.round(S.promoPct * 100) + "% off — the total above is the "
            + "one you will be charged.";
        }
        return;
      }
      /* spent, expired, or the route is not there: the sitewide sale stands,
         and the buyer is told rather than left reading a price that changed
         under them between two taps. */
      S.bingoToken = "";
      S.promoOk = false; S.promoPct = 0; S.promo = "";
      S.payNote = d.reason === "spent"
        ? "That inbox has already used its mystery code, so the " + salePctTxt()
          + " sale applies instead."
        : "";
    })
    .catch(() => { /* offline: fall through and let the server be the judge */ });
}

function salePctTxt() { return Math.round((S.data.promo.pct || 0) * 100) + "%"; }

/* The charge. Posts the order to the real shop and follows Stripe's own URL.
   A 503 is the shop with no Stripe key configured — the documented degrade —
   and it lands on the demo confirmation, which says plainly that nothing was
   taken, rather than on an error the buyer can do nothing about. */
function payNow() {
  const it = payRow();
  if (!it) return;
  if (!LIVE) {
    S.orderId = "ESB-" + Math.random().toString(36).slice(2, 8).toUpperCase();
    S.checkout = 3; renderCheckout(); return;
  }
  S.paying = true; S.payErr = ""; renderCheckout();
  /* ⚠ BEFORE the navigation, not on arrival: an event fired after the page
     has started unloading is the one the site's own CRO notes call out. */
  track("begin_checkout", {
    currency: "USD", value: rowPrice(it).total,
    items: [{ item_id: it.slug, item_name: it.game, item_category: it.svc,
              item_variant: it.title, price: rowPrice(it).total, quantity: 1 }],
  });
  fetch("/api/checkout", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payBody(it)),
  }).then((r) => r.json().then((d) => ({ status: r.status, body: d })))
    .then((res) => {
      if (res.status === 503) {        // no Stripe key: the documented degrade
        S.paying = false;
        S.orderId = "ESB-" + Math.random().toString(36).slice(2, 8).toUpperCase();
        S.checkout = 3; renderCheckout(); return;
      }
      /* ⚠ The MODE IS READ OFF THE RESPONSE, never off a flag in this file.
         An embedded session carries a client_secret and no url; a redirect
         session the reverse. So the server owns the decision and the browser
         cannot disagree with the till about which one it is in. */
      if (res.status === 200 && res.body && res.body.client_secret) {
        S.paying = false;
        S.clientSecret = res.body.client_secret;
        stashPending(res.body, it);
        mountEmbedded();
        return;
      }
      if (res.status === 200 && res.body && res.body.url) {
        S.audio && S.audio.coin();
        /* ⚠ WRITTEN BEFORE THE NAVIGATION. The order id is minted by the
           server and handed back here, and this is the only moment the page
           holds it — after `location.href` there is no page. It is what the
           DONE screen falls back to when the buyer comes back on a
           connection that cannot reach /api/session, so a confirmed payment
           is never met with "we don't know what you bought". A RECEIPT STUB,
           not proof: `S.paid` is only ever set from Stripe's own answer. */
        stashPending(res.body, it);
        location.href = res.body.url;  // → Stripe Checkout
        return;
      }
      S.paying = false;
      S.payErr = (res.body && res.body.error)
        || "Payment could not be started. Please try again.";
      renderCheckout();
    })
    .catch(() => {
      S.paying = false;
      S.payErr = "Could not reach payment. Check your connection and try again.";
      renderCheckout();
    });
}

/* ── back from Stripe ────────────────────────────────────────────────────
   The buyer left this page for Stripe's own checkout and has been sent back
   by the URL `payments.return_pair()` put on the Session. Two outcomes, and
   the arena has to be able to tell them apart without believing either one:

   ?paid=cs_…   the success leg. It is STILL only a claim — the URL is a URL
                and anyone can type it — so nothing is marked paid until
                /api/session answers with Stripe's own payment_status. Until
                then the screen says it is confirming, which is true.
   ?canceled=1  they backed out. Nothing was charged, the cart is exactly as
                they left it (see saveCart), and the pay step reopens on it
                rather than making them build the order a second time.

   The query is stripped either way, so a refresh is not a second confirm and
   the address bar does not keep a session id in it for the rest of the visit. */
function returnFromStripe() {
  let q;
  try { q = new URLSearchParams(location.search); } catch (e) { return; }
  const sid = q.get("paid") || "";
  const canceled = q.get("canceled");
  if (!sid && !canceled) {
    /* ⚠ THE BROWSER'S OWN BACK BUTTON, which is how most people on a phone
       leave Stripe — and it carries neither marker, so the buyer landed on
       the intro screen as if the visit had never happened, their order one
       small "Cart" chip away. The pending stub says they left for Stripe
       from this tab with this cart, so the pay step reopens on it.
       ⚠ It does NOT say "no payment was taken": unlike the cancel leg, Stripe
       has told us nothing. `returned` is set by the success leg, so a buyer
       whose confirmation failed is never invited to pay a second time. */
    const p = readPending();
    if (p.order_id && !p.returned && S.cart.length && S.email) {
      // once: a later reload of the same tab is a reload, not a return
      try { sessionStorage.setItem(PEND_KEY,
        JSON.stringify(Object.assign({}, p, { returned: 1 }))); } catch (e) {}
      enterArena(true);
      S.checkout = 2; S.paying = false; S.payErr = "";
      S.payNote = "Your order is still here \u2014 pay when you are ready.";
      S.modal = "checkout";
      openModal();
    }
    return;
  }
  stripQuery();

  if (canceled) {
    /* ⚠ NOT an error, and it must not read as one. They have done nothing
       wrong and nothing has gone wrong; the one thing they need to know is
       that no money moved and their order is still here. */
    if (!S.cart.length) return;                 // nothing to come back to
    enterArena(true);
    S.checkout = S.email ? 2 : 1;
    S.paying = false; S.payErr = "";
    S.payNote = "No payment was taken. Your order is still here — "
      + "pay when you are ready.";
    S.modal = "checkout";
    openModal();
    return;
  }

  /* The success leg. Open the DONE step straight away in its confirming
     state: the answer takes a round trip, and a paid buyer staring at the
     intro screen for a second assumes it did not work and pays again. */
  const pend = readPending();
  // this tab has been to Stripe AND come back on the success leg: see above
  try {
    if (pend.order_id) sessionStorage.setItem(PEND_KEY,
      JSON.stringify(Object.assign({}, pend, { returned: 1 })));
  } catch (e) {}
  enterArena(true);
  S.confirming = true;
  S.paid = null;
  S.orderId = pend.order_id || "";
  S.email = S.email || pend.email || "";
  S.checkout = 3;
  S.modal = "checkout";
  openModal();

  if (!LIVE) { S.confirming = false; return renderCheckout(); }

  fetch("/api/session?id=" + encodeURIComponent(sid))
    .then((r) => r.json().then((d) => ({ status: r.status, body: d })))
    .then((res) => {
      const d = res.body || {};
      S.confirming = false;
      if (res.status === 200 && d.paid) {
        S.paid = d;
        S.orderId = d.order_id || S.orderId;
        S.email = d.email || S.email;
        /* The sale is done: the cart it was made from must not come back on
           the next load, and the mystery token is spent. */
        S.cart = []; S.promo = ""; S.promoPct = 0; S.promoCode = "";
        S.promoOk = false; S.bingoToken = "";
        clearSaved();
        S.audio && S.audio.success();
        firePurchase(d);
        paintTop(); pushCashier();
      } else if (res.status === 200) {
        /* Stripe has the session and has not settled it. Says so, and does
           NOT clear the cart: an unsettled payment may yet fail. */
        S.payErr = "Stripe has not confirmed this payment yet. If you "
          + "completed checkout it will settle shortly, and your order link "
          + "arrives by email when it does.";
      } else {
        // never the payment API's own wording: "No such checkout.session…"
        // is a sentence for a log, not for somebody who may have just paid
        S.payErr = "We could not confirm this payment.";
      }
      renderCheckout();
    })
    .catch(() => {
      /* ⚠ The connection failed, not the payment — and we do not know which
         way it went. The one thing that must not be said here is that
         nothing was taken. */
      S.confirming = false;
      S.payErr = "We could not reach the payment service to confirm this "
        + "order. If your card was charged, your order link is on its way by "
        + "email.";
      renderCheckout();
    });
}

/* ⚠ A PAGE RESTORED FROM THE BACK/FORWARD CACHE keeps the JS state it was
   frozen with — and it was frozen mid-navigation, with `S.paying` true. Safari
   restores this way as a matter of course, so Back from Stripe handed the
   buyer a Pay button reading "Taking you to payment…", disabled, for ever. */
window.addEventListener("pageshow", (e) => {
  if (!e.persisted || !S.paying) return;
  S.paying = false; S.payErr = "";
  S.payNote = "Your order is still here \u2014 pay when you are ready.";
  if (S.modal === "checkout") renderCheckout();
});

function readPending() {
  try { return JSON.parse(sessionStorage.getItem(PEND_KEY) || "{}") || {}; }
  catch (e) { return {}; }
}

/* Take the markers off the address bar without touching history: the buyer
   can still go Back to wherever they were before the arena. */
function stripQuery() {
  try {
    history.replaceState(null, "", location.pathname + location.hash);
  } catch (e) {}
}

/* ⚠ THE CONVERSION, AND THE ONLY PLACE THE ARENA FIRES ONE. It was the site's
   own /checkout/success.html that did this, and an arena order no longer goes
   through that page at all — so without this block the arm taking the traffic
   reports every sale as a click that went nowhere: no purchase in the funnel
   /ops compares the two arms with, no Google Ads conversion for Smart Bidding
   to learn from, and no browser-side Meta Purchase.

   It mirrors that page deliberately, down to the field names, because the two
   arms have to be comparable and because of what is in the details:

   - CONFIRMED-PAID SESSIONS ONLY. Nothing here fires off the redirect alone.
   - The amount is the one STRIPE CHARGED, in the currency it charged it in.
     value and currency travel as a PAIR or not at all — Meta reads a bare
     value against the ad account's own currency, so a €79 order would be
     banked as $79 and bid against on that.
   - eventID is the ORDER ID. Meta dedupes on (event_name, eventID) for 48h,
     and `capi.py` sends the same id from the webhook — so the server-side
     Purchase and this one are one sale, not two. Break that and Ads Manager
     bids on revenue that does not exist.
   - It never throws. A tracking failure may not take down a receipt. */
function firePurchase(d) {
  const amount = typeof d.amount_total === "number" ? d.amount_total / 100 : null;
  const cur = d.currency ? String(d.currency).toUpperCase() : "";
  try {
    const p = { currency: cur || "USD", transaction_id: d.order_id || "" };
    if (amount !== null) p.value = amount;
    track("purchase", p);
  } catch (e) {}
  try {
    if (GADS_PURCHASE && window.gtag) {
      window.gtag("event", "conversion", {
        send_to: GADS_PURCHASE,
        value: amount === null ? undefined : amount,
        currency: cur || undefined,
        transaction_id: d.order_id || "",
      });
    }
  } catch (e) {}
  try {
    if (window.fbq) {
      const fb = { content_type: "product" };
      if (amount !== null && cur) { fb.value = amount; fb.currency = cur; }
      if (d.detail) fb.content_name = String(d.detail);
      window.fbq("track", "Purchase", fb,
                 d.order_id ? { eventID: String(d.order_id) } : undefined);
    }
  } catch (e) {}
}

/* The Google Ads Purchase conversion's send_to, injected by build.py the same
   way the mystery rate is. Empty everywhere the tag is not configured — the
   prototype's own server, the published artifact — and the block above is
   then a no-op rather than a guess at an account id. */
/* ⚠ EMBEDDED CHECKOUT IS DECIDED BY THE SERVER, READ HERE AS A FACT.
   The publishable key is injected by build.py only when `STRIPE_EMBEDDED=1`
   is also set server-side, so its presence IS the mode — the browser never
   holds a second copy of the switch that could disagree with the till. With
   no key the pay step redirects exactly as it always has.

   The key is public by design: it can create a payment, never read one or
   move money. It is still only shipped where it is used. */
const STRIPE_PK = (document.querySelector(
  'meta[name="esb-stripe-pk"]') || {}).content || "";

/* Stripe.js is loaded from js.stripe.com and MUST NOT be vendored — Stripe
   require the live copy so fraud signals and payment-method changes reach the
   page, and a self-hosted build silently stops being PCI-eligible. It is the
   ONE third-party script this build loads, and only on the pay step: fetching
   it at boot would put a request to Stripe on every arena visit, including
   every visitor who never opens the cart. */
let _stripeJs = null;
function loadStripeJs() {
  if (_stripeJs) return _stripeJs;
  _stripeJs = new Promise((ok, no) => {
    if (window.Stripe) return ok(window.Stripe);
    const el = document.createElement("script");
    el.src = "https://js.stripe.com/v3/";
    el.onload = () => (window.Stripe ? ok(window.Stripe) : no(new Error("stripe.js")));
    el.onerror = () => no(new Error("stripe.js blocked"));
    document.head.appendChild(el);
  });
  return _stripeJs;
}

const GADS_PURCHASE = (document.querySelector(
  'meta[name="esb-gads-purchase"]') || {}).content || "";

/* The receipt stub, written before the page can be torn down — see payNow().
   Shared by both modes: an embedded payment still ends in a redirect to the
   return URL, so the order id is just as unrecoverable afterwards. */
function stashPending(body, it) {
  try {
    sessionStorage.setItem(PEND_KEY, JSON.stringify({
      order_id: body.order_id || "", total: rowPrice(it).total,
      email: S.email.trim(), game: it.game, title: it.title,
      slug: it.slug, svc: it.svc, at: Date.now(),
    }));
  } catch (e) {}
}

/* ⚠ STRIPE'S OWN IFRAME, IN OUR MODAL — the card is still never ours.
   Everything inside the frame is Stripe's document on Stripe's origin, so
   this page cannot read a card number and stays out of PCI scope exactly as
   the redirect does. What changes is only that the buyer never leaves the
   room they bought in, which is the arena's whole premise.

   ⚠ The init method is FEATURE-DETECTED, newer name first, because Stripe is
   mid-rename and an ACCOUNT'S API VERSION decides which half of the pair it
   is on — see the ⚠ in payments.py, where the same business's two accounts
   answered oppositely on the same day. `createEmbeddedCheckoutPage` pairs
   with `ui_mode: embedded_page`, which is what this account requires;
   `initEmbeddedCheckout` is the older name kept for an account still pinned
   behind it. Tolerating the rename at one call site beats pinning a name that
   is already moving; if neither exists we fall back to the redirect rather
   than showing a blank frame. */
function mountEmbedded() {
  S.mounting = true;
  renderCheckout();
  loadStripeJs().then((Stripe) => {
    const stripe = Stripe(STRIPE_PK);
    const init = stripe.createEmbeddedCheckoutPage || stripe.initEmbeddedCheckout;
    if (!init) throw new Error("embedded checkout unavailable");
    return init.call(stripe, { clientSecret: S.clientSecret });
  }).then((checkout) => {
    const host = $("[data-stripe-mount]", modalEl);
    if (!host) { try { checkout.destroy(); } catch (e) {} return; }
    S.embed = checkout;
    S.mounting = false;
    checkout.mount(host);
  }).catch((e) => {
    /* ⚠ Fall back to the redirect rather than stranding the buyer. They have
       an order, a price and the intent to pay; a blocked third-party script
       or an ad blocker must not be the end of it. */
    S.mounting = false;
    S.clientSecret = "";
    S.payErr = "";
    renderCheckout();
    retryRedirect();
  });
}

/* Tear the frame down — Stripe keeps a live connection behind it, and a
   second mount over the first leaves two. */
function unmountEmbedded() {
  if (S.embed) { try { S.embed.destroy(); } catch (e) {} }
  S.embed = null; S.clientSecret = ""; S.mounting = false;
}

/* The one escape hatch: re-ask the server for a REDIRECT session. It is a
   fresh order id, which is correct — the embedded one was never paid. */
function retryRedirect() {
  const it = payRow();
  if (!it) return;
  S.paying = true; renderCheckout();
  fetch("/api/checkout", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify(Object.assign(payBody(it), { force_redirect: 1 })),
  }).then((r) => r.json()).then((d) => {
    if (d && d.url) { stashPending(d, it); location.href = d.url; return; }
    S.paying = false;
    S.payErr = "Payment could not be started. Please try again.";
    renderCheckout();
  }).catch(() => {
    S.paying = false;
    S.payErr = "Could not reach payment. Check your connection and try again.";
    renderCheckout();
  });
}

function openModal() {
  S.modal = S.modal || "checkout";
  S.sheet = null;
  sheetEl.hidden = true;
  scrim.hidden = false;
  modalEl.hidden = false;
  S.scene.setInputEnabled(false);
  S.scene.setViewShift(0, 0);
  // same as openSheet(): on a phone the form gets the frame budget
  if (S.scene.setQuiet) S.scene.setQuiet(isMobile());
  /* ⚠ RELEASE THE BOOTH FRAMING. This hides the sheet and recentres the
     view, but it used to leave `forcedFocus` set — only `closeSheet()` ever
     cleared it. So opening the mystery box or the checkout from a booth, and
     closing it again, left the camera welded to that booth's screen for the
     rest of the visit: the avatar still walked, the camera never followed,
     and the arena read as "I'm stuck, I can only move here". */
  S.scene.setFocus(null);
  S.audio && S.audio.open();
  /* ⚠ The DISPATCHER, not the checkout renderer. This modal is either the
     mystery card or the checkout, and `renderModal()` is the one line that
     knows which. Calling `renderCheckout()` straight drew the checkout panel
     over the mystery box — the box opened, and what came up was step 1 of a
     payment flow for a cart the player had not filled. */
  renderModal();
  paintPrompt();
  paintDock();
}
function closeModal() {
  unmountEmbedded();
  S.modal = null;
  scrim.hidden = true;
  modalEl.hidden = true;
  modalEl.dataset.step = "";   // same reason as closeSheet()'s
  modalEl.scrollTop = 0;
  S.scene.setInputEnabled(true);
  // the pair of the release in openModal(): no panel is open, so no booth
  // owns the camera. Cheap, and it costs nothing when none was set.
  S.scene.setFocus(null);
  if (S.scene.setQuiet) S.scene.setQuiet(false);
  S.audio && S.audio.close();
  paintAll();
}
scrim.addEventListener("click", () => {
  // ⚠ Not while the payment is still being confirmed: closing here runs
  // finishOrder(), which clears the order the buyer has just paid for before
  // they have been shown its number.
  if (S.confirming) return;
  if (S.modal === "checkout" && S.checkout === 3) finishOrder();
  else closeModal();
});

function renderModal() {
  if (S.modal === "mystery") return renderMystery();
  renderCheckout();
}

function renderCheckout() {
  const t = cartTotals();
  const step = S.checkout;
  /* `.modal` is its own scroller, so the same rule the sheet follows applies
     here: a re-render for a typed character or a toggled payment method must
     not throw the buyer back to the top of the form. Keyed on the step —
     moving to Payment is a new thing to read and starts at the top. */
  const place = modalEl.dataset.step === String(step) ? modalEl : null;
  modalEl.dataset.step = String(step);
  modalEl.className = "modal";
  let b = '<div class="steps">'
    + [1, 2, 3].map((i) => '<i class="' + (i <= step ? "on" : "") + '"></i>').join("")
    + '</div><div class="steps-l">'
    + ["Details", "Payment", "Done"].map((s, i) => '<span class="'
        + (i + 1 <= step ? "on" : "") + '">' + s + "</span>").join("")
    + "</div>";

  if (step === 1) {
    b += "<h2>Where should the order link go?</h2>"
      + '<div class="mf"><div class="field"><label for="k-email">Email</label>'
      + '<input id="k-email" type="email" data-email value="' + esc(S.email)
      + '" placeholder="you@example.com" autocomplete="email"></div>'
      + (S.emailErr ? '<p class="err">' + esc(S.emailErr) + "</p>" : "")
      + '<div class="field" style="margin-top:12px"><label for="k-disc">Discord (optional)</label>'
      + '<input id="k-disc" type="text" data-discord value="' + esc(S.discord)
      + '" placeholder="name#0000" autocomplete="off"></div></div>'
      + '<p class="note">The order link goes to this address.</p>' 
      + '<button class="btn" data-next>' + (S.minting ? "One moment…" : "Continue to payment")
      + "</button>";
  } else if (step === 2 && (S.clientSecret || S.mounting)) {
    /* ⚠ Stripe's frame replaces the rows and the Pay button, never sits under
       them: two "pay" affordances on one screen is how a buyer pays twice.
       The total stays as the heading, because the frame states its own and
       the two agreeing is the thing worth showing. */
    const row = payRow();
    const rp = row ? rowPrice(row) : null;
    b += "<h2>Pay " + esc(money(rp ? rp.total : t.total)) + "</h2>"
      + '<div class="mf" data-stripe-mount></div>'
      + (S.mounting ? '<p class="note">Loading the payment form…</p>' : "")
      + '<div class="mrow"><button class="btn btn-2" data-back>Back</button></div>'
      + '<p class="note">Card details are entered on Stripe and never reach '
      + "this page.</p>";
  } else if (step === 2) {
    const row = payRow();
    const rp = row ? rowPrice(row) : null;
    const extra = S.cart.length - 1;
    b += "<h2>Pay " + esc(money(rp ? rp.total : t.total)) + "</h2>"
      /* ⚠ NO CARD FIELD. On the live shop Stripe collects the card on its own
         page; drawing inputs here would either be theatre or, far worse, a
         real card typed into a form that is not PCI anything. The row of
         marks says which methods the Stripe session actually offers. */
      + payChips()
      + '<div class="rows">'
      + (row ? "<div><span>" + esc(row.short + " · " + row.title)
          + "</span><span>" + esc(money(rp.subtotal)) + "</span></div>" : "")
      + (rp && rp.discount
          ? '<div class="dsc"><span>' + esc(row.coaching ? "Pack discount"
              : S.promoOk && S.promoCode ? S.promoCode : "Sale")
            + "</span><span>−" + esc(money(rp.discount)) + "</span></div>" : "")
      + '<div class="tot"><span>Total</span><b>'
      + esc(money(rp ? rp.total : t.total)) + "</b></div></div>"
      + (S.payNote ? '<p class="note">' + esc(S.payNote) + "</p>" : "")
      /* ⚠ Kept as a GUARD, not a routine case: `putInCart()` and the restore
         clamp mean the cart holds one row, so this should never render. It
         stays because the thing it catches is a buyer being charged for one
         of several rows without being told — if a third push path is ever
         added, this is what says so instead of the till staying quiet. */
      + (extra > 0
        ? '<p class="note">Paying for ' + esc(row.game) + " · " + esc(row.title)
          + ". The other " + extra + (extra > 1 ? " rows stay" : " row stays")
          + " in your cart — one order at a time.</p>"
        : "")
      + (S.payErr ? '<p class="err">' + esc(S.payErr) + "</p>" : "")
      + '<div class="mrow"><button class="btn btn-2" data-back>Back</button>'
      + '<button class="btn" data-pay-go' + (S.paying ? " disabled" : "") + ">"
      + (S.paying ? "Taking you to payment…" : "Pay " + esc(money(rp ? rp.total : t.total)))
      + "</button></div>"
      + (LIVE
        /* ⚠ The refund promise is deliberately NOT repeated here (the owner's
           call): "Refunded in full until a booster claims the order" used to
           close this note, one line above the Pay button. The claim is still
           made where it belongs — the guarantee page, the game pages' close
           and `/checkout.html`'s own refund line, which words it differently
           and carries the link to the policy. What is left is the sentence
           that answers the question actually being asked at this moment,
           which is where the card number goes. */
        ? '<p class="note">Card, Apple Pay and Google Pay are on the next screen — '
          + "card details are entered on Stripe's secure checkout, never here.</p>"
        : '<p class="note">Demo checkout — no payment is taken and no order is created.</p>');
  } else if (S.confirming) {
    /* The round trip to /api/session. Says what is happening, and offers no
       way out: a buyer who has paid and is handed a "Back to the arena"
       button at this moment takes it and never sees their order number. */
    b += "<h2>Confirming your payment…</h2>"
      + '<p class="note">One moment — we are checking this with Stripe. '
      + "Do not close this tab.</p>";
  } else if (S.paid) {
    /* ⚠ A CONFIRMED SALE, and every sentence here is now true: Stripe has
       said paid, the webhook has the order, and the mail goes out. The demo
       wording below may never reach this branch — telling somebody who has
       just been charged that no payment was taken is the worst sentence on
       the site. */
    const amt = typeof S.paid.amount_total === "number"
      ? fmtPaid(S.paid.amount_total / 100, S.paid.currency) : "";
    b += "<h2>Order placed.<br><em style=\"color:var(--acc);font-style:normal\">"
      + "Go play something else.</em></h2>"
      + '<p class="code" style="justify-content:flex-start">' + esc(S.orderId || "—") + "</p>"
      + '<div class="rows">'
      + (S.paid.detail
          ? "<div><span>" + esc(S.paid.detail) + "</span><span>"
            + esc(amt) + "</span></div>"
          : (amt ? '<div class="tot"><span>Paid</span><b>' + esc(amt) + "</b></div>" : ""))
      + (S.paid.eta ? "<div><span>Delivered in</span><span>"
          + esc(S.paid.eta) + "</span></div>" : "")
      + "</div>"
      + '<p class="note">Your order link is on its way to <b>'
      + esc(S.email || "your inbox") + "</b>, and a booster claims it in about "
      + esc(S.data.stats.claim) + ". Refunded in full until one does.</p>"
      + '<button class="btn" data-done>Back to the arena</button>';
  } else if (S.payErr) {
    /* ⚠ We do not know whether the card was charged — the call that would
       have told us is the one that failed. So this screen states exactly
       that and never the comforting version. It keeps the order number,
       because that is what support will ask for. */
    b += "<h2>We could not confirm it</h2>"
      + (S.orderId
          ? '<p class="code" style="justify-content:flex-start">' + esc(S.orderId) + "</p>"
          : "")
      + '<p class="err">' + esc(S.payErr) + "</p>"
      + '<p class="note">' + (S.orderId ? "Keep this order number. " : "")
      + "If your card was charged, "
      + "the order exists and the link reaches your inbox — nothing is lost.</p>"
      + '<button class="btn" data-done>Back to the arena</button>';
  } else {
    b += "<h2>Order placed.<br><em style=\"color:var(--acc);font-style:normal\">"
      + "Go play something else.</em></h2>"
      + '<p class="code" style="justify-content:flex-start">' + esc(S.orderId) + "</p>"
      /* ⚠ Says plainly that nothing happened. On the real shop this sentence
         is true — a booster claims the order and the mail goes out — and a
         demo that borrows it tells the buyer to wait for something that is
         never coming. Same rule as /demo.html's "link sent" notice. */
      + '<p class="note">On the real shop this is where the order link would go '
      + "to " + esc(S.email || "your inbox") + ", and a booster would claim it in about "
      + esc(S.data.stats.claim) + ". <b>This is a demo: no payment was taken and "
      + "no order exists.</b></p>"
      + '<button class="btn" data-done>Back to the arena</button>';
  }
  keepPlace(place, () => { modalEl.innerHTML = b; }, () => modalEl);

  const q = (s) => $(s, modalEl);
  if (q("[data-email]")) q("[data-email]").addEventListener("input", (e) => (S.email = e.target.value));
  if (q("[data-discord]")) q("[data-discord]").addEventListener("input", (e) => (S.discord = e.target.value));
  /* The keyboard's own Go / Enter key. There is no <form> here, so on a phone
     the one key the keyboard offers for "done" did nothing at all. */
  ["[data-email]", "[data-discord]"].forEach((sel) => {
    if (q(sel)) q(sel).addEventListener("keydown", (e) => {
      if (e.key === "Enter" && q("[data-next]")) { e.preventDefault(); q("[data-next]").click(); }
    });
  });
  if (q("[data-next]")) q("[data-next]").addEventListener("click", () => {
    /* Anchored: the old test only looked for an address SOMEWHERE in the
       field, so "my mail is a@b.co" passed here and was refused at the till. */
    if (!/^\s*[^\s@]+@[^\s@]+\.[^\s@]+\s*$/.test(S.email)) {
      S.emailErr = "Enter a valid email so we can send your order link.";
      S.audio && S.audio.error();
      return renderCheckout();
    }
    S.emailErr = ""; S.audio && S.audio.blip();
    track("arena_email");
    captureLead();
    /* ⚠ The code is minted BEFORE the total is shown, never after. The mint
       can come back "spent" — one card per inbox, ever — and the discount has
       to be gone from the figure on the pay step rather than removed under
       the buyer at the till, or by the server refusing the charge outright. */
    S.minting = true; renderCheckout();
    mintCode().then(() => {
      S.minting = false; S.checkout = 2;
      pushCashier(); renderCheckout();
    });
  });
  modalEl.querySelectorAll("[data-pay]").forEach((n) => n.addEventListener("click", (e) => {
    S.pay = e.currentTarget.dataset.pay; S.audio && S.audio.blip(); renderCheckout();
  }));
  if (q("[data-back]")) q("[data-back]").addEventListener("click", () => {
    // the frame holds a live connection to Stripe — never leave one behind
    unmountEmbedded();
    S.checkout = 1; renderCheckout();
  });
  if (q("[data-pay-go]")) q("[data-pay-go]").addEventListener("click", payNow);
  if (q("[data-done]")) q("[data-done]").addEventListener("click", finishOrder);
  pushCashier();
}

/* ⚠ The arena's own `money()` is whole dollars — every boost total is a whole
   unit and that is the right rounding for a quote. A RECEIPT is not a quote:
   this is the figure Stripe actually charged, in the currency it charged it
   in, and it is quoted to the cent. Rounding it here would print a number the
   buyer's card statement disagrees with. */
function fmtPaid(amount, cur) {
  try {
    return new Intl.NumberFormat(undefined, {
      style: "currency", currency: (cur || "usd").toUpperCase(),
    }).format(amount);
  } catch (e) { return money(amount); }
}

function finishOrder() {
  /* ⚠ AN UNCONFIRMED PAYMENT IS NOT A FINISHED ORDER. The "we could not
     confirm it" screen closes through here too, and it used to empty the cart
     on the way out — so a buyer whose payment had NOT gone through (or whose
     connection dropped on the way back) lost the order they had built, on
     the strength of a screen that says outright it does not know. Only a
     confirmed sale, or the demo's own done screen, clears anything. */
  const unconfirmed = !S.paid && (!!S.payErr || S.confirming);
  S.checkout = 0; S.orderId = "";
  S.paid = null; S.confirming = false; S.payErr = ""; S.payNote = "";
  unmountEmbedded();
  if (!unconfirmed) {
    S.cart = []; S.promo = ""; S.promoPct = 0; S.promoCode = "";
    S.promoMsg = "";
    clearSaved();
  }
  closeModal();
  paintTop(); pushCashier();
}

/* ── the agents' chat panel ─────────────────────────────────────────────── */
function openChat(agentId, keepConfig) {
  track("arena_chat", { agent: S.ai ? S.ai.infoFor(agentId).name : agentId });
  S.agent = agentId;
  S.boothBack = keepConfig
    ? { gi: S.gi, svc: S.svc, from: S.from, to: S.to, n: S.n, unranked: S.unranked,
        mode: S.mode, region: S.region, addons: new Set(S.addons), coach: S.coach, pack: S.pack }
    : null;
  if (!S.chats[agentId]) {
    S.chats[agentId] = [{ role: "assistant", text: S.ai.greeting(agentId), receipts: [] }];
  }
  openSheet("chat");
}

function chatLog() { return S.chats[S.agent] || []; }

/* Nova's panel is two views of one counter. The tabs are drawn by both
   renderers so switching never changes the sheet's chrome under the player. */
function cashTabs(active) {
  return '<div class="ch-tabs">'
    + '<button data-cashtab="chat" aria-pressed="' + (active === "chat") + '">Chat with Nova</button>'
    /* The total, not the count: one row means "(1)" or "(0)", and the price
       is what somebody switching to this tab actually wants to see. */
    + '<button data-cashtab="cart" aria-pressed="' + (active === "cart") + '">Cart'
    + (S.cart.length ? " · " + esc(money(cartTotals().total)) : "")
    + "</button></div>";
}
function wireCashTabs() {
  sheetEl.querySelectorAll("[data-cashtab]").forEach((n) => n.addEventListener("click", () => {
    const t = n.dataset.cashtab;
    /* ⚠ GUARD ON WHAT IS ON SCREEN, NOT ON `cashTab`. The cart can be opened
       from the top bar while `cashTab` still holds "chat" from an earlier
       visit — and then "Chat with Nova" was a DEAD BUTTON, because the guard
       read the stale flag and decided you were already there. `S.sheet` is
       what the player is actually looking at, so it is what "already there"
       has to mean. `cashTab` is kept in step below for the next render. */
    const here = S.sheet === "cart" ? "cart" : "chat";
    if (t === here) return;
    S.cashTab = t;
    blip();
    if (t === "cart") { S.sheet = "cart"; renderCart(); }
    else { S.agent = "checkout"; openChatInPlace(); }
  }));
}
function openChatInPlace() {
  if (!S.chats.checkout) S.chats.checkout = [{ role: "assistant", text: S.ai.greeting("checkout"), receipts: [] }];
  S.sheet = "chat"; renderChat();
}

function renderChat() {
  const ag = S.ai.infoFor(S.agent);
  const g = ag.slug ? S.data.games.find((x) => x.slug === ag.slug) : null;
  const log = chatLog();

  let b = g ? "" : cashTabs("chat");
  if (g) {
    b += '<button class="ch-back" data-back>'
      + "<span>← Back to " + esc(g.name) + " configurator</span>"
      + "<s>from " + esc(money(g.floor)) + "</s></button>";
  }
  b += '<div class="ch-log" data-chlog>'
    + log.map((m) => m.role === "user"
        ? '<div class="ch-u">' + esc(m.text) + "</div>"
        : '<div class="ch-a">' + esc(m.text) + "</div>"
          + (m.receipts || []).map((r) => '<p class="ch-r" style="--rc:' + esc(r.color) + '">'
              + "<i></i>" + esc(r.text) + "</p>").join("")).join("")
    + (S.chatBusy ? '<div class="ch-a ch-wait"><i></i><i></i><i></i></div>' : "")
    + "</div>";

  /* ⚠ AT THE CASHIER, WITH AN ORDER IN THE CART, THE CHIPS ARE THE UPSELL AND
     NOTHING ELSE (the owner's call, 2026-12-10). Every option the order does
     not carry yet is offered with its price in brackets — "Priority order
     (+$9)" — and they stay under the conversation until each one is taken,
     not only before the first message. The general question ("Is my account
     safe?") came off: it is one the player can type.

     ⚠ "CHECKOUT" IS ALWAYS THE LAST CHIP (the owner's call, 2026-12-12,
     reversing the 2026-12-10 removal). It stays after every extra is taken,
     so the row never offers only ways to spend more and no way to finish.
     It opens the checkout directly — no model call, same as the footer's
     button. */
  const atTill = !g && S.cart.length > 0;
  const ups = atTill ? cartUpsells() : [];
  if (atTill && !S.chatBusy) {
    b += '<div class="ch-ideas">' + ups.map((u) =>
      '<button class="ch-idea ch-up" data-upsell="' + esc(u.id) + '">' + esc(u.label)
      + "</button>").join("")
      + '<button class="ch-idea ch-out" data-chout>Checkout</button>' + "</div>";
  } else if (!log.some((m) => m.role === "user") && !S.cart.length) {
    // suggestions only until the player has said something
    const ideas = g
      ? ["Best way to climb from " + g.ladder[S.from] + "?", "Solo or duo — which is safer?",
         "How long to " + g.ladder[Math.min(g.ladder.length - 1, S.from + 8)] + "?"]
      : ["LoL Gold IV to Platinum IV, how much?", "Fastest option for Valorant Silver?",
         "Is my account safe?"];
    b += '<div class="ch-ideas">' + ideas.map((t) =>
      '<button class="ch-idea" data-idea="' + esc(t) + '">' + esc(t) + "</button>").join("") + "</div>";
  }

  /* ⚠ The cart row shows for EVERY agent, not just Nova. It used to be
     hers alone, on the reasoning that an expert's job is the configurator
     and the cart is not theirs — and that was wrong the moment the experts
     got the same `add_to_cart` tool she has. Rin can price a climb, put it
     in the cart when the player says yes, and the panel was then showing
     them a priced order with no way to pay for it: the one moment the
     button is worth anything is the moment it was hidden.

     It is still driven by the CART, never by the fact that a price was
     said out loud. A quote is not an order — offering "Checkout" over a
     figure nobody has agreed to buy would either check out something else
     or nothing at all. The agent adds first, and then this appears. */
  const t = cartTotals();
  /* Names the order rather than counting it — with a one-row cart a count
     can only read "1 item", which is true and says nothing. */
  const only = S.cart[0];
  /* ⚠ THE PRICE IS ITS OWN CHILD, NOT THE TAIL OF THE CLIPPED TEXT. With the
     total inside the span, a long climb ("Celestial III → One Above All")
     truncated on a 375px phone and took the money with it — the one figure
     in the row that has to survive. The climb clips; the price never does. */
  const foot = (only
      ? '<div class="ch-cart"><span>' + esc(only.short + " · " + only.title)
        + "</span><b>" + esc(money(t.total)) + "</b>"
        + '<button class="ch-go" data-chgo>Checkout <i>\u2192</i></button></div>'
      : "")
    + '<div class="ch-in"><input type="text" data-chin placeholder="'
    + esc(g ? "Ask " + ag.name + " about " + g.name + "…" : "Ask Nova to price, add or check out…")
    + '" aria-label="Message ' + esc(ag.name) + '">'
    + '<button class="ch-send" data-chsend' + (S.chatBusy ? " disabled" : "") + '>Send</button></div>'
    + '<p class="foot-note">AI ' + (g ? "game expert" : "cashier") + " · " + esc(ag.name)
    + " never asks for your game password</p>";

  sheetShell(ag.color, ag.initial, ag.name + " · " + ag.role,
    S.chatBusy ? "TYPING…" : "ESPORTS BOOST · ONLINE", b, foot);
  wireChat();
  if (!g) wireCashTabs();
  scrollChatDown();
}

/* ⚠ Scroll the element that actually SCROLLS. This used to set
   `scrollTop` on `[data-chlog]`, which is a plain flex column with no
   overflow of its own — so it moved nothing and every new message landed
   below the fold, on the one panel where the newest line is the only one
   that matters. The scroller is the sheet's body, two levels up.

   And it has to run AFTER layout: the markup was replaced one statement
   earlier, so at this point the browser has not re-measured and
   `scrollHeight` is still the old content's. One frame later it is right.
   Walked rather than hard-coded, so a future wrapper between the log and
   the body cannot silently break it again. */
function scrollChatDown() {
  const lg = $("[data-chlog]", sheetEl);
  if (!lg) return;
  let box = lg;
  while (box && box !== sheetEl.parentNode) {
    const oy = getComputedStyle(box).overflowY;
    if ((oy === "auto" || oy === "scroll") && box.scrollHeight > box.clientHeight) break;
    box = box.parentElement;
  }
  if (!box) return;
  const go = () => { box.scrollTop = box.scrollHeight; };
  go();
  requestAnimationFrame(go);
}

function wireChat() {
  const on = (sel, ev, fn) => sheetEl.querySelectorAll(sel).forEach((n) => n.addEventListener(ev, fn));
  const back = $("[data-back]", sheetEl);
  if (back) back.addEventListener("click", () => {
    // restore the exact configuration the player left, not a fresh default
    if (S.boothBack) Object.assign(S, S.boothBack, { addons: new Set(S.boothBack.addons) });
    blip(); openSheet("booth");
  });
  on("[data-idea]", "click", (e) => sendChat(e.currentTarget.dataset.idea));
  on("[data-upsell]", "click", (e) => takeUpsell(e.currentTarget.dataset.upsell));
  on("[data-chout]", "click", () => { blip(); openCheckout(); });
  const inp = $("[data-chin]", sheetEl), snd = $("[data-chsend]", sheetEl);
  if (snd) snd.addEventListener("click", () => sendChat(inp && inp.value));
  const go = $("[data-chgo]", sheetEl);
  if (go) go.addEventListener("click", () => { blip(); openCheckout(); });
  if (inp) {
    inp.addEventListener("keydown", (e) => {
      if (e.key === "Enter") { e.preventDefault(); sendChat(inp.value); }
      e.stopPropagation();          // the arena listens for Enter too
    });
    if (!S.chatBusy) inp.focus();
  }
}

/* ── the cashier's upsell ─────────────────────────────────────────────────
   The cart row keeps the site's order shape (`siteOrder()`), so the state it
   was priced from is rebuilt from it and re-quoted through the ONE quote() —
   the bracketed figure on a chip is the difference that option makes to THIS
   order's total, never a typed percentage. */
function rowState(row) {
  const gi = S.data.games.findIndex((x) => x.slug === row.slug);
  if (gi < 0 || !row.order || row.coaching) return null;
  const g = S.data.games[gi], o = row.order;
  return {
    gi, svc: o.service, from: Math.max(0, g.ladder.indexOf(o.from)),
    to: Math.max(0, g.ladder.indexOf(o.to)),
    n: o.service === "wins" ? o.wins : o.service === "placements" ? o.placements : 3,
    unranked: !!o.unranked, mode: o.mode, region: o.region,
    addons: new Set(o.addons || []), coach: o.coach, pack: o.pack,
    promoPct: S.promoPct || 0, promoCode: S.promoCode || "",
  };
}

function cartUpsells() {
  const st = rowState(S.cart[0] || {});
  if (!st) return [];
  const q0 = quote(st);
  if (!q0.ok) return [];
  const g = S.data.games[st.gi];
  return ["priority", MODE_ADDON[st.mode], "stream"].filter((id) => {
    if (!id || st.addons.has(id)) return false;
    const a = addonById(id);
    return a && !a.incl && (!a.mode || a.mode === st.mode)
      && (id !== "schedule" || g.offers.duo);
  }).map((id) => {
    const next = Object.assign({}, st, { addons: new Set([...st.addons, id]) });
    const q1 = quote(next);
    const d = q1.ok ? q1.total - q0.total : 0;
    return { id, st: next, q: q1, name: addonById(id).name,
             label: addonById(id).name + " (" + (d > 0 ? "+" + money(d) : "free") + ")" };
  }).filter((u) => u.q.ok);
}

/* Taken on the spot rather than sent to the model: it is one known option on
   a known order, so it needs no reply to be correct, it costs nothing, and it
   still works when the agents are switched off. Nova's line is written here
   for the same reason — and it is logged to the chat store through
   logLocalTurn(), so a transcript in /ops still shows the upsell taken. */
function takeUpsell(id) {
  const u = cartUpsells().find((x) => x.id === id);
  if (!u || S.chatBusy) return;
  putInCart(u.st, u.q);
  track("arena_extra", { addon: u.name, game: S.data.games[u.st.gi].name });
  S.audio && S.audio.coin();
  paintTop(); pushCashier();
  const t = cartTotals();
  const said = "Add " + u.label;
  /* ⚠ CONFIRM AND STOP (the owner's call, 2026-12-12). This used to end on
     "Want anything else too?" — the chips for what is left are still drawn
     right under the line, so the question only made every add a second
     pitch. */
  const reply = "Done — " + u.name + " is on your order. New total " + money(t.total) + ".";
  const log = chatLog();
  log.push({ role: "user", text: said, receipts: [] });
  log.push({ role: "assistant", text: reply, receipts: [] });
  S.ai.logLocal && S.ai.logLocal(S.agent, log, said, reply);
  blip();
  renderChat();
}

async function sendChat(raw) {
  const text = String(raw || "").trim();
  if (!text || S.chatBusy) return;
  const agentId = S.agent;
  chatLog().push({ role: "user", text, receipts: [] });
  S.chatBusy = true;
  blip();
  S.scene.setNpcTalking && S.scene.setNpcTalking(agentId, true);
  renderChat();

  const out = await S.ai.send(agentId, chatLog(), () => {});
  // the player may have walked off to another agent mid-reply
  (S.chats[agentId] || []).push({ role: "assistant", text: out.text, receipts: out.receipts });
  S.chatBusy = false;
  if (S.sheet === "chat") renderChat(); else paintTop();
  clearTimeout(S.talkT);
  S.talkT = setTimeout(() => S.scene.setNpcTalking && S.scene.setNpcTalking(agentId, false), 1600);
}

/* ── the mystery box ─────────────────────────────────────────────────────── */
function openMystery() {
  S.modal = "mystery";
  openModal();
}

function renderMystery() {
  modalEl.className = "modal mystery";
  let b;
  if (S.mystery) {
    b = '<p class="eyebrow">You won</p>'
      + '<p class="big">' + S.mystery.pct + "% OFF</p>"
      + '<p class="code">' + esc(S.mystery.code)
      + "<button data-copy>Copy code</button></p>"
      + '<p class="note">Already applied to your cart. It works on every game booth.</p>'
      + '<button class="btn" data-pick>Pick your game</button>';
  } else if (S.rolling) {
    b = '<p class="big">' + S.rollN + "%</p>"
      + '<p class="eyebrow">Opening…</p>';
  } else {
    b = '<div class="qtile">?</div>'
      /* ⚠ A range may only be named while the draw is GENUINE. Live, the deck
         is one rung — the engine's own rate — so the card states that figure
         and nothing about odds or luck, which is the rule the live site's own
         mystery copy follows and `test_copy_claims_no_odds` enforces there. */
      + (FLAT
        ? "<h2>Win " + DECK[0] + "% off your boost</h2>"
        : "<h2>Win " + MYSTERY_LOW + " to " + MYSTERY_HIGH + "% off your boost</h2>")
      + '<p class="note">One box per player. Your code is applied to your cart '
      + "automatically, and it replaces the "
      + Math.round((S.data.promo.pct || 0) * 100) + "% sale rather than adding to it.</p>"
      + '<div class="mrow"><button class="btn" data-open>Open the box</button></div>'
      + '<button class="btn btn-2" data-later style="margin-top:10px">Maybe later</button>';
  }
  modalEl.innerHTML = b;
  const q = (s) => $(s, modalEl);
  if (q("[data-open]")) q("[data-open]").addEventListener("click", rollBox);
  if (q("[data-later]")) q("[data-later]").addEventListener("click", closeModal);
  if (q("[data-pick]")) q("[data-pick]").addEventListener("click", closeModal);
  if (q("[data-copy]")) q("[data-copy]").addEventListener("click", (e) => {
    navigator.clipboard && navigator.clipboard.writeText(S.mystery.code);
    e.currentTarget.textContent = "Copied";
    setTimeout(() => { if (e.currentTarget) e.currentTarget.textContent = "Copy code"; }, 1500);
  });
}

function rollBox() {
  if (S.rolling || S.mystery) return;
  S.rolling = true;
  S.audio && S.audio.whoosh();
  let k = 0;
  const tick = setInterval(() => {
    S.rollN = DECK[Math.floor(Math.random() * DECK.length)];
    renderMystery();
    if (++k >= 22) {
      clearInterval(tick);
      // a real draw, which is the only thing that makes the range honest
      const pct = DECK[Math.floor(Math.random() * DECK.length)];
      S.rolling = false;
      S.mystery = {
        pct,
        code: "ARENA" + pct + "-" + Math.random().toString(36).slice(2, 6).toUpperCase(),
      };
      S.promoPct = pct / 100;
      S.promoCode = S.mystery.code;
      S.promo = S.mystery.code;
      S.promoOk = true;
      S.promoMsg = pct + "% off applied.";
      try { localStorage.setItem(BOX_KEY, JSON.stringify(S.mystery)); } catch (e) {}
      S.scene.setMystery(["mystery"]);
      S.audio && S.audio.success();
      S.scene.burst(S.data.accentLit);
      paintTop(); pushCashier(); renderMystery();
    }
  }, 75);
}

/* ── the cart across the hop ─────────────────────────────────────────────
   Saved from `pushCashier()` rather than from each mutation: that function
   is already the single funnel every cart change goes through — it exists so
   the kiosk in the arena can never disagree with the pill in the top bar —
   so hanging the write there is one call site instead of five, and a sixth
   way to change the cart gets persistence for free.

   What is stored is the CONFIGURATION and the figures the row already
   carries, exactly as the row holds them. Nothing is re-priced on restore
   and nothing needs to be: the server re-quotes the order at the till and
   refuses any total this page did not show, so a stale row fails loudly at
   `client_total` rather than quietly charging the wrong number. */
function saveCart() {
  try {
    if (!S.cart.length) return sessionStorage.removeItem(CART_KEY);
    sessionStorage.setItem(CART_KEY, JSON.stringify({
      cart: S.cart, email: S.email, discord: S.discord,
      promo: S.promo, promoPct: S.promoPct, promoCode: S.promoCode,
      promoOk: S.promoOk, bingoToken: S.bingoToken,
    }));
  } catch (e) { /* private mode, quota: the arena still works, the hop does not */ }
}

function restoreCart() {
  try {
    const raw = sessionStorage.getItem(CART_KEY);
    if (!raw) return;
    const d = JSON.parse(raw);
    if (!d || !Array.isArray(d.cart) || !d.cart.length) return;
    // ⚠ A session saved before the one-order rule can hold several rows, and
    // only the first was ever payable. Clamp on the way in rather than let a
    // legacy cart reintroduce the state the rule exists to prevent.
    S.cart = d.cart.slice(0, 1);
    S.email = d.email || ""; S.discord = d.discord || "";
    S.promo = d.promo || ""; S.promoPct = d.promoPct || 0;
    S.promoCode = d.promoCode || ""; S.promoOk = !!d.promoOk;
    S.bingoToken = d.bingoToken || "";
    paintTop(); pushCashier();
  } catch (e) { /* a corrupt row is an empty cart, never a dead arena */ }
}

function clearSaved() {
  try { sessionStorage.removeItem(CART_KEY); } catch (e) {}
  try { sessionStorage.removeItem(PEND_KEY); } catch (e) {}
}

function restoreBox() {
  try {
    const raw = localStorage.getItem(BOX_KEY);
    if (!raw) return;
    const m = JSON.parse(raw);
    if (!m || !m.pct) return;
    /* ⚠ CLAMP THE RESTORED RATE TO THE DECK WE ACTUALLY PAY. The card lives
       in localStorage, so it outlives every deploy — a 30% card opened
       before the cap came down is still sitting in somebody's browser, and
       the engine issues `BINGO_PCT`. Restoring it as written puts "30% OFF"
       on the card, 30% in the price, and 20% in the charge: three numbers
       for one discount, and `mintCode()` would quietly correct the last two
       at the till. Clamped, the card, the price and the charge say one
       thing. Written back, so this is a one-off per stale card. */
    const ceiling = Math.max.apply(null, DECK);
    let dirty = false;
    if (m.pct > ceiling) { m.pct = ceiling; dirty = true; }
    /* ⚠ THE CODE IS A FOURTH PLACE THE FIGURE APPEARS, and the clamp above
       used to leave it saying the old rate: a card minted at 30% kept
       `ARENA30-9EKE` while paying 20%, and that string is exactly what the
       pay step prints on the discount row — so the receipt named a rate the
       charge never made. Found on a live order.

       ⚠ THIS IS CHECKED EVERY RESTORE, NOT ONLY WHEN THE CLAMP FIRES, and
       that is the whole point: the clamp writes the new rate back, so a card
       seen once is already at the ceiling and would never take a fix hung off
       `m.pct > ceiling`. The browsers carrying this are exactly the ones that
       have already been here. The invariant is simply that the name matches
       the rate, whatever brought them apart.

       The card's own suffix is kept, so it stays the same card; only the
       figure in the name follows. Display only — `mintCode()` replaces it
       with the server's own code the moment the engine answers. */
    const want = "ARENA" + m.pct + "-";
    if (String(m.code || "").indexOf(want) !== 0) {
      m.code = want + (String(m.code || "").split("-")[1]
        || Math.random().toString(36).slice(2, 6).toUpperCase());
      dirty = true;
    }
    if (dirty) {
      try { localStorage.setItem(BOX_KEY, JSON.stringify(m)); } catch (e2) {}
    }
    S.mystery = m;
    S.promoPct = m.pct / 100; S.promoCode = m.code; S.promo = m.code;
    /* ⚠ A RESTORED CARD IS A CLAIMED CARD, and this flag is what says so.
       It was missing, and it was a guaranteed dead checkout for anybody who
       opened the box and came back later — which, the box being the arena's
       headline mechanic, is most people who open it.

       `mintCode()` reads `promoOk` to decide whether there is a card to turn
       into a real server-issued token. False here meant it returned early,
       no token was minted, `bingo` went to the server empty — and the page
       charged ahead quoting a discount the engine had never granted. The
       server re-priced at the sitewide sale, the two totals disagreed, and
       `client_total` refused the order with "the price updated since you
       configured this order" — the one message that cannot help, because
       the page was the side that was wrong.

       The tell was on the receipt all along: the discount row reads
       `promoOk ? promoCode : "Sale"`, so it printed **Sale** next to an
       amount that was plainly the box's rate, not the sale's. */
    S.promoOk = true;
    S.scene.setMystery(["mystery"]);
  } catch (e) {}
}

/* ── HUD paints ──────────────────────────────────────────────────────────── */
function paintAll() { paintTop(); paintDock(); paintPrompt(); }

function paintTop() {
  const D = S.data;
  const t = cartTotals();
  $("[data-online] b").textContent = D.roster.free + " boosters free now";
  $("[data-rating]").textContent = "★ " + D.stats.rating.split("/")[0].trim();
  $("[data-cart-label]").textContent = "Cart · " + money(t.total);
  $("[data-cart-count]").textContent = S.cart.length;
  const mb = $("[data-mute]");
  const blocked = !!(S.audio && !S.audio.active());
  mb.classList.toggle("is-blocked", blocked);
  mb.textContent = blocked ? "TAP FOR SOUND"
    : S.muted ? "SOUND OFF" : "SOUND ON";
  const box = $("[data-open-box]");
  box.classList.toggle("is-won", !!S.mystery);
  /* The pill NAMES the thing in every state — "20% off box" — rather than
     changing its noun once the box is open. It used to read "20% off" before
     and "20% off won" after, so the control had no name until you had already
     used it: a bare "20% off" in a row of pills reads as a banner, not as
     something to click, which is the one thing this pill has to say.
     The state it is in is carried by the green treatment (`is-won`) and by the
     title below, which says outright that the code is applied to the cart —
     and by the cart's own total, which is where a discount is actually
     checked. */
  const boxPct = S.mystery ? S.mystery.pct : FLAT ? DECK[0] : null;
  $("[data-box-label]").textContent = (boxPct !== null
    ? boxPct + ""
    : MYSTERY_LOW + "\u2013" + MYSTERY_HIGH) + "% off box";
  box.title = S.mystery
    ? "Your " + S.mystery.pct + "% code is applied to the cart"
    : "Open the mystery box in the arena";
}

/* A wordmark names the game; a symbol does not. Anything close to square is
   the second kind, so the word rides beside it. Measured from the loaded file
   rather than listed per game, so the rule survives a logo being replaced. */
const LOGO_WORDMARK_RATIO = 1.9;
function fitLogos(root) {
  root.querySelectorAll(".glogo").forEach((img) => {
    const judge = () => {
      const w = img.naturalWidth, h = img.naturalHeight;
      if (!w || !h) return;
      if (w / h < LOGO_WORDMARK_RATIO) img.closest(".gpill").classList.add("is-mark");
    };
    if (img.complete) judge(); else img.addEventListener("load", judge, { once: true });
  });
}

function paintDock() {
  const row = $("[data-dock-row]");
  if (!row.dataset.built) {
    /* ⚠ THE PILL WEARS THE GAME'S OWN MARK, AND THE NAME IS THE FALLBACK
       RATHER THAN THE DEFAULT. A row of six names set in one face is a row
       of six things that look alike; a player scanning for their game reads
       a logo in a glance and a word in a beat, which is the whole job this
       rail does. The files are the site's own `assets-in/_logos/`, the same
       nine real marks `art.scene()` inlines into the key art — not a second
       copy filed somewhere else.

       Three things are deliberate:

       - **The name still SHIPS, hidden**, and comes back on its own for a
         logo that is a SYMBOL rather than a wordmark. `fitLogos()` measures
         the loaded file: near-square means the mark does not say the game's
         name, so the name is shown beside it. Dota 2's file is exactly that
         today. Drop a real Dota wordmark in and the word disappears with no
         code change — the opposite of a per-game table, which is the drift
         the catalogue note warns about.
       - **A missing file falls back to the name**, via onerror, so a seventh
         game added without art is a word rather than a broken image.
       - **The accessible name is on the BUTTON**, because the logo is alt=""
         decoration and the visible name may be hidden. Without it a screen
         reader hears "from $4" and nothing else. */
    row.innerHTML = S.data.games.map((g, i) =>
      '<button class="gpill" data-go="' + g.slug + '" data-i="' + i
      + '" aria-label="' + esc(g.name)
      + '" style="--gc:' + g.color + '"><i></i>'
      + '<img class="glogo" alt="" src="./assets/logos/' + esc(g.slug) + '.svg"'
      + ' onerror="this.closest(\'.gpill\').classList.add(\'is-word\');this.remove()">'
      + '<b>' + esc(g.name) + "</b></button>").join("")
      + '<button class="gpill gpill-rev" data-go="reviews" style="--gc:'
      + S.data.accent + '"><i></i>★ ' + esc(S.data.stats.rating.split("/")[0].trim())
      + " Reviews</button>";
    row.dataset.built = "1";
    fitLogos(row);
    row.querySelectorAll("[data-go]").forEach((n) => n.addEventListener("click", (e) => {
      const id = e.currentTarget.dataset.go;
      /* A pick made within the half second after "Add to cart" was overridden
         by that button's own delayed walk to the cashier: the player clicked
         a game and was marched to the till instead. Their click wins. */
      clearTimeout(S.goT);
      /* The form that is already open is the answer to this click. A slow
         phone opens it before the walk arrives, so "am I near it" is not the
         test: picking the open game again used to close its form and set off
         on the walk a second time. */
      if ((S.sheet === "booth" && G().slug === id) || (S.sheet === "reviews" && id === "reviews")) return;
      S.heading = id;
      S.audio && S.audio.blip();
      sayPick(id);
      /* An open panel freezes the avatar, so a game picked from the dock with
         another game's form open played its sound and went nowhere. The pick
         closes the panel, which is what lets the walk start. */
      if (S.sheet && S.near !== id) closeSheet();
      walkTo(id);
      paintDock();
    }));
  }
  row.querySelectorAll("[data-go]").forEach((n) => {
    const id = n.dataset.go;
    n.setAttribute("aria-current", String(S.near === id || S.heading === id));
  });
  const head = $("[data-dock-head]");
  const names = { checkout: "HEADING TO THE CASHIER…", reviews: "HEADING TO THE REVIEWS WALL…",
                  mystery: "HEADING TO THE MYSTERY BOX…" };
  if (S.heading && !S.near) {
    head.textContent = names[S.heading] || "HEADING THERE…";
    head.hidden = false;
  } else head.hidden = true;
  $("[data-dock-hint]").style.opacity = S.near ? "0" : "1";
  $("[data-mapwrap]").style.opacity = (S.sheet || S.modal || S.near) ? "0" : "1";
}

/* One flag on <html> saying a surface is open. It hangs off paintPrompt()
   because that is the one call every open and every close already makes —
   openSheet, openModal and both closers — so there is no path that can set
   the panel and forget the flag. */
function markPanel() {
  document.documentElement.toggleAttribute("data-panel", !!(S.sheet || S.modal));
}

function paintPrompt() {
  markPanel();
  const p = $("[data-prompt]");
  if (!S.near || S.sheet || S.modal) { p.hidden = true; return; }
  const g = S.data.games.find((x) => x.slug === S.near);
  // "Click Enter" is a keyboard instruction and there is no Enter key on a
  // phone — the control is the pill itself, which is a real button.
  const verb = isMobile() ? "Tap to" : "Click Enter to";
  const text = g ? verb + " configure your " + g.name + " boost"
    : S.near === "checkout" ? verb + " open the cashier"
    : S.near === "reviews" ? verb + " read all reviews"
    : verb + " open the mystery box";
  p.style.setProperty("--gc", g ? g.color : S.data.accent);
  $("[data-prompt-text]").textContent = text;
  p.hidden = false;
}

function toast(text, secs, cart) {
  const t = $("[data-toast]");
  $("[data-toast-text]").textContent = text;
  $("[data-toast-cart]").hidden = cart === false;
  t.hidden = false;
  clearTimeout(S.toastT);
  S.toastT = setTimeout(() => (t.hidden = true), (secs || 3.5) * 1000);
}

/* the cashier's own screen reads the cart, so the kiosk can never disagree
   with the pill in the top bar */
function pushCashier() {
  // every cart change already comes through here — see saveCart()
  saveCart();
  if (!S.scene) return;
  const t = cartTotals();
  S.scene.setCashier({
    items: S.cart.map((it) => ({
      color: it.color, short: it.short, title: it.title,
      price: money(it.subtotal), eta: it.eta,
      addons: it.lines.length ? it.lines.map((l) => l.name).join(", ") : "none",
    })),
    sub: money(t.sub), disc: t.disc ? money(t.disc) : "",
    discLabel: t.pct > (S.data.promo.pct || 0) ? S.promoCode : S.data.promo.code,
    total: money(t.total),
    step: S.checkout === 3 ? "paid" : S.checkout === 2 ? "payment"
      : S.checkout === 1 ? "details" : "review",
    orderId: S.orderId,
  });
}

/* ── chrome wiring ───────────────────────────────────────────────────────── */
$("[data-open-cart]").addEventListener("click", () => openSheet("cart"));
$("[data-open-reviews]").addEventListener("click", () => openSheet("reviews"));
/* The chip WALKS you to the box rather than opening it from across the map —
   the handoff's goMystery. Opening it from the top bar would make the object
   in the arena decoration, and the walk is what makes it a place. Once the
   box is claimed there is nothing to walk to, so it just shows the code. */
$("[data-open-box]").addEventListener("click", () => {
  S.audio && S.audio.blip();
  if (S.mystery) return openMystery();
  const id = S.scene.nearestBox([]) || "mystery";
  if (S.near === id) return openMystery();
  clearTimeout(S.goT);          // same race as the dock pills
  if (S.sheet) closeSheet();    // an open panel freezes the walk
  S.heading = id;
  walkTo(id);
  paintDock();
});
$("[data-toast-cart]").addEventListener("click", () => {
  $("[data-toast]").hidden = true;
  openSheet("cart");
});
$("[data-mute]").addEventListener("click", () => {
  // while the context is blocked the pill is the way back IN, not a mute
  // toggle — toggling mute on a silent arena does nothing anybody can hear
  if (S.audio && !S.audio.active()) { S.audio.start(); paintTop(); return; }
  S.muted = !S.muted;
  S.audio && S.audio.setMuted(S.muted);
  paintTop();
});
$("[data-jump]").addEventListener("click", () => S.scene && S.scene.jump());
$("[data-prompt]").addEventListener("click", () => onInteract(S.near));

/* Escape closes the top-most overlay, in the handoff's order. */
addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if (S.modal === "mystery") return closeModal();
  if (S.confirming) return;                 // see the scrim handler
  if (S.modal === "checkout") return S.checkout === 3 ? finishOrder() : closeModal();
  if (S.sheet) return closeSheet();
});

/* A page the search engines must not index, and a prototype a visitor can
   always leave: the back-out is the real shop. */
window.__arena = S;
boot();
