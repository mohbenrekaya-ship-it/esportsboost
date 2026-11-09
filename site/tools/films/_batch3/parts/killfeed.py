# -*- coding: utf-8 -*-
"""14 · "The feed nobody posts" — the killfeed."""
import themes as TH

PLACE = """THE PLACE: a game HUD's killfeed, five rows deep. The film moves: the feed runs
         -> your two deaths slam in red, with hit markers and LP coming off -> the season's ledger,
         the rank glitching because it has not moved -> a hard cut -> the same feed in green
         -> the screen share."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"

STYLE = TH.neon("#ff2d55", "#ffd166", ground="bars") + """
      /* ── the HUD ─────────────────────────────────────────────────────────── */
      #hud { left: 70px; top: 452px; width: 940px; display: flex; align-items: center;
             justify-content: space-between; z-index: 10; opacity: 0; }
      #hudL { font-size: 30px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
              color: var(--dim); }
      #hudR { font-size: 30px; font-weight: 700; letter-spacing: .1em; color: var(--muted);
              font-variant-numeric: tabular-nums; }

      /* Your LP, under the HUD. The two deaths drain it, so the killfeed rows are not
         the only thing on screen paying for them. */
      #lpRow { left: 70px; top: 512px; width: 940px; z-index: 10; opacity: 0; }
      #lpHead { display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 12px; }
      #lpRank { font-size: 34px; font-weight: 700; color: var(--gold); }
      #lpVal { font-size: 32px; font-weight: 700; color: var(--muted); font-variant-numeric: tabular-nums; }
      #lpRow .fx-bar { height: 30px; }

      /* The feed: a right-aligned column, exactly where a game puts it. Five rows deep,
         because a two-row feed reads as a caption and a five-row one reads as a HUD. */
      #feed { left: 70px; top: 630px; width: 940px; display: flex; flex-direction: column;
              align-items: flex-end; gap: 16px; z-index: 12; }
      #feed .fx-kill { font-size: 36px; padding: 18px 28px; }
      #feed .fx-kill .ic { width: 40px; height: 40px; }
      #feed .who { font-weight: 700; }
      #feed .bad .who { color: #ffd9d3; }
      #feed .arrow { font-weight: 700; font-size: 38px; color: var(--dim); }
      #feed .bad .arrow { color: var(--red); }

      /* Centred on the two rows that die — rows are right-aligned and 100px apart. */
      #hit1 { left: 718px; top: 682px; } #hit2 { left: 718px; top: 982px; }
      #d1 { left: 300px; top: 744px; } #d2 { left: 290px; top: 1032px; }

      /* ── the season's ledger ─────────────────────────────────────────────── */
      #ledger { left: 70px; top: 1176px; width: 940px; z-index: 11; opacity: 0;
                display: flex; align-items: center; gap: 28px; }
      #lLeft { flex: 1; }
      #lFig { font-size: 156px; font-weight: 700; line-height: .88; letter-spacing: -.055em;
              color: var(--ink); display: inline-flex; }
      #lSub { margin-top: 4px; font-size: 36px; font-weight: 600; color: var(--muted); }

      /* The rank that has not moved. .fx-rgb + .fx-mosh do the refusing. */
      #rank { position: relative; width: 400px; flex: none; z-index: 11; opacity: 0;
              background: var(--panel); border: 2px solid var(--hair); border-radius: 36px;
              padding: 26px 18px; text-align: center; }
      /* position+z-index so the mosh slices tear the ground BEHIND these, not over them. */
      #rkName { position: relative; z-index: 1; font-size: 72px; font-weight: 700;
                color: var(--gold); display: inline-block; }
      #rkNote { position: relative; z-index: 1; margin-top: 10px; font-size: 31px; font-weight: 700;
                letter-spacing: .14em; text-transform: uppercase; color: var(--red); }
      /* TWO mosh layers, driven once each. One layer glitched twice left the first
         call's x tail running 45ms past the second call's end, so the second never
         showed — and overwrite:"auto" is not the fix here, because killing tweens in
         a timeline the renderer seeks backwards through does not come back. */
      #mosh1, #mosh2 { position: absolute; inset: 0; border-radius: 36px; overflow: hidden;
                       background: var(--panel); }

      /* ── the feed, in green ──────────────────────────────────────────────── */
      #good { left: 70px; top: 436px; width: 940px; display: flex; flex-direction: column;
              align-items: flex-end; gap: 16px; z-index: 12; }
      #good .fx-kill { font-size: 36px; padding: 18px 28px; }
      #good .fx-kill .ic { width: 40px; height: 40px; }
      #good .who { color: #c8f6dd; font-weight: 700; }
      #good .arrow { color: var(--green); font-weight: 700; font-size: 38px; }
      #gRing { left: 690px; top: 358px; width: 240px; height: 240px; }

      /* The two ways out, as a pair of HUD cards. */
      #ways { left: 70px; top: 812px; width: 940px; display: flex; gap: 24px; z-index: 12; }
      .way { flex: 1; opacity: 0; background: var(--panel); border: 2px solid var(--hair);
             border-radius: 34px; padding: 34px 30px; }
      .way b { display: block; font-size: 52px; font-weight: 700; }
      .way span { display: block; margin-top: 12px; font-size: 32px; font-weight: 500; color: var(--muted); }
      #wDuo { border-color: rgba(165,111,208,.5); } #wDuo b { color: var(--master); }
      #wSolo { border-color: rgba(255,74,31,.45); } #wSolo b { color: var(--ember-lit); }
      #call { left: 70px; top: 1152px; width: 940px; text-align: center; z-index: 12; opacity: 0;
              font-size: 86px; font-weight: 700; letter-spacing: -.01em; }
      #call i { font-style: normal; color: var(--ember); }

      /* ── the screen share ───────────────────────────────────────────────── */
      #phone { left: 258px; top: 448px; width: 564px; z-index: 14; opacity: 0; }
      #handset { position: relative; border-radius: 58px; background: #0b0b12; border: 6px solid #2b2b38;
                 padding: 24px 18px; box-shadow: 0 30px 70px rgba(0,0,0,.6); }
      #notch { width: 140px; height: 12px; border-radius: 999px; background: #22222e; margin: 0 auto 18px; }
      #screen { border-radius: 34px; border: 2px solid #23232f; padding: 22px 20px 24px;
                background: linear-gradient(180deg, #141420, #0d0d15); }
      #view { margin-top: 18px; height: 430px; border-radius: 22px; border: 2px solid #23232f;
              position: relative; overflow: hidden;
              background: radial-gradient(300px 190px at 38% 30%, rgba(165,111,208,.28), transparent 70%),
                          linear-gradient(180deg, #16161f, #101018); }
      #view .mini { position: absolute; right: 14px; bottom: 14px; width: 86px; height: 86px;
                    border-radius: 12px; border: 2px solid rgba(255,255,255,.14);
                    background: rgba(255,255,255,.05); }
      #view .lpbar { position: absolute; left: 18px; right: 120px; bottom: 22px; }
      #pName { margin-top: 18px; font-size: 36px; font-weight: 700; color: var(--master); }
      #pLine { margin-top: 7px; font-size: 31px; font-weight: 600; color: var(--dim);
               font-variant-numeric: tabular-nums; }
      #pLabel { left: 70px; top: 1234px; width: 940px; text-align: center; z-index: 14; opacity: 0;
                font-size: 50px; font-weight: 700; }
      #pLabel i { font-style: normal; color: var(--green); }

      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("glitch")["css"]

HOOK = TH.hook("glitch")["markup"]
HOOK_SCORE = TH.hook("glitch")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>

        <div id="hud" class="abs">
          <div id="hudL">Ranked solo &middot; duo</div>
          <div id="hudR">GAME 412</div>
        </div>

        <!-- The feed. Three ordinary rows run dim so the two that matter can light up
             red; every row ships in the DOM, because a row written in by script is a
             row the rendered frame does not have. -->
        <div id="lpRow" class="abs">
          <div id="lpHead"><span id="lpRank">Gold IV</span><span id="lpVal">68 LP</span></div>
          <div class="fx-bar"><div class="fill" id="lpFill"></div><div class="gloss"></div></div>
        </div>

        <div id="feed" class="abs">
          <div id="f1" class="fx-kill"><span class="ic"></span><span class="who">mid</span><span class="arrow">&#9656;</span><b>enemy jg</b></div>
          <div id="k1" class="fx-kill bad"><span class="ic"></span><span class="who">jungler</span><span class="arrow">&#9656;</span><b>YOU</b></div>
          <div id="f2" class="fx-kill"><span class="ic"></span><span class="who">enemy mid</span><span class="arrow">&#9656;</span><b>support</b></div>
          <div id="f3" class="fx-kill"><span class="ic"></span><span class="who">enemy adc</span><span class="arrow">&#9656;</span><b>top</b></div>
          <div id="k2" class="fx-kill bad"><span class="ic"></span><span class="who">jungler</span><span class="arrow">&#9656;</span><b>YOU</b></div>
        </div>
        <div id="hit1" class="fx-hit" data-fx-hit data-layout-ignore></div>
        <div id="hit2" class="fx-hit" data-fx-hit data-layout-ignore></div>
        <div id="d1" class="fx-dmg red abs" data-layout-ignore>&minus;18 LP</div>
        <div id="d2" class="fx-dmg red crit abs" data-layout-ignore>&minus;22 LP</div>

        <!-- The ledger. The figure is an odometer: a column of digits translated inside a
             window, so a SEEK lands on a real reading with no callback. -->
        <div id="ledger" class="abs">
          <div id="lLeft">
            <div id="lFig" class="fx-odo" data-fx-odo="400" data-fx-wraps="2"></div>
            <div id="lSub">of those, in one season</div>
          </div>
          <div id="rank">
          <div id="mosh1" class="fx-mosh" data-fx-mosh="7" data-layout-ignore></div>
          <div id="mosh2" class="fx-mosh" data-fx-mosh="9" data-layout-ignore></div>
          <div id="rkName" class="fx-rgb" data-fx-rgb>GOLD IV</div>
          <div id="rkNote">same as March</div>
          </div>
        </div>

        <!-- The same feed, after. Green, and nobody is killing you in it. -->
        <div id="good" class="abs">
          <div id="g1" class="fx-kill good"><span class="ic"></span><span class="who">booster</span><span class="arrow">&#9656;</span><b>CLAIMED YOUR ORDER</b></div>
          <div id="g2" class="fx-kill good"><span class="ic"></span><span class="who">+24 LP</span><span class="arrow">&#9656;</span><b>PROMOTED</b></div>
          <div id="g3" class="fx-kill good"><span class="ic"></span><span class="who">+21 LP</span><span class="arrow">&#9656;</span><b>PROMOTED</b></div>
        </div>
        <div id="gRing" class="fx-ring green abs" data-layout-ignore></div>

        <div id="ways" class="abs">
          <div id="wDuo" class="way"><b>Duo</b><span>beside you, your hands</span></div>
          <div id="wSolo" class="way"><b>Solo</b><span>while you sleep</span></div>
        </div>
        <div id="call" class="abs" data-layout-allow-occlusion>Your <i>call</i>.</div>

        <div id="phone" class="abs">
          <div id="handset">
            <div id="notch"></div>
            <div id="screen">
              <div class="fx-chip live" id="liveChip"><i id="liveDot"></i>LIVE</div>
              <div id="view">
                <div class="mini"></div>
                <div class="fx-bar lpbar"><div class="fill green" id="vFill"></div><div class="gloss"></div></div>
              </div>
              <div id="pName">vantaa &middot; Master</div>
              <div id="pLine">Game 3 &middot; 24 min &middot; +24 LP</div>
            </div>
          </div>
        </div>
        <div id="pLabel" class="abs">Every game, <i>live on your phone</i></div>
"""

SCORE = """        /* Frame 0 is the social thumbnail, so the HUD is already there behind the hook,
           ghosted — an empty lower two thirds under three lines of type is a slide. */
        gsap.set(["#hud", "#feed"], { opacity: 0 });
        gsap.set("#feed .fx-kill", { opacity: 0.5 });

        /* ── the HUD, then the feed nobody posts ──────────────────────────── */
        tl.to("#hud", { opacity: 1, duration: 0.5, ease: "power3.out", immediateRender: false }, Ls[1] - 0.1);
        tl.to("#feed", { opacity: 1, duration: 0.4, ease: "power3.out", immediateRender: false }, W("feed") - 0.12);
        F.up("#lpRow", W("feed") + 0.1, { d: 0.42, y: 20 });
        F.fill("#lpFill", W("feed") + 0.18, 0.68, { d: 0.6 });
        F.lit(["#f1", "#f2", "#f3"], W("feed") - 0.05, { from: 0.5, d: 0.4, stagger: 0.12 });

        /* The two deaths. Each is a killfeed slam + a hit marker + LP coming off + a
           shake: the frame is HIT, not told. */
        F.kill("#k1", W("killed") - 0.14, { stagger: 0 });
        F.hit("#hit1", W("killed") - 0.06);
        F.dmg("#d1", W("killed") + 0.02, { rise: 56 });
        F.shake("#stage", W("killed") - 0.06, 15, 0.4, 2);
        F.fill("#lpFill", W("killed") + 0.04, 0.5, { from: 0.68, d: 0.34, ease: "power3.out" });

        F.kill("#k2", W("twice") - 0.16, { stagger: 0 });
        F.hit("#hit2", W("twice") - 0.08);
        F.dmg("#d2", W("twice") + 0.02, { rise: 70 });
        F.shake("#stage", W("twice") - 0.08, 26, 0.52, 5);
        F.flash("#flash", W("twice") - 0.08, { peak: 0.3, d: 0.18 });
        F.fill("#lpFill", W("twice") + 0.04, 0.28, { from: 0.5, d: 0.34, ease: "power3.out" });

        /* ── what the season came to ──────────────────────────────────────── */
        F.dim("#feed", W("four") - 0.3, { to: 0.13 });
        F.dim(["#hud", "#lpRow"], W("four") - 0.3, { to: 0.1 });
        tl.to("#ledger", { opacity: 1, duration: 0.01, immediateRender: false }, W("four") - 0.28);
        tl.to("#rank", { opacity: 1, duration: 0.01, immediateRender: false }, W("four") - 0.28);
        F.odo("#lFig", W("four") - 0.2, { d: 1.0, stagger: 0.08 });
        F.up("#lSub", W("season") - 0.1, { d: 0.42, y: 26 });

        /* The rank refuses to move: it arrives, then glitches rather than changing. */
        tl.fromTo("#rank", { opacity: 0, y: 36 }, { opacity: 1, y: 0, duration: 0.46,
          ease: "power3.out", immediateRender: false }, W("rank") - 0.18);
        F.rgb("#rkName", W("rank") + 0.3, { amp: 22, n: 7, d: 1.5 });
        F.mosh("#mosh1", W("rank") + 0.34, { d: 0.42, amp: 84, seed: 31 });
        F.mosh("#mosh2", W("started") - 0.06, { d: 0.5, amp: 110, seed: 47 });
        F.shake("#stage", W("started") - 0.06, 12, 0.46, 9);

        /* ── the hard cut: change who is in the lobby ─────────────────────── */
        F.flash("#flash", W("change") - 0.1, { peak: 0.95, d: 0.26 });
        F.bars("#bars", W("change") - 0.14, { hold: 0.26 });
        F.speed("#speed", W("change") - 0.06, { d: 0.6, peak: 0.7 });
        tl.to(["#feed", "#hud", "#lpRow", "#ledger"], { opacity: 0, duration: 0.14,
          ease: "none", immediateRender: false }, W("change") - 0.08);
        F.punch("#stage", W("change") - 0.06, { to: 1.1, d: 0.5 });

        /* ── the same feed, in green ──────────────────────────────────────── */
        F.kill("#g1", W("booster") - 0.16, { stagger: 0, dist: 580 });
        F.kill("#g2", W("climb") - 0.14, { stagger: 0, dist: 580 });
        F.kill("#g3", W("climb") + 0.3, { stagger: 0, dist: 580 });
        F.ring("#gRing", W("climb") + 0.04, { to: 3.4, d: 0.7 });
        F.pop("#ways .way", W("duos") - 0.14, { from: 0.72, back: 2.4, stagger: 0.16, d: 0.44 });
        F.slam("#call", W("call") - 0.12, { from: 2.2, d: 0.38 });
        F.shake("#stage", W("call") - 0.1, 13, 0.34, 13);

        /* ── the screen share: the close of every film in this batch ──────── */
        tl.to(["#good", "#ways", "#call"], { opacity: 0, y: -210, duration: 0.5,
          ease: "power2.inOut", immediateRender: false }, W("watch") - 0.44);
        F.up("#phone", W("watch") - 0.18, { d: 0.56, y: 72, scale: 0.94 });
        F.pop("#liveChip", W("live") - 0.12, { from: 0.55, back: 2.6 });
        F.pulse("#liveDot", W("live") + 0.1, { reps: 4, d: 0.42 });
        F.fill("#vFill", W("live") - 0.1, 0.72, { d: 1.6, ease: "power1.inOut" });
        /* Early enough to clear the read floor: 0.5s + 0.3s a word, and the stage
           fades at tEnd-0.26, so a label hung on W("phone") had 0.58s for six words. */
        F.up("#pLabel", W("watch") + 0.05, { d: 0.45, y: 24 });
"""
