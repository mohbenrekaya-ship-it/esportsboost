# -*- coding: utf-8 -*-
"""17 · "Eighty LP" — BRUTALIST POSTER.

STYLE: flat colour fields and enormous Impact type. No panels, no rounded corners,
no shadows, no glows, no gradients — the opposite of the site's chrome. The ground
is a colour that CHANGES, and the change IS the transition: a loss inverts the
frame to black, a win throws it back to orange. Nothing fades; everything cuts or
slams. Type is the whole image.
"""

PLACE = """THE PLACE: a poster that re-prints itself. One idea per screen at 200px, and the
         screen's own colour is the edit — orange for a win, black for a loss, white for the
         promotion. The LP bar is a slab across the frame, not a UI control."""
SUB = "PICK YOUR RANK"
NOTE = "MONEY BACK UNTIL A BOOSTER TAKES IT"
FONTS = ["400 180px Impact", "400 60px 'DIN Condensed'"]

STYLE = """
      /* ── BRUTALIST. Flat fields, one idea per screen, type at poster scale. ──
         Deliberately none of the site's chrome: no radius, no shadow, no gradient,
         no glow. The ground colour is the edit. */
      :root { --o: #ff4a1f; --k: #0a0a0a; --w: #f4f1ec; }
      #ground { position: absolute; inset: 0; z-index: 0; background: var(--o); }
      #root { background: var(--k); font-family: Impact, "Haettenschweiler", sans-serif; color: var(--k); }
      .slab { position: absolute; left: 0; right: 0; background: var(--k); }

      /* ── the hook: a poster cover that FILLS the frame ──────────────────
         Six lines of type from y=352 to y=1300, one word per line, nothing else on
         screen. The lines not yet spoken are OUTLINED and fill in solid on their own
         word — so frame 0 (the social thumbnail) carries the whole block rather than
         one line over an empty field, and the hook still animates. */
      #title { left: 52px; right: 52px; top: 300px; z-index: 30; }
      /* Poster furniture: a solid rule across the foot so the frame is composed to its
         bottom edge rather than trailing off into flat colour. */
      #rule { left: 52px; right: 52px; top: 1324px; height: 116px; z-index: 30;
              background: var(--k); display: flex; align-items: center;
              justify-content: space-between; padding: 0 30px; }
      #rule span { font-family: "DIN Condensed", Impact, sans-serif; font-size: 58px;
                   letter-spacing: .02em; text-transform: uppercase; color: var(--o); }
      #title .fx-m { padding: 22px 0 12px; margin: -22px 0 -12px; }
      .hl { text-transform: uppercase; line-height: .84; letter-spacing: -.045em; }
      #t1, #t1b { font-size: 170px; color: var(--k); }
      #t2, #t2b { font-size: 246px; }
      #t3, #t3b { font-size: 98px; letter-spacing: -.02em; color: var(--k);
                  font-family: "DIN Condensed", Impact, sans-serif; }
      #t2, #t2b { color: var(--w); }
      /* The un-spoken state: cut out of the field, not printed on it.
         ⚠ Scoped `#title .ghost` (1,1,0), not `.ghost` (0,1,0) — the line ids above are
         (1,0,0) and would win at any source order, which is why the first cut of this
         hook rendered every line solid and animated nothing. */
      #title .ghost { color: transparent; -webkit-text-stroke: 4px var(--k); }
      #title #t2.ghost, #title #t2b.ghost { -webkit-text-stroke: 6px #f4f1ec; }

      /* ── the figure, the bar, the verdict ──────────────────────────────── */
      #fig { left: 56px; right: 56px; top: 360px; z-index: 12; opacity: 0;
             font-size: 300px; line-height: .78; letter-spacing: -.055em; color: var(--w); }
      #figUnit { font-size: 92px; letter-spacing: 0; display: block; margin-top: 6px;
                 font-family: "DIN Condensed", Impact, sans-serif; color: var(--k); }

      /* The bar is a slab, 108px of solid ink across the frame. */
      #bar { left: 56px; top: 880px; width: 968px; height: 108px; z-index: 12; opacity: 0;
             border: 8px solid var(--k); }
      #barIn { position: absolute; inset: 0; background: var(--k); transform: scaleX(0);
               transform-origin: 0 50%; }

      /* Every win and loss is a number the size of a headline. */
      #hit { left: 56px; right: 56px; top: 1040px; z-index: 13; height: 230px; }
      #hit div { position: absolute; left: 0; right: 0; font-size: 230px; line-height: .8;
                 letter-spacing: -.05em; opacity: 0; }
      .gain { color: var(--k); } .drop { color: var(--w); }

      /* All season: a grid of solid squares, win or loss, nothing else. */
      #grid { left: 56px; right: 56px; top: 1040px; z-index: 12;
              display: grid; grid-template-columns: repeat(8, 1fr); gap: 14px; }
      #grid i { aspect-ratio: 1; display: block; opacity: 0; background: var(--k); }
      #grid i.w { background: var(--w); }

      #word { left: 56px; right: 56px; top: 520px; z-index: 14; opacity: 0;
              font-size: 230px; line-height: .78; letter-spacing: -.05em; text-transform: uppercase; }
      #word small { display: block; font-size: 70px; letter-spacing: -.01em; margin-top: 24px;
                    font-family: "DIN Condensed", Impact, sans-serif; }

      /* ── the close, in the same register ───────────────────────────────── */
      #endLogo { left: 56px; right: 56px; top: 560px; z-index: 50; opacity: 0; }
      #lockup { display: flex; align-items: center; gap: 22px; }
      #shard { width: 56px; height: 124px; flex: none; background: var(--k);
               clip-path: polygon(0 0, 100% 18%, 62% 100%, 18% 62%); }
      #wordmark { font-size: 128px; letter-spacing: -.03em; text-transform: uppercase; color: var(--k); }
      #wordmark b { font-weight: inherit; color: var(--w); }
      #endSub { font-size: 64px; letter-spacing: -.01em; text-transform: uppercase; margin-top: 10px;
                font-family: "DIN Condensed", Impact, sans-serif; color: var(--k); }
      #cta { left: 56px; right: 56px; top: 1060px; z-index: 50; opacity: 0; }
      .btn { position: relative; height: 168px; background: var(--k); color: var(--o);
             font-size: 84px; letter-spacing: -.02em; text-transform: uppercase;
             display: flex; align-items: center; justify-content: center; overflow: hidden; }
      #ctaShine { position: absolute; top: 0; bottom: 0; left: 0; width: 180px;
                  background: rgba(255,255,255,.22); }
      #endNote { left: 56px; right: 56px; top: 1256px; z-index: 50; opacity: 0;
                 font-size: 44px; letter-spacing: 0; text-transform: uppercase; color: var(--k);
                 font-family: "DIN Condensed", Impact, sans-serif; }
      #chev { left: 490px; top: 1372px; width: 100px; height: 90px; z-index: 50; opacity: 0; color: var(--k); }
"""

# ⚠ The ground is OUTSIDE #stage: the stage fades at the close, and this film's
# ground colour is the edit — it has to survive it.
OVERLAYS = '''      <div id="ground"></div>
      <div id="flash" class="fx-flash"></div>
      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i><i data-layout-allow-overflow></i></div>'''

HOOK = '''        <div id="title" class="abs">
          <div class="fx-m"><div id="t1" class="hl">Do you</div></div>
          <div class="fx-m"><div id="t1b" class="hl ghost">play</div></div>
          <div class="fx-m"><div id="t2" class="hl ghost">League</div></div>
          <div class="fx-m"><div id="t2b" class="hl ghost">Valorant</div></div>
          <div class="fx-m"><div id="t3" class="hl ghost">or any other</div></div>
          <div class="fx-m"><div id="t3b" class="hl ghost">ranked game?</div></div>
        </div>
        <div id="rule" class="abs"><span>Season 2026</span><span>&rarr;</span></div>'''

# The hook SLAMS a word at a time and the ground flips under it — no mask rise,
# no fade. The thumbnail is black type at 196px on a flat orange field.
# Each line is CUT OUT of the orange until the voice reaches it, then printed solid
# with a one-frame overshoot. No mask rise, no fade — this film does not own a fade.
HOOK_SCORE = '''        const ink = (sel, t, col) => {
          tl.to(sel, { webkitTextStrokeWidth: 0, color: col, duration: 0.05, ease: "none",
            immediateRender: false }, t);
          tl.fromTo(sel, { scaleX: 1.08, transformOrigin: "0% 50%" },
            { scaleX: 1, duration: 0.3, ease: "power4.out", immediateRender: false }, t);
        };
        tl.fromTo("#t1", { scaleX: 1.1, transformOrigin: "0% 50%" }, { scaleX: 1, duration: 0.7,
          ease: "power3.out", immediateRender: true }, 0);
        ink("#t1b", W("play") - 0.08, "#0a0a0a");
        ink("#t2", W("league") - 0.1, "#f4f1ec");
        ink("#t2b", W("valorant") - 0.1, "#f4f1ec");
        ink("#t3", W("other") - 0.08, "#0a0a0a");
        ink("#t3b", W("ranked") - 0.08, "#0a0a0a");
        F.shake("#stage", W("ranked") - 0.06, 10, 0.26, 4);
        /* Furniture, not content: it is on the thumbnail, so it draws from t=0. */
        tl.fromTo("#rule", { scaleX: 0, transformOrigin: "0% 50%" },
          { scaleX: 1, duration: 0.5, ease: "power4.out", immediateRender: true }, 0);
        /* It does not fade out — the next screen cuts over it. */
        tl.to(["#title", "#rule"], { opacity: 0, duration: 0.06, ease: "none",
          immediateRender: false }, Ls[1] - 0.2);'''

BODY = """        <div id="fig" class="abs"><span class="fx-odo" data-fx-odo="80" data-fx-wraps="2"></span><span id="figUnit">LP</span></div>

        <div id="bar" class="abs"><div id="barIn"></div></div>

        <div id="hit" class="abs">
          <div id="h1" class="gain">+22</div><div id="h2" class="gain">+19</div>
          <div id="h3" class="drop">&minus;21</div><div id="h4" class="drop">&minus;24</div>
          <div id="h5" class="gain">+18</div><div id="h6" class="drop">&minus;23</div>
          <div id="h7" class="drop">&minus;25</div><div id="h8" class="drop">&minus;26</div>
        </div>

        <div id="grid" class="abs">
          <i class="w"></i><i class="w"></i><i></i><i></i><i class="w"></i><i></i><i></i><i></i>
          <i class="w"></i><i></i><i></i><i class="w"></i><i></i><i></i><i class="w"></i><i></i>
          <i></i><i class="w"></i><i></i><i></i><i></i><i class="w"></i><i></i><i></i>
        </div>

        <div id="word" class="abs">ONE WAY<small>a Master plays it until it promotes, then stops</small></div>
"""

SCORE = """        /* Every scene change in this film is a COLOUR CUT: the ground flips in two
           frames and the type inverts with it. Nothing cross-fades. */
        const flip = (bg, ink, t) => {
          tl.to("#ground", { backgroundColor: bg, duration: 0.06, ease: "none",
            immediateRender: false }, t);
          tl.to("#root", { color: ink, duration: 0.06, ease: "none", immediateRender: false }, t);
        };

        /* ── EIGHTY LP ───────────────────────────────────────────────────── */
        flip("#0a0a0a", "#f4f1ec", Ls[1] - 0.2);
        tl.to("#fig", { opacity: 1, duration: 0.01, immediateRender: false }, W("eighty") - 0.3);
        F.slam("#fig", W("eighty") - 0.26, { from: 1.35, d: 0.3 });
        F.odo("#fig .fx-odo", W("eighty") - 0.18, { d: 0.7, stagger: 0.06 });
        tl.to("#figUnit", { color: "#ff4a1f", duration: 0.01, immediateRender: false }, 0);
        tl.to("#bar", { opacity: 1, borderColor: "#f4f1ec", duration: 0.01,
          immediateRender: false }, W("eighty") - 0.1);
        tl.to("#barIn", { backgroundColor: "#ff4a1f", duration: 0.01, immediateRender: false }, 0);
        F.fill("#barIn", W("eighty") - 0.05, 0.8, { d: 0.5, ease: "power3.out" });

        /* ── win two, lose two, win one, lose three ──────────────────────── */
        /* A win throws the frame to ORANGE, a loss cuts it to BLACK. The edit is
           the scoreline; the numbers are just what is printed on it. */
        const beat = (sel, to, t, win) => {
          flip(win ? "#ff4a1f" : "#0a0a0a", win ? "#0a0a0a" : "#f4f1ec", t);
          tl.to("#bar", { borderColor: win ? "#0a0a0a" : "#f4f1ec", duration: 0.06,
            ease: "none", immediateRender: false }, t);
          tl.to("#barIn", { backgroundColor: win ? "#0a0a0a" : "#f4f1ec", duration: 0.06,
            ease: "none", immediateRender: false }, t);
          tl.to("#fig .fx-odo, #figUnit", { color: win ? "#0a0a0a" : "#f4f1ec", duration: 0.06,
            ease: "none", immediateRender: false }, t);
          F.fill("#barIn", t, to, { d: 0.24, ease: "power3.out" });
          tl.fromTo(sel, { opacity: 1, scale: 2.1 }, { opacity: 0, scale: 1, duration: 0.5,
            ease: "power3.out", immediateRender: false }, t);
          if (!win) F.shake("#stage", t, 20, 0.3, 3);
        };
        beat("#h1", 0.9, W("win") - 0.06, true);
        beat("#h2", 0.98, W("two") - 0.04, true);
        beat("#h3", 0.74, W("lose") - 0.06, false);
        beat("#h4", 0.5, W("two", 8.9) - 0.04, false);
        beat("#h5", 0.64, W("win", 9.5) - 0.06, true);
        beat("#h6", 0.44, W("lose", 10.2) - 0.06, false);
        beat("#h7", 0.24, W("three") - 0.04, false);
        beat("#h8", 0.06, W("three") + 0.22, false);

        /* ── ALL SEASON: the grid replaces the numbers, same slot ────────── */
        tl.to(["#fig", "#bar"], { opacity: 0, duration: 0.06, ease: "none",
          immediateRender: false }, W("all") - 0.26);
        F.slam("#grid i", W("all") - 0.2, { from: 2, d: 0.26, stagger: 0.018 });

        /* ── it fills, and somebody empties it ───────────────────────────── */
        tl.to("#grid", { opacity: 0, duration: 0.06, ease: "none", immediateRender: false },
          W("fills") - 0.3);
        tl.to(["#fig", "#bar"], { opacity: 1, duration: 0.01, immediateRender: false },
          W("fills") - 0.26);
        F.fill("#barIn", W("fills") - 0.1, 0.95, { from: 0.06, d: 1.9, ease: "power1.inOut" });
        F.fill("#barIn", W("empties") - 0.06, 0.02, { from: 0.95, d: 0.2, ease: "power4.in" });
        flip("#0a0a0a", "#f4f1ec", W("empties") - 0.06);
        F.shake("#stage", W("empties") - 0.06, 34, 0.5, 8);
        tl.fromTo("#h8", { opacity: 1, scale: 2.4 }, { opacity: 0, scale: 1, duration: 0.55,
          ease: "power3.out", immediateRender: false }, W("empties") - 0.04);

        /* ── ONE WAY ─────────────────────────────────────────────────────── */
        flip("#ff4a1f", "#0a0a0a", W("only") - 0.12);
        tl.to(["#fig", "#bar"], { opacity: 0, duration: 0.06, ease: "none",
          immediateRender: false }, W("only") - 0.12);
        tl.to("#word", { opacity: 1, duration: 0.01, immediateRender: false }, W("only") - 0.12);
        F.slam("#word", W("only") - 0.1, { from: 1.45, d: 0.3 });
        F.shake("#stage", W("only") - 0.1, 16, 0.3, 11);

        /* ── PROMOTED: the frame goes white, which it has not done once ──── */
        flip("#f4f1ec", "#0a0a0a", W("promotes") - 0.1);
        tl.to("#word", { opacity: 0, duration: 0.05, ease: "none", immediateRender: false },
          W("promotes") - 0.1);
        tl.to("#word small", { opacity: 0, duration: 0.01, immediateRender: false }, W("promotes") - 0.1);
        tl.to("#word", { opacity: 1, duration: 0.01, immediateRender: false }, W("promotes") - 0.04);
        F.slam("#word", W("promotes") - 0.04, { from: 1.6, d: 0.32 });
        F.shake("#stage", W("promotes") - 0.04, 26, 0.44, 13);

        /* ── and the last screen before the close ────────────────────────── */
        flip("#ff4a1f", "#0a0a0a", W("live") - 0.12);
        tl.to("#word", { opacity: 0, duration: 0.05, ease: "none", immediateRender: false },
          W("live") - 0.12);
"""

# The close is the poster's back cover: black ink on the orange field, a black
# slab for a button. Same lockup geometry as every other film, nothing else shared.
CLOSE_SCORE = '''        tl.to("#stage", { opacity: 0, duration: 0.1, ease: "none", immediateRender: false }, tEnd - 0.14);
        tl.to("#ground", { backgroundColor: "#ff4a1f", duration: 0.06, ease: "none",
          immediateRender: false }, tEnd - 0.14);
        tl.fromTo("#endLogo", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.34,
          ease: "power4.out", immediateRender: false }, tEnd);
        F.slam("#endSub", tEnd + 0.18, { from: 1.3, d: 0.26 });
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tEnd + 1.1);
        tl.fromTo("#cta", { opacity: 0, scaleY: 0 }, { opacity: 1, scaleY: 1, duration: 0.28,
          ease: "power4.out", immediateRender: false }, tCta - 0.26);
        F.shine("#ctaShine", tCta + 0.5, { from: -200, to: 1100, d: 0.7 });
        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tCta + 0.44);
        tl.fromTo("#chevIn", { y: -8 }, { y: 12, duration: 0.3, ease: "steps(3)", yoyo: true,
          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.6) - 1), immediateRender: false }, tCta + 0.74);'''
