/* The arena's sales agents — Nova at the cashier and one expert per booth.
   ────────────────────────────────────────────────────────────────────────
   This file owns the agent's WORDS and its TOOL SCHEMAS. It owns no cart and
   touches no DOM: arena.js passes the handful of things a tool has to do
   (add an item, apply a code, open checkout) in as callbacks. That split is
   what keeps the one dangerous surface here — what the model is told it may
   say — in a file small enough to read in full.

   ⚠ EVERY FIGURE IN THE PROMPT IS READ FROM arena.json, NEVER TYPED. The
   handoff ships a "facts you may use" block with four numbers in it that are
   wrong against this engine: Duo at +40% (it is +55%), Priority at +20% (it
   is +15%), the stream add-on at +10% (it is FREE), and "4.7/5 on Trustpilot
   by 13,280 clients" (13,280 is the client count, not reviews, and only the
   229 reviews actually ON Trustpilot may stand beside their name). A facts
   block is exactly where a model reaches when no tool was called, so a wrong
   one is a shop quoting prices it does not charge. If you add a fact here,
   it comes from the data or it does not go in. */

/* The experts' names, exported because the 3D scene puts them on a name tag
   and arena.js puts them on a button: one spelling, one file. */
export const EXPERTS = {
  "league-of-legends": "Kai", "valorant": "Rin", "marvel-rivals": "Max",
  "teamfight-tactics": "Juno", "overwatch-2": "Theo", "rocket-league": "Ivo",
};

export function createAgent(api) {
  const D = api.data;

  /* The roster. Names are the handoff's; the COLOUR is each game's own, the
     one its booth, its art and its cards already use — the handoff gives the
     experts a separate palette, which would be a second colour per game and
     the drift the catalogue note warns about. */

  function roster() {
    const out = [{ id: "checkout", name: "Nova", role: "Cashier", color: D.accent,
                   initial: "N", slug: null }];
    D.games.forEach((g) => out.push({
      id: "chat:" + g.slug, name: EXPERTS[g.slug] || g.short, role: g.short + " expert",
      color: g.color, initial: (EXPERTS[g.slug] || g.short)[0], slug: g.slug,
    }));
    return out;
  }
  const ROSTER = roster();
  const infoFor = (id) => ROSTER.find((a) => a.id === id) || ROSTER[0];

  /* ── what the agent is allowed to state ───────────────────────────────── */
  const pct = (n) => Math.round(n * 100) + "%";
  function addon(id) { return D.addons.find((a) => a.id === id) || {}; }

  function facts() {
    const a = D.stats, pr = addon("priority"), st = addon("stream");
    const lines = [
      "Orders are refundable in full until a booster claims one.",
      "A booster usually claims an order in about " + a.claim.replace(" min", " minutes") + ".",
      "The booster plays on a VPN matched to the player's own region.",
      "Duo queue means the booster plays alongside the player, and costs +"
        + Math.round((D.duoMult - 1) * 100) + "% of the boost.",
      '"' + pr.name + '" costs +' + pct(pr.pct) + " and puts the order at the front of the claim queue.",
      '"' + st.name + '" is FREE here'
        + (st.wasPct ? " (it is listed at " + pct(st.wasPct) + " of the boost)" : "")
        + " — it is an option the player ticks, not something every order has.",
      "A sitewide sale is running: " + D.promo.code + ", " + pct(D.promo.pct) + " off.",
      "Discounts never stack. The best single one applies.",
      "The mystery box in the arena gives one code per player, worth "
        /* ⚠ A RANGE ONLY WHEN THERE IS ONE. The deck is flat at the engine's
           own rate, so this read "worth 20% to 20% off" the moment the
           business capped the box — a sentence that reads as broken and
           invites the player to ask what the other number is. It is derived
           either way so a real weighted deck would still print a range. */
        + (api.mysteryLow === api.mysteryHigh
            ? api.mysteryLow + "% off"
            : api.mysteryLow + "% to " + api.mysteryHigh + "% off")
        + ", and it replaces the sale rather than adding to it.",
      "Rated " + a.rating + " from " + a.reviews + " reviews, " + a.tpReviews + " of them on Trustpilot.",
      a.clients + " customers served. " + a.online + " boosters on the roster, " + a.freeNow + " free right now.",
      "At most " + D.unitMax + " net wins or placement games per order.",
    ];
    D.addons.filter((x) => x.incl).forEach((x) =>
      lines.push("Every order includes: " + x.name + " — " + x.note.replace(/\.$/, "") + "."));
    return lines.map((l) => "- " + l).join("\n");
  }

  function catalogue() {
    return D.games.map((g) => {
      const svc = ["Climb (rank to rank)"];
      if (g.offers.wins) svc.push("Net wins");
      if (g.offers.placements) svc.push("Placement games");
      if (g.offers.coaching) svc.push("Coaching");
      return "- " + g.name + " (id " + g.slug + "), from " + api.money(g.floor)
        + ". Services: " + svc.join(", ") + (g.offers.duo ? "" : " (no duo queue)")
        + ". Ranks low to high: " + g.ladder.join(", ")
        + ". Servers: " + g.regions.join(", ") + ".";
    }).join("\n");
  }

  function cartText() {
    const c = api.cart();
    if (!c.items.length) return "The cart is empty.";
    /* ⚠ THE OPTIONS ARE NAMED, ON AND OFF. The title and the total alone
       cannot say whether Priority is on the order, and the till's chips add
       an option WITHOUT the model (takeUpsell() in arena.js). Nova was asked
       "what is priority order" one line after a chip had added it, saw a
       "Done" in the history with no tool call behind it, and told a customer
       it had never been added and the total was "still $55 without it" —
       $55 being the total WITH it. This line is what she reads instead of
       guessing. */
    const left = (api.upsells ? api.upsells() : []).map((u) => u.label);
    return c.items.map((it, i) => {
      const on = ((it.order && it.order.addons) || [])
        .map((id) => addon(id).name).filter(Boolean);
      return (i + 1) + ". " + it.game + " · " + it.title + " · " + api.money(it.total)
        + (it.coaching ? "" : "\n   Options ALREADY on this order and in that price: "
            + (on.length ? on.join(", ") : "none") + "."
          + "\n   Options not on it yet: " + (left.length ? left.join(", ") : "none") + ".");
    }).join("\n")
      + "\nSubtotal " + api.money(c.sub) + ", discount " + api.money(c.disc)
      + ", total " + api.money(c.total) + ".";
  }

  function system(agentId) {
    const ag = infoFor(agentId);
    const g = ag.slug ? D.games.find((x) => x.slug === ag.slug) : null;
    const who = g
      ? "You are " + ag.name + ", the " + g.name + " expert at eSports Boost. You know this "
        + "ladder in detail and you talk about it like someone who plays it. You can price and "
        + "add " + g.name + " orders. For anything else, or to pay, send the player to Nova at "
        + "the cashier, or call open_checkout.\n\n"
        /* The booth IS the game. Without this the model reads a rank name that
           several ladders share — Gold IV is League's, TFT's and Rivals' — and
           asks which game it is, standing under a sign that says. The tools are
           pinned too, in tools(), so it cannot price another ladder either. */
        + "The game is always " + g.name + ". It is settled — never ask which game the player "
        + "means, never offer them another one, and read every rank they name as a "
        + g.name + " rank."
      : "You are Nova, the cashier at eSports Boost. You price orders, add them to the cart, "
        + "apply discount codes and open checkout.";
    return [
      who,
      "",
      "Voice: friendly, gamer-native, one to three short sentences. Plain text only — no emoji, "
      + "no markdown, no bullet lists.",
      "",
      "Rules:",
      "- ALWAYS use a tool for a price, a delivery time or a total. Never do the arithmetic "
        + "yourself and never estimate. If a tool fails, say what you need instead of guessing.",
      "- Quote the price the tool returns. When a code is applied, give the after-discount price "
        + "and name the code; never call the before-discount price discounted.",
      "- When the player wants something, call add_to_cart. When they are ready to pay, call "
        + "open_checkout.",
      /* The model cannot see the cart between turns, so without this it will
         cheerfully add a second order and then talk about "both" of them. */
      "- The cart holds ONE order at a time, because checkout takes one "
        + "configuration. Adding another REPLACES what is there — if the tool says it "
        + "replaced something, tell the player what was swapped out. Never say the cart "
        + "holds more than one.",
      /* See the ⚠ in cartText(): the chips change the cart without a tool
         call, so the conversation is not the record of what is in it. */
      "- The cart listed at the end of these instructions is the truth about the order, "
        + "read fresh for this message. The page's own buttons add options directly, so a "
        + "line like \"Done — Priority order is on your order\" in the conversation was the "
        + "page confirming a change that really happened, even with no tool call behind it. "
        + "Never say an option was not added, never 'correct' an earlier reply about the "
        + "cart, and never offer to add an option the cart already lists.",
      "- After adding something to the cart, confirm it in ONE short sentence with the new "
        + "total and stop. Do not ask whether they want anything else, do not list or pitch "
        + "other options, and do not add anything the player did not ask for.",
      "- add_to_cart REPLACES the order, so when you change an order that is in the cart, "
        + "pass every option it already has again or it will be dropped.",
      "- If the current rank or the target is missing, ask ONE short question. "
        + (g ? "The game is already settled — do not ask it. " : "")
        + "Default to Solo and the player's current server unless told otherwise.",
      "- NEVER ask for a game password, a login, or any account credential, and never accept one "
        + "if it is offered. Account access is arranged after payment, on the order page.",
      "- Only state the facts listed below. If you are asked something they do not cover — a "
        + "refund already in progress, an order already placed, anything about a named person — "
        + "say it needs the support team and offer the Discord.",
      "- Stay on eSports Boost: its games, orders, safety and this arena. Decline anything else "
        + "politely and briefly.",
      "",
      "Facts you may state:",
      facts(),
      "",
      "Catalogue:",
      catalogue(),
      "",
      "The player's cart right now:",
      cartText(),
      api.mysteryCode()
        ? "\nThe player has mystery code " + api.mysteryCode() + " available."
        : "\nThe player has no mystery code yet.",
    ].join("\n");
  }

  /* ── turning loose words into a real order ────────────────────────────── */
  /* The model writes "Gold 4" or "gold iv" or "Archon 3". This resolves that
     against the game's OWN ladder rather than a parser's idea of ranks: the
     longest matching tier name first (so "Grandmaster" never matches as
     "Master"), then a division token against that tier's own labels. */
  const ROMAN = { i: 1, ii: 2, iii: 3, iv: 4, v: 5 };
  const divValue = (l) => ROMAN[String(l).toLowerCase()] || parseInt(l, 10) || null;

  function rankIndex(g, str, fallback) {
    const s = String(str || "").trim().toLowerCase();
    if (!s) return fallback;
    const exact = g.ladder.findIndex((r) => r.toLowerCase() === s);
    if (exact >= 0) return exact;
    const tier = g.tiers.slice().sort((a, b) => b.name.length - a.name.length)
      .find((t) => s.includes(t.name.toLowerCase()));
    if (!tier) return fallback;
    const tok = s.replace(tier.name.toLowerCase(), "").trim().replace(/[^a-z0-9]/g, "");
    if (!tok) return tier.rungs[0];
    const k = tier.labels.findIndex((l) => l.toLowerCase() === tok);
    if (k >= 0) return tier.rungs[k];
    /* ⚠ A number is matched to the division's own VALUE, never to its
       POSITION. League counts its divisions DOWN (IV, III, II, I) and Valorant
       counts them UP (1, 2, 3), so "Gold 4" is the FIRST of League's four and
       "Silver 2" is the second of Valorant's three. Taking the nth label
       resolved "gold 4" to Gold I — the top of the tier instead of the
       bottom, which is a four-division error in the direction that
       under-quotes the climb. */
    const want = ROMAN[tok] || parseInt(tok, 10);
    if (want) {
      const byVal = tier.labels.findIndex((l) => divValue(l) === want);
      if (byVal >= 0) return tier.rungs[byVal];
    }
    return tier.rungs[0];
  }

  const SVC = [
    [/coach/i, "coaching"], [/place|calib/i, "placements"],
    [/win|net/i, "wins"], [/./, "division"],
  ];

  function resolve(inp) {
    const gi = D.games.findIndex((g) => g.slug === inp.game);
    if (gi < 0) throw new Error("No such game. Use one of: " + D.games.map((g) => g.slug).join(", "));
    const g = D.games[gi];
    let svc = (SVC.find(([re]) => re.test(String(inp.service || ""))) || [])[1] || "division";
    if (svc === "wins" && !g.offers.wins) throw new Error(g.name + " has no net wins service.");
    if (svc === "placements" && !g.offers.placements) throw new Error(g.name + " has no placement service.");
    if (svc === "coaching" && !g.offers.coaching) throw new Error(g.name + " has no coaching.");

    const st = Object.assign(api.blankState(), { gi, svc });
    st.mode = /duo/i.test(String(inp.queue || "")) && g.offers.duo ? "Duo queue" : "Solo";
    const reg = g.regions.find((r) => r.toLowerCase() === String(inp.region || "").toLowerCase());
    st.region = reg || api.currentRegion(g) || g.regions[0];

    if (svc === "coaching") {
      const hrs = Math.max(1, parseInt(inp.hours, 10) || 1);
      let best = 0;
      D.coach.packs.forEach((p, i) => { if (Math.abs(p.hours - hrs) < Math.abs(D.coach.packs[best].hours - hrs)) best = i; });
      st.pack = best;
    } else if (svc === "division") {
      st.from = rankIndex(g, inp.current_rank, -1);
      if (st.from < 0) throw new Error("I need the player's current rank on " + g.name + ".");
      st.to = rankIndex(g, inp.target_rank, -1);
      if (st.to < 0) throw new Error("I need the target rank on " + g.name + ".");
      if (st.to <= st.from) throw new Error("The target has to be above the current rank. "
        + g.ladder[st.from] + " is not below " + g.ladder[st.to] + ".");
    } else {
      st.n = Math.min(D.unitMax, Math.max(1, parseInt(inp.amount, 10) || 1));
      st.unranked = svc === "placements" && /unranked/i.test(String(inp.current_rank || ""));
      if (!st.unranked) {
        st.from = rankIndex(g, inp.current_rank, -1);
        if (st.from < 0) throw new Error("I need the player's current rank on " + g.name + ".");
      }
    }
    if (inp.priority) st.addons.add("priority");
    if (inp.stream) st.addons.add("stream");
    // each queue owns its option — the engine charges neither in the other one
    if (inp.solo_only && st.mode === "Solo") st.addons.add("soloq");
    if (inp.own_schedule && st.mode === "Duo queue") st.addons.add("schedule");
    const q = api.quote(st);
    if (!q.ok) throw new Error("That combination does not price. Check the ranks.");
    return { g, st, q };
  }

  const money = api.money;
  function priced(q) {
    return {
      price_before_discount: money(q.subtotal),
      price_after_discount: money(q.total),
      discount_applied: q.discount ? money(q.discount) : "none",
      delivery: q.eta,
    };
  }

  const BOOST = {
    game: { type: "string", enum: D.games.map((g) => g.slug) },
    service: { type: "string", description: "climb, net wins, placements or coaching" },
    current_rank: { type: "string", description: 'e.g. "Gold IV", "Archon 3", or "unranked" for placements' },
    target_rank: { type: "string", description: "climb only" },
    amount: { type: "integer", description: "wins or placement games, 1 to " + D.unitMax },
    hours: { type: "integer", description: "coaching hours" },
    queue: { type: "string", enum: ["Solo", "Duo"] },
    region: { type: "string" },
    priority: { type: "boolean" },
    stream: { type: "boolean", description: "the free Watch-your-booster option" },
    solo_only: { type: "boolean", description: '"' + (addon("soloq").name || "Solo only queue") + '" — Solo orders only' },
    own_schedule: { type: "boolean", description: '"' + (addon("schedule").name || "Play on your schedule") + '" — Duo orders only' },
  };
  const SCHEMA = { type: "object", properties: BOOST, required: ["game", "service"] };

  /* A booth expert's schema carries no `game` at all, so the ladder is not a
     field the model can get wrong — it is supplied below from the booth. Only
     Nova, who covers the whole catalogue, is asked for one. */
  function schemaFor(pin) {
    if (!pin) return SCHEMA;
    const props = Object.assign({}, BOOST);
    delete props.game;
    return { type: "object", properties: props, required: ["service"] };
  }

  function tools(receipt, pin) {
    const SCHEMA = schemaFor(pin);
    const fix = (inp) => (pin ? Object.assign({}, inp, { game: pin }) : inp);
    return [
      {
        name: "quote_boost",
        description: "Price a boost and get its delivery time. Does not add anything.",
        inputSchema: SCHEMA,
        execute: (inp) => {
          const { g, st, q } = resolve(fix(inp));
          return Object.assign({ game: g.name, order: api.orderTitle(st) }, priced(q));
        },
      },
      {
        name: "add_to_cart",
        description: "Add a configured boost to the player's cart.",
        inputSchema: SCHEMA,
        execute: (inp) => {
          const { g, st, q } = resolve(fix(inp));
          const title = api.orderTitle(st);
          /* ⚠ The cart holds ONE order — the checkout takes a single
             configuration — so this replaces whatever was there. The row it
             replaced comes back here precisely so the model can say so: an
             order that vanishes without a word is the failure the limit
             exists to prevent, and the model cannot see the cart between
             turns. */
          const replaced = api.addItem(st, q);
          receipt(g.short + " · " + title + " · " + money(q.total), g.color);
          const c = api.cart();
          const out = Object.assign({ added: title, game: g.name,
            cart_items: c.items.length, cart_total: money(c.total) }, priced(q));
          if (replaced) {
            out.replaced = replaced;
            out.tell_the_player = "This replaced " + replaced
              + " — the cart takes one order at a time. Say so.";
          }
          return out;
        },
      },
      {
        name: "remove_from_cart",
        description: "Remove one item from the cart by its 1-based number.",
        inputSchema: { type: "object", properties: { item_number: { type: "integer" } },
          required: ["item_number"] },
        execute: ({ item_number }) => {
          const c = api.cart(), i = (item_number | 0) - 1;
          if (!c.items[i]) throw new Error("No item " + item_number + "; the cart has " + c.items.length + ".");
          const it = c.items[i];
          api.removeItem(i);
          receipt("Removed " + it.game + " · " + it.title, "#9a9aa8");
          return { removed: it.title, cart_items: api.cart().items.length };
        },
      },
      {
        name: "apply_discount_code",
        description: "Apply a discount code. Leave it empty to use the player's mystery-box code.",
        inputSchema: { type: "object", properties: { code: { type: "string" } } },
        execute: ({ code }) => {
          const r = api.applyCode(code);
          if (!r.ok) throw new Error(r.msg);
          receipt("Applied " + r.code + " · −" + r.pct + "%", D.accent);
          return { applied: r.code, percent_off: r.pct, cart_total: money(api.cart().total) };
        },
      },
      {
        name: "open_checkout",
        description: "Open the secure checkout for the current cart.",
        inputSchema: { type: "object", properties: {} },
        execute: () => {
          if (!api.cart().items.length) throw new Error("The cart is empty.");
          api.openCheckout();
          receipt("Opening secure checkout…", "#5cff9d");
          return { opening: true, total: money(api.cart().total) };
        },
      },
    ];
  }

  /* ── the call ─────────────────────────────────────────────────────────── */
  /* TWO TRANSPORTS, ONE CONTRACT. `window.claude` exists on the artifact host
     and nowhere else, so on esportsboost.com the agents reach Claude through
     our own `/api/arena/agent` instead. Both are resolved to the SAME shape —
     `sample(messages, {system, tools, modelTier}) → {text}` — so everything
     above this line, the prompts and all five tools, is written once and does
     not know which one it is talking through.

     ⚠ THE TOOL LOOP IS HERE, on purpose, in both transports. Every tool
     mutates the arena — the cart, the configurator, the checkout — which
     lives in this page. A server running the loop would have to reach back
     into a tab it cannot see, so the server stays a message proxy and this
     side runs `execute()` and posts the results back. */
  const AGENT_URL = "/api/arena/agent";
  const MAX_HOPS = 6;   // a turn that cannot settle in six tool rounds is stuck

  /* ── who is talking, for the chat log ─────────────────────────────────
     The server writes every turn to its chat log (src/chats.py). It needs to
     know which conversation a turn belongs to, and the page is the only one
     that knows: one id per agent per page load, the same lifetime S.chats
     has. The two analytics ids are the anonymous ones analytics.js minted —
     they let /ops open the visitor's session beside the transcript — and are
     read, never created, here. `chatMeta` is set by send() for the turn in
     flight and read by httpSample; the host transport never sees it. */
  const chatIds = {};
  let chatMeta = null;
  function rid() {
    const a = new Uint8Array(12);
    (window.crypto || {}).getRandomValues ? crypto.getRandomValues(a)
      : a.forEach((_, i) => { a[i] = Math.random() * 256; });
    return "c" + Array.from(a, (b) => b.toString(16).padStart(2, "0")).join("");
  }
  /* The greeting is sent only with the chat's FIRST visitor line, so the log
     records it once — it is drawn by the page and never reaches the model. */
  const greeted = {};
  function metaFor(agentId, history) {
    if (!chatIds[agentId]) chatIds[agentId] = rid();
    const sess = lsJson("esb.sess.v1");
    const first = !greeted[agentId] && history[0] && history[0].role === "assistant";
    greeted[agentId] = true;
    return {
      chat: chatIds[agentId], agent: agentId, agent_name: infoFor(agentId).name,
      vid: lsJson("esb.anon.v1") || "", sid: (sess && sess.id) || "",
      page: location.pathname, greeting: first ? history[0].text : undefined,
    };
  }

  /* An exchange the PAGE answered (the cashier's upsell chips): recorded
     server-side without a model call. Fire-and-forget — a failed log must
     never be something the player notices. */
  function logLocal(agentId, history, said, reply) {
    try {
      fetch(AGENT_URL, { method: "POST", headers: { "Content-Type": "application/json" },
        keepalive: true,
        body: JSON.stringify(Object.assign({ log_only: true, said, reply },
          metaFor(agentId, history))) }).catch(() => {});
    } catch (e) { /* the log is best-effort */ }
  }
  function lsJson(k) { try { return JSON.parse(localStorage.getItem(k) || "null"); } catch (e) { return null; } }

  /* The HTTP transport, shaped to look exactly like the host's `sample`. */
  async function httpSample(messages, opts) {
    const tools = (opts.tools || []);
    const byName = {};
    tools.forEach((t) => { byName[t.name] = t; });
    const wire = tools.map((t) => ({
      name: t.name, description: t.description, input_schema: t.inputSchema,
    }));
    const msgs = messages.map((m) => ({ role: m.role, content: m.content }));

    for (let hop = 0; hop < MAX_HOPS; hop++) {
      const r = await fetch(AGENT_URL, {
        method: "POST", headers: { "Content-Type": "application/json" },
        /* The greeting rides only on the first hop of a chat's first turn,
           so the log records it once. */
        body: JSON.stringify(Object.assign({ messages: msgs, system: opts.system, tools: wire },
          chatMeta || {}, hop ? { greeting: undefined } : {})),
      });
      const d = await r.json().catch(() => ({}));
      if (!r.ok) {
        const err = new Error(d.error || ("http_" + r.status));
        /* 503 is the documented degrade (no key); the caller reads this the
           same way it reads the host refusing the capability. */
        err.code = r.status === 503 ? "not_granted"
          : r.status === 429 ? "rate_limited" : "upstream";
        err.message = d.message || err.message;
        throw err;
      }
      const blocks = d.content || [];
      const calls = blocks.filter((b) => b.type === "tool_use");
      if (!calls.length || d.stop_reason !== "tool_use") {
        return { text: blocks.filter((b) => b.type === "text")
          .map((b) => b.text).join("").trim() };
      }
      msgs.push({ role: "assistant", content: blocks });
      const results = [];
      for (const c of calls) {
        const t = byName[c.name];
        let out, bad = false;
        try {
          out = t ? await t.execute(c.input || {}) : { error: "unknown tool" };
        } catch (e) {
          /* ⚠ A tool that threw is reported BACK to the model rather than
             killing the turn: "that rank is not on this ladder" is something
             it can recover from by asking, and an exception here would leave
             the player staring at a dead chat. */
          out = { error: String((e && e.message) || e) }; bad = true;
        }
        results.push({ type: "tool_result", tool_use_id: c.id,
                       content: JSON.stringify(out === undefined ? {} : out),
                       is_error: bad || undefined });
      }
      msgs.push({ role: "user", content: results });
    }
    return { text: "That took more steps than I expected — tell me the game and "
      + "the rank you want and I will price it straight away." };
  }

  let sample;            // resolved once; null means this view cannot ask Claude
  let asked = false;
  async function ready() {
    if (asked) return sample;
    asked = true;
    /* The host's own capability first: on the artifact it needs no key of
       ours and costs us nothing. Our route is the fallback. */
    try { sample = (window.claude && window.claude.use) ? await window.claude.use("sample") : null; }
    catch (e) { sample = null; }
    if (sample) return sample;
    try {
      const r = await fetch(AGENT_URL, { method: "GET" });
      const d = await r.json().catch(() => ({}));
      sample = (r.ok && d.ok) ? httpSample : null;
    } catch (e) { sample = null; }
    return sample;
  }

  function greeting(agentId) {
    const ag = infoFor(agentId), c = api.cart();
    if (!ag.slug) {
      /* ⚠ NAME THE ORDER, DON'T COUNT IT. The cart holds one row now, so a
         count can only ever say "1 item" — true, and it tells the player
         nothing they did not already know. The thing they want confirmed is
         WHICH order Nova is looking at. */
      const it = c.items[0];
      /* ⚠ An order missing options is ASKED about them (the owner's call,
         2026-12-10): the chips under this line carry each option with its
         price, so the question has its answers right below it. */
      const extras = api.upsells ? api.upsells() : [];
      return it
        ? "Hey — I'm Nova. I've got your " + it.game + ", " + it.title + ", at "
          + money(c.total) + "."
          + (extras.length
            ? " Before checkout — want to add any extras? " + extras.map((u) => u.label).join(", ") + "."
            : " Everything's on it — shall I open checkout?")
        : "Hey — I'm Nova, the cashier. Tell me the game and where you want to get to, and I'll price it.";
    }
    const g = D.games.find((x) => x.slug === ag.slug);
    return "Hey, I'm " + ag.name + " — I cover " + g.name + ". What rank are you now, and where "
      + "do you want to be?";
  }

  async function send(agentId, history, onReceipt) {
    const s = await ready();
    if (!s) {
      return { text: "I can't get online from here — this view isn't allowed to reach me. You can "
        + "still configure and check out yourself from the booth.", offline: true, receipts: [] };
    }
    const receipts = [];
    chatMeta = metaFor(agentId, history);
    const msgs = history.slice(-14).map((m) => ({ role: m.role, content: m.text }));
    while (msgs.length && msgs[0].role !== "user") msgs.shift();
    if (!msgs.length) return { text: "", receipts: [] };
    try {
      const r = await s(msgs, {
        system: system(agentId),
        tools: tools((text, color) => { receipts.push({ text, color }); onReceipt && onReceipt(); },
          infoFor(agentId).slug || ""),
        modelTier: "quick",
      });
      return { text: String((r && r.text) || "").trim() || "Done.", receipts };
    } catch (e) {
      if (e && e.code === "not_granted") {
        return { text: "I'm switched off for this view. Configure it at the booth and I'll see you "
          + "at the till.", offline: true, receipts };
      }
      /* ⚠ Said plainly, and NOT as "offline" — the agent is fine, this
         visitor has simply used their allowance. Marking it offline would
         withdraw every Ask bar on the page for the rest of the visit over
         something that clears itself in a few minutes. */
      if (e && e.code === "rate_limited") {
        return { text: e.message || "You've asked a lot in a short time — give it a few "
          + "minutes. You can still configure and check out at the booth.", receipts };
      }
      return { text: "My terminal glitched for a second — try that again?", receipts };
    }
  }

  // `ready()` is exported so the page can find out whether anybody is
  // THERE before it invites the visitor to talk to them
  return { roster: () => ROSTER, infoFor, greeting, send, system, resolve, ready, logLocal };
}
