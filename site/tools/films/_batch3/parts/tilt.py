# -*- coding: utf-8 -*-
"""22 · "Tilt" — the meter."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a tilt meter beside the chat that is filling it. The film moves: the chat
         lands line by line and the meter climbs with it -> it maxes and the frame floods red ->
         a cut, and the meter empties -> the evenings come back -> the two ways out -> the screen
         share. The meter is on screen the whole time: everything else is what moves it."""
SUB = "PICK YOUR RANK"
NOTE = "Your account either way"

STYLE = TH.neon("#ff2a2a", "#ff8a00", ground="mesh") + """
      #chat { left: 70px; top: 456px; width: 616px; z-index: 11; }
      .cr { opacity: 0; background: var(--panel); border: 2px solid var(--hair);
            border-left: 6px solid var(--hair); border-radius: 18px;
            padding: 18px 22px; margin-bottom: 16px; font-size: 32px; font-weight: 500;
            color: var(--muted); }
      .cr b { display: block; font-size: 29px; font-weight: 700; letter-spacing: .1em;
              text-transform: uppercase; color: var(--dim); margin-bottom: 7px; }
      .cr.hot { border-left-color: var(--red); color: #ffd9d3; background: rgba(40,14,12,.86); }
      .cr.hot b { color: rgba(255,217,211,.72); }

      /* The meter. scaleY off the bottom edge, so it fills like a gauge. */
      #meter { left: 732px; top: 456px; width: 278px; z-index: 11; opacity: 0; }
      #mTube { position: relative; height: 560px; border-radius: 28px; overflow: hidden;
               border: 3px solid var(--hair); background: #13131d; }
      #mFill { position: absolute; left: 0; right: 0; bottom: 0; top: 0;
               transform: scaleY(0); transform-origin: 50% 100%;
               background: linear-gradient(180deg, #e0574f, #ff8a3d 55%, #e0ac3e); }
      #mFillGood { position: absolute; left: 0; right: 0; bottom: 0; top: 0;
                   transform: scaleY(0); transform-origin: 50% 100%;
                   background: linear-gradient(180deg, #7ff0b4, #34c77b); }
      #mTube i { position: absolute; left: 0; right: 0; height: 2px; background: rgba(255,255,255,.1); display: block; }
      #mLab { margin-top: 18px; text-align: center; font-size: 34px; font-weight: 700;
              letter-spacing: .18em; text-transform: uppercase; color: var(--dim); }
      #mPct { margin-top: 4px; text-align: center; font-size: 56px; font-weight: 700;
              color: var(--red); display: flex; justify-content: center; }

      /* The flood. A veil rather than the shared white flash: the colour is the point. */
      #redVeil { position: absolute; inset: 0; z-index: 30; opacity: 0; pointer-events: none;
                 background: radial-gradient(120% 90% at 50% 50%, rgba(224,87,79,.30), rgba(130,24,18,.62)); }
      #noSay { left: 70px; top: 1104px; width: 940px; text-align: center; z-index: 32; opacity: 0;
               font-size: 92px; font-weight: 700; letter-spacing: -.01em; color: #ffd9d3; }

      #back { left: 70px; top: 1104px; width: 940px; text-align: center; z-index: 12; opacity: 0; }
      #backFig { font-size: 120px; font-weight: 700; line-height: .9; color: var(--green);
                 display: inline-flex; }
      #backLab { margin-top: 8px; font-size: 36px; font-weight: 600; color: var(--muted); }
      #ways { top: 1104px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("glitch")["css"] + B.WAYS_STYLE + B.PHONE_STYLE

HOOK = TH.hook("glitch")["markup"]
HOOK_SCORE = TH.hook("glitch")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="chat" class="abs">
          <div class="cr hot" id="c1"><b>minute 4</b>"jungler diff, report"</div>
          <div class="cr hot" id="c2"><b>minute 5</b>"i'm done, not playing this"</div>
          <div class="cr hot" id="c3"><b>minute 7</b>afk</div>
          <div class="cr" id="c4"><b>minute 19</b>surrender vote passed</div>
        </div>

        <div id="meter" class="abs">
          <div id="mTube">
            <div id="mFill"></div>
            <div id="mFillGood"></div>
            <i style="top:25%"></i><i style="top:50%"></i><i style="top:75%"></i>
          </div>
          <div id="mLab">Tilt</div>
          <div id="mPct"><span class="fx-odo" data-fx-odo="98" data-fx-wraps="2"></span></div>
        </div>

        <div id="redVeil" data-layout-ignore></div>
        <div id="noSay" class="abs">You never had a say.</div>

        <div id="back" class="abs">
          <span id="backFig" class="fx-odo" data-fx-odo="28" data-fx-wraps="2"></span>
          <div id="backLab">evenings back, and the rank with them</div>
        </div>

""" + B.ways_body(duo="beside you, your hands", solo="while you sleep") + "\n\n" + \
    B.phone_body(line="Game 3 &middot; 22 min &middot; +21 LP",
                 label="Watch it, <i>instead of living it</i>")

SCORE = """        /* Frame 0: the meter is already there behind the hook, ghosted and empty. */
        gsap.set("#meter", { opacity: 0 });

        /* ── the feeling ─────────────────────────────────────────────────── */
        tl.to("#meter", { opacity: 1, duration: 0.5, ease: "power3.out", immediateRender: false },
          W("feeling") - 0.2);

        /* ── minute four ─────────────────────────────────────────────────── */
        /* Every chat line drives the meter, so the gauge and the abuse are one move. */
        F.side("#c1", W("flames") - 0.16, { dir: -1, dist: 70, d: 0.4 });
        F.fill2("#mFill", W("flames") - 0.12, 0.3);
        F.side("#c2", W("jungler") - 0.12, { dir: -1, dist: 70, d: 0.4 });
        F.fill2("#mFill", W("jungler") - 0.08, 0.46, 0.3);
        F.side("#c3", W("stops") - 0.12, { dir: -1, dist: 70, d: 0.4 });
        F.fill2("#mFill", W("stops") - 0.08, 0.62, 0.46);
        F.shake("#stage", W("playing") - 0.08, 13, 0.36, 2);

        /* ── you never had a say ─────────────────────────────────────────── */
        F.fill2("#mFill", W("tilted") - 0.1, 0.78, 0.62);
        F.side("#c4", W("lost") - 0.14, { dir: -1, dist: 70, d: 0.4 });
        F.fill2("#mFill", W("tilted", 13.0) - 0.1, 1, 0.78, 0.5);
        tl.to("#mPct", { opacity: 1, duration: 0.01, immediateRender: false }, W("tilted", 13.0) - 0.1);
        F.odo("#mPct .fx-odo", W("tilted", 13.0) - 0.06, { d: 0.9, stagger: 0.07 });
        /* The flood: a red veil and the hardest shake in the film. */
        tl.to("#redVeil", { opacity: 1, duration: 0.3, ease: "power2.out", immediateRender: false },
          W("never") - 0.14);
        F.shake("#stage", W("never") - 0.12, 30, 0.66, 6);
        F.slam("#noSay", W("never") - 0.08, { from: 2.2, d: 0.4 });
        F.punch("#stage", W("say") - 0.08, { to: 1.08, d: 0.44 });

        /* ── the cut: the rank without the evenings ──────────────────────── */
        F.flash("#flash", W("rank") - 0.14, { peak: 0.94, d: 0.3 });
        F.bars("#bars", W("rank") - 0.18, { hold: 0.24 });
        F.speed("#speed", W("rank") - 0.08, { d: 0.6, peak: 0.7 });
        tl.to(["#redVeil", "#noSay", "#chat"], { opacity: 0, duration: 0.16, ease: "none",
          immediateRender: false }, W("rank") - 0.1);
        F.punch("#stage", W("rank") - 0.08, { to: 1.1, d: 0.5 });
        /* The meter empties and comes back green — same tube, other colour. */
        tl.to("#mFill", { opacity: 0, duration: 0.2, ease: "none", immediateRender: false },
          W("rank") - 0.04);
        tl.to("#mPct", { opacity: 0, duration: 0.2, ease: "none", immediateRender: false },
          W("rank") - 0.04);
        tl.to("#mLab", { color: "#34c77b", duration: 0.4, immediateRender: false }, W("rank") + 0.1);
        F.fill2("#mFillGood", W("without") - 0.1, 0.1, 0, 1.0);

        tl.to("#back", { opacity: 1, duration: 0.01, immediateRender: false }, W("evenings") - 0.26);
        F.odo("#backFig", W("evenings") - 0.2, { d: 0.9, stagger: 0.07 });
        F.up("#backLab", W("evenings") + 0.16, { d: 0.42, y: 24 });

        /* ── the two ways out ────────────────────────────────────────────── */
        tl.to("#back", { opacity: 0, y: -60, duration: 0.36, ease: "power2.in",
          immediateRender: false }, W("duos") - 0.5);
        F.pop("#wDuo", W("duos") - 0.14, { from: 0.72, back: 2.4, d: 0.46 });
        F.pop("#wSolo", W("duos") + 0.3, { from: 0.72, back: 2.4, d: 0.46 });
        F.punch("#wDuo", W("account") - 0.08, { to: 1.05, d: 0.4 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to(["#chat", "#meter", "#ways"], { opacity: 0, y: -190, duration: 0.5,
          ease: "power2.inOut", immediateRender: false }, W("watch") - 0.36);
""" + B.phone_score('W("watch") - 0.12', 'W("live") - 0.1', 'W("watch") + 0.12')
