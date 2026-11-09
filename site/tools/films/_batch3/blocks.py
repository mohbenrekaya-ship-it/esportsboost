# -*- coding: utf-8 -*-
"""Blocks shared by several batch-3 films.

The screen share closes EVERY film in this batch — that is the business's own
spine for the catalogue films — so the handset is written once here rather than
twenty times. A film imports what it needs and keeps its own place in its part.

⚠ The handset's proportions are measured, not guessed: 564 wide at y=448 with a
430px view puts its bottom edge at ~1150, which leaves the label clear of the
1550 safe-zone floor. A shorter view read as a tablet in review.
"""

# ── the screen share ──────────────────────────────────────────────────────────
PHONE_STYLE = """
      /* The screen share — the close of every film in this batch. */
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
      /* ⚠ opacity:0 at rest. Without it the chip is fully painted while the handset
         is still fading in, which is text at partial opacity over a partial ground —
         an AA failure for exactly as long as the fade lasts. CSS owns the resting
         state; F.pop owns the move. */
      #liveChip { opacity: 0; }
      #pName { margin-top: 18px; font-size: 36px; font-weight: 700; color: var(--master); }
      #pLine { margin-top: 7px; font-size: 31px; font-weight: 600; color: var(--dim);
               font-variant-numeric: tabular-nums; }
      #pLabel { left: 70px; top: 1234px; width: 940px; text-align: center; z-index: 14; opacity: 0;
                font-size: 50px; font-weight: 700; }
      #pLabel i { font-style: normal; color: var(--green); }
"""


def phone_body(who="vantaa &middot; Master", line="Game 3 &middot; 24 min &middot; +24 LP",
               label="Every game, <i>live on your phone</i>"):
    return """        <div id="phone" class="abs">
          <div id="handset">
            <div id="notch"></div>
            <div id="screen">
              <div class="fx-chip live" id="liveChip"><i id="liveDot"></i>LIVE</div>
              <div id="view">
                <div class="mini"></div>
                <div class="fx-bar lpbar"><div class="fill green" id="vFill"></div><div class="gloss"></div></div>
              </div>
              <div id="pName">%s</div>
              <div id="pLine">%s</div>
            </div>
          </div>
        </div>
        <div id="pLabel" class="abs">%s</div>""" % (who, line, label)


def phone_score(t_in, t_live, t_label, clear=None):
    """`clear` is the selector list the phase before this one leaves on."""
    out = []
    if clear:
        out.append('        tl.to(%s, { opacity: 0, y: -210, duration: 0.5, ease: "power2.inOut", '
                   'immediateRender: false }, %s);' % (clear, t_in + " - 0.26"))
    out.append('        F.up("#phone", %s, { d: 0.56, y: 72, scale: 0.94 });' % t_in)
    out.append('        F.pop("#liveChip", %s, { from: 0.55, back: 2.6 });' % t_live)
    out.append('        F.pulse("#liveDot", %s + 0.1, { reps: 4, d: 0.42 });' % t_live)
    out.append('        F.fill("#vFill", %s - 0.1, 0.72, { d: 1.6, ease: "power1.inOut" });' % t_live)
    # The label must clear its read floor (0.5s + 0.3s a word) before the stage
    # fades at tEnd-0.26, which is why it is hung early rather than on the last word.
    out.append('        F.up("#pLabel", %s, { d: 0.45, y: 24 });' % t_label)
    return "\n".join(out)


# ── the two ways out ──────────────────────────────────────────────────────────
WAYS_STYLE = """
      /* The two ways out, as a pair of HUD cards. Duo takes the master purple the
         site tints a Master rank with; solo takes the ember. */
      #ways { left: 70px; width: 940px; display: flex; gap: 24px; z-index: 12; }
      .way { flex: 1; opacity: 0; background: var(--panel); border: 2px solid var(--hair);
             border-radius: 34px; padding: 34px 30px; }
      .way b { display: block; font-size: 52px; font-weight: 700; }
      .way span { display: block; margin-top: 12px; font-size: 32px; font-weight: 500; color: var(--muted); }
      #wDuo { border-color: rgba(165,111,208,.5); } #wDuo b { color: var(--master); }
      #wSolo { border-color: rgba(255,74,31,.45); } #wSolo b { color: var(--ember-lit); }
"""


def ways_body(duo="beside you, your hands", solo="while you sleep"):
    return """        <div id="ways" class="abs">
          <div id="wDuo" class="way"><b>Duo</b><span>%s</span></div>
          <div id="wSolo" class="way"><b>Solo</b><span>%s</span></div>
        </div>""" % (duo, solo)
