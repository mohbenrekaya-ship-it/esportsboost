# -*- coding: utf-8 -*-
"""21 · "The number that will not move" — the badge that refuses."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: one rank badge, centre frame, for the whole film. The film moves: eight
         months light up under it and the badge does not change -> four strangers and a coin decide
         it instead -> a cut -> the SAME badge rolls, properly, to a rank it has never held -> the
         screen share. Nothing else is on screen: the badge not moving IS the film."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"

STYLE = TH.neon("#b14dff", "#00e5ff", ground="mesh") + """
      #badge { left: 282px; top: 452px; width: 516px; z-index: 12; opacity: 0;
               border-radius: 40px; border: 3px solid var(--hair); background: var(--panel);
               padding: 32px 24px 28px; text-align: center; }
      #mosh1, #mosh2 { position: absolute; inset: 0; border-radius: 40px; overflow: hidden;
                       background: var(--panel); }
      #bMark { position: relative; z-index: 1; width: 150px; height: 150px; margin: 0 auto;
               border-radius: 36px; display: flex; align-items: center; justify-content: center;
               font-size: 58px; font-weight: 700; color: var(--tier, #e0ac3e);
               border: 5px solid var(--tier, #e0ac3e); background: rgba(255,255,255,.04); }
      /* The rank NAME changes, and a seekable timeline cannot do that with
         textContent: both words ship in the DOM, in one slot, and replace each other. */
      #nameSlot { position: relative; z-index: 1; margin-top: 18px; height: 98px; }
      #bName, #bName2 { position: absolute; left: 0; right: 0; font-size: 68px; font-weight: 700;
                        line-height: 1.06; display: block; }
      #bName { color: #e0ac3e; }
      #bName2 { color: #5f93de; opacity: 0; }
      #bLp { position: relative; z-index: 1; margin-top: 10px; font-size: 40px; font-weight: 700;
             color: var(--muted); display: flex; justify-content: center; gap: 10px; }

      #months { left: 70px; top: 880px; width: 940px; z-index: 11;
                display: flex; gap: 10px; justify-content: center; }
      .mo { flex: 1; opacity: 0; text-align: center; font-size: 29px; font-weight: 700;
            letter-spacing: .08em; color: var(--dim); background: var(--panel);
            border: 2px solid var(--hair); border-radius: 14px; padding: 13px 0; }
      .mo.on { color: #ffd9d3; border-color: rgba(224,87,79,.5); background: rgba(40,14,12,.85); }

      #deciders { left: 70px; top: 972px; width: 940px; z-index: 11; opacity: 0; text-align: center; }
      #dRow { display: flex; gap: 20px; justify-content: center; }
      .face { width: 112px; height: 112px; border-radius: 50%; opacity: 0;
              border: 3px solid rgba(95,147,222,.5); background: rgba(95,147,222,.14); }
      #dLab { margin-top: 20px; font-size: 36px; font-weight: 600; color: var(--muted); }
      /* Line 3 — "three hundred hours against a coin flip" — had nothing on screen and
         read as a 3.25s dead stretch. The figure and the coin are that line. */
      #hoursRow { left: 70px; top: 1200px; width: 940px; z-index: 12; opacity: 0;
                  display: flex; align-items: center; justify-content: center; gap: 26px; }
      #hFig { font-size: 104px; font-weight: 700; line-height: .9; letter-spacing: -.04em;
              color: var(--ink); display: inline-flex; }
      #hLab { font-size: 34px; font-weight: 600; color: var(--muted); }
      #coin { width: 112px; height: 112px; flex: none; opacity: 0;
              border-radius: 50%; border: 5px solid rgba(224,87,79,.7);
              background: radial-gradient(circle at 36% 32%, rgba(255,184,76,.5), rgba(224,87,79,.16)); }

      /* After the cut, what the booster works under — line 5 had nothing either. */
      #ticks { left: 130px; top: 1012px; width: 820px; z-index: 12; }
      .tick { display: flex; align-items: center; gap: 18px; font-size: 36px; font-weight: 600;
              color: var(--muted); margin-top: 20px; opacity: 0; }
      .tick b { width: 42px; height: 42px; border-radius: 50%; flex: none; display: flex;
                align-items: center; justify-content: center; font-size: 25px; font-weight: 700;
                color: #06060a; background: var(--green); }

      #moves { left: 70px; top: 892px; width: 940px; text-align: center; z-index: 12; opacity: 0;
               font-size: 62px; font-weight: 700; }
      #moves i { font-style: normal; color: var(--ember); }
      #bRing { left: 400px; top: 486px; width: 280px; height: 280px; }
      #bBurst { left: 540px; top: 616px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("glitch")["css"] + B.PHONE_STYLE

HOOK = TH.hook("glitch")["markup"]
HOOK_SCORE = TH.hook("glitch")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>

        <div id="badge" class="abs" style="--tier:#e0ac3e">
          <div id="mosh1" class="fx-mosh" data-fx-mosh="8" data-layout-ignore></div>
          <div id="mosh2" class="fx-mosh" data-fx-mosh="10" data-layout-ignore></div>
          <div id="bMark">IV</div>
          <div id="nameSlot">
            <div id="bName" class="fx-rgb" data-fx-rgb>GOLD IV</div>
            <div id="bName2">DIAMOND IV</div>
          </div>
          <div id="bLp"><span class="fx-odo" data-fx-odo="41" data-fx-wraps="2"></span><span>LP</span></div>
        </div>
        <div id="bRing" class="fx-ring ember abs" data-layout-ignore></div>
        <div id="bBurst" class="fx-burst abs" data-fx-burst="28" data-layout-ignore></div>

        <div id="months" class="abs">
          <div class="mo" id="m1">MAR</div><div class="mo" id="m2">APR</div><div class="mo" id="m3">MAY</div>
          <div class="mo" id="m4">JUN</div><div class="mo" id="m5">JUL</div><div class="mo" id="m6">AUG</div>
          <div class="mo" id="m7">SEP</div><div class="mo" id="m8">NOV</div>
        </div>

        <div id="deciders" class="abs">
          <div id="dRow"><i class="face" id="f1"></i><i class="face" id="f2"></i><i class="face" id="f3"></i><i class="face" id="f4"></i></div>
          <div id="dLab">Four strangers decide it. Every game.</div>
        </div>
        <div id="hoursRow" class="abs">
          <span id="hFig" class="fx-odo" data-fx-odo="300" data-fx-wraps="2"></span>
          <span id="hLab">hours, against a coin flip</span>
          <i id="coin"></i>
        </div>

        <div id="ticks" class="abs">
          <div class="tick" id="k1"><b>&#10003;</b>Your own account</div>
          <div class="tick" id="k2"><b>&#10003;</b>A VPN in your region</div>
          <div class="tick" id="k3"><b>&#10003;</b>Your normal hours</div>
        </div>

        <div id="moves" class="abs">The number <i>moves</i>.</div>

""" + B.phone_body(line="Game 7 &middot; 25 min &middot; +24 LP",
                   label="Watch it move, <i>live on your phone</i>")

SCORE = """        /* Frame 0: the badge is already there behind the hook, ghosted. */
        gsap.set("#badge", { opacity: 0 });

        /* ── the number ──────────────────────────────────────────────────── */
        tl.to("#badge", { opacity: 1, duration: 0.5, ease: "power3.out", immediateRender: false },
          W("number") - 0.2);
        /* Eight months light under it and nothing about it changes. */
        ["#m1", "#m2", "#m3", "#m4", "#m5", "#m6", "#m7", "#m8"].forEach((sel, i) =>
          tl.fromTo(sel, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.3,
            ease: "power3.out", immediateRender: false }, W("moved") - 0.16 + i * 0.11));
        tl.to("#months .mo", { color: "#ffd9d3", borderColor: "rgba(224,87,79,.5)",
          backgroundColor: "rgba(40,14,12,.85)", duration: 0.45, ease: "power2.out",
          stagger: 0.03, immediateRender: false }, W("march") - 0.1);
        F.rgb("#bName", W("march") - 0.04, { amp: 20, n: 5, d: 0.9 });
        F.mosh("#mosh1", W("march") - 0.02, { d: 0.44, amp: 86, seed: 31 });

        /* ── four strangers and a coin ───────────────────────────────────── */
        tl.to("#deciders", { opacity: 1, duration: 0.01, immediateRender: false }, W("four") - 0.3);
        F.pop(".face", W("four") - 0.22, { from: 0.3, back: 2.6, stagger: 0.11, d: 0.34 });
        F.up("#dLab", W("strangers") + 0.1, { d: 0.42, y: 22 });
        tl.to("#hoursRow", { opacity: 1, duration: 0.01, immediateRender: false }, W("three") - 0.26);
        F.odo("#hFig", W("three") - 0.2, { d: 0.9, stagger: 0.07 });
        F.up("#hLab", W("hours") - 0.1, { d: 0.42, y: 22 });
        F.pop("#coin", W("coin") - 0.12, { from: 0.3, back: 2.6, d: 0.36 });
        /* The coin spins on rotateY — a real flip, not a wobble. */
        tl.fromTo("#coin", { rotateY: 0 }, { rotateY: 1440, duration: 1.0, ease: "power2.out",
          immediateRender: false }, W("coin") - 0.06);
        F.shake("#stage", W("flip") - 0.06, 14, 0.4, 5);
        F.mosh("#mosh2", W("flip") - 0.04, { d: 0.5, amp: 112, seed: 47 });

        /* ── the cut: the number moves ───────────────────────────────────── */
        F.flash("#flash", W("number", 15.5) - 0.14, { peak: 0.94, d: 0.28 });
        F.bars("#bars", W("number", 15.5) - 0.18, { hold: 0.24 });
        F.speed("#speed", W("number", 15.5) - 0.08, { d: 0.6, peak: 0.7 });
        tl.to(["#months", "#deciders", "#hoursRow"], { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, W("number", 15.5) - 0.1);
        F.punch("#stage", W("number", 15.5) - 0.08, { to: 1.1, d: 0.5 });

        /* It becomes a rank it has never held — colour, mark and LP all move together,
           off the SAME tier table the site's own marks read (D.tier_color). */
        tl.to("#badge", { borderColor: "rgba(95,147,222,.5)", duration: 0.5,
          ease: "power2.out", immediateRender: false }, W("moves") - 0.1);
        tl.to("#bMark", { color: "#5f93de", borderColor: "#5f93de", duration: 0.45,
          ease: "power2.out", immediateRender: false }, W("moves") - 0.1);
        /* The name REPLACES itself: Gold leaves before Diamond arrives. */
        tl.to("#bName", { opacity: 0, y: -22, duration: 0.2, ease: "power2.in",
          immediateRender: false }, W("moves") - 0.14);
        tl.fromTo("#bName2", { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.34,
          ease: "back.out(1.8)", immediateRender: false }, W("moves") + 0.02);
        F.odo("#bLp .fx-odo", W("moves") - 0.08, { d: 1.2, stagger: 0.07 });
        F.ring("#bRing", W("moves") - 0.06, { to: 3.2, d: 0.8 });
        F.burst("#bBurst", W("moves") - 0.04, { dist: 380, d: 1.0, grav: 110, seed: 9 });
        F.up("#moves", W("moves") - 0.1, { d: 0.44, y: 26 });
        F.punch("#badge", W("moves") - 0.06, { to: 1.06, d: 0.44 });

        /* ── what the booster works under (line 5) ───────────────────────── */
        F.side("#k1", W("account") - 0.14, { dir: -1, dist: 60, d: 0.42 });
        F.side("#k2", W("vpn") - 0.14, { dir: -1, dist: 60, d: 0.42 });
        F.side("#k3", W("normal") - 0.14, { dir: -1, dist: 60, d: 0.42 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to(["#badge", "#moves", "#ticks"], { opacity: 0, y: -200, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("watch") - 0.36);
""" + B.phone_score('W("watch") - 0.12', 'W("live") - 0.1', 'W("watch") + 0.12')
