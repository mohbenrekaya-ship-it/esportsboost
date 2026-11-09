# -*- coding: utf-8 -*-
"""30 · "Same lobby, different player" — the stat bars."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a head-to-head card, you against the player who would do it for you. The film
         moves: two columns arrive -> three "same" rows tick identical -> the one row that is not
         the same, and the bars race -> a cut, and they are on one side of the board -> the screen
         share."""
SUB = "PICK YOUR RANK"
NOTE = "Your hands, or theirs"

STYLE = TH.neon("#ff4d4d", "#4dd2ff", ground="columns") + """
      /* visibility, not opacity: the scene sits under the hook until the hook leaves,
         and only visibility is inherited by the children the layout pass inspects. */
      #vs { left: 70px; top: 452px; width: 940px; z-index: 11; visibility: hidden; }
      #vsHd { display: flex; align-items: center; gap: 20px; opacity: 0; }
      .vcol { flex: 1; text-align: center; border-radius: 28px; border: 3px solid var(--hair);
              background: var(--panel); padding: 24px 16px; }
      .vcol .av { width: 96px; height: 96px; border-radius: 50%; margin: 0 auto 16px;
                  border: 3px solid var(--hair); background: rgba(255,255,255,.05); }
      .vcol .nm { font-size: 38px; font-weight: 700; }
      .vcol .rk { margin-top: 6px; font-size: 30px; font-weight: 700; }
      #vYou { border-color: rgba(255,74,31,.45); }
      #vYou .av { border-color: rgba(255,74,31,.7); background: rgba(255,74,31,.14); }
      #vYou .rk { color: var(--gold); }
      #vThem { border-color: rgba(165,111,208,.55); background: rgba(22,16,30,.9); }
      #vThem .av { border-color: rgba(165,111,208,.8); background: rgba(165,111,208,.16); }
      #vThem .rk { color: var(--master); }
      #vsMark { flex: none; width: 200px; text-align: center; font-size: 44px; font-weight: 700;
                letter-spacing: .06em; color: var(--dim); }

      .srow { display: flex; align-items: center; gap: 20px; margin-top: 18px; opacity: 0; }
      /* The middle label gets its own ground. Bare text wedged between two opaque
         panels reads to the checker as text sitting under one of them. */
      .srow .k { flex: none; width: 200px; white-space: nowrap; text-align: center; font-size: 28px; font-weight: 700;
                 letter-spacing: .08em; text-transform: uppercase; color: var(--dim); order: 2;
                 background: var(--panel); border: 2px solid var(--hair); border-radius: 999px;
                 padding: 12px 0; }
      .srow .a, .srow .b { flex: 1; font-size: 36px; font-weight: 700; border-radius: 20px;
                           border: 2px solid var(--hair); background: var(--panel); padding: 18px 24px; }
      .srow .a { order: 1; text-align: right; } .srow .b { order: 3; text-align: left; }
      .srow.same .a, .srow.same .b { color: var(--muted); }
      #rDiff .a { color: var(--ink); border-color: rgba(255,74,31,.4); }
      #rDiff .b { color: var(--master); border-color: rgba(165,111,208,.55); background: rgba(22,16,30,.9); }

      /* The bars race: the only row where the two sides are not the same length. */
      #bars2 { margin-top: 26px; opacity: 0; }
      #bars2 .bl { margin-top: 16px; }
      #bars2 .lab { display: flex; justify-content: space-between; font-size: 29px;
                    font-weight: 700; color: var(--dim); margin-bottom: 9px; }
      #bars2 .fx-bar { height: 28px; }
      #bYouF.fill { background: linear-gradient(90deg, #e0ac3e, #ff8a3d); }
      #bThemF.fill { background: linear-gradient(90deg, #a56fd0, #c79ae8); }

      #one { left: 70px; top: 1150px; width: 940px; text-align: center; z-index: 12; opacity: 0;
             font-size: 56px; font-weight: 700; }
      #one i { font-style: normal; color: var(--ember); }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("bars")["css"] + B.PHONE_STYLE

HOOK = TH.hook("bars")["markup"]
HOOK_SCORE = TH.hook("bars")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="22" data-layout-ignore></div>

        <div id="vs" class="abs">
          <div id="vsHd">
            <div id="vYou" class="vcol"><div class="av"></div><div class="nm">You</div><div class="rk">Gold IV</div></div>
            <div id="vsMark">VS</div>
            <div id="vThem" class="vcol"><div class="av"></div><div class="nm">vantaa</div><div class="rk">Master</div></div>
          </div>

          <div class="srow same" id="s1"><span class="a">Ahri</span><span class="k">champion</span><span class="b">Ahri</span></div>
          <div class="srow same" id="s2"><span class="a">14.22</span><span class="k">patch</span><span class="b">14.22</span></div>
          <div class="srow same" id="s3"><span class="a">Solo queue</span><span class="k">lobby</span><span class="b">Solo queue</span></div>
          <div class="srow" id="rDiff"><span class="a">3 seasons</span><span class="k">games</span><span class="b">years of them</span></div>

          <div id="bars2">
            <div class="bl">
              <div class="lab"><span>You</span><span>49% win rate</span></div>
              <div class="fx-bar"><div class="fill" id="bYouF"></div><div class="gloss"></div></div>
            </div>
            <div class="bl">
              <div class="lab"><span>vantaa</span><span>Master</span></div>
              <div class="fx-bar"><div class="fill" id="bThemF"></div><div class="gloss"></div></div>
            </div>
          </div>
        </div>

        <div id="one" class="abs">Put them on <i>your side</i>.</div>

""" + B.phone_body(line="Game 3 &middot; 24 min &middot; +23 LP",
                   label="Every game, <i>live on your phone</i>")

SCORE = """        tl.to("#vs", { visibility: "visible", duration: 0.01,
          immediateRender: false }, Ls[1] - 0.3);
        /* ── you, against the player who would do it for you ─────────────── */
        F.pop("#vsHd", W("you") - 0.14, { from: 0.8, back: 1.8, d: 0.46 });
        F.pop("#vsMark", W("against") - 0.08, { from: 0.4, back: 2.6, d: 0.36 });

        /* ── same, same, same ────────────────────────────────────────────── */
        F.side("#s1", W("same") - 0.14, { dir: -1, dist: 50, d: 0.34 });
        F.side("#s2", W("same", 8.1) - 0.14, { dir: 1, dist: 50, d: 0.34 });
        F.side("#s3", W("same", 9.2) - 0.14, { dir: -1, dist: 50, d: 0.34 });

        /* ── and the one thing that is not ───────────────────────────────── */
        F.up("#rDiff", W("difference") - 0.16, { d: 0.44, y: 30 });
        tl.to("#bars2", { opacity: 1, duration: 0.01, immediateRender: false }, W("years") - 0.24);
        F.fill("#bYouF", W("years") - 0.14, 0.49, { d: 0.9 });
        F.fill("#bThemF", W("master") - 0.14, 1, { d: 0.9 });
        F.punch("#vThem", W("master") - 0.06, { to: 1.05, d: 0.42 });
        F.shake("#stage", W("rank") - 0.08, 13, 0.36, 3);

        /* ── the cut: put them on your side ──────────────────────────────── */
        tl.to(["#s1", "#s2", "#s3", "#rDiff", "#bars2"], { opacity: 0, duration: 0.16,
          ease: "none", immediateRender: false }, W("put") - 0.34);
        F.flash("#flash", W("put") - 0.2, { peak: 0.9, d: 0.26 });
        F.bars("#bars", W("put") - 0.24, { hold: 0.22 });
        F.speed("#speed", W("put") - 0.1, { d: 0.6, peak: 0.7 });
        F.punch("#stage", W("put") - 0.1, { to: 1.08, d: 0.5 });
        /* They cross the board: the VS mark goes and the two columns close up. */
        tl.to("#vsMark", { opacity: 0, scale: 0.5, duration: 0.3, ease: "power2.in",
          immediateRender: false }, W("put") - 0.06);
        tl.to("#vThem", { x: -112, duration: 0.6, ease: "power3.inOut", immediateRender: false },
          W("put") + 0.02);
        tl.to("#vYou", { x: 0, duration: 0.6, ease: "power3.inOut", immediateRender: false },
          W("put") + 0.02);
        tl.to("#vThem", { borderColor: "rgba(52,199,123,.6)", duration: 0.5,
          immediateRender: false }, W("account") - 0.1);
        F.up("#one", W("account") - 0.14, { d: 0.44, y: 28 });
        F.punch("#one", W("duo") - 0.08, { to: 1.05, d: 0.38 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to(["#vs", "#one"], { opacity: 0, y: -180, duration: 0.46, ease: "power2.in",
          immediateRender: false }, W("watch", 19.8) - 0.3);
""" + B.phone_score('W("watch", 19.8) - 0.06', 'W("live", 21.0) - 0.1', 'W("watch", 19.8) + 0.16')
