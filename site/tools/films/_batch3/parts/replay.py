# -*- coding: utf-8 -*-
"""24 · "Scrub it back" — the replay."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a replay scrubber. The film moves: the timeline draws -> the playhead finds
         minute four, where he left, and minute twenty, the surrender -> it scrubs back and forth and
         ends the same way every time -> a cut -> the screen share -> and this one closes on DUO
         rather than on the phone, because that is the order its last line takes."""
SUB = "PICK YOUR RANK"
NOTE = "Same account, your hands on the keyboard"

STYLE = TH.neon("#ff6ad5", "#00e5ff", ground="mesh") + """
      #player { left: 70px; top: 452px; width: 940px; z-index: 11; opacity: 0;
                border-radius: 34px; border: 3px solid var(--hair); background: var(--panel);
                padding: 26px; }
      #screenArea { height: 388px; border-radius: 22px; border: 2px solid #23232f; position: relative;
                    overflow: hidden; background: linear-gradient(170deg, #15151f, #0c0c13); }
      #screenArea .vg { position: absolute; inset: 0;
                        background: radial-gradient(420px 260px at 46% 38%, rgba(95,147,222,.16), transparent 72%); }
      #sStamp { position: absolute; left: 50%; top: 50%; width: 400px; margin: -56px 0 0 -200px;
                opacity: 0; text-align: center; font-size: 66px; font-weight: 700; letter-spacing: .16em;
                color: #ffd9d3; background: rgba(60,20,16,.94); border: 4px solid rgba(224,87,79,.75);
                border-radius: 18px; padding: 12px 0; transform: rotate(-5deg); }

      #scrub { position: relative; margin-top: 24px; height: 26px; border-radius: 999px;
               background: #16161f; border: 2px solid var(--hair); }
      #scrubSeen { position: absolute; left: 0; top: 0; bottom: 0; width: 100%;
                   transform: scaleX(0); transform-origin: 0 50%; border-radius: 999px;
                   background: linear-gradient(90deg, #ff6a3d, #ff4a1f); }
      #head { position: absolute; top: -13px; left: 0; width: 10px; height: 48px; border-radius: 6px;
              background: #f4f1ec; box-shadow: 0 0 18px rgba(255,255,255,.55); }
      .mk { position: absolute; top: -8px; width: 20px; height: 38px; border-radius: 6px; opacity: 0;
            background: rgba(224,87,79,.9); }
      #mk4 { left: 20%; } #mk20 { left: 76%; }
      #marks { position: relative; margin-top: 18px; height: 72px; }
      .mlab { position: absolute; top: 0; opacity: 0; text-align: center; width: 300px;
              font-size: 29px; font-weight: 700; color: #ffd9d3;
              background: rgba(40,14,12,.9); border: 2px solid rgba(224,87,79,.5);
              border-radius: 14px; padding: 11px 0; }
      #lab4 { left: 20px; } #lab20 { right: 20px; left: auto; }

      #again { left: 70px; top: 1024px; width: 940px; text-align: center; z-index: 12; opacity: 0;
               font-size: 46px; font-weight: 600; color: var(--muted); }
      #again b { color: var(--ink); }
      #ways { top: 980px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("scan")["css"] + B.WAYS_STYLE + B.PHONE_STYLE

HOOK = TH.hook("scan")["markup"]
HOOK_SCORE = TH.hook("scan")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="22" data-layout-ignore></div>

        <div id="player" class="abs">
          <div id="screenArea">
            <div class="vg" data-layout-ignore></div>
            <div id="sStamp">DEFEAT</div>
          </div>
          <div id="scrub">
            <div id="scrubSeen"></div>
            <div id="mk4" class="mk"></div><div id="mk20" class="mk"></div>
            <div id="head"></div>
          </div>
          <div id="marks">
            <div id="lab4" class="mlab">minute 4 &middot; left the keyboard</div>
            <div id="lab20" class="mlab">minute 20 &middot; surrender</div>
          </div>
        </div>

        <div id="again" class="abs">Watch it back a <b>hundred times</b>. Same ending.</div>

""" + B.ways_body(duo="beside them, your hands", solo="while you sleep") + "\n\n" + \
    B.phone_body(line="Game 1 &middot; 24 min &middot; +22 LP",
                 label="Live, <i>on your phone</i>")

SCORE = """        /* ── the replay ──────────────────────────────────────────────────── */
        F.up("#player", W("scrub") - 0.16, { d: 0.55, y: 44, scale: 0.95 });
        /* The playhead and the seen-bar move together: one is the other's edge. */
        const seek = (frac, t, d) => {
          tl.to("#head", { x: 884 * frac, duration: d, ease: "power2.inOut",
            immediateRender: false }, t);
          tl.to("#scrubSeen", { scaleX: frac, duration: d, ease: "power2.inOut",
            immediateRender: false }, t);
        };

        /* ── minute four, and minute twenty ──────────────────────────────── */
        seek(0.2, W("minute") - 0.14, 0.5);
        F.pop("#mk4", W("four") - 0.1, { from: 0.3, back: 2.6, d: 0.3 });
        F.up("#lab4", W("walks") - 0.12, { d: 0.4, y: 20 });
        seek(0.76, W("minute", 8.8) - 0.14, 0.6);
        F.pop("#mk20", W("twenty") - 0.1, { from: 0.3, back: 2.6, d: 0.3 });
        F.up("#lab20", W("surrender") - 0.12, { d: 0.4, y: 20 });
        tl.fromTo("#sStamp", { opacity: 0, scale: 1.5, rotate: -5 },
          { opacity: 1, scale: 1, rotate: -5, duration: 0.38, ease: "back.out(2)",
            immediateRender: false }, W("vote") - 0.1);
        F.shake("#stage", W("vote") - 0.08, 20, 0.46, 3);

        /* ── a hundred times, and it ends the same way ───────────────────── */
        F.up("#again", W("hundred") - 0.16, { d: 0.44, y: 26 });
        /* Three hard scrubs back and forth. The stamp never leaves: that is the line. */
        seek(0.12, W("watch") - 0.1, 0.3);
        seek(0.9, W("watch") + 0.25, 0.34);
        seek(0.18, W("hundred") + 0.1, 0.3);
        seek(0.94, W("times") - 0.02, 0.32);
        seek(0.3, W("times") + 0.34, 0.28);
        seek(1.0, W("ends") - 0.06, 0.36);
        F.flash("#flash", W("same") - 0.1, { peak: 0.4, d: 0.24 });
        F.punch("#sStamp", W("same") - 0.08, { to: 1.1, d: 0.4 });
        F.shake("#stage", W("way") - 0.08, 16, 0.4, 8);

        /* ── the cut ─────────────────────────────────────────────────────── */
        F.flash("#flash", W("stop") - 0.14, { peak: 0.94, d: 0.28 });
        F.bars("#bars", W("stop") - 0.18, { hold: 0.24 });
        F.speed("#speed", W("stop") - 0.08, { d: 0.6, peak: 0.7 });
        tl.to(["#player", "#again"], { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, W("stop") - 0.1);
        F.punch("#stage", W("stop") - 0.08, { to: 1.1, d: 0.5 });

        /* ── the screen share, and then duo ──────────────────────────────── */
""" + B.phone_score('W("verified") - 0.1', 'W("live") - 0.1', 'W("watch", 19.0) + 0.06') + """
        /* This film's last line is the duo one, so the phone leaves and the cards close
           it — the batch's order, not its usual arrangement. */
        tl.to(["#phone", "#pLabel"], { opacity: 0, y: -180, duration: 0.44, ease: "power2.in",
          immediateRender: false }, W("duo") - 0.34);
        F.pop("#wDuo", W("duo") - 0.08, { from: 0.72, back: 2.4, d: 0.46 });
        F.pop("#wSolo", W("duo") + 0.34, { from: 0.72, back: 2.4, d: 0.46 });
        F.punch("#wDuo", W("hands") - 0.08, { to: 1.05, d: 0.4 });
"""
