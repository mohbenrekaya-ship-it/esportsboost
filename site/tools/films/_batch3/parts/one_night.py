# -*- coding: utf-8 -*-
"""31 · "One night" — the clock."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a clock face, and one night across it twice. The film moves: the hand sweeps
         eleven, midnight, one, and four games land under it, three of them lost -> a cut, and the
         same night runs with somebody else playing it -> the screen share, which here is what you
         see if you open your phone at two -> morning, and the rank moved."""
SUB = "PICK YOUR RANK"
NOTE = "A VPN in your own region"

STYLE = TH.neon("#5f7cff", "#ffd9a0", ground="rings") + """
      #clock { left: 280px; top: 452px; width: 520px; height: 520px; z-index: 11; opacity: 0;
               border-radius: 50%; border: 5px solid var(--hair);
               background: radial-gradient(circle at 50% 36%, #15151f, #0b0b12); }
      .tk { position: absolute; left: 50%; top: 10px; width: 4px; height: 22px; margin-left: -2px;
            background: rgba(255,255,255,.18); transform-origin: 50% 250px; }
      .hr { position: absolute; width: 90px; text-align: center; font-size: 36px; font-weight: 700;
            color: var(--dim); }
      #h11 { left: 86px; top: 112px; } #h12 { left: 215px; top: 58px; }
      #h1 { left: 344px; top: 112px; } #h7 { left: 215px; top: 398px; }
      .hr.on { color: var(--ink); }
      /* The hand is a FULL-DIAL rotor with the needle drawn inside it, not a bar
         pivoting on its base. Both put the needle in the same place, but a base-pivoted
         bar's bounding box swings 164px across the sweep, which the motion pass reads
         as an element spinning about a point it was resized out of. Rotating a square
         about its own centre has no drift. It is a tween either way, so a seek lands on
         a real time rather than wherever a CSS animation's wall clock had got to. */
      #hand { position: absolute; inset: 0; }
      #needle { position: absolute; left: 50%; top: 62px; width: 8px; height: 192px;
                margin-left: -4px; border-radius: 6px;
                background: linear-gradient(180deg, #ff6a3d, #ff4a1f); }
      #hub { position: absolute; left: 50%; top: 50%; width: 26px; height: 26px; margin: -13px 0 0 -13px;
             border-radius: 50%; background: #ff6a3d; }
      #dialLab { position: absolute; left: 0; right: 0; top: 300px; text-align: center;
                 font-size: 34px; font-weight: 700; color: var(--muted); opacity: 0; }

      #pips { left: 70px; top: 1040px; width: 940px; z-index: 11;
              display: flex; gap: 18px; justify-content: center; }
      #pips i { width: 96px; height: 96px; border-radius: 24px; display: block; opacity: 0;
                border: 3px solid rgba(255,255,255,.14); background: rgba(255,255,255,.05); }
      #pips i.l { border-color: rgba(224,87,79,.6); background: rgba(40,14,12,.88); }
      #pipLab { left: 70px; top: 1160px; width: 940px; text-align: center; z-index: 11; opacity: 0;
                font-size: 34px; font-weight: 600; color: var(--muted); }

      #climb { left: 170px; top: 1040px; width: 740px; z-index: 12; opacity: 0; }
      #climb .lab { display: flex; justify-content: space-between; font-size: 31px;
                    font-weight: 700; color: var(--muted); margin-bottom: 12px; }
      #climb .fx-bar { height: 30px; }
      #terms { left: 70px; top: 1150px; width: 940px; text-align: center; z-index: 12; opacity: 0;
               font-size: 33px; font-weight: 600; color: var(--muted); }
      #terms i { font-style: normal; color: var(--ember); padding: 0 .4em; }

      #final { left: 70px; top: 500px; width: 940px; z-index: 14; opacity: 0; text-align: center; }
      #fMark { width: 180px; height: 180px; margin: 0 auto; border-radius: 42px; display: flex;
               align-items: center; justify-content: center; font-size: 68px; font-weight: 700;
               color: #4fb0aa; border: 5px solid #4fb0aa; background: rgba(79,176,170,.1); }
      #fName { margin-top: 22px; font-size: 78px; font-weight: 700; color: #4fb0aa; }
      #fCap { margin-top: 10px; font-size: 38px; font-weight: 600; color: var(--muted); }
      #fRing { left: 400px; top: 548px; width: 280px; height: 280px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("scan")["css"] + B.PHONE_STYLE

_TICKS = "".join('            <i class="tk" style="transform:rotate(%ddeg)"></i>\n' % (i * 30)
                 for i in range(12))

HOOK = TH.hook("scan")["markup"]
HOOK_SCORE = TH.hook("scan")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="22" data-layout-ignore></div>

        <div id="clock" class="abs">
""" + _TICKS + """            <div id="h11" class="hr">11</div><div id="h12" class="hr">12</div>
            <div id="h1" class="hr">1</div><div id="h7" class="hr">7</div>
            <div id="dialLab">four games, three lost</div>
            <div id="hand"><div id="needle"></div></div><div id="hub"></div>
        </div>

        <div id="pips" class="abs"><i class="l"></i><i class="l"></i><i></i><i class="l"></i></div>
        <div id="pipLab" class="abs">bed at two</div>

        <div id="climb" class="abs">
          <div class="lab"><span>Gold IV</span><span>Platinum IV</span></div>
          <div class="fx-bar"><div class="fill green" id="cFill"></div><div class="gloss"></div></div>
        </div>
        <div id="terms" class="abs">A verified booster<i>&middot;</i>your account<i>&middot;</i>a VPN in your region</div>

        <div id="final" class="abs">
          <div id="fMark">IV</div>
          <div id="fName">Platinum IV</div>
          <div id="fCap">morning, and the rank moved</div>
        </div>
        <div id="fRing" class="fx-ring abs" data-layout-ignore></div>

""" + B.phone_body(line="02:14 &middot; game 6 &middot; +23 LP",
                   label="Open it at any point. <i>It is live.</i>")

SCORE = """        /* The hand starts at eleven (-30deg) and the dial is already there at frame 0. */
        gsap.set("#clock", { opacity: 0 });
        gsap.set("#hand", { rotate: -30 });

        /* ── one night ──────────────────────────────────────────────────── */
        tl.to("#clock", { opacity: 1, duration: 0.5, ease: "power3.out", immediateRender: false },
          W("watch") - 0.16);

        /* ── eleven, midnight, one ──────────────────────────────────────── */
        const hour = (sel, deg, t) => {
          tl.to("#hand", { rotate: deg, duration: 0.6, ease: "power2.inOut",
            immediateRender: false }, t);
          tl.to(sel, { color: "#f4f1ec", duration: 0.3, immediateRender: false }, t + 0.3);
        };
        hour("#h11", -30, W("eleven") - 0.12);
        hour("#h12", 0, W("midnight") - 0.12);
        hour("#h1", 30, W("one") - 0.12);

        /* ── four games, three of them lost ─────────────────────────────── */
        F.pop("#pips i", W("four") - 0.12, { from: 0.3, back: 2.4, stagger: 0.12, d: 0.34 });
        F.shake("#stage", W("lost") - 0.08, 18, 0.44, 2);
        /* Early enough to clear its read floor before the cut takes the frame. */
        F.up("#pipLab", W("games") + 0.12, { d: 0.42, y: 22 });
        tl.to("#hand", { rotate: 90, duration: 0.8, ease: "power2.inOut", immediateRender: false },
          W("lost") + 0.1);

        /* ── the cut: the same night, with somebody else playing it ─────── */
        tl.to(["#pips", "#pipLab"], { opacity: 0, duration: 0.16, ease: "none",
          immediateRender: false }, W("now") - 0.3);
        F.flash("#flash", W("now") - 0.16, { peak: 0.9, d: 0.26 });
        F.bars("#bars", W("now") - 0.2, { hold: 0.22 });
        F.speed("#speed", W("now") - 0.08, { d: 0.6, peak: 0.7 });
        F.punch("#stage", W("now") - 0.08, { to: 1.08, d: 0.5 });
        /* The hand goes back to eleven and sweeps the whole night in one move. */
        tl.to("#hand", { rotate: -30, duration: 0.01, immediateRender: false }, W("now") + 0.02);
        tl.to("#hand", { rotate: 240, duration: 8.4, ease: "none", immediateRender: false },
          W("same") - 0.1);
        tl.to("#clock", { "--x": 0, duration: 0.01, immediateRender: false }, W("same") - 0.1);
        tl.to("#climb", { opacity: 1, duration: 0.01, immediateRender: false }, W("somebody") - 0.2);
        F.fill("#cFill", W("somebody") - 0.12, 0.9, { d: 4.0, ease: "power1.inOut" });
        F.up("#terms", W("verified") - 0.14, { d: 0.44, y: 26 });

        /* ── open your phone at any point ───────────────────────────────── */
        tl.to(["#clock", "#climb", "#terms"], { opacity: 0, y: -170, duration: 0.5,
          ease: "power2.inOut", immediateRender: false }, W("open") - 0.36);
""" + B.phone_score('W("open") - 0.12', 'W("live", 21.6) - 0.3', 'W("open") + 0.12') + """

        /* ── morning, and the rank moved ────────────────────────────────── */
        tl.to(["#phone", "#pLabel"], { opacity: 0, y: -170, duration: 0.42, ease: "power2.in",
          immediateRender: false }, W("morning") - 0.4);
        F.flash("#flash", W("morning") - 0.12, { peak: 0.5, d: 0.26 });
        tl.fromTo("#final", { opacity: 0, y: 70, scale: 0.86 },
          { opacity: 1, y: 0, scale: 1, duration: 0.55, ease: "back.out(1.8)",
            immediateRender: false }, W("morning") - 0.08);
        F.ring("#fRing", W("morning") + 0.02, { to: 3, d: 0.8 });
        F.punch("#final", W("moved") - 0.08, { to: 1.05, d: 0.4 });
"""
