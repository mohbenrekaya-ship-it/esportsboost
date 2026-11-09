# -*- coding: utf-8 -*-
"""Theme kits for batch 3.

Each film still owns its look — these only generate the MECHANICS a family of
films shares (a neon grid, scan bars, a holo panel, chrome type, a device frame),
parameterised so two films in the same family never come out as twins.

⚠ THE PALETTE IS THE FIRST LEVER AND THE STRUCTURE IS THE SECOND. Seven "neon"
films in one cyan-and-magenta scheme on one grid floor would repeat the mistake
this batch was rebuilt to fix. Every caller passes its own two or three colours
AND picks a different ground structure (grid / rings / columns / hex / tunnel /
bars / mesh), so the family reads as one campaign and never as one film.
"""


def neon(a, b, bg="#05060c", ink="#eaf2ff", ground="grid", warm=None):
    """The cyber kit: a lit ground, scan bars, glow helpers and chrome type.

    a, b      the two neon hues this film owns
    ground    grid | rings | columns | hex | tunnel | bars | mesh
    warm      an optional third accent for the one thing that must not be neon
    """
    warm = warm or a
    grounds = {
        # A perspective floor grid, the oldest cyber shorthand there is.
        "grid": """
      #gnd { position: absolute; left: -60%%; right: -60%%; bottom: -12%%; height: 92%%; z-index: 1;
             background-image: linear-gradient(%(a)s 2px, transparent 2px),
                               linear-gradient(90deg, %(a)s 2px, transparent 2px);
             background-size: 110px 110px; opacity: .3;
             transform: perspective(620px) rotateX(74deg); transform-origin: 50%% 100%%; }""",
        # Concentric rings, pulsing out from the centre.
        "rings": """
      #gnd { position: absolute; left: 50%%; top: 44%%; width: 2400px; height: 2400px; z-index: 1;
             margin: -1200px 0 0 -1200px; border-radius: 50%%; opacity: .34;
             background: repeating-radial-gradient(circle, %(a)s 0 2px, transparent 2px 118px); }""",
        # Vertical light columns, like a stage rig.
        "columns": """
      #gnd { position: absolute; inset: 0; z-index: 1; opacity: .2;
             background: repeating-linear-gradient(90deg, %(a)s 0 3px, transparent 3px 132px); }""",
        # A hex mesh — the "shield" texture every sci-fi HUD uses.
        "hex": """
      #gnd { position: absolute; inset: -10%%; z-index: 1; opacity: .26;
             background-image: radial-gradient(circle at 50%% 0, %(a)s 2px, transparent 2.4px),
                               radial-gradient(circle at 0 50%%, %(a)s 2px, transparent 2.4px);
             background-size: 92px 92px; }""",
        # A tunnel: rings that get tighter toward a vanishing point.
        "tunnel": """
      #gnd { position: absolute; left: 50%%; top: 46%%; width: 2000px; height: 2000px; z-index: 1;
             margin: -1000px 0 0 -1000px; border-radius: 50%%; opacity: .4;
             background: repeating-radial-gradient(circle, transparent 0 46px, %(a)s 46px 49px);
             -webkit-mask-image: radial-gradient(circle, #000 8%%, transparent 62%%);
             mask-image: radial-gradient(circle, #000 8%%, transparent 62%%); }""",
        # Horizontal bars — a broadcast/equaliser ground.
        "bars": """
      #gnd { position: absolute; inset: 0; z-index: 1; opacity: .15;
             background: repeating-linear-gradient(0deg, %(a)s 0 3px, transparent 3px 96px); }""",
        # A diagonal mesh, for the films that want motion in the ground itself.
        "mesh": """
      #gnd { position: absolute; inset: -20%%; z-index: 1; opacity: .24;
             background-image: repeating-linear-gradient(48deg, %(a)s 0 2px, transparent 2px 86px),
                               repeating-linear-gradient(-48deg, %(b)s 0 2px, transparent 2px 86px); }""",
    }
    return (("""
      /* ── NEON CYBER. Dark ground, two owned hues, light that bleeds. ──────
         ⚠ THIS BLOCK RE-SKINS THE WHOLE FILM BY REDEFINING ITS TOKENS. Every part
         in the batch is written against --panel / --hair / --ink / --ember rather
         than against literals, so a theme that redefines them re-colours the film's
         entire component set — rows, cards, chips, bars, the handset — without
         touching the film's geometry or its voice-timed choreography. That is what
         makes twenty genuinely different looks affordable; it is also why a part
         must never hard-code a colour it could take from a token. */
      :root {
        --a: %(a)s; --b: %(b)s; --warm: %(warm)s; --ink: %(ink)s; --bg: %(bg)s;
        /* the batch's component tokens, re-pointed at this film's neon */
        --panel: color-mix(in srgb, %(a)s 10%%, rgba(6,8,16,.86));
        --panel2: color-mix(in srgb, %(a)s 15%%, rgba(6,8,16,.9));
        --hair: color-mix(in srgb, %(a)s 46%%, transparent);
        --muted: color-mix(in srgb, %(ink)s 80%%, transparent);
        --dim: color-mix(in srgb, %(ink)s 58%%, transparent);
        --ember: %(b)s; --ember-lit: %(b)s; --amber: %(warm)s;
        --green: %(a)s; --red: %(b)s; --master: %(b)s;
        --iron: %(ink)s; --bronze: %(warm)s; --silver: %(ink)s; --gold: %(warm)s;
        --plat: %(a)s; --emerald: %(a)s; --diamond: %(a)s;
      }
      /* Hard corners and lit edges: the neon family has no soft cards. */
      .fx-kill, .way, .fx-chip, .holo, .pan, .tst, .lc, .col, .node, .it, .slot,
      .cr, .lg, .mo, .tick b, .opt { border-radius: 6px !important; }
      .fx-kill, .way, .lc, .col, .it, .slot, .cr, .lg {
        box-shadow: 0 0 26px color-mix(in srgb, %(a)s 16%%, transparent),
                    inset 0 0 30px color-mix(in srgb, %(a)s 8%%, transparent); }
      .fx-bar { border-radius: 2px !important; }
      .fx-bar .fill { background: linear-gradient(90deg, %(b)s, %(a)s) !important;
                      box-shadow: 0 0 24px color-mix(in srgb, %(a)s 70%%, transparent); }
      #root { background: %(bg)s; color: %(ink)s; font-family: Inter, sans-serif; }
      #sky { position: absolute; inset: 0; z-index: 0;
             background: radial-gradient(130%% 72%% at 50%% 8%%, color-mix(in srgb, %(a)s 26%%, transparent), transparent 64%%),
                         radial-gradient(120%% 64%% at 50%% 104%%, color-mix(in srgb, %(b)s 24%%, transparent), transparent 62%%),
                         %(bg)s; }
"""
             + grounds[ground] + """
      /* Scan bars crawling the frame — the one texture that says "signal". */
      #scan { position: absolute; inset: -100%% 0; z-index: 40; pointer-events: none; opacity: .28;
              background: repeating-linear-gradient(180deg, rgba(255,255,255,.055) 0 2px, transparent 2px 6px);
              mix-blend-mode: screen; }
      #vig { position: absolute; inset: 0; z-index: 2; pointer-events: none;
             background: radial-gradient(126%% 84%% at 50%% 46%%, transparent 40%%, rgba(0,0,0,.76) 100%%); }

      /* Type that glows rather than sits. */
      .neo { color: %(ink)s; text-shadow: 0 0 22px color-mix(in srgb, %(a)s 72%%, transparent),
                                          0 0 64px color-mix(in srgb, %(a)s 44%%, transparent); }
      .neo-b { color: %(b)s; text-shadow: 0 0 24px color-mix(in srgb, %(b)s 80%%, transparent),
                                          0 0 70px color-mix(in srgb, %(b)s 48%%, transparent); }
      .neo-a { color: %(a)s; text-shadow: 0 0 24px color-mix(in srgb, %(a)s 80%%, transparent),
                                          0 0 70px color-mix(in srgb, %(a)s 48%%, transparent); }
      /* A holo panel: a lit edge, a tinted fill and corner ticks. */
      .holo { position: relative; background: color-mix(in srgb, %(a)s 9%%, rgba(6,8,16,.82));
              border: 2px solid color-mix(in srgb, %(a)s 54%%, transparent);
              box-shadow: 0 0 38px color-mix(in srgb, %(a)s 26%%, transparent),
                          inset 0 0 44px color-mix(in srgb, %(a)s 12%%, transparent); }
      .holo::before, .holo::after { content: ""; position: absolute; width: 22px; height: 22px;
              border: 3px solid %(b)s; }
      .holo::before { left: -3px; top: -3px; border-right: 0; border-bottom: 0; }
      .holo::after { right: -3px; bottom: -3px; border-left: 0; border-top: 0; }
      /* A beam that sweeps a panel as it arrives. */
      .sweep { position: absolute; left: 0; right: 0; height: 180px; pointer-events: none;
               background: linear-gradient(180deg, transparent, color-mix(in srgb, %(b)s 55%%, transparent), transparent); }
""") % dict(a=a, b=b, bg=bg, ink=ink, warm=warm))


# The close, shared mechanically across the neon family — each film still sets its
# own colours through the kit's tokens above, so it is never the same card twice.
NEON_CLOSE = """
      #endLogo { left: 0; right: 0; top: 686px; text-align: center; z-index: 50; opacity: 0; }
      #lockup { display: inline-flex; align-items: center; gap: 22px; }
      #shard { width: 46px; height: 102px; flex: none; background: linear-gradient(var(--b), var(--a));
               clip-path: polygon(0 0, 100% 18%, 62% 100%, 18% 62%);
               filter: drop-shadow(0 0 26px color-mix(in srgb, var(--a) 70%, transparent)); }
      #wordmark { font-size: 78px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase;
                  color: var(--ink); text-shadow: 0 0 28px color-mix(in srgb, var(--a) 60%, transparent); }
      #wordmark b { color: var(--b); text-shadow: 0 0 30px color-mix(in srgb, var(--b) 80%, transparent); }
      #endSub { display: inline-flex; margin-top: 16px; font-size: 30px; font-weight: 600;
                letter-spacing: .18em; color: color-mix(in srgb, var(--ink) 76%, transparent); }
      #cta { left: 120px; top: 1110px; width: 840px; height: 140px; z-index: 50; opacity: 0; }
      .btn { position: relative; width: 100%; height: 100%; border-radius: 10px; overflow: hidden;
             background: linear-gradient(90deg, var(--b), var(--a)); color: #05060c;
             font-size: 46px; font-weight: 700; letter-spacing: .02em; display: flex;
             align-items: center; justify-content: center;
             box-shadow: 0 0 60px color-mix(in srgb, var(--a) 55%, transparent); }
      #ctaShine { position: absolute; top: -30%; left: 0; width: 150px; height: 160%;
                  background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.6), rgba(255,255,255,0)); }
      #endNote { left: 0; right: 0; top: 1286px; text-align: center; z-index: 50; opacity: 0;
                 font-size: 30px; font-weight: 500; color: color-mix(in srgb, var(--ink) 62%, transparent); }
      #chev { left: 490px; top: 1390px; width: 100px; height: 90px; z-index: 50; opacity: 0;
              color: var(--b); }
"""

NEON_OVERLAYS = '''      <div id="sky"></div>
      <div id="gnd" data-layout-ignore></div>
      <div id="vig" data-layout-ignore></div>
      <div id="scan" data-layout-ignore></div>
      <div id="flash" class="fx-flash"></div>
      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i><i data-layout-allow-overflow></i></div>'''


# ── hook treatments ──────────────────────────────────────────────────────────
# ⚠ The FIRST SCREEN is what made the first cut of this batch read as one video:
# twenty films opened on the same three centred lines with the same mask rise. The
# words are the campaign's and never change; the treatment is the film's. Five
# structures here, spread across the family so no two neighbours open alike.
_HOOKS = {
    # A: the line sweeps in behind a scanning beam, inside a holo frame.
    "scan": dict(
        css="""
      #title { left: 62px; right: 62px; top: 420px; z-index: 30; padding: 54px 44px 58px; }
      #t1 { font-size: 46px; font-weight: 600; letter-spacing: .22em; text-transform: uppercase; }
      #t2 { font-size: 104px; font-weight: 700; line-height: 1.02; letter-spacing: -.01em;
            text-transform: uppercase; margin-top: 14px; }
      #t3 { font-size: 40px; font-weight: 500; letter-spacing: .04em; margin-top: 18px; }
      #tSweep { top: -180px; opacity: 0; }""",
        markup='''        <div id="title" class="abs holo">
          <div id="tSweep" class="sweep" data-layout-ignore></div>
          <div class="fx-m"><div id="t1" class="neo-a">Do you play</div></div>
          <div class="fx-m"><div id="t2" class="neo fx-rgb" data-fx-rgb>League &middot; Valorant</div></div>
          <div class="fx-m"><div id="t3">or any other ranked game?</div></div>
        </div>''',
        score='''        tl.fromTo("#title", { scaleY: 0.86, opacity: 0.9 }, { scaleY: 1, opacity: 1,
          duration: 0.6, ease: "power3.out", immediateRender: true }, 0);
        tl.fromTo("#tSweep", { opacity: 0.9, y: 0 }, { y: 620, duration: 1.0,
          ease: "power2.inOut", immediateRender: false }, W("league") - 0.5);
        tl.to("#tSweep", { opacity: 0, duration: 0.3, immediateRender: false }, W("league") + 0.4);
        F.rgb("#t2", W("valorant") - 0.08, { amp: 24, n: 4, d: 0.5 });
        F.rise("#t3", W("other") - 0.1, 0.44);
        tl.to("#title", { opacity: 0, scaleY: 0.9, duration: 0.22, ease: "power2.in",
          immediateRender: false }, Ls[1] - 0.3);'''),
    # B: the words arrive broken and snap together — chromatic split and mosh.
    "glitch": dict(
        css="""
      #title { left: 56px; right: 56px; top: 440px; z-index: 30; text-align: center; }
      #t1 { font-size: 50px; font-weight: 600; letter-spacing: .2em; text-transform: uppercase;
            transform-origin: 50% 50%; }
      #t2 { font-size: 126px; font-weight: 700; line-height: .98; letter-spacing: -.025em;
            text-transform: uppercase; margin-top: 12px; display: inline-block; }
      #t3 { font-size: 42px; font-weight: 500; letter-spacing: .05em; margin-top: 20px; }
      #tMosh { position: absolute; inset: -30px -20px; background: transparent; }""",
        markup='''        <div id="title" class="abs">
          <div id="tMosh" class="fx-mosh" data-fx-mosh="9" data-layout-ignore></div>
          <div class="fx-m"><div id="t1" class="neo-b">Do you play</div></div>
          <div class="fx-m"><div id="t2" class="neo fx-rgb" data-fx-rgb>League &middot; Valorant</div></div>
          <div class="fx-m"><div id="t3">or any other ranked game?</div></div>
        </div>''',
        score='''        tl.fromTo("#t1", { scaleX: 1.22, opacity: 0.85 },
          { scaleX: 1, opacity: 1, duration: 0.8, ease: "power3.out",
            immediateRender: true }, 0);
        F.slam("#t2", W("league") - 0.1, { from: 1.22, d: 0.26 });
        F.rgb("#t2", W("league") - 0.06, { amp: 34, n: 6, d: 0.8 });
        F.mosh("#tMosh", W("valorant") - 0.08, { d: 0.44, amp: 90, seed: 17 });
        F.rgb("#t2", W("valorant") - 0.04, { amp: 26, n: 5, d: 0.7 });
        F.rise("#t3", W("other") - 0.1, 0.44);
        F.shake("#stage", W("ranked") - 0.06, 12, 0.28, 5);
        tl.to("#title", { opacity: 0, duration: 0.12, ease: "none",
          immediateRender: false }, Ls[1] - 0.26);'''),
    # C: a ring opens and the words scale out of its centre.
    "ring": dict(
        css="""
      #title { left: 56px; right: 56px; top: 560px; z-index: 30; text-align: center; }
      #t1 { font-size: 46px; font-weight: 600; letter-spacing: .24em; text-transform: uppercase; }
      #t2 { font-size: 118px; font-weight: 700; line-height: 1; letter-spacing: -.02em;
            text-transform: uppercase; margin-top: 16px; }
      #t3 { font-size: 40px; font-weight: 500; letter-spacing: .05em; margin-top: 20px; }
      #tRing, #tRing2 { position: absolute; left: 50%; top: 150px; width: 640px; height: 640px;
                        margin-left: -320px; border-radius: 50%; border: 3px solid var(--b);
                        opacity: 0; }""",
        markup='''        <div id="title" class="abs">
          <div id="tRing" data-layout-ignore></div>
          <div id="tRing2" data-layout-ignore></div>
          <div class="fx-m"><div id="t1" class="neo-a">Do you play</div></div>
          <div class="fx-m"><div id="t2" class="neo fx-rgb" data-fx-rgb>League &middot; Valorant</div></div>
          <div class="fx-m"><div id="t3">or any other ranked game?</div></div>
        </div>''',
        score='''        tl.fromTo("#t1", { scale: 0.9, opacity: 0.9 }, { scale: 1, opacity: 1, duration: 0.7,
          ease: "power3.out", immediateRender: true }, 0);
        F.ring("#tRing", W("league") - 0.16, { from: 0.1, to: 2.2, d: 1.1 });
        F.pop("#t2", W("league") - 0.1, { from: 0.62, back: 2.2, d: 0.5 });
        F.ring("#tRing2", W("valorant") - 0.1, { from: 0.1, to: 2.6, d: 1.2 });
        F.rise("#t3", W("other") - 0.1, 0.44);
        tl.to("#title", { opacity: 0, scale: 1.1, duration: 0.26, ease: "power2.in",
          immediateRender: false }, Ls[1] - 0.32);'''),
    # D: two bars part and the words are behind them.
    "bars": dict(
        css="""
      #title { left: 0; right: 0; top: 500px; z-index: 30; text-align: center; overflow: hidden;
               padding: 40px 0; }
      #t1 { font-size: 48px; font-weight: 600; letter-spacing: .22em; text-transform: uppercase; }
      #t2 { font-size: 122px; font-weight: 700; line-height: 1; letter-spacing: -.02em;
            text-transform: uppercase; margin-top: 14px; }
      #t3 { font-size: 40px; font-weight: 500; letter-spacing: .05em; margin-top: 20px; }
      .tbar { position: absolute; left: 0; right: 0; height: 50%; background: var(--bg); z-index: 2; }
      #tbU { top: 0; } #tbD { bottom: 0; }""",
        markup='''        <div id="title" class="abs">
          <div class="fx-m"><div id="t1" class="neo-b">Do you play</div></div>
          <div class="fx-m"><div id="t2" class="neo fx-rgb" data-fx-rgb>League &middot; Valorant</div></div>
          <div class="fx-m"><div id="t3">or any other ranked game?</div></div>
          <div id="tbU" class="tbar" data-layout-ignore></div>
          <div id="tbD" class="tbar" data-layout-ignore></div>
        </div>''',
        score='''        tl.fromTo("#tbU", { y: 0 }, { y: "-100%", duration: 0.9, ease: "power4.inOut",
          immediateRender: true }, 0);
        tl.fromTo("#tbD", { y: 0 }, { y: "100%", duration: 0.9, ease: "power4.inOut",
          immediateRender: true }, 0);
        F.slam("#t2", W("league") - 0.1, { from: 1.18, d: 0.3 });
        F.rgb("#t2", W("valorant") - 0.06, { amp: 20, n: 4, d: 0.5 });
        F.rise("#t3", W("other") - 0.1, 0.44);
        tl.to("#title", { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, Ls[1] - 0.28);'''),
    # E: flush left against a lit rule, the words stacked like a readout.
    "stack": dict(
        css="""
      #title { left: 76px; right: 76px; top: 430px; z-index: 30; text-align: left;
               border-left: 5px solid var(--b); padding-left: 38px; }
      #t1 { font-size: 44px; font-weight: 600; letter-spacing: .22em; text-transform: uppercase; }
      #t2 { font-size: 112px; font-weight: 700; line-height: .98; letter-spacing: -.025em;
            text-transform: uppercase; margin-top: 12px; }
      #t2b { font-size: 112px; font-weight: 700; line-height: .98; letter-spacing: -.025em;
             text-transform: uppercase; }
      #t3 { font-size: 40px; font-weight: 500; letter-spacing: .05em; margin-top: 22px; }""",
        markup='''        <div id="title" class="abs">
          <div class="fx-m"><div id="t1" class="neo-a">Do you play</div></div>
          <div class="fx-m"><div id="t2" class="neo">League</div></div>
          <div class="fx-m"><div id="t2b" class="neo-b">Valorant</div></div>
          <div class="fx-m"><div id="t3">or any other ranked game?</div></div>
        </div>''',
        score='''        tl.fromTo("#t1", { x: -40, opacity: 0.8 }, { x: 0, opacity: 1, duration: 0.7,
          ease: "power3.out", immediateRender: true }, 0);
        F.side("#t2", W("league") - 0.1, { dir: -1, dist: 80, d: 0.4 });
        F.side("#t2b", W("valorant") - 0.1, { dir: -1, dist: 80, d: 0.4 });
        F.rise("#t3", W("other") - 0.1, 0.44);
        tl.to("#title", { opacity: 0, x: -60, duration: 0.3, ease: "power2.in",
          immediateRender: false }, Ls[1] - 0.34);'''),
}


def hook(kind):
    """css / markup / score for one of the five neon hook treatments."""
    return _HOOKS[kind]
