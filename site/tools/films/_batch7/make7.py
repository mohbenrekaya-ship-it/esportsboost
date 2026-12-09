#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 7: the prop film. Written against a reference the owner supplied.

    python3 _batch7/make7.py frame-aida
    python3 _batch3/build_pages.py frame-aida

⚠ THE REFERENCE IS "Solar Agency / 2 story.mp4" AND IT IS A DIFFERENT KIND OF
FILM FROM EVERY BATCH BEFORE IT. Not atmosphere, not a place, not a camera move
over a sculpture: a flat brand-coloured ground with ONE LITERAL PROP PER
SENTENCE standing on it — a calendar, a phone, a form, a fine notice, a shield —
and a two-tone headline above it that changes with the prop. What makes it work
is density and literalness: a new visual idea every 1.5-2 seconds, and every one
of them is a picture OF the sentence being spoken rather than a mood beside it.

⚠ SO THE RULE FOR THIS BATCH IS: EVERY BEAT IS AN OBJECT YOU COULD NAME. If a
beat cannot be drawn as a thing — a card, a counter, a stamp, a tick list, a
price tag — it is not a beat, it is a mood, and this batch does not have moods.
Two batches were rejected before this one for exactly that: stock footage of
nobody's rooms, then one piece of geometry doing one slow thing for 32 seconds.

⚠ IT IS DOM, NOT three.js, AND THAT IS THE RIGHT CALL RATHER THAN A SHORTCUT.
The reference's depth is a card with a thick edge, a soft drop shadow and a page
that flips — perspective and shadow, not light transport. CSS gives all three
for free and gives the checkers something to read; a three.js version would mean
modelling a calendar, a phone and a price tag by hand in code and would look
worse. The one true 3D move in the reference, the page flip, is `rotateY` on a
`preserve-3d` card, and the rank plate here does exactly that.

The motion vocabulary is the kit's (_template/assets/fx.js): slam, pop, flip,
odo, strike, wipe, ring, burst, fill. Nothing new was invented for this.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
TOOLS = os.path.dirname(FILMS_DIR)
SITE = os.path.dirname(TOOLS)
PARTS = os.path.join(FILMS_DIR, "_batch3", "parts")

# ⚠ THIS BATCH IMPORTS NOTHING FROM THE SITE, AND THAT IS THE BUSINESS'S CALL
# (2026-12-08). Every other batch quotes the engine — build_film.py still checks
# any price the VOICE says against pricing.py — but these three show no figure
# that belongs to the shop: no price, no delivery date, no booster's handle, no
# roster count, no win rate. The reason is the product itself: what a climb costs
# depends on the rank you are and the rank you want, so a number on a card is a
# number that is wrong for almost everybody who sees it. What is left is the idea
# of boosting in general — a rank that will not move, somebody better who plays
# it, and the rank you pick — which is true whatever the shop charges.
# ⚠ So do NOT "restore" data.py or pricing.py here. The games below are the
# popular ranked titles, written out, not read from the catalogue.
GAMES = ["Valorant", "League of Legends", "Marvel Rivals", "Counter-Strike 2",
         "Teamfight Tactics", "Wild Rift", "Rocket League", "Overwatch 2",
         "Apex Legends", "Dota 2"]
GRID = "".join('<span class="gchip">%s</span>' % n for n in GAMES)

PLACE = ("THE SCENE: a flat ember field with one piece of the game's own furniture on it at "
         "a time — the ranked panel whose LP bar fills and drops back, a Master player's card, "
         "the rank path from where you are to the rank you pick, the client's account row, the "
         "price on a bright card, and the promotion screen turning over. The headline above "
         "swaps with every prop. Every beat is an object a player recognises.")


def emb(cls, size=""):
    """A rank emblem: a hex shield and a double chevron, tinted by the tier.
    ⚠ OUR OWN GEOMETRY — a publisher's tier art is its IP, the same rule
    pay_marks(), the Trustpilot star and the site's own _EMBLEM follow."""
    return ('<span class="emb %s %s"><svg viewBox="0 0 100 110" aria-hidden="true">'
            '<path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".14"/>'
            '<path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" '
            'stroke-width="5" stroke-linejoin="round"/>'
            '<path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" '
            'stroke="currentColor" stroke-width="8" stroke-linecap="round" '
            'stroke-linejoin="round"/></svg></span>' % (cls, size))

STYLE = """
      /* ── the ground: flat, lit, and the same in every beat ───────────────
         ⚠ FLAT. The reference states its ground as one brand field so the props
         read as objects standing on a surface. Fog and a sky sphere are what the
         batch before this one had, and they are why its props read as scenery. */
      /* ⚠ A FIELD, NOT A VOID. The reference's ground is a saturated brand colour,
         so the empty half of a 9:16 frame still reads as designed. The first cut
         of this film put the same props on near-black and the bottom third read
         as an unlit screen — the props were right and the picture was empty. */
      #root { background: #120b12; }
      #bg { position: absolute; inset: 0; z-index: 0;
            background: radial-gradient(1150px 920px at 50% 16%, rgba(255,106,61,.34), transparent 62%),
                        radial-gradient(980px 820px at 50% 96%, rgba(255,74,31,.20), transparent 66%),
                        radial-gradient(760px 700px at 12% 56%, rgba(95,147,222,.10), transparent 70%),
                        linear-gradient(180deg, #1d1016 0%, #150c13 44%, #0c0810 100%); }
      /* The prop stands on something: one soft ellipse under the card. */
      #pad { position: absolute; left: 150px; width: 780px; top: 1300px; height: 150px; z-index: 1;
             border-radius: 50%; background: radial-gradient(closest-side, rgba(0,0,0,.55), transparent 72%);
             filter: blur(10px); }
      #grain { position: absolute; inset: 0; z-index: 1; opacity: .5;
               background: radial-gradient(132% 78% at 50% 38%, transparent 50%, rgba(8,4,10,.72) 100%); }

      /* ── the headline band ───────────────────────────────────────────────
         One box, six cards, one visible at a time. ⚠ visibility, not opacity
         alone: the layout pass reads each element's OWN opacity, so a hidden
         headline still reports as overlapping the one on screen. */
      #hl { left: 64px; right: 64px; top: 236px; height: 300px; z-index: 30; text-align: center; }
      .h { position: absolute; left: 0; right: 0; top: 0; opacity: 0; visibility: hidden; }
      .h em { display: block; font-style: normal; font-size: 50px; font-weight: 600;
              letter-spacing: .005em; color: rgba(244,241,236,.9); }
      .h b { display: block; margin-top: 10px; font-size: 92px; font-weight: 700;
             letter-spacing: -.028em; line-height: 1.02; color: #ff8a3d; white-space: nowrap; }
      .h.two b { font-size: 74px; white-space: normal; }
      .h.dark em { color: rgba(14,14,22,.72); }
      .h.dark b { color: #d83d12; }

      /* ── one card vocabulary ─────────────────────────────────────────────
         ⚠ THE PROPS STACK, THEY DO NOT REPLACE EACH OTHER. This is film 13's
         pattern (two-ways), not the Solar Agency reference's: the ranked panel
         arrives, shrinks, and STAYS at the top while the booster, the order and
         the guarantees build underneath it, so by the close the whole argument
         is on screen at once and somebody who joins late still sees the offer.
         It also buys the payoff: the panel that has shown Gold for twenty
         seconds is the thing that turns Platinum.
         ⚠ So every band below is fixed and they must not collide — a prop that
         grows past its band lands on the one under it, and the layout pass
         reads that as two text blocks in one box. */
      .card { border-radius: 26px; padding: 30px 34px;
              background: linear-gradient(180deg, #171722, #101019);
              border: 1px solid #2a2a3a; box-shadow: 0 34px 70px rgba(0,0,0,.55),
              inset 0 1px 0 rgba(255,255,255,.05); }
      .k { font-size: 27px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase;
           color: #8b8b99; }
      .bar { margin-top: 18px; height: 20px; border-radius: 999px; background: #1d1d28; overflow: hidden; }
      .bar i { display: block; height: 100%; width: 100%; transform-origin: left center;
               background: linear-gradient(90deg, #ffb046, #ff6a3d); }

      /* ⚠ The emblem pair is the payoff's 3D move: one box, two faces, one
         turned away. transform-style must sit on the SPAN that rotates. */
      #embFlip { position: relative; display: block; width: 86px; height: 94px; flex: none;
                 transform-style: preserve-3d; }
      #embFlip > .emb, #embFlip > .back { position: absolute; inset: 0; backface-visibility: hidden; }
      #embFlip > .back { transform: rotateY(180deg); }

      /* ── the emblem ──────────────────────────────────────────────────────── */
      .emb { display: block; width: 86px; height: 94px; flex: none; }
      .emb svg { width: 100%; height: 100%; display: block; }
      .emb.sm { width: 54px; height: 59px; }
      .emb.lg { width: 190px; height: 209px; }
      .emb.g { color: var(--gold); }
      .emb.p { color: var(--plat); }
      .emb.m { color: var(--master); }

      /* ── band 1 · the ranked panel, which stays ──────────────────────────── */
      #client { left: 90px; width: 900px; top: 612px; z-index: 22; opacity: 0;
                transform-origin: 50% 0%; }
      .ptop { display: flex; align-items: center; gap: 22px; }
      .pname { position: relative; font-size: 46px; font-weight: 700; letter-spacing: -.01em;
               white-space: nowrap; }
      .pname .n2, .plp .n2 { position: absolute; left: 0; top: 0; opacity: 0; color: var(--plat); }
      .plp b { position: relative; display: inline-block; }
      .plp .n2 { left: auto; right: 0; }
      .psub { margin-top: 2px; font-size: 28px; font-weight: 600; letter-spacing: .08em;
              text-transform: uppercase; color: #8b8b99; }
      .plp { margin-left: auto; text-align: right; }
      .plp b { font-size: 46px; font-weight: 700; color: var(--gold); font-variant-numeric: tabular-nums; }
      /* ⚠ DIRECT CHILD. "LP" is the small label; the figure now lives in spans
         inside the <b> so it can be swapped at the payoff, and a loose
         `.plp span` dropped that figure to 26px — under the 28px type floor. */
      .plp > span { display: block; font-size: 26px; font-weight: 700; letter-spacing: .14em;
                    color: #8b8b99; }
      .plp b span { font-size: inherit; font-weight: inherit; letter-spacing: normal; }
      .hist { display: flex; gap: 10px; margin-top: 18px; }
      .hist span { flex: 1; height: 46px; border-radius: 10px; display: flex; align-items: center;
                   justify-content: center; font-size: 28px; font-weight: 700; opacity: 0; }
      .hist .w { background: rgba(52,199,123,.16); color: #34c77b; }
      .hist .l { background: rgba(224,87,79,.16); color: #e0574f; }
      .foot { display: flex; align-items: center; justify-content: space-between;
              margin-top: 20px; padding-top: 18px; border-top: 1px solid #262632;
              font-size: 28px; font-weight: 600; color: #a8a5b2; }
      .foot b { color: #f4f1ec; }
      .stamp { position: absolute; right: 30px; bottom: -34px; padding: 10px 20px;
               border: 4px solid #e0574f; border-radius: 10px; color: #ff6a5f;
               font-size: 32px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
               transform: rotate(-9deg); opacity: 0; background: rgba(224,87,79,.12); }
      /* the payoff: the panel that has been Gold all film turns over */
      #pban { position: absolute; right: 30px; bottom: -34px; padding: 10px 22px; border-radius: 10px;
              background: linear-gradient(90deg, #ff6a3d, #ff4a1f); color: #0b0b12;
              font-size: 32px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
              opacity: 0; }

      /* ── band 2 · who plays it ───────────────────────────────────────────── */
      #master { left: 90px; width: 900px; top: 1002px; z-index: 21; opacity: 0; }
      .mname { font-size: 42px; font-weight: 700; }
      .mtier { margin-top: 2px; font-size: 28px; font-weight: 700; letter-spacing: .1em;
               text-transform: uppercase; color: var(--master); }
      .dot { width: 18px; height: 18px; border-radius: 50%; background: #34c77b; margin-left: auto;
             box-shadow: 0 0 0 9px rgba(52,199,123,.16); flex: none; }
      .wrap { display: flex; align-items: center; gap: 20px; }
      .wrap .bar { flex: 1; }
      .wrap b { font-size: 34px; font-weight: 700; color: #34c77b; flex: none; }
      #master .bar i { background: linear-gradient(90deg, #34c77b, #7fe0ad); }

      /* ── band 3 · the order, and the price that lands on it ──────────────── */
      #order { left: 90px; width: 900px; top: 1234px; z-index: 21; opacity: 0; }
      /* ⚠ Four things on ONE line in 832px of usable width: two rank nodes, the
         arrow and the price chip. The first cut ran the chip off the card and
         shipped "$36 · about 1 da" — measure before widening anything here. */
      .orow { display: flex; align-items: center; gap: 12px; }
      .node { display: flex; align-items: center; gap: 10px; padding: 8px 12px; border-radius: 16px;
              border: 2px solid transparent; }
      .node b { font-size: 30px; font-weight: 700; line-height: 1.1; }
      .node.g b { color: var(--gold); }
      .node.t b { color: var(--plat); }
      .node.t { border-color: rgba(79,176,170,.55); box-shadow: 0 0 0 4px rgba(79,176,170,.12); }
      .oarrow { color: #ff6a3d; font-size: 32px; flex: none; }
      #tag { margin-left: auto; position: relative; overflow: hidden; padding: 11px 20px;
             border-radius: 999px; background: linear-gradient(90deg, #ff6a3d, #ff4a1f);
             color: #0b0b12; font-size: 30px; font-weight: 700; white-space: nowrap; opacity: 0;
             flex: none; }
      /* ⚠ It is parked OFF to the left at rest, and every sweep returns it there.
         F.shine is a fromTo that ENDS at its destination, so the sweep left this
         90px block sitting 340px inside a 260px box for the rest of the film —
         which the layout pass reads as the price being clipped by its own chip. */
      #tagShine { position: absolute; top: -30%; left: 0; width: 90px; height: 160%;
                  transform: translateX(-140px);
                  background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.6), rgba(255,255,255,0)); }
      #cursor { position: absolute; left: 470px; bottom: -34px; width: 40px; height: 48px;
                opacity: 0; z-index: 4; }

      /* ── band 4 · what does not change ───────────────────────────────────── */
      #ticks { left: 90px; width: 900px; top: 1404px; z-index: 21; display: flex; gap: 14px; }
      /* ⚠ 290px a chip, of which the icon and padding take ~80: "Nothing moved"
         is the longest label any of the three films uses and it wrapped at the
         old padding. Measure before adding a word to a tick. */
      .tick { flex: 1; display: flex; align-items: center; gap: 10px; padding: 20px 14px;
              border-radius: 18px; background: linear-gradient(180deg, #171722, #101019);
              border: 1px solid #2a2a3a; font-size: 28px; font-weight: 600; opacity: 0;
              box-shadow: 0 20px 44px rgba(0,0,0,.4); }
      .tick i { width: 34px; height: 34px; border-radius: 50%; flex: none; font-style: normal;
                background: rgba(52,199,123,.16); color: #34c77b; font-size: 22px;
                display: flex; align-items: center; justify-content: center; }

      #ring { position: absolute; left: 540px; top: 740px; width: 420px; height: 420px;
              margin: -210px 0 0 -210px; border: 5px solid #ff6a3d; border-radius: 50%;
              z-index: 20; opacity: 0; }
      #hookEmb { left: 445px; top: 840px; width: 190px; z-index: 20; opacity: 0; }
      /* ── the impact layer ────────────────────────────────────────────────
         ⚠ The hit marker is parked where the stack is, because FX.hit does not
         position it — it only animates it. */
      #hitA { left: 450px; top: 700px; }
      #dmg1 { right: 44px; top: 96px; }
      #dmg2 { right: 44px; top: 96px; }
      #dmg3 { right: 44px; top: 96px; }
      #dmgUp { right: 30px; top: 70px; }

      /* ── the hook's answer to its own question ───────────────────────────
         Ten names, then how many more. Type, not logos — see HOT in make7.py. */
      #games { left: 70px; right: 70px; top: 760px; z-index: 23; }
      .grid { display: flex; flex-wrap: wrap; gap: 14px; justify-content: center; }
      .gchip { display: block; padding: 18px 24px; border-radius: 16px; opacity: 0;
               background: linear-gradient(180deg, #1b1b27, #12121c); border: 1px solid #2d2d3d;
               box-shadow: 0 18px 40px rgba(0,0,0,.45);
               font-size: 32px; font-weight: 700; letter-spacing: -.01em; color: #f4f1ec;
               white-space: nowrap; }
      #gmore { margin-top: 22px; text-align: center; font-size: 32px; font-weight: 600;
               letter-spacing: .04em; color: #ff8a3d; opacity: 0; }

      /* ── the hook ────────────────────────────────────────────────────────── */
      #title { left: 70px; right: 70px; top: 300px; z-index: 30; text-align: center; }
      #t1 { font-size: 52px; font-weight: 500; color: rgba(244,241,236,.86); }
      #t2 { font-size: 110px; font-weight: 700; letter-spacing: -.02em; line-height: 1.02;
            text-transform: uppercase;
            background: linear-gradient(180deg, #fff 10%, #ffb046 58%, #ff4a1f 100%);
            -webkit-background-clip: text; background-clip: text; color: transparent; }
      #t3 { font-size: 42px; font-weight: 500; letter-spacing: .04em; margin-top: 16px;
            color: rgba(244,241,236,.86); }
      #title .fx-m { padding: 24px 0 14px; margin: -24px 0 -14px; }

      /* ── the close: brand chrome, carried over, not redrawn ──────────────── */
      #endLogo { left: 0; right: 0; top: 690px; text-align: center; z-index: 50; opacity: 0; }
      #lockup { display: inline-flex; align-items: center; gap: 22px; }
      #shard { width: 46px; height: 102px; flex: none; background: linear-gradient(#ffb046, #ff3d0f);
               clip-path: polygon(0 0, 100% 18%, 62% 100%, 18% 62%); }
      #wordmark { font-size: 78px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase;
                  color: #f2efec; }
      #wordmark b { color: #ff5a1f; }
      #endSub { display: inline-flex; margin-top: 16px; font-size: 30px; font-weight: 600;
                letter-spacing: .15em; color: rgba(244,241,236,.82); }
      #cta { left: 120px; top: 1110px; width: 840px; height: 140px; z-index: 50; opacity: 0; }
      .btn { position: relative; width: 100%; height: 100%; border-radius: 70px;
             background: linear-gradient(90deg, #ff6a3d, #ff4a1f); overflow: hidden; color: #06060a;
             font-size: 46px; font-weight: 700; display: flex; align-items: center;
             justify-content: center; box-shadow: 0 20px 60px rgba(255,74,31,.46); }
      #ctaShine { position: absolute; top: -30%; left: 0; width: 150px; height: 160%;
                  background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55), rgba(255,255,255,0)); }
      #endNote { left: 0; right: 0; top: 1286px; text-align: center; z-index: 50; opacity: 0;
                 font-size: 30px; font-weight: 500; color: rgba(244,241,236,.8); }
      #chev { left: 490px; top: 1390px; width: 100px; height: 90px; z-index: 50; opacity: 0;
              color: #ff4a1f; }
"""

# ⚠ THE GROUND LIVES IN OVERLAYS, NOT IN #stage. The close fades #stage out, and
# with the field inside it the last six seconds went back to near-black — the one
# thing this batch's ground exists to prevent. Overlays sit outside #stage, so the
# brand field is still there under the lockup, which is where the reference puts
# its strongest colour.
OVERLAYS = """      <div id="bg" data-layout-ignore></div>
      <div id="grain" data-layout-ignore></div>
      <div id="pad" data-layout-ignore></div>
      <div class="fx-scan" id="scan" data-layout-ignore></div>
      <div class="fx-speed" id="speed" data-fx-speed="30" data-layout-ignore></div>
      <div class="fx-hit" id="hitA" data-fx-hit data-layout-ignore></div>
      <div id="flash" class="fx-flash"></div>
      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i><i data-layout-allow-overflow></i></div>"""

BODY = """        <div id="hl" class="abs">
__HEADS__
        </div>

        <div id="games" class="abs">
          <div class="grid">__GRID__</div>
        </div>

        <!-- band 1 · the ranked panel. It arrives big, shrinks, and stays. -->
        <div id="ring" data-layout-ignore></div>
        <div id="client" class="abs card">
          <div class="ptop">
            <!-- ⚠ Two emblems stacked, one turned away: the panel TURNS at the
                 payoff rather than cross-fading, and backface-visibility is
                 invisible to the layout pass. -->
            <span id="embFlip" data-layout-allow-overlap>__EMB_G__<span class="back">__EMB_P__</span></span>
            <!-- ⚠ Two names and two LP figures, one hidden: the panel has to SAY
                 Platinum at the payoff, not just wear its colour. A tween cannot
                 change text, and both states must be in the DOM. -->
            <div><div class="pname" id="pname" data-layout-allow-overlap><span class="n1">Gold IV</span><span class="n2">Platinum IV</span></div><div class="psub">Ranked solo</div></div>
            <div class="plp"><b id="plp" data-layout-allow-overlap><span class="n1">47</span><span class="n2">100</span></b><span>LP</span></div>
          </div>
          <div class="bar"><i id="lp"></i></div>
          <div class="hist">
            <span class="l">L</span><span class="w">W</span><span class="l">L</span><span class="l">L</span>
            <span class="w">W</span><span class="l">L</span><span class="w">W</span><span class="l">L</span>
          </div>
          <div class="foot"><span>400 games this season</span><b>49% win</b></div>
          <div class="fx-mosh" id="mosh" data-fx-mosh="7" data-layout-ignore></div>
          <div class="fx-dmg red" id="dmg1" data-layout-ignore>&minus;20 LP</div>
          <div class="fx-dmg red" id="dmg2" data-layout-ignore>&minus;18 LP</div>
          <div class="fx-dmg red" id="dmg3" data-layout-ignore>&minus;22 LP</div>
          <div class="fx-dmg green crit" id="dmgUp" data-layout-ignore>+100 LP</div>
          <div id="stamp" class="stamp">No change</div>
          <div id="pban">Rank up</div>
        </div>

        <!-- band 2 · who plays it -->
        <div id="master" class="abs card">
          <div class="ptop">
            __EMB_M_SM__
            <div><div class="mname">A Master player</div><div class="mtier">Verified &middot; on shift</div></div>
            <div class="dot"></div>
          </div>
        </div>

        <!-- band 3 · the order, and the price that lands on it -->
        <div id="order" class="abs card">
          <div class="orow">
            <div class="node g">__EMB_G_SM__<b>Gold IV</b></div>
            <div class="oarrow">&rarr;</div>
            <div class="node t" id="tgt">__EMB_P_SM__<b>Platinum IV</b></div>
            <div id="tag">__TAG__<div id="tagShine" data-layout-allow-overflow></div></div>
          </div>
          <svg id="cursor" viewBox="0 0 24 30" data-layout-ignore>
            <path d="M2 2l18 11-8 2-3 8z" fill="#fff" stroke="#06060a" stroke-width="1.6"
                  stroke-linejoin="round"/>
          </svg>
        </div>

        <!-- band 4 · what does not change -->
        <div id="ticks" class="abs">
__TICKS__
        </div>
        <div class="fx-burst" id="burst" data-fx-burst="26" data-layout-ignore></div>"""

# ⚠ The hook's WORDS are the part's now, not build_pages' default: that default
# still reads "LEAGUE · VALORANT / or any other ranked game?", which is films
# 9-83's line and no longer this batch's.
HOOK = """        <div id="title" class="abs">
          <div class="fx-m"><div id="t1">Do you play</div></div>
          <div class="fx-m"><div id="t2"><span class="fx-rgb" data-fx-rgb>VALORANT &middot; LEAGUE &middot; MARVEL</span></div></div>
          <div class="fx-m"><div id="t3">or any other ranked game listed below?</div></div>
        </div>"""

# ⚠ W() THROWS ON A WORD THE TAKE DOES NOT SAY. The old cues hung on "league",
# which this hook no longer contains, so the hook has to be re-cued whenever the
# line is re-written — which is also when the take is re-recorded.
HOOK_SCORE = """        tl.fromTo("#t1", { scale: 1.075 }, { scale: 1, duration: 0.8, ease: "power3.out", immediateRender: true }, 0);
        F.rise("#t2", W("valorant") - 0.16, 0.5);
        F.rise("#t3", W("other") - 0.08, 0.46);
        F.rgb("#t2 .fx-rgb", W("marvel") - 0.1, { amp: 26, d: 0.34 });
        /* ⚠ THE GRID IS HELD, NOT FLASHED. Ten names need about 0.3s each to be
           read, and the first cut had them fully assembled for 0.6s — the chips
           were still arriving when they left. They now start on the word after
           "Valorant" and stay until the first prop needs the band: about 4.1s on
           screen, 2.9s of it complete. Anything that shortens the hook or brings
           the ranked panel in earlier takes it straight back off this beat. */
        F.slam(".gchip", W("marvel") + 0.22, { from: 2.4, d: 0.24, stagger: 0.065 });
        F.shake("#stage", W("valorant") + 0.3, 7, 0.2, 77);
        F.out(["#games"], Ls[1] + 0.9, { d: 0.32, y: -40 });"""

# ⚠ Every prop is KILLED before the next arrives, and its headline HIDDEN before
# the next is shown: out ends at -0.24, hide at -0.22, show at -0.20. The
# reference never has two objects on screen, and the layout checker reads two
# visible cards in one band as an overlap whatever the art direction says.
# ── the kinetic vocabulary ───────────────────────────────────────────────────
# ⚠ EVERY BEAT IS AN IMPACT, AND NOTHING ON SCREEN IS EVER STILL. The audience is
# young gamers: in the games they play nothing arrives by fading in. A card lands
# with a hit marker, a frame of white and a camera shake; a lost game throws a
# damage number; the turn slams the letterbox shut over speed lines. The quiet
# half of the kit — rise, up, lit — is deliberately not used in this batch. The
# first cut of these three used only that half and read as a slideshow.
MOVE = """        /* ⚠ The frame pushes in for the whole film and the field drifts past it,
           so there is no frame in this ad where nothing is moving. Shake writes
           x/y/rotate on the same element and does not fight this scale. */
        tl.fromTo("#stage", { scale: 1 }, { scale: 1.04, duration: T, ease: "none",
          immediateRender: false }, 0);
        tl.fromTo("#bg", { scale: 1.02 }, { scale: 1.16, duration: T, ease: "none",
          immediateRender: false }, 0);
        tl.fromTo("#scan", { y: 0 }, { y: 260, duration: T, ease: "none",
          immediateRender: false }, 0);
"""


def H_IN(n, t):
    """A headline does not fade in: it lands, and the channels split off it."""
    return ('        tl.to("#h%d", { visibility: "visible", duration: 0.01, immediateRender: false }, %s - 0.26);\n'
            '        tl.fromTo("#h%d", { opacity: 0, y: 56, scale: 1.18 },\n'
            '          { opacity: 1, y: 0, scale: 1, duration: 0.28, ease: "power4.out",\n'
            '            immediateRender: false }, %s - 0.2);\n'
            '        F.rgb("#h%d .fx-rgb", %s - 0.18, { amp: 24, d: 0.3 });\n') % (n, t, n, t, n, t)


def H_OUT(n, t):
    return ('        F.skid("#h%d", %s - 0.4, { dir: -1, d: 0.22 });\n'
            '        tl.to("#h%d", { visibility: "hidden", duration: 0.01, immediateRender: false }, %s - 0.14);\n') % (n, t, n, t)


def CARD(sel, t, amp=14, seed=3):
    """In from the edge, hard, with the frame reacting to it."""
    # ⚠ It translates in at FULL opacity. F.kill fades 0 -> 1, and the contrast
    # pass samples mid-fade: white type at 40% over the field measured 2:1 against
    # a 3:1 floor, five failures on one frame. Movement, not opacity.
    return ('        tl.fromTo("%s", { opacity: 1, x: 640, skewX: -11 },\n'
            '          { opacity: 1, x: 0, skewX: 0, duration: 0.3, ease: "power4.out",\n'
            '            immediateRender: false }, %s);\n'
            '        F.flash("#flash", %s, { peak: 0.3, d: 0.16 });\n'
            '        F.hit("#hitA", %s + 0.02, { d: 0.3 });\n'
            '        F.shake("#stage", %s + 0.02, %d, 0.26, %d);\n'
            '        F.punch("%s", %s + 0.06, { to: 1.06, d: 0.3 });\n') % (sel, t, t, t, t, amp, seed, sel, t)


def DROP(t, frm, to, dmg, seed=7):
    """A lost game: the bar snaps back and the number flies off it."""
    return ('        F.fill("#lp", %s, %s, { from: %s, d: 0.15, ease: "power3.in" });\n'
            '        F.dmg("%s", %s, { rise: 46, d: 0.6 });\n'
            '        F.shake("#stage", %s, 11, 0.22, %d);\n'
            '        F.mosh("#mosh", %s, { d: 0.26, amp: 64 });\n'
            '        F.flash("#flash", %s, { peak: 0.16, d: 0.12 });\n') % (t, to, frm, dmg, t, t, seed, t, t)


def LPUP(t, frm, to, d=0.4):
    return '        F.fill("#lp", %s, %s, { from: %s, d: %s });\n' % (t, to, frm, d)


def TURN(t):
    """The moment the film changes its mind — the loudest thing in it."""
    return ('        F.bars("#bars", %s - 0.12, { hold: 0.16 });\n'
            '        F.speed("#speed", %s, { d: 0.55, peak: 0.75 });\n'
            '        F.shake("#stage", %s, 19, 0.34, 11);\n'
            '        F.flash("#flash", %s, { peak: 0.5, d: 0.2 });\n') % (t, t, t, t)


def PAYOFF(t):
    """The plate turns over, and the frame celebrates it."""
    return ('        tl.fromTo("#embFlip", { rotateY: 0 },\n'
            '          { rotateY: 180, duration: 0.5, ease: "power3.inOut",\n'
            '            immediateRender: false }, %s + 0.08);\n'
            '        tl.to(["#pname .n1", "#plp .n1"], { opacity: 0, duration: 0.16,\n'
            '          immediateRender: false }, %s + 0.3);\n'
            '        tl.to(["#pname .n2", "#plp .n2"], { opacity: 1, duration: 0.2,\n'
            '          immediateRender: false }, %s + 0.34);\n'
            '        F.fill("#lp", %s + 0.2, 1, { d: 0.45 });\n'
            '        F.dmg("#dmgUp", %s + 0.42, { rise: 54, d: 0.7 });\n'
            '        F.slam("#pban", %s + 0.5, { from: 2.6, rot: -8, d: 0.3 });\n'
            '        F.punch("#client", %s + 0.46, { to: 1.08, d: 0.34 });\n'
            '        F.ring("#ring", %s + 0.44, { d: 0.6 });\n'
            '        F.burst("#burst", %s + 0.46, { dist: 320, d: 0.8 });\n'
            '        F.speed("#speed", %s + 0.4, { d: 0.5, peak: 0.8 });\n'
            '        F.shake("#stage", %s + 0.42, 20, 0.34, 5);\n'
            '        F.flash("#flash", %s + 0.4, { peak: 0.6, d: 0.22 });\n') % ((t,) * 12)


SCORE_AIDA = MOVE + """
        /* ── L1 · the panel lands, and the climb will not hold ─────────── */
        F.skid("#title", Ls[1] - 0.46, { dir: -1, d: 0.3 });
""" + CARD("#client", "Ls[1] + 1.18", 15, 3) + H_IN(1, "Ls[1]") + """        F.pop(".hist span", Ls[1] + 1.46, { from: 0.3, back: 3.0, d: 0.24, stagger: 0.05 });
""" + LPUP("Ls[1] + 1.4", 0, 0.92) + DROP("Ls[1] + 1.84", 0.92, 0.18, "#dmg1", 7)    + LPUP("Ls[1] + 2.14", 0.18, 0.88, 0.34) + DROP("Ls[1] + 2.52", 0.88, 0.2, "#dmg2", 13) + """        F.slam("#stamp", W("started") - 0.1, { from: 3.4, rot: -26, d: 0.3 });
        F.shake("#stage", W("started") - 0.06, 14, 0.3, 4);
""" + H_OUT(1, "Ls[2]") + """
        /* ── L2 · it drops into the stack and the booster hits ─────────── */
        tl.to("#client", { scale: 1, y: 0, duration: 0.4, ease: "power4.inOut",
          immediateRender: false }, Ls[2] - 0.3);
        tl.to("#stamp", { opacity: 0, duration: 0.22, immediateRender: false }, Ls[2] - 0.3);
""" + H_IN(2, "Ls[2]") + CARD("#master", "Ls[2] + 0.26", 12, 21) + """        F.pulse(".dot", Ls[2] + 0.7, { reps: 4, d: 0.42, hi: 1, lo: 0.25 });
""" + H_OUT(2, "Ls[3]") + """
        /* ── L3 · the order hits ───────────────────────────────────────── */
""" + H_IN(3, "Ls[3]") + CARD("#order", "Ls[3] + 0.18", 12, 31) + """        tl.fromTo("#cursor", { opacity: 0, x: 90, y: 70 },
          { opacity: 1, x: 0, y: 0, duration: 0.34, ease: "power4.out",
            immediateRender: false }, Ls[3] + 0.7);
        tl.to("#cursor", { scale: 0.8, duration: 0.07, yoyo: true, repeat: 1,
          immediateRender: false }, Ls[3] + 1.12);
        F.slam("#tgt", Ls[3] + 1.16, { from: 1.5, d: 0.26 });
        F.hit("#hitA", Ls[3] + 1.16, { d: 0.26 });
        F.shake("#stage", Ls[3] + 1.16, 10, 0.2, 33);
        tl.to("#cursor", { opacity: 0, duration: 0.2, immediateRender: false }, Ls[3] + 1.6);
""" + H_OUT(3, "Ls[4]") + """
        /* ── L4 · three that do not move ───────────────────────────────── */
""" + H_IN(4, "Ls[4]") + """        F.slam(".tick", Ls[4] + 0.2, { from: 2.2, d: 0.26, stagger: 0.74 });
        F.shake("#stage", Ls[4] + 0.22, 7, 0.16, 41);
""" + H_OUT(4, "Ls[5]") + """
        /* ── L5 · the price hits the order ─────────────────────────────── */
""" + H_IN(5, "Ls[5]") + """        F.slam("#tag", Ls[5] + 0.4, { from: 2.8, rot: -6, d: 0.3 });
        F.hit("#hitA", Ls[5] + 0.4, { d: 0.28 });
        F.shake("#stage", Ls[5] + 0.42, 12, 0.22, 51);
        F.punch("#order", Ls[5] + 0.44, { to: 1.06, d: 0.32 });
        F.shine("#tagShine", Ls[5] + 0.8, { from: -140, to: 340, d: 0.6 });
        tl.to("#tagShine", { x: -140, duration: 0.01, immediateRender: false }, Ls[5] + 1.42);
""" + H_OUT(5, "Ls[6]") + """
        /* ── L6 · the plate turns ──────────────────────────────────────── */
""" + TURN("Ls[6] - 0.02") + H_IN(6, "Ls[6]") + PAYOFF("Ls[6]") 

SCORE_PAS = MOVE + """
        /* ── L1 · stuck, said plainly ──────────────────────────────────── */
        F.skid("#title", Ls[1] - 0.46, { dir: -1, d: 0.3 });
""" + CARD("#client", "Ls[1] + 1.04", 15, 3) + H_IN(1, "Ls[1]")    + LPUP("Ls[1] + 1.26", 0, 0.9) + DROP("Ls[1] + 1.72", 0.9, 0.2, "#dmg1", 7) + H_OUT(1, "Ls[2]") + """
        /* ── L2 · four a night, and it comes straight back down ────────── */
""" + H_IN(2, "Ls[2]") + """        F.pop(".hist span", Ls[2] + 0.16, { from: 0.3, back: 3.0, d: 0.24, stagger: 0.07 });
""" + LPUP("Ls[2] + 0.36", 0.2, 0.88, 0.38) + DROP("Ls[2] + 0.9", 0.88, 0.18, "#dmg2", 13) + H_OUT(2, "Ls[3]") + """
        /* ── L3 · the third one, and the stamp ─────────────────────────── */
""" + H_IN(3, "Ls[3]") + LPUP("Ls[3] + 0.26", 0.18, 0.86, 0.36) + DROP("Ls[3] + 0.78", 0.86, 0.18, "#dmg3", 17) + """        F.slam("#stamp", W("exactly") - 0.1, { from: 3.4, rot: -26, d: 0.3 });
        F.shake("#stage", W("exactly") - 0.06, 16, 0.32, 4);
""" + H_OUT(3, "Ls[4]") + """
        /* ── L4 · the turn ─────────────────────────────────────────────── */
""" + TURN("Ls[4] - 0.26") + """        tl.to("#client", { scale: 1, y: 0, duration: 0.4, ease: "power4.inOut",
          immediateRender: false }, Ls[4] - 0.3);
        tl.to("#stamp", { opacity: 0, duration: 0.22, immediateRender: false }, Ls[4] - 0.3);
""" + H_IN(4, "Ls[4]") + CARD("#master", "Ls[4] + 0.26", 12, 21) + """        F.pulse(".dot", Ls[4] + 0.7, { reps: 4, d: 0.42, hi: 1, lo: 0.25 });
""" + CARD("#order", "Ls[4] + 1.6", 12, 31) + """        F.slam("#tag", W("days") - 0.1, { from: 2.8, rot: -6, d: 0.3 });
        F.hit("#hitA", W("days") - 0.1, { d: 0.28 });
        F.shake("#stage", W("days") - 0.08, 12, 0.22, 51);
        F.shine("#tagShine", W("days") + 0.34, { from: -140, to: 340, d: 0.6 });
        tl.to("#tagShine", { x: -140, duration: 0.01, immediateRender: false }, W("days") + 0.96);
""" + H_OUT(4, "Ls[5]") + """
        /* ── L5 · what the order is bound by ───────────────────────────── */
""" + H_IN(5, "Ls[5]") + """        F.slam(".tick", Ls[5] + 0.24, { from: 2.2, d: 0.26, stagger: 0.9 });
        F.shake("#stage", Ls[5] + 0.26, 7, 0.16, 41);
""" + H_OUT(5, "Ls[6]") + """
        /* ── L6 · the plate turns ──────────────────────────────────────── */
""" + TURN("Ls[6] - 0.02") + H_IN(6, "Ls[6]") + PAYOFF("Ls[6]") 

SCORE_BAB = MOVE + """
        /* ── L1 · tonight ──────────────────────────────────────────────── */
        F.skid("#title", Ls[1] - 0.46, { dir: -1, d: 0.3 });
""" + CARD("#client", "Ls[1] + 1.18", 15, 3) + H_IN(1, "Ls[1]") + """        F.pop(".hist span", Ls[1] + 1.46, { from: 0.3, back: 3.0, d: 0.24, stagger: 0.05 });
""" + LPUP("Ls[1] + 1.4", 0, 0.92) + DROP("Ls[1] + 1.84", 0.92, 0.18, "#dmg1", 7)    + LPUP("Ls[1] + 2.14", 0.18, 0.88, 0.34) + DROP("Ls[1] + 2.52", 0.88, 0.2, "#dmg2", 13) + H_OUT(1, "Ls[2]") + """
        /* ── L2 · every week of it ─────────────────────────────────────── */
""" + H_IN(2, "Ls[2]") + """        F.slam("#stamp", W("looked") - 0.1, { from: 3.4, rot: -26, d: 0.3 });
        F.shake("#stage", W("looked") - 0.06, 16, 0.32, 4);
""" + DROP("W(\"looked\") + 0.4", 0.2, 0.16, "#dmg3", 17) + H_OUT(2, "Ls[3]") + """
        /* ── L3 · THE AFTER, stated before the how ─────────────────────── */
        tl.to("#stamp", { opacity: 0, duration: 0.22, immediateRender: false }, Ls[3] - 0.34);
""" + TURN("Ls[3] - 0.04") + H_IN(3, "Ls[3]") + PAYOFF("Ls[3]") + """        tl.to("#client", { scale: 1, y: 0, duration: 0.42, ease: "power4.inOut",
          immediateRender: false }, Ls[4] - 0.38);
""" + H_OUT(3, "Ls[4]") + """
        /* ── L4 · and nothing about the account moved ──────────────────── */
""" + H_IN(4, "Ls[4]") + """        F.slam(".tick", Ls[4] + 0.24, { from: 2.2, d: 0.26, stagger: 0.76 });
        F.shake("#stage", Ls[4] + 0.26, 7, 0.16, 41);
""" + H_OUT(4, "Ls[5]") + """
        /* ── L5 · the bridge ───────────────────────────────────────────── */
""" + H_IN(5, "Ls[5]") + CARD("#master", "Ls[5] + 0.26", 12, 21) + """        F.pulse(".dot", Ls[5] + 0.7, { reps: 4, d: 0.42, hi: 1, lo: 0.25 });
""" + CARD("#order", "Ls[5] + 1.5", 12, 31) + """        tl.fromTo("#cursor", { opacity: 0, x: 90, y: 70 },
          { opacity: 1, x: 0, y: 0, duration: 0.34, ease: "power4.out",
            immediateRender: false }, Ls[5] + 2.1);
        tl.to("#cursor", { scale: 0.8, duration: 0.07, yoyo: true, repeat: 1,
          immediateRender: false }, Ls[5] + 2.56);
        F.slam("#tgt", Ls[5] + 2.6, { from: 1.5, d: 0.26 });
        F.hit("#hitA", Ls[5] + 2.6, { d: 0.26 });
        F.shake("#stage", Ls[5] + 2.6, 10, 0.2, 33);
        tl.to("#cursor", { opacity: 0, duration: 0.2, immediateRender: false }, Ls[5] + 3.0);
        F.slam("#tag", Ls[5] + 3.1, { from: 2.8, rot: -6, d: 0.3 });
        F.shake("#stage", Ls[5] + 3.12, 12, 0.22, 51);
""" + H_OUT(5, "Ls[6]") + """
        /* ── L6 · days, not a season ───────────────────────────────────── */
""" + H_IN(6, "Ls[6]") + """        F.punch("#order", Ls[6] + 0.16, { to: 1.07, d: 0.32 });
        F.shine("#tagShine", Ls[6] + 0.3, { from: -140, to: 340, d: 0.6 });
        tl.to("#tagShine", { x: -140, duration: 0.01, immediateRender: false }, Ls[6] + 0.92);
        F.speed("#speed", Ls[6] + 0.2, { d: 0.5, peak: 0.7 });
        F.ring("#ring", Ls[6] + 0.24, { d: 0.55 });
        F.shake("#stage", Ls[6] + 0.2, 13, 0.26, 61);
""" 


SCORES = {"AIDA": SCORE_AIDA, "PAS": SCORE_PAS, "BAB": SCORE_BAB}


# ⚠ ONE SET OF PROPS, THREE BUILD ORDERS. These films are a test of the script
# structure, so the stack is identical in all three and what differs is WHEN each
# band arrives — which is the structure, made visible:
#   AIDA  panel · booster · order · guarantees · the price lands · the panel turns
#   PAS   the panel is stuck THREE times, once per problem line, and nothing else
#         is allowed on screen until the turn
#   BAB   the panel turns PLATINUM on line 3 — the after, stated before the how —
#         and the booster and the order arrive afterwards, as the bridge
SPECS = {
    "frame-aida": dict(n=84, title="AIDA", score="AIDA",
        heads=[("Four hundred games this season", "Same rank.", ""),
               ("And somebody out there", "does this for a living", ""),
               ("So he plays it instead", "A Master player", ""),
               ("On your account", "Nothing else changes", "two"),
               ("Quoted on the page", "Before you pay", "two"),
               ("You open the client on", "the rank you picked", "")],
        ticks=["Your region", "Your hours", "Your login"], tag="Price before you pay"),
    "frame-pas": dict(n=85, title="PAS", score="PAS",
        heads=[("You are stuck where you were", "last season", ""),
               ("Four games a night", "and it comes back down", "two"),
               ("Another season of this", "ends exactly here", ""),
               ("Or a Master takes it", "and closes it in days", "two"),
               ("Your region, your hours", "refundable until claimed", "two"),
               ("Stop paying for it", "in evenings", "")],
        ticks=["Your region", "Your hours", "Refundable"], tag="Done in days"),
    "frame-bab": dict(n=86, title="BAB", score="BAB",
        heads=[("Four games tonight", "same rank tomorrow", ""),
               ("Every week this season", "has looked like that", "two"),
               ("Now the client opens on", "the rank you wanted", ""),
               ("Same account, same name", "nothing moved", ""),
               ("The bridge is one order", "and a Master plays it", "two"),
               ("A few days", "not another season", "")],
        ticks=["Same account", "Same name", "Nothing moved"], tag="Days, not a season"),
}


def heads(sp):
    # ⚠ The accent line is wrapped for FX.rgb: fx.js's build() turns
    # [data-fx-rgb] into the text plus two channel ghosts, and the helper needs
    # them to exist in the DOM before the timeline is built.
    return "\n".join('          <div class="h %s" id="h%d"><em>%s</em>'
                      '<b><span class="fx-rgb" data-fx-rgb>%s</span></b></div>'
                      % (c, n, em, b) for n, (em, b, c) in enumerate(sp["heads"], 1))


def ticks(sp):
    return "\n".join('          <div class="tick"><i>&check;</i>%s</div>' % t for t in sp["ticks"])


def fill(t, sp):
    """Every figure and every emblem substituted once, in one place."""
    return (t.replace("__EMB_G_SM__", emb("g", "sm")).replace("__EMB_P_SM__", emb("p", "sm"))
             .replace("__EMB_M_SM__", emb("m", "sm")).replace("__EMB_G_LG__", emb("g", "lg"))
             .replace("__EMB_G__", emb("g")).replace("__EMB_P__", emb("p"))
             .replace("__TAG__", sp["tag"])
             .replace("__GRID__", GRID)
             .replace("__HEADS__", heads(sp)).replace("__TICKS__", ticks(sp)))


def write(name, sp):
    q = '"' * 3
    out = [
        "# -*- coding: utf-8 -*-",
        '%s%d · "%s" — the prop film, written by _batch7/make7.py.' % (q, sp["n"], sp["title"]),
        "",
        PLACE,
        "",
        "⚠ Do not hand-edit: re-run _batch7/make7.py.%s" % q,
        "",
        "PLACE = %s%s%s" % (q, PLACE, q),
        'SUB = "PICK YOUR RANK"',
        'NOTE = "Money back until a booster takes it"',
        'FONTS = ["700 100px Inter", "600 46px Inter", "700 168px Inter"]',
        "",
        "STYLE = %s%s%s" % (q, STYLE, q),
        "",
        "OVERLAYS = %s%s%s" % (q, OVERLAYS, q),
        "",
        "BODY = %s%s%s" % (q, fill(BODY, sp), q),
        "",
        "HOOK = %s%s%s" % (q, HOOK, q),
        "",
        "HOOK_SCORE = %s%s%s" % (q, HOOK_SCORE, q),
        "",
        "SCORE = %s%s%s" % (q, fill(SCORES[sp["score"]], sp), q),
        "",
    ]
    p = os.path.join(PARTS, name.replace("-", "_") + ".py")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return p


if __name__ == "__main__":
    for nm in (sys.argv[1:] or list(SPECS)):
        print("wrote", write(nm, SPECS[nm]))
