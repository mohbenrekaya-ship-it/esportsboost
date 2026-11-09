# -*- coding: utf-8 -*-
"""17 · "Eighty LP" — one bar, all film."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: one LP bar, the width of the frame. The film moves: it fills to eighty
         -> win two, lose two, win one, lose three, each one driving the bar and throwing a number
         -> it fills again and somebody empties it -> a cut -> it only goes one way, past the top,
         and PROMOTED -> the screen share. The bar never leaves: everything happens TO it."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"

STYLE = TH.neon("#ffb020", "#ff3d6e", ground="columns") + """
      #lpHead { left: 70px; top: 470px; width: 940px; z-index: 11; opacity: 0;
                display: flex; align-items: baseline; justify-content: space-between; }
      #lpRank { font-size: 46px; font-weight: 700; color: var(--gold); }
      #lpTag { font-size: 30px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
               color: var(--dim); }
      #lpFig { left: 70px; top: 548px; width: 940px; text-align: center; z-index: 11; opacity: 0;
               font-size: 188px; font-weight: 700; line-height: .9; letter-spacing: -.055em;
               color: var(--ink); }
      #lpFig .fx-odo { justify-content: center; }
      #lpUnit { margin-top: -6px; font-size: 40px; font-weight: 700; letter-spacing: .2em;
                color: var(--muted); }

      /* The bar. 78px tall because it is the subject of the film, not a detail of it. */
      #bar { left: 70px; top: 840px; width: 940px; height: 78px; z-index: 11; opacity: 0; }
      #bar.fx-bar { border-width: 3px; }
      #bar .tick { top: 0; bottom: 0; }
      #barFill.fill { background: linear-gradient(90deg, #e0ac3e, #ff8a3d); }
      /* After the cut the same bar is ours, so it takes the ember. */
      #barGood { position: absolute; left: 0; top: 0; bottom: 0; width: 100%; transform: scaleX(0);
                 transform-origin: 0 50%; background: linear-gradient(90deg, #ff6a3d, #ff4a1f); }

      /* Every win and loss throws a number. They are spread across the width so eight of
         them in four seconds read as a sequence rather than as one flashing spot. */
      .hit { position: absolute; z-index: 13; }
      #h1 { left: 150px; top: 760px; } #h2 { left: 270px; top: 724px; }
      #h3 { left: 400px; top: 762px; } #h4 { left: 520px; top: 726px; }
      #h5 { left: 648px; top: 760px; } #h6 { left: 762px; top: 722px; }
      #h7 { left: 850px; top: 764px; } #h8 { left: 330px; top: 700px; }

      #season { left: 70px; top: 962px; width: 940px; z-index: 11; opacity: 0;
                display: flex; gap: 9px; justify-content: center; }
      #season i { width: 36px; height: 36px; border-radius: 9px; display: block; opacity: 0;
                  background: rgba(224,87,79,.75); }
      #season i.w { background: rgba(52,199,123,.8); }
      #seasonLab { left: 70px; top: 1020px; width: 940px; text-align: center; z-index: 11;
                   opacity: 0; font-size: 32px; font-weight: 600; color: var(--dim); }

      #promo { left: 70px; top: 1026px; width: 940px; text-align: center; z-index: 14; opacity: 0; }
      #promoWord { font-size: 104px; font-weight: 700; letter-spacing: -.02em;
                   background: linear-gradient(90deg, #ff6a3d, #ffb046); -webkit-background-clip: text;
                   background-clip: text; color: transparent; }
      #promoSub { margin-top: 6px; font-size: 38px; font-weight: 700; color: var(--green); }
      #promoRing { left: 400px; top: 820px; width: 280px; height: 280px; }
      #promoBurst { left: 540px; top: 880px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("bars")["css"] + B.PHONE_STYLE

HOOK = TH.hook("bars")["markup"]
HOOK_SCORE = TH.hook("bars")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="28" data-layout-ignore></div>

        <div id="lpHead" class="abs"><span id="lpRank">Gold IV</span><span id="lpTag">Ranked solo</span></div>
        <div id="lpFig" class="abs">
          <span class="fx-odo" data-fx-odo="80" data-fx-wraps="2"></span>
          <div id="lpUnit">LP</div>
        </div>

        <div id="bar" class="fx-bar abs">
          <div class="fill" id="barFill"></div>
          <div id="barGood"></div>
          <div class="gloss"></div>
          <div class="tick" style="left:25%"></div><div class="tick" style="left:50%"></div>
          <div class="tick" style="left:75%"></div>
        </div>

        <div id="h1" class="hit"><span class="fx-dmg green" data-layout-ignore>+22</span></div>
        <div id="h2" class="hit"><span class="fx-dmg green" data-layout-ignore>+19</span></div>
        <div id="h3" class="hit"><span class="fx-dmg red" data-layout-ignore>&minus;21</span></div>
        <div id="h4" class="hit"><span class="fx-dmg red" data-layout-ignore>&minus;24</span></div>
        <div id="h5" class="hit"><span class="fx-dmg green" data-layout-ignore>+18</span></div>
        <div id="h6" class="hit"><span class="fx-dmg red" data-layout-ignore>&minus;23</span></div>
        <div id="h7" class="hit"><span class="fx-dmg red" data-layout-ignore>&minus;25</span></div>
        <div id="h8" class="hit"><span class="fx-dmg red crit" data-layout-ignore>&minus;26</span></div>

        <div id="season" class="abs">
          <i class="w"></i><i class="w"></i><i></i><i></i><i class="w"></i><i></i><i></i><i></i>
          <i class="w"></i><i></i><i></i><i class="w"></i><i></i><i></i><i class="w"></i><i></i>
        </div>
        <div id="seasonLab" class="abs">All season</div>

        <div id="promoRing" class="fx-ring ember abs" data-layout-ignore></div>
        <div id="promoBurst" class="fx-burst abs" data-fx-burst="30" data-layout-ignore></div>
        <div id="promo" class="abs">
          <div id="promoWord">PROMOTED</div>
          <div id="promoSub">and it stops there</div>
        </div>

""" + B.phone_body(line="Game 4 &middot; 28 min &middot; promoted",
                   label="The whole climb, <i>live on your phone</i>")

SCORE = """        /* Frame 0: the bar is already there under the hook, ghosted. */
        gsap.set(["#lpHead", "#lpFig", "#bar"], { opacity: 0 });

        /* ── eighty LP ────────────────────────────────────────────────────── */
        tl.to(["#lpHead", "#bar"], { opacity: 1, duration: 0.45, ease: "power3.out",
          immediateRender: false }, Ls[1] - 0.1);
        tl.to("#lpFig", { opacity: 1, duration: 0.3, immediateRender: false }, W("eighty") - 0.26);
        F.odo("#lpFig", W("eighty") - 0.2, { d: 0.8, stagger: 0.07 });
        F.fill("#barFill", W("eighty") - 0.1, 0.8, { d: 0.9 });

        /* ── win two, lose two, win one, lose three ───────────────────────── */
        /* Each beat is a bar move + a number + (on a loss) a shake. The bar is the
           only thing on screen, so the frame has to be hit for the beat to land. */
        F.fill("#barFill", W("win") - 0.06, 0.9, { from: 0.8, d: 0.26, ease: "power3.out" });
        F.dmg("#h1 .fx-dmg", W("win") - 0.04, { rise: 44, d: 0.6 });
        F.fill("#barFill", W("two") - 0.04, 0.98, { from: 0.9, d: 0.26, ease: "power3.out" });
        F.dmg("#h2 .fx-dmg", W("two") - 0.02, { rise: 44, d: 0.6 });

        F.fill("#barFill", W("lose") - 0.06, 0.74, { from: 0.98, d: 0.3, ease: "power3.out" });
        F.dmg("#h3 .fx-dmg", W("lose") - 0.04, { rise: 44, d: 0.6 });
        F.shake("#stage", W("lose") - 0.04, 11, 0.3, 2);
        F.fill("#barFill", W("two", 8.9) - 0.04, 0.5, { from: 0.74, d: 0.3, ease: "power3.out" });
        F.dmg("#h4 .fx-dmg", W("two", 8.9) - 0.02, { rise: 44, d: 0.6 });
        F.shake("#stage", W("two", 8.9) - 0.02, 12, 0.3, 4);

        F.fill("#barFill", W("win", 9.5) - 0.06, 0.64, { from: 0.5, d: 0.26, ease: "power3.out" });
        F.dmg("#h5 .fx-dmg", W("win", 9.5) - 0.04, { rise: 44, d: 0.6 });

        F.fill("#barFill", W("lose", 10.2) - 0.06, 0.44, { from: 0.64, d: 0.26, ease: "power3.out" });
        F.dmg("#h6 .fx-dmg", W("lose", 10.2) - 0.04, { rise: 44, d: 0.55 });
        F.fill("#barFill", W("three") - 0.04, 0.24, { from: 0.44, d: 0.24, ease: "power3.out" });
        F.dmg("#h7 .fx-dmg", W("three") - 0.02, { rise: 44, d: 0.55 });
        F.fill("#barFill", W("three") + 0.2, 0.06, { from: 0.24, d: 0.26, ease: "power3.out" });
        F.dmg("#h8 .fx-dmg", W("three") + 0.22, { rise: 60, d: 0.6 });
        F.shake("#stage", W("three") - 0.02, 24, 0.56, 6);
        F.flash("#flash", W("three") + 0.2, { peak: 0.3, d: 0.2 });

        /* ── all season ───────────────────────────────────────────────────── */
        tl.to(["#season", "#seasonLab"], { opacity: 1, duration: 0.01, immediateRender: false },
          W("all") - 0.2);
        F.pop("#season i", W("all") - 0.16, { from: 0.3, back: 2, stagger: 0.028, d: 0.3 });
        F.up("#seasonLab", W("season", 11.8) - 0.1, { d: 0.4, y: 18 });

        /* ── it fills, and somebody empties it ────────────────────────────── */
        F.fill("#barFill", W("fills") - 0.12, 0.95, { from: 0.06, d: 1.9, ease: "power1.inOut" });
        F.fill("#barFill", W("empties") - 0.08, 0.04, { from: 0.95, d: 0.34, ease: "power4.in" });
        F.shake("#stage", W("empties") - 0.06, 30, 0.62, 8);
        F.flash("#flash", W("empties") - 0.04, { peak: 0.5, d: 0.3 });
        F.dmg("#h8 .fx-dmg", W("again") - 0.12, { rise: 70, d: 0.7 });

        /* ── the cut: it only goes one way ────────────────────────────────── */
        F.flash("#flash", W("only") - 0.14, { peak: 0.92, d: 0.28 });
        F.bars("#bars", W("only") - 0.18, { hold: 0.24 });
        F.speed("#speed", W("only") - 0.08, { d: 0.6, peak: 0.7 });
        tl.to(["#season", "#seasonLab"], { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, W("only") - 0.1);
        tl.to("#barFill", { opacity: 0, duration: 0.12, ease: "none", immediateRender: false },
          W("only") - 0.08);
        tl.to("#lpRank", { color: "#ff6a3d", duration: 0.3, immediateRender: false }, W("only") - 0.06);
        F.punch("#stage", W("only") - 0.08, { to: 1.09, d: 0.5 });

        /* ── one way: past the top, and then it stops ─────────────────────── */
        F.fill("#barGood", W("master") - 0.1, 1, { d: 1.7, ease: "power1.inOut" });
        F.odo("#lpFig", W("master") - 0.1, { d: 1.7, stagger: 0.07, ease: "power1.inOut" });
        F.flash("#flash", W("promotes") - 0.1, { peak: 0.9, d: 0.3 });
        F.ring("#promoRing", W("promotes") - 0.06, { to: 3.2, d: 0.8 });
        F.burst("#promoBurst", W("promotes") - 0.04, { dist: 420, d: 1.1, grav: 110, seed: 3 });
        F.shake("#stage", W("promotes") - 0.06, 22, 0.5, 11);
        tl.to("#promo", { opacity: 1, duration: 0.01, immediateRender: false }, W("promotes") - 0.1);
        F.slam("#promoWord", W("promotes") - 0.04, { from: 2.4, d: 0.42 });
        F.up("#promoSub", W("stops") - 0.12, { d: 0.42, y: 24 });

        /* ── the screen share ─────────────────────────────────────────────── */
        tl.to(["#lpHead", "#lpFig", "#bar", "#promo"], { opacity: 0, y: -200, duration: 0.5,
          ease: "power2.inOut", immediateRender: false }, W("live") - 0.4);
""" + B.phone_score('W("live") - 0.16', 'W("live") + 0.1', 'W("phone") + 0.1')
