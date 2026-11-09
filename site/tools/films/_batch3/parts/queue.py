# -*- coding: utf-8 -*-
"""23 · "Searching, found, dodged" — the queue."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: the queue dialog. The film moves: searching, found, dodged — twice, and the
         second time faster -> six minutes on the clock and no game -> one finally starts and dies at
         minute four -> a cut, and somebody else is sitting in that queue -> a notification -> the
         screen share. Three states live in one slot and replace each other."""
SUB = "PICK YOUR RANK"
NOTE = "Pick your rank, we climb it"

STYLE = TH.neon("#00e5ff", "#7c4dff", ground="rings") + """
      #qcard { left: 190px; top: 452px; width: 700px; z-index: 12; opacity: 0;
               border-radius: 40px; border: 3px solid var(--hair); background: var(--panel);
               padding: 40px 36px 36px; text-align: center; }
      /* The spinner is one long rotation tween — seek-safe, where a CSS animation
         would be at whatever angle the renderer's clock happened to be on. */
      #spin { width: 128px; height: 128px; margin: 0 auto; border-radius: 50%;
              border: 8px solid rgba(255,255,255,.08); border-top-color: var(--ember); }
      #stateSlot { position: relative; height: 96px; margin-top: 26px; }
      .st { position: absolute; left: 0; right: 0; font-size: 60px; font-weight: 700;
            line-height: 1.1; opacity: 0; }
      #stSearch { color: var(--muted); } #stFound { color: var(--green); } #stDodge { color: var(--red); }
      #qTime { margin-top: 10px; font-size: 44px; font-weight: 700; color: var(--dim);
               display: flex; justify-content: center; }

      #log { left: 190px; top: 900px; width: 700px; z-index: 11; }
      .lg { opacity: 0; display: flex; align-items: center; justify-content: space-between;
            font-size: 30px; font-weight: 600; color: var(--dim); background: var(--panel);
            border: 2px solid var(--hair); border-radius: 16px; padding: 14px 22px; margin-bottom: 12px; }
      .lg b { color: #ffd9d3; font-weight: 700; }

      /* The one game that starts: a bar that fills and then dies at minute four. */
      #match { left: 130px; top: 1120px; width: 820px; z-index: 12; opacity: 0; }
      #matchHd { display: flex; align-items: baseline; justify-content: space-between;
                 margin-bottom: 14px; font-size: 30px; font-weight: 700; color: var(--muted); }
      #match .fx-bar { height: 34px; }
      #mStamp { left: 330px; top: 1192px; width: 420px; z-index: 14; opacity: 0; text-align: center;
                font-size: 54px; font-weight: 700; letter-spacing: .14em; color: #ffd9d3;
                background: rgba(60,20,16,.94); border: 4px solid rgba(224,87,79,.75);
                border-radius: 18px; padding: 10px 0; transform: rotate(-5deg); }

      /* After the cut: the same card, with somebody else in it. */
      #boostRow { left: 190px; top: 900px; width: 700px; z-index: 12; opacity: 0;
                  display: flex; align-items: center; gap: 20px; border-radius: 26px;
                  border: 3px solid rgba(165,111,208,.6); background: rgba(22,16,30,.9);
                  padding: 22px 26px; }
      #boostRow .av { width: 72px; height: 72px; border-radius: 50%; flex: none;
                      border: 3px solid rgba(165,111,208,.8); background: rgba(165,111,208,.16); }
      #boostRow .nm { flex: 1; text-align: left; font-size: 36px; font-weight: 700; }
      #boostRow .rk { font-size: 32px; font-weight: 700; color: var(--master); }

      #ticks { left: 150px; top: 1030px; width: 780px; z-index: 12; }
      .tick { display: flex; align-items: center; gap: 18px; font-size: 36px; font-weight: 600;
              color: var(--muted); margin-top: 20px; opacity: 0; }
      .tick b { width: 42px; height: 42px; border-radius: 50%; flex: none; display: flex;
                align-items: center; justify-content: center; font-size: 25px; font-weight: 700;
                color: #06060a; background: var(--green); }

      #toast { left: 130px; top: 1248px; width: 820px; z-index: 14; opacity: 0;
               display: flex; align-items: center; gap: 20px; border-radius: 26px;
               border: 3px solid rgba(52,199,123,.6); background: rgba(10,34,24,.95); padding: 22px 26px; }
      #toast .ic { width: 58px; height: 58px; border-radius: 16px; flex: none;
                   background: rgba(52,199,123,.3); }
      #toast .tx { text-align: left; font-size: 34px; font-weight: 700; color: #c8f6dd; }
      #toast .tx span { display: block; font-size: 28px; font-weight: 500; color: rgba(200,246,221,.75); margin-top: 5px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("scan")["css"] + B.PHONE_STYLE

HOOK = TH.hook("scan")["markup"]
HOOK_SCORE = TH.hook("scan")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>

        <div id="qcard" class="abs">
          <div id="spin"></div>
          <div id="stateSlot">
            <div id="stSearch" class="st">Searching&hellip;</div>
            <div id="stFound" class="st">Match found</div>
            <div id="stDodge" class="st">Dodged</div>
          </div>
          <div id="qTime"><span class="fx-odo" data-fx-odo="612" data-fx-wraps="2"></span></div>
        </div>

        <div id="log" class="abs">
          <div class="lg" id="g1"><span>Queue 1</span><b>dodged</b></div>
          <div class="lg" id="g2"><span>Queue 2</span><b>dodged</b></div>
          <div class="lg" id="g3"><span>Six minutes</span><b>0 games</b></div>
        </div>

        <div id="match" class="abs">
          <div id="matchHd"><span>Game 1</span><span>minute 4</span></div>
          <div class="fx-bar"><div class="fill" id="mFill"></div><div class="gloss"></div></div>
        </div>
        <div id="mStamp" class="abs">SURRENDER</div>

        <div id="boostRow" class="abs">
          <span class="av"></span><span class="nm">vantaa is in the queue</span><span class="rk">Master</span>
        </div>

        <div id="ticks" class="abs">
          <div class="tick" id="k1"><b>&#10003;</b>Your own account</div>
          <div class="tick" id="k2"><b>&#10003;</b>Your region</div>
          <div class="tick" id="k3"><b>&#10003;</b>Your normal hours</div>
        </div>

        <div id="toast" class="abs">
          <span class="ic"></span>
          <span class="tx">Your order is done<span>Diamond IV &middot; 14 games</span></span>
        </div>

""" + B.phone_body(line="Game 9 &middot; 23 min &middot; promoted",
                   label="Watch every game, <i>live</i>")

SCORE = """        /* Frame 0: the card is already there behind the hook, ghosted. */
        gsap.set("#qcard", { opacity: 0 });
        /* One long rotation: a CSS animation would render at whatever angle the
           renderer's wall clock happened to be on, which is not the same film twice. */
        tl.fromTo("#spin", { rotate: 0 }, { rotate: 360 * 9, duration: 14, ease: "none",
          immediateRender: false }, Ls[1] - 0.2);

        /* ── searching, found, dodged ────────────────────────────────────── */
        tl.to("#qcard", { opacity: 1, duration: 0.45, ease: "power3.out", immediateRender: false },
          Ls[1] - 0.2);
        /* Each state REPLACES the one before it; none is ever written in by script. */
        const state = (show, hide, t) => {
          tl.to(hide, { opacity: 0, y: -18, duration: 0.16, ease: "power2.in",
            immediateRender: false }, t - 0.1);
          tl.fromTo(show, { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.24,
            ease: "power3.out", immediateRender: false }, t);
        };
        state("#stSearch", "#stFound, #stDodge", W("searching") - 0.1);
        state("#stFound", "#stSearch", W("found") - 0.08);
        state("#stDodge", "#stFound", W("dodged") - 0.08);
        F.shake("#stage", W("dodged") - 0.06, 15, 0.36, 2);
        F.side("#g1", W("dodged") + 0.1, { dir: 1, dist: 60, d: 0.34 });

        state("#stSearch", "#stDodge", W("searching", 6.6) - 0.08);
        state("#stFound", "#stSearch", W("found", 7.5) - 0.08);
        state("#stDodge", "#stFound", W("dodged", 8.3) - 0.08);
        F.shake("#stage", W("dodged", 8.3) - 0.06, 20, 0.42, 4);
        F.side("#g2", W("dodged", 8.3) + 0.1, { dir: 1, dist: 60, d: 0.34 });

        /* ── six minutes, no game ────────────────────────────────────────── */
        F.odo("#qTime .fx-odo", W("six") - 0.14, { d: 1.0, stagger: 0.08 });
        F.side("#g3", W("minutes") - 0.1, { dir: 1, dist: 60, d: 0.36 });
        F.punch("#g3", W("game") - 0.08, { to: 1.04, d: 0.36 });

        /* ── one finally starts, and dies at minute four ─────────────────── */
        tl.to("#log", { opacity: 0.2, duration: 0.4, ease: "power2.inOut", immediateRender: false },
          W("starts") - 0.3);
        F.up("#match", W("starts") - 0.16, { d: 0.44, y: 30 });
        F.fill("#mFill", W("starts") - 0.06, 0.26, { d: 1.5, ease: "power1.out" });
        F.flash("#flash", W("over") - 0.12, { peak: 0.45, d: 0.26 });
        tl.fromTo("#mStamp", { opacity: 0, scale: 1.6, rotate: -5 },
          { opacity: 1, scale: 1, rotate: -5, duration: 0.4, ease: "back.out(2)",
            immediateRender: false }, W("over") - 0.1);
        F.shake("#stage", W("over") - 0.08, 24, 0.52, 7);

        /* ── the cut: somebody else sits in that queue ───────────────────── */
        F.flash("#flash", W("somebody") - 0.14, { peak: 0.94, d: 0.28 });
        F.bars("#bars", W("somebody") - 0.18, { hold: 0.24 });
        F.speed("#speed", W("somebody") - 0.08, { d: 0.6, peak: 0.7 });
        tl.to(["#log", "#match", "#mStamp"], { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, W("somebody") - 0.1);
        F.punch("#stage", W("somebody") - 0.08, { to: 1.09, d: 0.5 });
        state("#stSearch", "#stDodge", W("somebody") + 0.06);
        tl.to("#stSearch", { color: "#a56fd0", duration: 0.4, immediateRender: false },
          W("somebody") + 0.1);
        F.up("#boostRow", W("queue") - 0.14, { d: 0.46, y: 34 });

        /* ── what it runs under ─────────────────────────────────────────── */
        tl.to("#boostRow", { opacity: 0, y: -40, duration: 0.3, ease: "power2.in",
          immediateRender: false }, W("account") - 0.5);
        F.side("#k1", W("account") - 0.14, { dir: -1, dist: 60, d: 0.42 });
        F.side("#k2", W("region") - 0.14, { dir: -1, dist: 60, d: 0.42 });
        F.side("#k3", W("normal") - 0.14, { dir: -1, dist: 60, d: 0.42 });

        /* ── the notification ────────────────────────────────────────────── */
        tl.fromTo("#toast", { opacity: 0, y: 70, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.46, ease: "back.out(1.8)",
            immediateRender: false }, W("notification") - 0.14);
        F.punch("#toast", W("done") - 0.08, { to: 1.04, d: 0.36 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to(["#qcard", "#ticks", "#toast"], { opacity: 0, y: -200, duration: 0.5,
          ease: "power2.inOut", immediateRender: false }, W("watch") - 0.36);
""" + B.phone_score('W("watch") - 0.12', 'W("live") - 0.1', 'W("watch") + 0.14')
