# -*- coding: utf-8 -*-
"""32 · "This is their screen" — the screen share, as the whole film."""
import themes as TH

PLACE = """THE PLACE: one handset, centre frame, for the whole film — this is the only film in the
         batch where the screen share is not the close but the subject, so the phone is built large
         and local rather than from blocks.PHONE_STYLE. The film moves: it rises -> their game fills
         it -> rank-ups stack inside it while you are on a bus -> you pause it -> or duo instead.
         ⚠ What it shows is NOT built: streams.py does not exist. See CLAUDE.md, "Watch live"."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"

STYLE = TH.neon("#ff9e00", "#00d4ff", ground="tunnel") + """
      #phone { left: 220px; top: 428px; width: 640px; z-index: 12; opacity: 0; }
      #handset { position: relative; border-radius: 66px; background: #0b0b12; border: 7px solid #2b2b38;
                 padding: 26px 20px; box-shadow: 0 34px 80px rgba(0,0,0,.66); }
      #notch { width: 160px; height: 13px; border-radius: 999px; background: #22222e; margin: 0 auto 20px; }
      #screen { border-radius: 40px; border: 2px solid #23232f; padding: 24px 22px 26px;
                background: linear-gradient(180deg, #141420, #0d0d15); }
      #topRow { display: flex; align-items: center; justify-content: space-between; }
      /* LIVE and PAUSED are one slot: both ship in the DOM and replace each other. */
      #chipSlot { position: relative; width: 240px; height: 58px; }
      #chipSlot .fx-chip { position: absolute; left: 0; top: 0; opacity: 0; }
      #chipPaused { color: var(--amber); border-color: rgba(255,184,76,.6);
                    background: rgba(44,32,12,.95); }
      #chipPaused i { background: var(--amber); }
      #sig { font-size: 28px; font-weight: 700; letter-spacing: .1em; color: var(--dim); }

      #view { margin-top: 20px; height: 540px; border-radius: 28px; border: 2px solid #23232f;
              position: relative; overflow: hidden;
              background: radial-gradient(360px 240px at 40% 32%, rgba(165,111,208,.26), transparent 72%),
                          linear-gradient(180deg, #16161f, #101018); }
      #hud { position: absolute; inset: 0; opacity: 0; }
      #hud .mini { position: absolute; right: 16px; bottom: 16px; width: 108px; height: 108px;
                   border-radius: 14px; border: 2px solid rgba(255,255,255,.14);
                   background: rgba(255,255,255,.05); }
      #hud .kda { position: absolute; left: 18px; top: 16px; font-size: 30px; font-weight: 700;
                  color: #c8f6dd; font-variant-numeric: tabular-nums; }
      #hud .timer { position: absolute; right: 18px; top: 16px; font-size: 30px; font-weight: 700;
                    color: var(--dim); font-variant-numeric: tabular-nums; }
      #hud .lpbar { position: absolute; left: 18px; right: 140px; bottom: 24px; }
      /* The rank-ups stack inside the screen, which is the "every game" beat. */
      #ups { position: absolute; left: 16px; right: 140px; top: 70px; }
      .up { opacity: 0; display: flex; align-items: center; justify-content: space-between;
            border-radius: 14px; border: 2px solid rgba(52,199,123,.5); background: rgba(10,34,24,.92);
            padding: 11px 16px; margin-bottom: 11px; font-size: 29px; font-weight: 700; color: #c8f6dd; }

      #pName { margin-top: 20px; font-size: 38px; font-weight: 700; color: var(--master); }
      #pLine { margin-top: 7px; font-size: 31px; font-weight: 600; color: var(--dim);
               font-variant-numeric: tabular-nums; }

      #ctx { left: 70px; top: 1298px; width: 940px; z-index: 13; opacity: 0;
             display: flex; gap: 14px; justify-content: center; flex-wrap: wrap; }
      /* opacity:0 at rest — the row is revealed as a container, so without this BOTH
         chips painted the moment it appeared and the second one sat under the pause
         button for two seconds before its own cue. */
      #ctx .fx-chip { font-size: 30px; padding: 13px 26px; color: var(--muted); opacity: 0; }
      #pauseBtn { left: 330px; top: 1300px; width: 420px; z-index: 14; opacity: 0;
                  border-radius: 999px; border: 3px solid rgba(255,184,76,.7);
                  background: rgba(44,32,12,.95); color: var(--amber);
                  font-size: 40px; font-weight: 700; letter-spacing: .1em; text-align: center;
                  padding: 20px 0; }
      #ripple { left: 490px; top: 1300px; width: 100px; height: 100px; }

      #duo { left: 190px; top: 560px; width: 700px; z-index: 15; opacity: 0;
             border-radius: 36px; border: 3px solid rgba(165,111,208,.6);
             background: rgba(22,16,30,.96); padding: 36px 34px; text-align: center; }
      #duo b { display: block; font-size: 62px; font-weight: 700; color: var(--master); }
      #duo span { display: block; margin-top: 14px; font-size: 36px; font-weight: 500; color: var(--muted); }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("ring")["css"]

HOOK = TH.hook("ring")["markup"]
HOOK_SCORE = TH.hook("ring")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="phone" class="abs">
          <div id="handset">
            <div id="notch"></div>
            <div id="screen">
              <div id="topRow">
                <div id="chipSlot">
                  <div class="fx-chip live" id="chipLive"><i id="liveDot"></i>LIVE</div>
                  <div class="fx-chip" id="chipPaused"><i></i>PAUSED</div>
                </div>
                <div id="sig">vantaa&rsquo;s screen</div>
              </div>
              <div id="view">
                <div id="hud">
                  <span class="kda">8 / 1 / 6</span><span class="timer">24:11</span>
                  <span class="mini"></span>
                  <div class="fx-bar lpbar"><div class="fill green" id="vFill"></div><div class="gloss"></div></div>
                </div>
                <div id="ups">
                  <div class="up" id="u1"><span>Game 6</span><span>+24 LP</span></div>
                  <div class="up" id="u2"><span>Game 7</span><span>+22 LP</span></div>
                  <div class="up" id="u3"><span>Promoted</span><span>Platinum IV</span></div>
                </div>
              </div>
              <div id="pName">vantaa &middot; Master</div>
              <div id="pLine">playing your account &middot; live</div>
            </div>
          </div>
        </div>

        <div id="ctx" class="abs">
          <div class="fx-chip">On the bus</div>
          <div class="fx-chip">Your name never shows</div>
        </div>
        <div id="pauseBtn" class="abs">PAUSE</div>
        <div id="ripple" class="fx-ring abs" data-layout-ignore></div>

        <div id="duo" class="abs"><b>Or duo</b><span>a Master beside you, your hands on the keyboard</span></div>
"""

SCORE = """        /* ── the part people do not believe ─────────────────────────────── */
        F.up("#phone", W("here") - 0.16, { d: 0.6, y: 90, scale: 0.92 });
        F.pop("#chipLive", W("believe") - 0.12, { from: 0.55, back: 2.6 });
        F.pulse("#liveDot", W("believe") + 0.1, { reps: 10, d: 0.44 });

        /* ── your booster is playing your account right now ──────────────── */
        tl.fromTo("#hud", { opacity: 0 }, { opacity: 1, duration: 0.5, ease: "power2.out",
          immediateRender: false }, W("booster") - 0.14);
        F.fill("#vFill", W("account") - 0.1, 0.74, { d: 2.4, ease: "power1.inOut" });
        F.punch("#phone", W("now") - 0.08, { to: 1.03, d: 0.42 });

        /* ── and this is their screen ────────────────────────────────────── */
        F.flash("#flash", W("screen") - 0.12, { peak: 0.45, d: 0.26 });
        F.punch("#view", W("screen") - 0.08, { to: 1.04, d: 0.44 });
        F.shake("#stage", W("live") - 0.08, 12, 0.36, 2);

        /* ── every game, every rank up, on a bus ─────────────────────────── */
        F.side("#u1", W("every") - 0.14, { dir: 1, dist: 70, d: 0.34 });
        F.side("#u2", W("game") - 0.1, { dir: 1, dist: 70, d: 0.34 });
        F.side("#u3", W("rank") - 0.1, { dir: 1, dist: 70, d: 0.34 });
        F.punch("#u3", W("up") - 0.06, { to: 1.05, d: 0.36 });
        tl.to("#ctx", { opacity: 1, duration: 0.01, immediateRender: false }, W("bus") - 0.3);
        F.pop("#ctx .fx-chip:first-child", W("bus") - 0.2, { from: 0.6, back: 2.4, d: 0.38 });

        /* ── pause it whenever you want ──────────────────────────────────── */
        tl.fromTo("#pauseBtn", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4,
          ease: "power3.out", immediateRender: false }, W("pause") - 0.2);
        /* The tap: a ring out of the button, then the chip replaces itself. */
        F.ring("#ripple", W("want") - 0.14, { to: 3.4, d: 0.7 });
        tl.to("#chipLive", { opacity: 0, duration: 0.14, ease: "none", immediateRender: false },
          W("want") - 0.1);
        tl.fromTo("#chipPaused", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.3,
          ease: "back.out(2)", immediateRender: false }, W("want") + 0.02);
        tl.to("#hud", { opacity: 0.3, duration: 0.4, ease: "power2.inOut", immediateRender: false },
          W("want") + 0.02);
        tl.to("#pauseBtn", { opacity: 0, duration: 0.3, ease: "power2.in", immediateRender: false },
          W("name") - 0.3);
        F.pop("#ctx .fx-chip:last-child", W("name") - 0.14, { from: 0.6, back: 2.4, d: 0.38 });

        /* ── or duo instead ──────────────────────────────────────────────── */
        tl.to(["#phone", "#ctx"], { opacity: 0, y: -160, duration: 0.46, ease: "power2.in",
          immediateRender: false }, W("duo") - 0.34);
        tl.fromTo("#duo", { opacity: 0, y: 70, scale: 0.88 },
          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)",
            immediateRender: false }, W("duo") - 0.06);
        F.punch("#duo", W("play") - 0.08, { to: 1.04, d: 0.4 });
"""
