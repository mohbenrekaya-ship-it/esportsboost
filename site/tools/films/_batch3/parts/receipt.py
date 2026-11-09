# -*- coding: utf-8 -*-
"""29 · "The bill for last season" — the receipt."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a till receipt, printing. The film moves: the paper feeds out and the line
         items print — hours, games, nights -> the total is nothing -> a cut, and a second receipt
         prints with one line on it -> the terms -> the screen share. The paper is the only light
         thing in the batch, which is what makes the cut to it read."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"

STYLE = TH.neon("#00ff9d", "#c9ffe8", ground="columns") + """
      /* The paper. It is light on a dark frame on purpose — the one inverted surface
         in the batch, so the receipt reads as an object rather than a panel. */
      #slip { left: 240px; top: 452px; width: 600px; z-index: 12;
              background: #ece7df; color: #15141a; border-radius: 10px;
              padding: 38px 40px 44px; box-shadow: 0 26px 60px rgba(0,0,0,.6);
              clip-path: inset(0 0 100% 0); }
      #slipHd { text-align: center; font-size: 34px; font-weight: 700; letter-spacing: .2em;
                text-transform: uppercase; color: #4a4650; }
      #slipSub { margin-top: 8px; text-align: center; font-size: 27px; font-weight: 600; color: #6c6775; }
      #slipRule { margin: 26px 0; height: 0; border-top: 3px dashed #bdb7ae; }
      .li { display: flex; align-items: baseline; justify-content: space-between; gap: 16px;
            margin-bottom: 20px; opacity: 0; font-size: 36px; font-weight: 600; }
      .li .q { color: #3a3741; }
      .li .v { font-size: 44px; font-weight: 700; font-variant-numeric: tabular-nums; display: flex; }
      #tot { display: flex; align-items: baseline; justify-content: space-between; opacity: 0;
             border-top: 3px solid #15141a; padding-top: 22px; margin-top: 8px; }
      #tot .q { font-size: 38px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; }
      #tot .v { font-size: 56px; font-weight: 700; color: #b0372f; }
      #tot .v .ln { height: 6px; background: #b0372f; }
      #slipFoot { margin-top: 22px; text-align: center; font-size: 29px; font-weight: 700;
                  color: #b0372f; opacity: 0; }

      /* The second receipt: one line on it. */
      #slip2 { left: 240px; top: 560px; width: 600px; z-index: 13;
               background: #ece7df; color: #15141a; border-radius: 10px;
               padding: 38px 40px 44px; box-shadow: 0 26px 60px rgba(0,0,0,.6);
               clip-path: inset(0 0 100% 0); }
      #slip2 .one { display: flex; align-items: baseline; justify-content: space-between;
                    font-size: 38px; font-weight: 700; }
      #slip2 .one .v { color: #1f7a4c; }
      #slip2 .got { margin-top: 22px; text-align: center; font-size: 32px; font-weight: 700;
                    color: #1f7a4c; opacity: 0; }

      #terms { left: 70px; top: 1216px; width: 940px; text-align: center; z-index: 12; opacity: 0;
               font-size: 34px; font-weight: 600; color: var(--muted); }
      #terms i { font-style: normal; color: var(--ember); padding: 0 .4em; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("stack")["css"] + B.PHONE_STYLE

HOOK = TH.hook("stack")["markup"]
HOOK_SCORE = TH.hook("stack")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="22" data-layout-ignore></div>

        <div id="slip" class="abs">
          <div id="slipHd">Last season</div>
          <div id="slipSub">one account &middot; ranked solo</div>
          <div id="slipRule" data-layout-ignore></div>
          <div class="li" id="li1"><span class="q">Hours</span><span class="v fx-odo" data-fx-odo="300" data-fx-wraps="2"></span></div>
          <div class="li" id="li2"><span class="q">Games</span><span class="v fx-odo" data-fx-odo="400" data-fx-wraps="2"></span></div>
          <div class="li" id="li3"><span class="q">Nights</span><span class="v fx-odo" data-fx-odo="28" data-fx-wraps="2"></span></div>
          <div id="tot"><span class="q">Total</span><span class="v fx-strike">Nothing<span class="ln" data-layout-ignore></span></span></div>
          <div id="slipFoot">Same rank you started on</div>
        </div>

        <div id="slip2" class="abs">
          <div id="slipHd">This season</div>
          <div id="slipRule" data-layout-ignore></div>
          <div class="one"><span>One climb, paid once</span><span class="v">&#10003;</span></div>
          <div class="got">The rank arrives</div>
        </div>

        <div id="terms" class="abs">Money back until a booster takes it<i>&middot;</i>Your name never shows</div>

""" + B.phone_body(line="Game 5 &middot; 27 min &middot; +22 LP",
                   label="Live, <i>on your phone</i>")

SCORE = """        /* The paper FEEDS OUT of the top — a clip-path inset, which is a tween and so
           lands correctly on a seek. */
        F.wipe("#slip", W("bill") - 0.2, { dir: "d", d: 0.8, ease: "power2.out" });

        /* ── the line items print ────────────────────────────────────────── */
        F.side("#li1", W("three") - 0.14, { dir: -1, dist: 40, d: 0.32 });
        F.odo("#li1 .fx-odo", W("three") - 0.04, { d: 0.7, stagger: 0.06 });
        F.side("#li2", W("four") - 0.14, { dir: -1, dist: 40, d: 0.32 });
        F.odo("#li2 .fx-odo", W("four") - 0.04, { d: 0.7, stagger: 0.06 });
        F.side("#li3", W("twentyeight") - 0.14, { dir: -1, dist: 40, d: 0.32 });
        F.odo("#li3 .fx-odo", W("twentyeight") - 0.04, { d: 0.7, stagger: 0.06 });

        /* ── and the total ───────────────────────────────────────────────── */
        F.up("#tot", W("total") - 0.16, { d: 0.42, y: 24 });
        F.strike("#tot .ln", W("nothing") - 0.04, { d: 0.36 });
        F.shake("#stage", W("nothing") - 0.04, 16, 0.42, 2);
        tl.fromTo("#slipFoot", { opacity: 0 }, { opacity: 1, duration: 0.4,
          immediateRender: false }, W("same") - 0.1);

        /* ── the cut: you pay once and the rank arrives ──────────────────── */
        tl.to("#slip", { opacity: 0, y: -60, duration: 0.16, ease: "none",
          immediateRender: false }, W("pay") - 0.3);
        F.flash("#flash", W("pay") - 0.16, { peak: 0.9, d: 0.26 });
        F.bars("#bars", W("pay") - 0.2, { hold: 0.22 });
        F.speed("#speed", W("pay") - 0.08, { d: 0.6, peak: 0.7 });
        F.punch("#stage", W("pay") - 0.08, { to: 1.08, d: 0.5 });
        F.wipe("#slip2", W("pay") + 0.04, { dir: "d", d: 0.6, ease: "power2.out" });
        tl.fromTo("#slip2 .got", { opacity: 0 }, { opacity: 1, duration: 0.4,
          immediateRender: false }, W("arrives") - 0.12);
        F.punch("#slip2", W("arrives") - 0.08, { to: 1.04, d: 0.4 });

        /* ── the terms ───────────────────────────────────────────────────── */
        F.up("#terms", W("money") - 0.14, { d: 0.44, y: 26 });
        F.punch("#terms", W("name") - 0.08, { to: 1.04, d: 0.36 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to(["#slip2", "#terms"], { opacity: 0, y: -180, duration: 0.46, ease: "power2.in",
          immediateRender: false }, W("watch") - 0.34);
""" + B.phone_score('W("watch") - 0.1', 'W("live") - 0.1', 'W("watch") + 0.04')
