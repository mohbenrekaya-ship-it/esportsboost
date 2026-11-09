# -*- coding: utf-8 -*-
"""20 · "Your build this season" — the loadout grid."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a build/loadout grid, six slots. The film moves: three slots fill with what
         the season actually cost -> a price tag that says what it bought -> a cut -> the SAME six
         slots fill with the other build -> the screen share. Two grids in one box, replacing each
         other, because a slot rewritten by script is a slot the rendered frame does not have."""
SUB = "PICK YOUR RANK"
NOTE = "Your name never shows"

STYLE = TH.neon("#ffcf4d", "#b14dff", ground="hex") + """
      #slots { left: 70px; top: 452px; width: 940px; height: 616px; z-index: 11; }
      .grid { position: absolute; inset: 0; display: grid; gap: 28px;
              grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(2, 1fr); }
      .it { opacity: 0; border-radius: 28px; border: 3px solid var(--hair); background: var(--panel);
            display: flex; flex-direction: column; align-items: center; justify-content: center;
            gap: 10px; padding: 14px; }
      .it b { font-size: 76px; font-weight: 700; line-height: .9; letter-spacing: -.04em;
              font-variant-numeric: tabular-nums; }
      .it span { font-size: 27px; font-weight: 600; letter-spacing: .11em; text-transform: uppercase;
                 color: var(--dim); text-align: center; }
      .it.empty { border-style: dashed; border-color: rgba(255,255,255,.1); background: transparent; }
      .it.empty span { color: rgba(255,255,255,.22); }
      /* The bad build. The zero is the only one that takes a colour — six identical
         accents would be no accent at all. */
      #gBad .it b { color: var(--ink); }
      #gBad #iDiv { border-color: rgba(224,87,79,.55); background: rgba(40,14,12,.7); }
      #gBad #iDiv b { color: var(--red); }
      /* The other build. */
      #gGood .it { border-color: rgba(52,199,123,.45); background: rgba(10,26,20,.7); }
      #gGood .it b { font-size: 60px; color: #c8f6dd; }
      #gGood .it span { color: rgba(200,246,221,.72); }
      #gGood #gBoost { border-color: rgba(165,111,208,.6); background: rgba(22,16,30,.8); }
      #gGood #gBoost b { color: var(--master); }

      #tag { left: 70px; top: 1116px; width: 940px; text-align: center; z-index: 12; opacity: 0; }
      #tagLab { font-size: 32px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
                color: var(--dim); }
      #tagVal { margin-top: 10px; font-size: 86px; font-weight: 700; color: var(--red);
                letter-spacing: -.02em; }
      #tagVal .ln { height: 7px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("ring")["css"] + B.PHONE_STYLE

HOOK = TH.hook("ring")["markup"]
HOOK_SCORE = TH.hook("ring")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="slots" class="abs">
          <div id="gBad" class="grid">
            <div class="it" id="iHrs"><b class="fx-odo" data-fx-odo="300" data-fx-wraps="2"></b><span>hours</span></div>
            <div class="it" id="iGms"><b class="fx-odo" data-fx-odo="400" data-fx-wraps="2"></b><span>games</span></div>
            <div class="it" id="iDiv"><b>0</b><span>divisions</span></div>
            <div class="it empty" id="iE1"><span>empty</span></div>
            <div class="it empty" id="iE2"><span>empty</span></div>
            <div class="it empty" id="iE3"><span>empty</span></div>
          </div>
          <div id="gGood" class="grid">
            <div class="it" id="gBoost"><b>1</b><span>verified booster</span></div>
            <div class="it" id="gDay"><b>1</b><span>day</span></div>
            <div class="it" id="gName"><b>&#10003;</b><span>name hidden</span></div>
            <div class="it" id="gAcc"><b>&#10003;</b><span>your account</span></div>
            <div class="it" id="gReg"><b>&#10003;</b><span>your region</span></div>
            <div class="it" id="gHrs"><b>&#10003;</b><span>your hours</span></div>
          </div>
        </div>

        <div id="tag" class="abs">
          <div id="tagLab">What it bought you</div>
          <div id="tagVal" class="fx-strike">Nothing<span class="ln" data-layout-ignore></span></div>
        </div>

""" + B.phone_body(line="Game 2 &middot; 27 min &middot; +20 LP",
                   label="Every game, <i>live on your phone</i>")

SCORE = """        /* The good build is hidden until the cut; both grids sit in one box. */
        gsap.set("#gGood", { opacity: 0 });

        /* ── your build for the season ───────────────────────────────────── */
        F.pop(["#iE1", "#iE2", "#iE3"], W("build") - 0.14, { from: 0.8, back: 1.8, stagger: 0.07, d: 0.4 });
        F.flip("#iHrs", W("three") - 0.14, { d: 0.5 });
        F.odo("#iHrs .fx-odo", W("three") - 0.04, { d: 0.8, stagger: 0.07 });
        F.flip("#iGms", W("four") - 0.14, { d: 0.5 });
        F.odo("#iGms .fx-odo", W("four") - 0.04, { d: 0.8, stagger: 0.07 });
        F.flip("#iDiv", W("zero") - 0.14, { d: 0.5 });
        F.slam("#iDiv b", W("divisions") - 0.12, { from: 2.1, d: 0.36 });
        F.shake("#stage", W("divisions") - 0.1, 15, 0.4, 2);

        /* ── what it bought ──────────────────────────────────────────────── */
        F.up("#tag", W("bought") - 0.16, { d: 0.46, y: 30 });
        F.strike("#tagVal .ln", W("year") - 0.06, { d: 0.36 });

        /* ── the cut: the same rank, built a different way ───────────────── */
        F.flash("#flash", W("built") - 0.14, { peak: 0.92, d: 0.28 });
        F.bars("#bars", W("built") - 0.18, { hold: 0.24 });
        F.speed("#speed", W("built") - 0.08, { d: 0.6, peak: 0.7 });
        /* The grids REPLACE each other: the bad one is gone before the good one lands. */
        tl.to(["#gBad", "#tag"], { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, W("built") - 0.1);
        tl.to("#gGood", { opacity: 1, duration: 0.01, immediateRender: false }, W("built") + 0.06);
        F.punch("#stage", W("built") - 0.08, { to: 1.09, d: 0.5 });
        F.flip(["#gBoost", "#gDay", "#gName", "#gAcc", "#gReg", "#gHrs"], W("built") + 0.08,
          { d: 0.46, stagger: 0.075 });
        F.punch("#gBoost", W("verified") - 0.08, { to: 1.06, d: 0.38 });
        F.punch("#gDay", W("day") - 0.08, { to: 1.06, d: 0.38 });
        F.punch("#gName", W("name") - 0.08, { to: 1.06, d: 0.38 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to("#slots", { opacity: 0, y: -190, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("watch") - 0.34);
""" + B.phone_score('W("watch") - 0.12', 'W("live") - 0.1', 'W("watch") + 0.1')
