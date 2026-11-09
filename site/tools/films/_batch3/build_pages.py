#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble batch 3's index.html files: one shell, one part per film.

    python3 _batch3/build_pages.py              # every batch-3 film
    python3 _batch3/build_pages.py killfeed …   # just these

⚠ A PART OWNS ITS WHOLE LOOK, INCLUDING THE HOOK AND THE CLOSE. The first cut of
this batch shared a palette, a typeface, a hook screen and a close across twenty
films and only varied the middle — which read as ONE video with twenty middles,
and was rejected on exactly that. The shell (`head.html`) now carries the render
contract and nothing else: scripts, a reset, the frame box, `#stage`. Ground,
type, colour, the hook and the close come from the film.

A part is a module in `_batch3/parts/` exposing:

    PLACE    one paragraph: the place and how the film moves through it
    STYLE    the film's ENTIRE stylesheet — ground, fonts, palette, hook, close
    BODY     the scene, which is dropped inside #stage
    SCORE    the middle of the timeline (F, W, Ls, Le, T are in scope)

and optionally, to replace the defaults below:

    FONTS       faces to wait on before measuring, e.g. ["700 100px Impact"]
    HOOK        markup for the three hook lines
    HOOK_SCORE  how they arrive and leave
    CLOSE       markup for the lockup, the button and the chevrons
    CLOSE_SCORE how the close assembles
    OVERLAYS    full-frame layers (the flash and the letterbox bars by default)
    HEAD        extra tags in <head> — an SVG filter bank, a shader, an import map
    TAIL        markup/scripts after the close — a <canvas>, say
    MODULE      an ES module written to <film>/assets/scene3d.js and referenced from
                the page; use it for a Three.js scene rather than inlining one

⚠ RUN build_film.py FIRST. A score hangs on W("word") and Ls[i], which come from
assets/timing.js; the duration written into #root and the <audio> is read from it
here. The order for a new film is: build_film.py <name> --new, write the part,
then this.
"""
import importlib.util, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
sys.path.insert(0, FILMS_DIR)
sys.path.insert(0, HERE)          # so a part can `import blocks` / `import kit`
from scripts import FILMS                                      # noqa: E402

HEAD = open(os.path.join(HERE, 'head.html'), encoding='utf-8').read()

# ── defaults a part may replace outright ─────────────────────────────────────
# The three hook lines. The WORDS are fixed for the campaign; how they look is
# the film's business, so a part that keeps this default must at least style
# #t1/#t2/#t3 itself — there is no styling for them in the shell.
DEFAULT_HOOK = '''        <div id="title" class="abs">
          <div class="fx-m"><div id="t1">Do you play</div></div>
          <div class="fx-m"><div id="t2">LEAGUE &middot; VALORANT</div></div>
          <div class="fx-m"><div id="t3">or any other ranked game?</div></div>
        </div>'''

DEFAULT_HOOK_SCORE = '''        tl.fromTo("#t1", { scale: 1.075 }, { scale: 1, duration: 0.8, ease: "power3.out", immediateRender: true }, 0);
        F.rise("#t2", W("league") - 0.14, 0.52);
        F.rise("#t3", W("valorant") + 0.42, 0.5);
        F.out("#title", Ls[1] - 0.34, { d: 0.42, y: -52 });'''

# The brand lockup is the one thing that may NOT be redrawn: a logo in an ad has
# to match the page the click lands on. Its TREATMENT is free — on a flat colour
# field, inside a comic panel, over a VHS frame — and every theme restyles it.
DEFAULT_CLOSE = '''      <div id="endLogo" class="abs">
        <div id="lockup"><span id="shard"></span><span id="wordmark">esports<b>boost</b></span></div>
        <div class="fx-m"><div id="endSub">__SUB__</div></div>
      </div>
      <div id="cta" class="abs"><div class="btn"><span>Get my rank</span><div id="ctaShine" data-layout-allow-overflow></div></div></div>
      <div id="endNote" class="abs"><div id="enSub">__NOTE__</div></div>
      <div id="chev" class="abs"><svg id="chevIn" width="100" height="90" viewBox="0 0 60 54"><path d="M14 10l16 13 16-13M14 27l16 13 16-13" stroke="currentColor" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round" /></svg></div>'''

# ⚠ The close is built to the SPOKEN CTA, not to the lockup. tEnd is the brand
# line and tCta the last line, so the button arrives WITH "click the link below"
# rather than sitting on screen waiting for it — a CTA already up when the voice
# reaches it is furniture, and on two batch-2 films that gap measured 3.1s dead.
DEFAULT_CLOSE_SCORE = '''        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);
        tl.fromTo("#endLogo", { opacity: 0, scale: 0.88 },
          { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tEnd);
        F.rise("#endSub", tEnd + 0.16, 0.44);
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);
        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);
        F.shine("#ctaShine", tCta + 0.55);
        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);
        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,
          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'''

DEFAULT_OVERLAYS = '''      <div id="flash" class="fx-flash"></div>
      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i><i data-layout-allow-overflow></i></div>'''

DEFAULT_FONTS = ['700 100px Inter', '400 40px Inter']

PAGE = '''%(head)s
%(style)s
    </style>
%(extra_head)s  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%(total)s" data-film data-width="1080" data-height="1920">
      <div id="stage">
%(body)s
%(hook)s
      </div>
%(overlays)s
%(close)s
%(tail)s
      <!-- Soundtrack (voice + music + cues), written by ../build_film.py. -->
      <audio id="bande-son" class="clip" data-start="0" data-duration="%(total)s" data-track-index="9" data-volume="1" src="assets/bande-son.wav"></audio>
    </div>

    <script>
      window.__timelines = window.__timelines || {};
      /* Expand the kit's [data-fx-*] markers into real DOM, synchronously, before
         anything measures: a burst assembled later is a burst the first frame does
         not have, and the layout checker would see an empty box. */
      FX.build(document);
      Promise.all(%(fonts)s.map((f) => document.fonts.load(f))).then(() => {
        for (const el of document.querySelectorAll(".fit")) {
          let fs = parseFloat(getComputedStyle(el).fontSize);
          while (el.scrollWidth > el.clientWidth + 1 && fs > 28) { fs -= 2; el.style.fontSize = fs + "px"; }
        }
        const tl = gsap.timeline({ paused: true });
        const F = FX.bind(tl);
        const Ls = VO.lines.map((l) => l.start), Le = VO.lines.map((l) => l.end), T = VO.total;
        const tEnd = Ls[Ls.length - 2], tCta = Ls[Ls.length - 1];

        /* ── the hook ─────────────────────────────────────────────────────── */
%(hook_score)s

%(score)s

        /* ── the close ────────────────────────────────────────────────────── */
%(close_score)s

        const film = gsap.timeline({ paused: true });
        film.add(tl.paused(false).timeScale(VO.speed || 1), 0);
        window.__timelines["main"] = film;
      });
    </script>
  </body>
</html>
'''


def part(name):
    p = os.path.join(HERE, 'parts', name.replace('-', '_') + '.py')
    spec = importlib.util.spec_from_file_location('part_' + name.replace('-', '_'), p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def duration(proj, name):
    t = os.path.join(proj, 'assets', 'timing.js')
    if not os.path.exists(t):
        raise SystemExit('%s has no assets/timing.js — run build_film.py %s --new first'
                         % (proj, name))
    s = open(t, encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rindex(';')])['total']


def one(name):
    F = FILMS[name]
    proj = os.path.join(FILMS_DIR, name)
    P = part(name)
    total = duration(proj, name)
    g = lambda k, d: getattr(P, k, d)                                  # noqa: E731

    close = (g('CLOSE', DEFAULT_CLOSE).replace('__SUB__', g('SUB', 'PICK YOUR RANK'))
                                      .replace('__NOTE__', g('NOTE', 'Money back until a booster takes it')))
    html = PAGE % dict(
        head=HEAD.replace('__TITLE__', F['title']).replace('__PLACE__', P.PLACE.strip()),
        style=P.STYLE.rstrip('\n'),
        extra_head=g('HEAD', ''),
        body=P.BODY.rstrip('\n'),
        hook=g('HOOK', DEFAULT_HOOK).rstrip('\n'),
        overlays=g('OVERLAYS', DEFAULT_OVERLAYS).rstrip('\n'),
        close=close.rstrip('\n'),
        tail=g('TAIL', ''),
        total=total,
        fonts=json.dumps(g('FONTS', DEFAULT_FONTS)),
        hook_score=g('HOOK_SCORE', DEFAULT_HOOK_SCORE).rstrip('\n'),
        score=P.SCORE.rstrip('\n'),
        close_score=g('CLOSE_SCORE', DEFAULT_CLOSE_SCORE).rstrip('\n'),
    )
    mod = g('MODULE', '')
    if mod:
        ap = os.path.join(proj, 'assets')
        os.makedirs(ap, exist_ok=True)
        with open(os.path.join(ap, 'scene3d.js'), 'w', encoding='utf-8') as f:
            f.write(mod.lstrip('\n'))

    with open(os.path.join(proj, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print('%-12s -> %s/index.html  (%s s, %d lines)' % (name, name, total, html.count('\n') + 1))


def main():
    names = sys.argv[1:] or [k for k in FILMS if FILMS[k]['n'] >= 14]
    for n in sorted(names, key=lambda k: FILMS[k]['n']):
        one(n)


if __name__ == '__main__':
    main()
