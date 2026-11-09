# -*- coding: utf-8 -*-
"""18 · "Two runs" — speedrun splits."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a speedrun splits board. Two runs at the same rank, side by side: yours
         in hours, ours in a day. The film moves: your column fills row by row in red -> ours lands
         in one green split -> the terms -> the two ways out -> the screen share."""
SUB = "PICK YOUR RANK"
NOTE = "Your evenings back, and the rank with them"

STYLE = TH.neon("#00ffc8", "#ff00a8", ground="tunnel") + """
      #board { left: 70px; top: 448px; width: 940px; z-index: 11;
               display: flex; gap: 24px; align-items: stretch; }
      .col { flex: 1; opacity: 0; background: var(--panel); border: 2px solid var(--hair);
             border-radius: 34px; padding: 28px 26px 32px; }
      .col .hd { font-size: 30px; font-weight: 700; letter-spacing: .13em; text-transform: uppercase;
                 color: var(--dim); padding-bottom: 20px; border-bottom: 2px solid var(--hair); }
      .col .row { display: flex; align-items: baseline; justify-content: space-between;
                  gap: 14px; margin-top: 24px; opacity: 0; }
      .col .row .k { font-size: 30px; font-weight: 600; color: var(--muted); }
      .col .row .v { font-size: 56px; font-weight: 700; font-variant-numeric: tabular-nums; }
      #colYou { border-color: rgba(224,87,79,.4); }
      #colYou .hd { color: #ffd9d3; }
      #colYou .v { color: var(--ink); }
      #colYou #rDiv .v { color: var(--red); }
      #colUs { border-color: rgba(52,199,123,.5); background: rgba(10,26,20,.72); }
      #colUs .hd { color: #c8f6dd; }
      #colUs .big { margin-top: 42px; text-align: center; opacity: 0; }
      #colUs .big b { display: block; font-size: 150px; font-weight: 700; line-height: .86;
                      letter-spacing: -.05em; color: var(--green); }
      #colUs .big span { display: block; margin-top: 10px; font-size: 34px; font-weight: 700;
                         letter-spacing: .14em; text-transform: uppercase; color: #c8f6dd; }
      /* Above the board, not on it: at the board's own top it covered "Our run". */
      #pb { left: 560px; top: 378px; width: 450px; z-index: 13; opacity: 0; text-align: center; }
      #pbChip { display: inline-flex; font-size: 30px; font-weight: 700; letter-spacing: .14em;
                color: #06060a; background: linear-gradient(90deg, #7ff0b4, #34c77b);
                border-radius: 999px; padding: 11px 28px; }
      #pbRing { left: 660px; top: 700px; width: 240px; height: 240px; }

      #ticks { left: 110px; top: 1120px; width: 860px; z-index: 12; }
      .tick { display: flex; align-items: center; gap: 18px; font-size: 36px; font-weight: 600;
              color: var(--muted); margin-top: 20px; opacity: 0; }
      .tick b { width: 42px; height: 42px; border-radius: 50%; flex: none; display: flex;
                align-items: center; justify-content: center; font-size: 25px; font-weight: 700;
                color: #06060a; background: var(--green); }
      #ways { top: 640px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("ring")["css"] + B.WAYS_STYLE + B.PHONE_STYLE

HOOK = TH.hook("ring")["markup"]
HOOK_SCORE = TH.hook("ring")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="board" class="abs">
          <div id="colYou" class="col">
            <div class="hd">Your run</div>
            <div class="row" id="rHrs"><span class="k">Hours</span><span class="v fx-odo" data-fx-odo="300" data-fx-wraps="2"></span></div>
            <div class="row" id="rGms"><span class="k">Games</span><span class="v fx-odo" data-fx-odo="400" data-fx-wraps="2"></span></div>
            <div class="row" id="rDiv"><span class="k">Divisions</span><span class="v">0</span></div>
          </div>
          <div id="colUs" class="col">
            <div class="hd">Our run</div>
            <div class="big" id="usBig"><b>1</b><span>day</span></div>
          </div>
        </div>
        <div id="pb" class="abs"><span id="pbChip">NEW BEST</span></div>
        <div id="pbRing" class="fx-ring green abs" data-layout-ignore></div>

        <div id="ticks" class="abs">
          <div class="tick" id="k1"><b>&#10003;</b>Your own account</div>
          <div class="tick" id="k2"><b>&#10003;</b>A verified booster</div>
          <div class="tick" id="k3"><b>&#10003;</b>A VPN in your region</div>
        </div>

""" + B.ways_body(duo="beside them, your hands", solo="close the laptop, sleep") + "\n\n" + \
    B.phone_body(line="Game 2 &middot; 26 min &middot; +21 LP",
                 label="Either way, <i>live on your phone</i>")

SCORE = """        /* ── two runs at the same rank ───────────────────────────────────── */
        F.up("#board .col", W("two") - 0.12, { d: 0.5, y: 46, stagger: 0.12 });

        /* ── yours ────────────────────────────────────────────────────────── */
        F.side("#rHrs", W("three") - 0.14, { dir: -1, dist: 50, d: 0.4 });
        F.odo("#rHrs .fx-odo", W("three") - 0.06, { d: 0.8, stagger: 0.07 });
        F.side("#rGms", W("four") - 0.14, { dir: -1, dist: 50, d: 0.4 });
        F.odo("#rGms .fx-odo", W("four") - 0.06, { d: 0.8, stagger: 0.07 });
        F.side("#rDiv", W("zero") - 0.14, { dir: -1, dist: 50, d: 0.4 });
        F.slam("#rDiv .v", W("divisions") - 0.12, { from: 2.2, d: 0.36 });
        F.shake("#stage", W("divisions") - 0.1, 14, 0.38, 2);

        /* ── ours: one split, and it is a personal best ───────────────────── */
        F.flash("#flash", W("ours") - 0.12, { peak: 0.5, d: 0.26 });
        tl.fromTo("#usBig", { opacity: 0, scale: 0.5, y: 40 },
          { opacity: 1, scale: 1, y: 0, duration: 0.5, ease: "back.out(2)", immediateRender: false },
          W("ours") - 0.08);
        F.ring("#pbRing", W("day") - 0.08, { to: 3, d: 0.7 });
        F.pop("#pb", W("day") - 0.06, { from: 0.5, back: 2.6, d: 0.4 });
        F.punch("#colUs", W("day") - 0.06, { to: 1.05, d: 0.42 });

        /* ── the terms ────────────────────────────────────────────────────── */
        F.side("#k1", W("account") - 0.14, { dir: -1, dist: 60, d: 0.4 });
        F.side("#k2", W("verified") - 0.14, { dir: -1, dist: 60, d: 0.4 });
        F.side("#k3", W("vpn") - 0.14, { dir: -1, dist: 60, d: 0.4 });

        /* ── the two ways out ─────────────────────────────────────────────── */
        tl.to(["#board", "#pb", "#ticks"], { opacity: 0, y: -170, duration: 0.46,
          ease: "power2.in", immediateRender: false }, W("duo") - 0.42);
        F.pop("#ways .way", W("duo") - 0.1, { from: 0.72, back: 2.4, stagger: 0.5, d: 0.46 });
        F.punch("#wSolo", W("laptop") - 0.08, { to: 1.05, d: 0.4 });

        /* ── the screen share ─────────────────────────────────────────────── */
        tl.to("#ways", { opacity: 0, y: -180, duration: 0.46, ease: "power2.in",
          immediateRender: false }, W("either") - 0.3);
""" + B.phone_score('W("either") - 0.06', 'W("live") - 0.1', 'W("either") + 0.2')
