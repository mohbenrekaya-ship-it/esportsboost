#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble batch 3's twenty index.html files from one head, one close and one
part per film.

    python3 _batch3/build_pages.py              # all twenty
    python3 _batch3/build_pages.py killfeed …   # just these

WHY THESE ARE GENERATED AND BATCHES 1-2 ARE NOT. Thirteen hand-written films was
thirteen copies of the same <head>, the same brand lockup and the same CTA
block, and they had already drifted: the chevron sat at three different heights
and two films carried a stale font list. Twenty more copies is not a style
choice, it is a guarantee that a fix reaches one film and no other. So the parts
that are THE SAME are written once here, and a film's own file carries only what
makes it that film: its place (STYLE + BODY) and its score (SCORE).

The split is exactly: this file owns the hook in, the hook out, the stage fade,
the lockup, the button, the shine and the chevrons — every beat that is
identical across the campaign — and a part owns the middle. A part never writes
a <head> and never writes the close.

⚠ RUN build_film.py FIRST. A part's score hangs on W("word") and Ls[i], which
come out of assets/timing.js; the duration written into #root and the <audio>
is read from it here, so a film with no take yet cannot be assembled. The order
for a new film is: build_film.py <name> --new (take + timing + soundtrack),
write the part, then this.
"""
import importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
sys.path.insert(0, FILMS_DIR)
sys.path.insert(0, HERE)      # so a part can `import blocks`
from scripts import FILMS                                      # noqa: E402

HEAD = open(os.path.join(HERE, 'head.html'), encoding='utf-8').read()
CLOSE = open(os.path.join(HERE, 'close.html'), encoding='utf-8').read()

# The shared score. Everything in here is a beat that must be the same in all
# twenty, so it lives in one place: the hook (line 1 settles rather than rising,
# because frame 0 is the social thumbnail and a mask rise starting at 0.1 leaves
# it blank), the hook's exit, the stage fade, and the close.
#
# ⚠ THE CLOSE IS BUILT TO THE SPOKEN CTA, NOT TO THE LOCKUP. tEnd is the brand
# line and tCta the last line; the button lands on tCta, so it arrives WITH the
# words "click the link below" rather than sitting on screen waiting for them. A
# CTA already on screen when the voice reaches it is furniture, not a call to
# action — and on the two batch-2 films that got this wrong the gap measured 3.1s
# as a dead_stretch.
SCORE_WRAP = '''    <script>
      window.__timelines = window.__timelines || {};
      /* Expand the kit's [data-fx-*] markers into real DOM, synchronously, before
         anything measures or renders: a burst assembled later is a burst the first
         frame does not have, and the layout checker would see an empty box. */
      FX.build(document);
      Promise.all(["700 100px Inter", "600 60px Inter", "400 40px Inter"].map((f) => document.fonts.load(f))).then(() => {
        /* Long headings shrink until they fit on one line (class .fit). */
        for (const el of document.querySelectorAll(".fit")) {
          let fs = parseFloat(getComputedStyle(el).fontSize);
          while (el.scrollWidth > el.clientWidth + 1 && fs > 28) { fs -= 2; el.style.fontSize = fs + "px"; }
        }
        const tl = gsap.timeline({ paused: true });
        const F = FX.bind(tl);
        const Ls = VO.lines.map((l) => l.start), Le = VO.lines.map((l) => l.end), T = VO.total;

        /* ── the hook, shared by the whole campaign ───────────────────────── */
        tl.fromTo("#t1", { scale: 1.075 }, { scale: 1, duration: 0.8, ease: "power3.out", immediateRender: true }, 0);
        F.rise("#t2", W("league") - 0.14, 0.52);
        F.rgb("#t2", W("valorant") - 0.05, { amp: 22, n: 4, d: 0.52 });
        F.rise("#t3", W("valorant") + 0.42, 0.5);
        F.out("#title", Ls[1] - 0.34, { d: 0.42, y: -52 });

__SCORE__

        /* ── the close, shared by the whole campaign ──────────────────────── */
        const tEnd = Ls[Ls.length - 2], tCta = Ls[Ls.length - 1];
        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);
        tl.fromTo("#endLogo", { opacity: 0, scale: 0.88 },
          { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tEnd);
        F.rise("#endSub", tEnd + 0.16, 0.44);
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);
        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);
        F.shine("#ctaShine", tCta + 0.55);
        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);
        /* The chevrons nod a WHOLE number of times, so the loop ends on the resting
           state rather than wherever the last frame happens to fall. */
        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,
          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);

        const film = gsap.timeline({ paused: true });
        film.add(tl.paused(false).timeScale(VO.speed || 1), 0);
        window.__timelines["main"] = film;
      });
    </script>
  </body>
</html>
'''

# The hook's own markup. `data-fx-rgb` on line 2 is what gives the batch its
# signature: the two channel ghosts ship in the DOM (a glitch assembled by script
# is a glitch the frame does not have) and fx.js pulls them apart on the word.
HOOK = '''        <div id="title" class="abs">
          <div class="fx-m" data-layout-allow-overflow data-layout-allow-occlusion><div id="t1">Do you play</div></div>
          <div class="fx-m" data-layout-allow-overflow data-layout-allow-occlusion><div id="t2" class="fx-rgb" data-fx-rgb>LEAGUE &middot; VALORANT</div></div>
          <div class="fx-m" data-layout-allow-overflow data-layout-allow-occlusion><div id="t3">or any other ranked game?</div></div>
        </div>
'''

# The overlays every film gets, OUTSIDE #stage so the grade and the flash are not
# faded out by the stage's own exit.
OVERLAYS = '''      <!-- The grade and the hard cuts. Outside #stage on purpose: the stage fades at
           the close, and the ground, the vignette and the scan lines belong to the frame,
           not the scene. The glow in particular HAS to live out here — inside #stage it
           faded with it, and the brand lockup and the button spent the last three seconds
           of every film on flat black. -->
      <div id="ground" class="fx-bloom" data-layout-ignore></div>
      <div id="flash" class="fx-flash"></div>
      <!-- The bars rest off-frame (translateY ±100%) and slam in on an impact, which
           reads to the layout checker as escaping their parent — hence the markers. -->
      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i><i data-layout-allow-overflow></i></div>
      <div class="fx-scan" data-layout-ignore></div>
      <div class="fx-vig" data-layout-ignore></div>
'''


def part(name):
    p = os.path.join(HERE, 'parts', name.replace('-', '_') + '.py')
    spec = importlib.util.spec_from_file_location('part_' + name.replace('-', '_'), p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def duration(proj):
    """The film's length, read out of the take's own timing.js."""
    t = os.path.join(proj, 'assets', 'timing.js')
    if not os.path.exists(t):
        raise SystemExit('%s has no assets/timing.js — run build_film.py %s --new first'
                         % (proj, os.path.basename(proj)))
    s = open(t, encoding='utf-8').read()
    return json.loads(s[s.index('{'):s.rindex(';')])['total']


def one(name):
    F = FILMS[name]
    proj = os.path.join(FILMS_DIR, name)
    P = part(name)
    total = duration(proj)

    head = (HEAD.replace('__TITLE__', F['title'])
                .replace('__PLACE__', P.PLACE.strip()))
    close = (CLOSE.replace('__SUB__', P.SUB)
                  .replace('__NOTE__', P.NOTE)
                  .replace('data-duration="30"', 'data-duration="%s"' % total))

    out = [head, P.STYLE.rstrip('\n'), '    </style>', '  </head>', '  <body>',
           '    <div id="root" data-composition-id="main" data-start="0" data-duration="%s" '
           'data-film data-width="1080" data-height="1920">' % total,
           '      <div id="stage">',
           P.BODY.rstrip('\n'),
           HOOK.rstrip('\n'),
           '      </div>',
           OVERLAYS.rstrip('\n'),
           close.rstrip('\n'),
           '    </div>',
           SCORE_WRAP.replace('__SCORE__', P.SCORE.rstrip('\n'))]
    html = '\n'.join(out)

    with open(os.path.join(proj, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)
    print('%-12s -> %s/index.html  (%s s, %d lines)' % (name, name, total, html.count('\n') + 1))


def main():
    names = sys.argv[1:] or [k for k in FILMS if FILMS[k]['n'] >= 14]
    for n in sorted(names, key=lambda k: FILMS[k]['n']):
        one(n)


if __name__ == '__main__':
    main()
