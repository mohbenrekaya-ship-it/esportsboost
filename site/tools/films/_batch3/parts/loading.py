# -*- coding: utf-8 -*-
"""15 · "Nine other people" — the loading screen."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a ranked loading screen, ten slots deep. The film moves: the lobby loads
         -> one of them is already typing -> the season's ledger, the division refusing to move
         -> a cut -> the SAME lobby, loading without you, a booster on your slot -> the screen share."""
SUB = "PICK YOUR RANK"
NOTE = "Your account, your region, your hours"

STYLE = TH.neon("#8f7bff", "#00d4ff", ground="hex") + """
      #lobby { left: 70px; top: 440px; width: 940px; z-index: 10;
               display: grid; grid-template-columns: 1fr 1fr; gap: 14px 22px; }
      .slot { position: relative; display: flex; align-items: center; gap: 16px; opacity: 0;
              background: var(--panel); border: 2px solid var(--hair); border-radius: 22px;
              padding: 14px 18px; height: 100px; }
      .slot .av { width: 62px; height: 62px; border-radius: 14px; flex: none;
                  background: #1d1d2a; border: 2px solid #2d2d3c; }
      .slot .col { flex: 1; min-width: 0; }
      .slot .nm { font-size: 30px; font-weight: 600; color: var(--muted);
                  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
      .slot .fx-bar { height: 12px; margin-top: 12px; border-width: 0; background: #1b1b26; }
      #sYou { border-color: rgba(255,74,31,.5); background: rgba(30,16,12,.86); }
      #sYou .nm { color: var(--ink); font-weight: 700; }
      #sYou .av { border-color: rgba(255,74,31,.7); background: rgba(255,74,31,.14); }
      /* The one who is already typing. A whole second state of the row, shipped in the
         DOM and opacity-flipped, because a row rewritten by script is a row the
         rendered frame does not have. */
      #sTypeState { position: absolute; inset: 0; border-radius: 22px; opacity: 0;
                    background: rgba(52,18,14,.96); border: 2px solid rgba(224,87,79,.62);
                    display: flex; align-items: center; gap: 16px; padding: 14px 18px; }
      #sTypeState .av { background: rgba(224,87,79,.18); border-color: rgba(224,87,79,.5); }
      #sTypeState .nm { color: #ffd9d3; font-weight: 700; }
      #sTypeState .dots { font-size: 32px; font-weight: 700; color: #ffd9d3; letter-spacing: .1em; }
      /* The booster who takes the slot after the cut. Same technique. */
      #sBoostState { position: absolute; inset: 0; border-radius: 22px; opacity: 0;
                     background: rgba(22,16,30,.96); border: 2px solid rgba(165,111,208,.7);
                     display: flex; align-items: center; gap: 16px; padding: 14px 18px; }
      #sBoostState .av { background: rgba(165,111,208,.18); border-color: rgba(165,111,208,.6); }
      #sBoostState .nm { color: var(--ink); font-weight: 700; }
      #sBoostState .rk { font-size: 28px; font-weight: 700; color: var(--master); }
      #sBoostState .fx-bar { height: 12px; margin-top: 12px; border-width: 0; background: #1b1b26; }

      #ledger { left: 70px; top: 1056px; width: 940px; z-index: 11; opacity: 0;
                display: flex; align-items: center; gap: 28px; }
      #lLeft { flex: 1; }
      #lFig { font-size: 150px; font-weight: 700; line-height: .88; letter-spacing: -.055em;
              color: var(--ink); display: inline-flex; }
      #lSub { margin-top: 4px; font-size: 34px; font-weight: 600; color: var(--muted); }
      #rank { position: relative; width: 390px; flex: none; opacity: 0; text-align: center;
              background: var(--panel); border: 2px solid var(--hair); border-radius: 34px; padding: 24px 16px; }
      #mosh1, #mosh2 { position: absolute; inset: 0; border-radius: 34px; overflow: hidden;
                       background: var(--panel); }
      #rkName { position: relative; z-index: 1; font-size: 66px; font-weight: 700;
                color: var(--gold); display: inline-block; }
      #rkNote { position: relative; z-index: 1; margin-top: 8px; font-size: 29px; font-weight: 700;
                letter-spacing: .13em; text-transform: uppercase; color: var(--red); }

      /* After the cut: what the booster works under. */
      #ticks { left: 110px; top: 1070px; width: 860px; z-index: 12; }
      .tick { display: flex; align-items: center; gap: 18px; font-size: 36px; font-weight: 600;
              color: var(--muted); margin-top: 20px; opacity: 0; }
      .tick b { width: 42px; height: 42px; border-radius: 50%; flex: none; display: flex;
                align-items: center; justify-content: center; font-size: 25px; font-weight: 700;
                color: #06060a; background: var(--green); }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("scan")["css"] + B.PHONE_STYLE

_SLOTS = "".join(
    '          <div id="s%d" class="slot"><span class="av"></span><span class="col">'
    '<span class="nm">%s</span><span class="fx-bar"><span class="fill" id="b%d"></span></span>'
    '</span></div>\n' % (i, n, i)
    for i, n in enumerate(
        ["silentcarry", "oso", "kaizen", "dravenkin", "mirael",
         "nocturnax", "tenk", "yuuzen", "bramblefox"], start=2))

# Slot 5 is the one already typing. Its alternate state is injected into that row
# rather than appended elsewhere, so the two states occupy the same box and can
# replace each other — a row rewritten by script is a row the frame does not have.
_SLOTS = _SLOTS.replace(
    '<span class="fill" id="b5"></span></span></span></div>',
    '<span class="fill" id="b5"></span></span></span>'
    '<span id="sTypeState"><span class="av"></span><span class="col">'
    '<span class="nm">dravenkin</span></span><span class="dots">typing&hellip;</span></span></div>')

HOOK = TH.hook("scan")["markup"]
HOOK_SCORE = TH.hook("scan")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>

        <!-- Ten slots. Yours first, then nine strangers; the one who is already typing and
             the booster who later takes that slot both ship as whole alternate rows. -->
        <div id="lobby" class="abs">
          <div id="sYou" class="slot"><span class="av"></span><span class="col"><span class="nm">YOU</span><span class="fx-bar"><span class="fill" id="bYou"></span></span></span>
            <span id="sBoostState"><span class="av"></span><span class="col"><span class="nm">vantaa</span><span class="fx-bar"><span class="fill green" id="bBoost"></span></span></span><span class="rk">Master</span></span>
          </div>
""" + _SLOTS + """        </div>

        <div id="ledger" class="abs">
          <div id="lLeft">
            <div id="lFig" class="fx-odo" data-fx-odo="300" data-fx-wraps="2"></div>
            <div id="lSub">hours of loading screens</div>
          </div>
          <div id="rank">
            <div id="mosh1" class="fx-mosh" data-fx-mosh="7" data-layout-ignore></div>
            <div id="mosh2" class="fx-mosh" data-fx-mosh="9" data-layout-ignore></div>
            <div id="rkName" class="fx-rgb" data-fx-rgb>GOLD IV</div>
            <div id="rkNote">every time</div>
          </div>
        </div>

        <div id="ticks" class="abs">
          <div class="tick" id="k1"><b>&#10003;</b>Your account</div>
          <div class="tick" id="k2"><b>&#10003;</b>A VPN in your region</div>
          <div class="tick" id="k3"><b>&#10003;</b>Your normal hours</div>
        </div>

""" + B.phone_body(label="Watch it, <i>live on your phone</i>")

SCORE = """        /* Frame 0: the lobby is already there behind the hook, ghosted. */
        gsap.set("#lobby .slot", { opacity: 0 });

        /* ── the lobby loads ──────────────────────────────────────────────── */
        F.flip("#lobby .slot", W("screen") - 0.2, { d: 0.5, stagger: 0.045, from: -70 });
        /* Ten load bars creeping at ten different rates — the thing a loading screen
           actually does while you wait on it. */
        ["#bYou", "#b2", "#b3", "#b4", "#b5", "#b6", "#b7", "#b8", "#b9", "#b10"].forEach((sel, i) =>
          F.fill(sel, W("screen") + 0.1 + i * 0.035, 0.55 + 0.045 * ((i * 7) % 9),
            { d: 2.4 + 0.3 * (i % 4), ease: "power1.out" }));

        /* ── nine other people, and one of them is already typing ─────────── */
        F.pop("#lobby .slot:not(#sYou)", W("nine") - 0.12, { from: 0.9, back: 1.6, stagger: 0.05, d: 0.34 });
        /* The row REPLACES itself: its own contents leave BEFORE the typing state
           arrives, or a sampled frame catches both and reads as a double exposure. */
        tl.to("#s5 > .av, #s5 > .col", { opacity: 0, duration: 0.16, ease: "power2.in",
          immediateRender: false }, W("typing") - 0.34);
        tl.fromTo("#sTypeState", { opacity: 0 }, { opacity: 1, duration: 0.22,
          ease: "power2.out", immediateRender: false }, W("typing") - 0.16);
        F.shake("#stage", W("typing") - 0.14, 18, 0.44, 3);
        F.flash("#flash", W("typing") - 0.14, { peak: 0.26, d: 0.2 });

        /* ── three hundred hours of this, same division ───────────────────── */
        F.dim("#lobby", W("three") - 0.3, { to: 0.14 });
        tl.to(["#ledger", "#rank"], { opacity: 1, duration: 0.01, immediateRender: false }, W("three") - 0.28);
        F.odo("#lFig", W("three") - 0.2, { d: 1.0, stagger: 0.08 });
        F.up("#lSub", W("hours") - 0.1, { d: 0.42, y: 26 });
        tl.fromTo("#rank", { opacity: 0, y: 36 }, { opacity: 1, y: 0, duration: 0.46,
          ease: "power3.out", immediateRender: false }, W("division") - 0.24);
        F.rgb("#rkName", W("division") + 0.2, { amp: 22, n: 7, d: 1.4 });
        F.mosh("#mosh1", W("division") + 0.24, { d: 0.42, amp: 84, seed: 31 });
        F.mosh("#mosh2", W("time") - 0.06, { d: 0.5, amp: 110, seed: 47 });
        F.shake("#stage", W("time") - 0.06, 12, 0.46, 9);

        /* ── the cut: the next one loads without you ──────────────────────── */
        F.flash("#flash", W("next") - 0.12, { peak: 0.95, d: 0.26 });
        F.bars("#bars", W("next") - 0.16, { hold: 0.24 });
        F.speed("#speed", W("next") - 0.08, { d: 0.6, peak: 0.7 });
        tl.to(["#ledger", "#rank"], { opacity: 0, duration: 0.14, ease: "none", immediateRender: false },
          W("next") - 0.1);
        F.punch("#stage", W("next") - 0.08, { to: 1.1, d: 0.5 });
        /* The lobby comes back, but YOUR slot is a Master player and the nine fade out
           of the argument: the loading screen runs without you in it. */
        tl.to("#lobby", { opacity: 1, duration: 0.3, ease: "power2.out", immediateRender: false }, W("next") + 0.02);
        tl.to("#lobby .slot:not(#sYou)", { opacity: 0.2, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("loads") - 0.1);
        tl.to("#sYou > .av, #sYou > .col", { opacity: 0, duration: 0.16, ease: "power2.in",
          immediateRender: false }, W("loads") - 0.2);
        tl.fromTo("#sBoostState", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.4,
          ease: "power3.out", immediateRender: false }, W("loads") - 0.02);
        F.fill("#bBoost", W("without") - 0.26, 1, { from: 0.1, d: 1.0, ease: "power2.inOut" });

        /* ── what the booster works under ─────────────────────────────────── */
        F.side("#k1", W("account") - 0.14, { dir: -1, dist: 60, d: 0.42 });
        F.side("#k2", W("vpn") - 0.14, { dir: -1, dist: 60, d: 0.42 });
        F.side("#k3", W("normal") - 0.14, { dir: -1, dist: 60, d: 0.42 });

        /* ── the screen share ─────────────────────────────────────────────── */
        tl.to(["#lobby", "#ticks"], { opacity: 0, y: -200, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("watch") - 0.3);
""" + B.phone_score('W("watch") - 0.1', 'W("live") - 0.12', 'W("every", 25.0) + 0.05')
