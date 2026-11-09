# -*- coding: utf-8 -*-
"""28 · "Mute all" — the chat."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: the in-game chat, filling from the bottom the way it actually does. The film
         moves: the rows arrive and the column scrolls -> a surrender vote -> the season's numbers
         over it -> MUTE ALL slams and the whole thing greys and leaves -> the two ways out -> the
         screen share."""
SUB = "PICK YOUR RANK"
NOTE = "Without reading a word of it"

STYLE = TH.neon("#ff3b3b", "#f2f4ff", ground="bars") + """
      /* The column is bottom-anchored and slides UP as rows land, which is what a
         game chat does — rows appearing at a fixed top would read as a list. */
      #chatBox { left: 70px; top: 452px; width: 940px; height: 700px; z-index: 11;
                 overflow: hidden; }
      #chatCol { position: absolute; left: 0; right: 0; bottom: 0; }
      .cr { opacity: 0; border-radius: 18px; border: 2px solid var(--hair);
            border-left: 6px solid var(--hair); background: var(--panel);
            padding: 16px 22px; margin-top: 14px; font-size: 32px; font-weight: 500;
            color: var(--muted); }
      .cr b { font-weight: 700; color: var(--dim); padding-right: 12px; }
      .cr.hot { border-left-color: var(--red); background: rgba(40,14,12,.88); color: #ffd9d3; }
      .cr.hot b { color: rgba(255,217,211,.75); }
      #vote { opacity: 0; margin-top: 16px; border-radius: 20px; border: 3px solid rgba(224,87,79,.6);
              background: rgba(52,18,14,.95); padding: 20px 24px; display: flex;
              align-items: center; justify-content: space-between; }
      #vote .q { font-size: 34px; font-weight: 700; color: #ffd9d3; }
      #vote .y { font-size: 30px; font-weight: 700; letter-spacing: .1em; color: #ffd9d3;
                 border: 2px solid rgba(224,87,79,.6); border-radius: 999px; padding: 9px 22px; }

      #ledger { left: 70px; top: 1176px; width: 940px; z-index: 13; opacity: 0;
                display: flex; gap: 18px; }
      .lc { flex: 1; opacity: 0; text-align: center; border-radius: 24px;
            border: 2px solid var(--hair); background: rgba(14,14,22,.96); padding: 20px 10px; }
      .lc b { display: block; font-size: 62px; font-weight: 700; line-height: .95;
              font-variant-numeric: tabular-nums; }
      .lc span { display: block; margin-top: 6px; font-size: 29px; font-weight: 600; color: var(--dim); }
      #lcDiv b { color: var(--red); }

      #mute { left: 260px; top: 740px; width: 560px; z-index: 15; opacity: 0;
              border-radius: 999px; background: var(--grad-h); color: #06060a;
              font-size: 52px; font-weight: 700; letter-spacing: .08em; text-align: center;
              padding: 26px 0; box-shadow: 0 20px 48px rgba(255,74,31,.4); }
      #ways { top: 980px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("glitch")["css"] + B.WAYS_STYLE + B.PHONE_STYLE

_ROWS = [
    ("hot", "minute 2", "\"jg diff, report him\""),
    ("hot", "minute 2", "\"team int, gg\""),
    ("hot", "minute 4", "\"i'm afk, not playing this\""),
    ("", "minute 6", "\"???\""),
    ("hot", "minute 9", "\"report mid, trolling\""),
    ("", "minute 14", "\"can we just ff\""),
]
_CHAT = "".join(
    '            <div class="cr %s" id="r%d"><b>%s</b>%s</div>\n' % (c, i, w, t)
    for i, (c, w, t) in enumerate(_ROWS, start=1))

HOOK = TH.hook("glitch")["markup"]
HOOK_SCORE = TH.hook("glitch")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="chatBox" class="abs" data-layout-allow-occlusion>
          <div id="chatCol" data-layout-allow-overflow>
""" + _CHAT + """            <div id="vote"><span class="q">Surrender vote</span><span class="y">4 / 5 YES</span></div>
          </div>
        </div>

        <div id="ledger" class="abs">
          <div class="lc" id="lcStr"><b>4</b><span>strangers a game</span></div>
          <div class="lc" id="lcHrs"><b class="fx-odo" data-fx-odo="300" data-fx-wraps="2"></b><span>hours a season</span></div>
          <div class="lc" id="lcDiv"><b>0</b><span>divisions</span></div>
        </div>

        <div id="mute" class="abs">MUTE ALL</div>

""" + B.ways_body(duo="beside you, your hands", solo="while you sleep") + "\n\n" + \
    B.phone_body(line="Game 2 &middot; 25 min &middot; +22 LP",
                 label="Live on your phone, <i>and silent</i>")

SCORE = """        /* ── the chat fills ──────────────────────────────────────────────── */
        /* Each row lands and the column rides up by its own height, so the box reads
           as a chat scrolling rather than a list being written. */
        const row = (sel, t, lift) => {
          F.side(sel, t, { dir: -1, dist: 60, d: 0.3 });
          tl.to("#chatCol", { y: lift, duration: 0.3, ease: "power2.out",
            immediateRender: false }, t);
        };
        row("#r1", W("minute") - 0.14, 0);
        row("#r2", W("two") + 0.12, 0);
        row("#r3", W("minute", 8.2) - 0.14, 0);
        row("#r4", W("afk") + 0.2, 0);
        row("#r5", W("minute", 10.8) - 0.14, 0);
        row("#r6", W("twenty") + 0.2, 0);
        tl.fromTo("#vote", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.36,
          ease: "back.out(1.9)", immediateRender: false }, W("surrender") - 0.04);
        F.shake("#stage", W("surrender") - 0.02, 20, 0.48, 3);

        /* ── the season, over the top of it ──────────────────────────────── */
        tl.to("#chatBox", { opacity: 0.3, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("four", 13.2) + 0.5);
        tl.to("#ledger", { opacity: 1, duration: 0.01, immediateRender: false }, W("four", 13.2) + 0.52);
        F.up("#lcStr", W("four", 13.2) + 0.6, { d: 0.44, y: 34 });
        F.up("#lcHrs", W("three") - 0.16, { d: 0.44, y: 34 });
        F.odo("#lcHrs .fx-odo", W("three") - 0.06, { d: 0.8, stagger: 0.07 });
        F.up("#lcDiv", W("same") - 0.16, { d: 0.44, y: 34 });
        F.shake("#stage", W("rank") - 0.1, 13, 0.36, 5);

        /* ── mute the whole thing ────────────────────────────────────────── */
        tl.fromTo("#mute", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: 0.36,
          ease: "power4.out", immediateRender: false }, W("mute") - 0.14);
        F.shake("#stage", W("mute") - 0.1, 24, 0.5, 7);
        F.flash("#flash", W("mute") - 0.1, { peak: 0.5, d: 0.26 });
        /* And it all goes: chat, vote, numbers, the button itself. */
        tl.to(["#chatBox", "#ledger"], { opacity: 0, x: -520, duration: 0.5, ease: "power3.in",
          immediateRender: false }, W("whole") - 0.1);
        tl.to("#mute", { opacity: 0, scale: 0.88, duration: 0.36, ease: "power2.in",
          immediateRender: false }, W("whole") + 0.32);

        /* ── the two ways out ────────────────────────────────────────────── */
        F.pop("#ways .way", W("verified") - 0.12, { from: 0.72, back: 2.4, stagger: 0.22, d: 0.46 });
        F.punch("#wSolo", W("climbs") - 0.08, { to: 1.05, d: 0.38 });
        F.punch("#wDuo", W("duos") - 0.08, { to: 1.05, d: 0.38 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to("#ways", { opacity: 0, y: -180, duration: 0.46, ease: "power2.in",
          immediateRender: false }, W("watch") - 0.34);
""" + B.phone_score('W("watch") - 0.1', 'W("live") - 0.1', 'W("watch") + 0.14')
