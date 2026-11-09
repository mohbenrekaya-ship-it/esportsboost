# -*- coding: utf-8 -*-
"""25 · "Two versions of tonight" — the split."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: one night, twice, split down the middle of the frame. The film moves: the
         left side plays it, four games and three losses to two in the morning -> the right side
         sleeps and the rank goes up anyway -> the terms -> the screen share, which here is the
         thing you see WHEN you wake at two -> and the rank you wake up to."""
SUB = "PICK YOUR RANK"
NOTE = "A VPN in your own region"

STYLE = TH.neon("#6f8cff", "#ffb86b", ground="grid") + """
      #split { left: 70px; top: 452px; width: 940px; height: 690px; z-index: 11; }
      #rule { position: absolute; left: 50%; top: 0; bottom: 0; width: 2px; margin-left: -1px;
              background: linear-gradient(180deg, transparent, var(--hair) 18%, var(--hair) 82%, transparent);
              transform: scaleY(0); transform-origin: 50% 0; }
      .side { position: absolute; top: 0; width: 446px; opacity: 0; }
      #sideL { left: 0; } #sideR { right: 0; }
      .side .hd { font-size: 29px; font-weight: 700; letter-spacing: .13em; text-transform: uppercase;
                  color: var(--dim); }
      .side .big { margin-top: 20px; font-size: 104px; font-weight: 700; line-height: .9;
                   letter-spacing: -.04em; display: flex; }
      #sideL .big { color: var(--ink); }
      #sideR .big { color: var(--green); }
      .side .cap { margin-top: 8px; font-size: 31px; font-weight: 600; color: var(--muted); }
      #pips { display: flex; gap: 12px; margin-top: 34px; }
      #pips i { width: 68px; height: 68px; border-radius: 18px; display: block; opacity: 0;
                background: rgba(224,87,79,.75); border: 2px solid rgba(224,87,79,.5); }
      #pips i.w { background: rgba(52,199,123,.75); border-color: rgba(52,199,123,.5); }
      #zzz { margin-top: 34px; display: flex; gap: 14px; align-items: flex-end; height: 68px; }
      #zzz i { font-style: normal; font-size: 40px; font-weight: 700; color: var(--master); opacity: 0; }
      #climb { margin-top: 26px; }
      #climb .fx-bar { height: 30px; }
      #climbLab { margin-top: 12px; font-size: 31px; font-weight: 700; color: var(--green); }

      #terms { left: 70px; top: 1180px; width: 940px; z-index: 12;
               display: flex; gap: 14px; justify-content: center; flex-wrap: wrap; }
      #terms .fx-chip { opacity: 0; font-size: 30px; padding: 13px 26px; color: var(--muted); }

      #final { left: 70px; top: 452px; width: 940px; z-index: 13; opacity: 0; text-align: center; }
      #fMark { width: 186px; height: 186px; margin: 0 auto; border-radius: 44px; display: flex;
               align-items: center; justify-content: center; font-size: 70px; font-weight: 700;
               color: #5f93de; border: 5px solid #5f93de; background: rgba(95,147,222,.1); }
      #fName { margin-top: 22px; font-size: 80px; font-weight: 700; color: #5f93de; }
      #fCap { margin-top: 10px; font-size: 38px; font-weight: 600; color: var(--muted); }
      #fRing { left: 400px; top: 500px; width: 280px; height: 280px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("bars")["css"] + B.PHONE_STYLE

HOOK = TH.hook("bars")["markup"]
HOOK_SCORE = TH.hook("bars")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="22" data-layout-ignore></div>

        <div id="split" class="abs">
          <div id="rule" data-layout-ignore></div>
          <div id="sideL" class="side">
            <div class="hd">Tonight, you</div>
            <div class="big"><span class="fx-odo" data-fx-odo="02" data-fx-wraps="2"></span><span>:00</span></div>
            <div class="cap">bed at two in the morning</div>
            <div id="pips"><i class="w"></i><i></i><i></i><i></i></div>
          </div>
          <div id="sideR" class="side">
            <div class="hd">Tonight, asleep</div>
            <div class="big"><span>+</span><span class="fx-odo" data-fx-odo="3" data-fx-wraps="2"></span></div>
            <div class="cap">divisions, while you sleep</div>
            <div id="zzz"><i>z</i><i>z</i><i>z</i></div>
            <div id="climb">
              <div class="fx-bar"><div class="fill green" id="cFill"></div><div class="gloss"></div></div>
              <div id="climbLab">Gold IV &rarr; Platinum IV</div>
            </div>
          </div>
        </div>

        <div id="terms" class="abs">
          <div class="fx-chip" id="c1">Verified booster</div>
          <div class="fx-chip" id="c2">Your account</div>
          <div class="fx-chip" id="c3">A VPN in your region</div>
        </div>

        <div id="final" class="abs">
          <div id="fMark">IV</div>
          <div id="fName">Platinum IV</div>
          <div id="fCap">the rank you were grinding for</div>
        </div>
        <div id="fRing" class="fx-ring abs" data-layout-ignore></div>

""" + B.phone_body(line="Game 6 &middot; 02:14 &middot; +23 LP",
                   label="Awake at two? <i>Watch them play.</i>")

SCORE = """        /* ── two versions of tonight ─────────────────────────────────────── */
        tl.fromTo("#rule", { scaleY: 0 }, { scaleY: 1, duration: 0.6, ease: "power3.inOut",
          immediateRender: false }, W("two") - 0.16);
        F.side("#sideL", W("left") - 0.14, { dir: -1, dist: 70, d: 0.5 });

        /* ── the left side plays it ──────────────────────────────────────── */
        F.pop("#pips i", W("four") - 0.12, { from: 0.3, back: 2.4, stagger: 0.13, d: 0.32 });
        F.shake("#stage", W("losses") - 0.08, 14, 0.38, 2);
        F.odo("#sideL .fx-odo", W("bed") - 0.12, { d: 0.9, stagger: 0.07 });

        /* ── the right side sleeps ───────────────────────────────────────── */
        F.side("#sideR", W("right") - 0.14, { dir: 1, dist: 70, d: 0.5 });
        tl.fromTo("#zzz i", { opacity: 0, y: 16 }, { opacity: 1, y: -12, duration: 0.5,
          ease: "power2.out", stagger: 0.16, immediateRender: false }, W("asleep") - 0.12);
        F.fill("#cFill", W("rank") - 0.1, 0.84, { d: 1.6, ease: "power1.inOut" });
        F.odo("#sideR .fx-odo", W("anyway") - 0.14, { d: 0.8, stagger: 0.07 });

        /* ── the terms ───────────────────────────────────────────────────── */
        F.pop("#c1", W("verified") - 0.12, { from: 0.6, back: 2.4, d: 0.38 });
        F.pop("#c2", W("account") - 0.12, { from: 0.6, back: 2.4, d: 0.38 });
        F.pop("#c3", W("vpn") - 0.12, { from: 0.6, back: 2.4, d: 0.38 });

        /* ── awake at two: the screen share ──────────────────────────────── */
        tl.to(["#split", "#terms"], { opacity: 0, y: -190, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("wake") - 0.4);
""" + B.phone_score('W("wake") - 0.12', 'W("live", 22.0) - 0.26', 'W("wake") + 0.14') + """
        /* ── and the rank you wake up to ─────────────────────────────────── */
        tl.to(["#phone", "#pLabel"], { opacity: 0, y: -170, duration: 0.42, ease: "power2.in",
          immediateRender: false }, W("properly") - 0.4);
        F.flash("#flash", W("properly") - 0.12, { peak: 0.5, d: 0.26 });
        tl.fromTo("#final", { opacity: 0, y: 70, scale: 0.86 },
          { opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "back.out(1.8)",
            immediateRender: false }, W("properly") - 0.08);
        F.ring("#fRing", W("properly") + 0.02, { to: 3, d: 0.8 });
        F.punch("#final", W("grinding") - 0.08, { to: 1.05, d: 0.4 });
"""
