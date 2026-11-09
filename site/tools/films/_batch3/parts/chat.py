# -*- coding: utf-8 -*-
"""28 · "Mute all" — MANGA PAGE.

STYLE: a comic page. Paper ground, halftone screentone, hand-inked panel borders
with gutters, speed lines, one spot red, and impact frames — two black frames with
reversed-out type — where another film would cut. Type is Phosphate for shouts and
a typewriter face for the chat. Nothing here is dark-UI: the page is CREAM, the ink
is black, and the only glow is a screentone dot.
"""

PLACE = """THE PLACE: a comic page that draws itself panel by panel. The film moves: panels of
         chat ink in down the page -> a surrender panel lands on a red screentone -> the season's
         numbers as one huge panel -> an IMPACT FRAME on 'mute' -> two panels for the two ways out
         -> a last panel of the phone. Transitions are panels sliding over the page, never fades."""
SUB = "PICK YOUR RANK"
NOTE = "Without reading a word of it"
FONTS = ["400 200px Phosphate", "400 46px 'Courier New'", "400 60px Silom"]

STYLE = """
      /* ── MANGA. Cream paper, black ink, one red, screentone everywhere. ──── */
      :root { --paper: #f3efe4; --ink: #121014; --red: #e0352b; --tone: rgba(18,16,20,.3); }
      #root { background: var(--paper); color: var(--ink);
              font-family: Silom, "Courier New", monospace; }
      /* The page itself: paper, with a screentone wash and a faint grain. */
      #page { position: absolute; inset: 0; z-index: 0; background: var(--paper); }
      #tone { position: absolute; inset: 0; z-index: 1; opacity: .16;
              background-image: radial-gradient(circle, var(--ink) 1.7px, transparent 1.9px);
              background-size: 13px 13px; }
      /* Speed lines: a hard conic fan, the comic kind, not a blur. */
      #speed { position: absolute; left: 50%; top: 50%; width: 2200px; height: 2200px;
               margin: -1100px 0 0 -1100px; z-index: 2; opacity: 0;
               background: repeating-conic-gradient(from 0deg, var(--ink) 0deg 0.5deg, transparent 0.5deg 2.6deg);
               -webkit-mask-image: radial-gradient(circle, transparent 26%, #000 56%);
               mask-image: radial-gradient(circle, transparent 26%, #000 56%); }

      /* Every box on this page is a PANEL: thick ink border, hard corners, a gutter. */
      .pan { position: absolute; background: var(--paper); border: 7px solid var(--ink);
             padding: 22px 26px; opacity: 0; }
      .pan.tone { background-image: radial-gradient(circle, var(--ink) 1.7px, transparent 1.9px);
                  background-size: 11px 11px; }
      .pan.red { background: var(--red); color: var(--paper); border-color: var(--ink); }
      .who { font-family: "Courier New", monospace; font-size: 30px; font-weight: 700;
             letter-spacing: .06em; text-transform: uppercase; opacity: .62; }
      .say { font-family: Silom, monospace; font-size: 44px; line-height: 1.12; margin-top: 8px; }

      /* ── the hook: a burst, the shape a comic shouts with ─────────────── */
      #title { left: 0; right: 0; top: 214px; z-index: 30; text-align: center; }
      #burst { position: relative; width: 1012px; height: 640px; margin: 0 auto;
               background: var(--ink); display: flex; flex-direction: column;
               align-items: center; justify-content: center; gap: 2px;
               clip-path: polygon(50% 0%, 60% 11%, 72% 4%, 76% 17%, 90% 15%, 88% 28%, 100% 32%,
                                  92% 43%, 100% 54%, 88% 62%, 93% 76%, 79% 76%, 80% 90%, 67% 85%,
                                  58% 97%, 50% 87%, 42% 97%, 33% 85%, 20% 90%, 21% 76%, 7% 76%,
                                  12% 62%, 0% 54%, 8% 43%, 0% 32%, 12% 28%, 10% 15%, 24% 17%,
                                  28% 4%, 40% 11%); }
      #t1 { font-family: Phosphate, Impact, sans-serif; font-size: 86px; letter-spacing: .02em;
            text-transform: uppercase; color: var(--paper); }
      #t2, #t2b { font-family: Phosphate, Impact, sans-serif; font-size: 142px; line-height: .92;
                  letter-spacing: -.01em; text-transform: uppercase; color: var(--red); }
      /* The caption box a comic puts narration in — bottom-left, ruled, not centred. */
      #t3 { position: absolute; left: 58px; top: 920px; width: 760px; text-align: left;
            background: var(--paper); border: 7px solid var(--ink); padding: 20px 24px;
            font-family: Silom, monospace; font-size: 46px; line-height: 1.1; }

      /* The page's own furniture: a ruled foot with a panel number, the way a comic
         page is laid out. It is on the thumbnail, so it draws from t=0. */
      #foot { position: absolute; left: 58px; right: 58px; top: 1300px; z-index: 30;
              display: flex; align-items: center; gap: 22px; }
      #foot .ln { flex: 1; height: 7px; background: var(--ink); transform: scaleX(0);
                  transform-origin: 0 50%; }
      #foot .no { font-family: Phosphate, Impact, sans-serif; font-size: 54px;
                  text-transform: uppercase; color: var(--ink); }

      /* ── the chat panels ───────────────────────────────────────────────── */
      #c1 { left: 56px;  top: 300px; width: 600px; }
      #c2 { left: 330px; top: 470px; width: 660px; }
      #c3 { left: 56px;  top: 650px; width: 640px; }
      #c4 { left: 300px; top: 826px; width: 700px; }
      #c5 { left: 56px;  top: 1010px; width: 620px; }
      #vote { left: 240px; top: 1180px; width: 760px; text-align: center; }
      #vote .q { font-family: Phosphate, Impact, sans-serif; font-size: 74px;
                 text-transform: uppercase; letter-spacing: .01em; }
      #vote .y { font-family: "Courier New", monospace; font-size: 38px; font-weight: 700;
                 margin-top: 10px; letter-spacing: .1em; }

      /* ── the season, as one big panel ──────────────────────────────────── */
      #big { left: 56px; top: 420px; width: 968px; text-align: center; padding: 40px 30px; }
      #big .n { font-family: Phosphate, Impact, sans-serif; font-size: 230px; line-height: .84;
                letter-spacing: -.02em; }
      #big .n small { display: block; font-family: Silom, monospace; font-size: 46px;
                      letter-spacing: 0; margin-top: 10px; }
      #big .rule { height: 6px; background: var(--ink); margin: 26px 0; }
      #big .z { font-family: Phosphate, Impact, sans-serif; font-size: 150px; color: var(--red);
                line-height: .9; }
      #big .z small { display: block; font-family: Silom, monospace; font-size: 42px;
                      color: var(--ink); margin-top: 8px; }

      /* ── the impact frame: two black frames, reversed out ──────────────── */
      #impact { position: absolute; inset: 0; z-index: 34; opacity: 0; background: var(--ink);
                display: flex; align-items: center; justify-content: center; }
      #impactW { font-family: Phosphate, Impact, sans-serif; font-size: 300px; color: var(--paper);
                 text-transform: uppercase; letter-spacing: -.02em; }

      /* ── the two ways, and the phone, as panels ───────────────────────── */
      #w1 { left: 56px; top: 520px; width: 968px; }
      #w2 { left: 56px; top: 790px; width: 968px; }
      .way-t { font-family: Phosphate, Impact, sans-serif; font-size: 86px; text-transform: uppercase; }
      .way-s { font-family: Silom, monospace; font-size: 42px; margin-top: 10px; }
      #w2 .way-t { color: var(--red); }
      #ph { left: 290px; top: 470px; width: 500px; height: 700px; padding: 0; }
      #phIn { position: absolute; inset: 20px; border: 5px solid var(--ink);
              background-image: radial-gradient(circle, var(--ink) 1.7px, transparent 1.9px);
              background-size: 11px 11px; }
      #phLab { left: 56px; top: 1210px; width: 968px; text-align: center; }
      #phLab .way-t { font-size: 66px; }

      /* ── the close, as the last panel of the page ─────────────────────── */
      #endLogo { left: 56px; right: 56px; top: 520px; z-index: 50; opacity: 0;
                 background: var(--paper); border: 7px solid var(--ink); padding: 40px 30px;
                 text-align: center; }
      #lockup { display: inline-flex; align-items: center; gap: 20px; }
      #shard { width: 52px; height: 116px; flex: none; background: var(--red);
               clip-path: polygon(0 0, 100% 18%, 62% 100%, 18% 62%); }
      #wordmark { font-family: Phosphate, Impact, sans-serif; font-size: 100px;
                  text-transform: uppercase; color: var(--ink); letter-spacing: -.01em; }
      #wordmark b { font-weight: inherit; color: var(--red); }
      #endSub { font-family: Silom, monospace; font-size: 46px; margin-top: 14px; color: var(--ink); }
      #cta { left: 110px; right: 110px; top: 980px; z-index: 50; opacity: 0; }
      .btn { position: relative; height: 150px; background: var(--red); color: var(--paper);
             border: 7px solid var(--ink); font-family: Phosphate, Impact, sans-serif;
             font-size: 72px; text-transform: uppercase; display: flex; align-items: center;
             justify-content: center; overflow: hidden; }
      #ctaShine { position: absolute; top: 0; bottom: 0; left: 0; width: 150px;
                  background: rgba(255,255,255,.3); }
      #endNote { left: 56px; right: 56px; top: 1174px; z-index: 50; opacity: 0; text-align: center;
                 font-family: Silom, monospace; font-size: 40px; color: var(--ink); }
      #chev { left: 490px; top: 1296px; width: 100px; height: 90px; z-index: 50; opacity: 0;
              color: var(--ink); }
"""

OVERLAYS = '''      <div id="page"></div>
      <div id="tone" data-layout-ignore></div>
      <div id="impact" data-layout-ignore><div id="impactW">MUTE</div></div>'''

HOOK = '''        <div id="title" class="abs">
          <div id="burst"><div id="t1">Do you play</div><div id="t2">League</div><div id="t2b">Valorant</div></div>
          <div id="t3">&hellip;or any other ranked game?</div>
        </div>
        <div id="foot"><span class="ln"></span><span class="no">Ranked &mdash; 01</span><span class="ln"></span></div>'''

# The burst is INKED on: it snaps in at an angle and settles, the way a comic shout
# is drawn. The caption box is ruled in from its left edge. No fades anywhere.
HOOK_SCORE = '''        tl.fromTo("#burst", { rotate: -4, scale: 1.06 }, { rotate: 0, scale: 1, duration: 0.7,
          ease: "power3.out", immediateRender: true }, 0);
        tl.fromTo("#t2", { scale: 0.82 }, { scale: 1, duration: 0.34, ease: "back.out(3)",
          immediateRender: false }, W("league") - 0.1);
        tl.fromTo("#t2b", { scale: 0.82 }, { scale: 1, duration: 0.34, ease: "back.out(3)",
          immediateRender: false }, W("valorant") - 0.1);
        tl.fromTo("#foot .ln", { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: "power4.out",
          immediateRender: true }, 0);
        F.speed("#speed", W("league") - 0.12, { d: 0.6, peak: .5, spin: 4 });
        tl.fromTo("#t3", { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, duration: 0.3,
          ease: "power4.out", immediateRender: false }, W("other") - 0.1);
        F.shake("#stage", W("ranked") - 0.06, 9, 0.24, 4);
        tl.to(["#title", "#foot"], { opacity: 0, duration: 0.06, ease: "none",
          immediateRender: false }, Ls[1] - 0.2);'''

BODY = """        <div id="speed" data-layout-ignore></div>

        <div id="c1" class="pan"><div class="who">minute 2</div><div class="say">&ldquo;jg diff, report him&rdquo;</div></div>
        <div id="c2" class="pan"><div class="who">minute 2</div><div class="say">&ldquo;team int, gg&rdquo;</div></div>
        <div id="c3" class="pan tone"><div class="who">minute 4</div><div class="say">&ldquo;i'm afk, not playing this&rdquo;</div></div>
        <div id="c4" class="pan"><div class="who">minute 9</div><div class="say">&ldquo;report mid, trolling&rdquo;</div></div>
        <div id="c5" class="pan"><div class="who">minute 14</div><div class="say">&ldquo;can we just ff&rdquo;</div></div>
        <div id="vote" class="pan red"><div class="q">Surrender</div><div class="y">4 / 5 &mdash; YES</div></div>

        <div id="big" class="pan">
          <div class="n">4<small>strangers a game</small></div>
          <div class="rule"></div>
          <div class="n"><span class="fx-odo" data-fx-odo="300" data-fx-wraps="2"></span><small>hours a season</small></div>
          <div class="rule"></div>
          <div class="z">0<small>divisions</small></div>
        </div>

        <div id="w1" class="pan"><div class="way-t">While you sleep</div><div class="way-s">a verified booster climbs it</div></div>
        <div id="w2" class="pan tone"><div class="way-t">Or duo</div><div class="way-s">beside you, your hands on the keyboard</div></div>

        <div id="ph" class="pan"><div id="phIn"></div></div>
        <div id="phLab" class="pan"><div class="way-t">Live, on your phone</div></div>
"""

SCORE = """        /* Panels are INKED onto the page: they arrive at an angle and snap square.
           Nothing cross-fades — a comic page does not dissolve. */
        const panel = (sel, t, rot) => {
          tl.fromTo(sel, { opacity: 0, scale: 0.88, rotate: rot == null ? -3 : rot },
            { opacity: 1, scale: 1, rotate: 0, duration: 0.26, ease: "back.out(2.2)",
              immediateRender: false }, t);
        };

        /* ── the chat, panel by panel, speeding up ───────────────────────── */
        panel("#c1", W("minute") - 0.12, -3);
        panel("#c2", W("two") + 0.12, 2.5);
        panel("#c3", W("minute", 8.2) - 0.12, -2);
        panel("#c4", W("afk") + 0.2, 3);
        panel("#c5", W("minute", 10.8) - 0.12, -2.5);
        F.speed("#speed", W("twenty") - 0.1, { d: 0.5, peak: .42, spin: -5 });
        panel("#vote", W("surrender") - 0.1, 4);
        F.shake("#stage", W("surrender") - 0.06, 22, 0.5, 3);

        /* ── the season: one panel over the whole page ───────────────────── */
        tl.to(["#c1", "#c2", "#c3", "#c4", "#c5", "#vote"], { opacity: 0, duration: 0.08,
          ease: "none", immediateRender: false }, W("four", 13.2) - 0.26);
        panel("#big", W("four", 13.2) - 0.2, -1.5);
        F.odo("#big .fx-odo", W("three") - 0.08, { d: 0.9, stagger: 0.07 });
        F.punch("#big", W("rank") - 0.08, { to: 1.03, d: 0.36 });

        /* ── MUTE: an impact frame. Two black frames, reversed out. ──────── */
        tl.to("#big", { opacity: 0, duration: 0.05, ease: "none", immediateRender: false },
          W("mute") - 0.14);
        tl.to("#impact", { opacity: 1, duration: 0.04, ease: "none", immediateRender: false },
          W("mute") - 0.14);
        tl.fromTo("#impactW", { scale: 2.6 }, { scale: 1, duration: 0.3, ease: "power4.out",
          immediateRender: false }, W("mute") - 0.12);
        F.speed("#speed", W("mute") - 0.1, { d: 0.7, peak: .7, spin: 7 });
        F.shake("#stage", W("mute") - 0.12, 30, 0.52, 7);
        tl.to("#impact", { opacity: 0, duration: 0.06, ease: "none", immediateRender: false },
          W("whole") + 0.1);

        /* ── the two ways, as two panels ─────────────────────────────────── */
        panel("#w1", W("verified") - 0.12, -2);
        panel("#w2", W("duos") - 0.12, 2);

        /* ── the last panel: the phone ───────────────────────────────────── */
        tl.to(["#w1", "#w2"], { opacity: 0, duration: 0.08, ease: "none",
          immediateRender: false }, W("watch") - 0.3);
        panel("#ph", W("watch") - 0.24, -2);
        panel("#phLab", W("live") - 0.12, 2);
        F.punch("#ph", W("phone") - 0.08, { to: 1.03, d: 0.36 });
"""

# The close is the page's last panel: ruled box, red shard, red button.
CLOSE_SCORE = '''        tl.to("#stage", { opacity: 0, duration: 0.1, ease: "none", immediateRender: false }, tEnd - 0.16);
        tl.fromTo("#endLogo", { opacity: 0, scale: 0.9, rotate: -2 },
          { opacity: 1, scale: 1, rotate: 0, duration: 0.3, ease: "back.out(2.2)",
            immediateRender: false }, tEnd);
        tl.fromTo("#endSub", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tEnd + 0.24);
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tEnd + 1.1);
        tl.fromTo("#cta", { opacity: 0, scale: 0.86, rotate: 2 },
          { opacity: 1, scale: 1, rotate: 0, duration: 0.3, ease: "back.out(2.4)",
            immediateRender: false }, tCta - 0.26);
        F.shine("#ctaShine", tCta + 0.5, { from: -180, to: 1000, d: 0.7 });
        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tCta + 0.44);
        tl.fromTo("#chevIn", { y: -8 }, { y: 12, duration: 0.3, ease: "steps(3)", yoyo: true,
          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.6) - 1), immediateRender: false }, tCta + 0.74);'''
