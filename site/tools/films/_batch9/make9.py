#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Films 102-105 — four on the spine of `two-ways`, the film that sold.

    cd site/tools/films
    <venv> _batch9/make9.py            # all four, or name them
    <venv> build_film.py <name>        # the take -> timing.js + the soundtrack
    cd <name> && npx hyperframes check
    <venv> build_film.py <name> --render

⚠ THE SHELL IS `two-ways/index.html` ITSELF, READ AT GENERATE TIME — not a copy
of it. These four exist to be run against the film they came from, so a change
to its hook, its grade, its close or its type scale has to reach them without a
second edit; a forked copy is how five films that are supposed to differ in one
variable quietly start differing in four. Only three regions are substituted:
the problem panel, the two lanes, and the stretch of score between the hook and
the handset. Everything else is two-ways', byte for byte.

⚠ EVERY ANCHOR IS A SPOKEN WORD AND W() TAKES THE FIRST AT OR AFTER ITS FLOOR,
so a word that occurs twice in a take resolves to the earlier one. Each spec
below is written against its own script with that in mind — "a couple of hours"
rather than "two hours" because the pivot rides on "two"; "starting" rather than
"tonight" in 105's second lane because line 4 says "tonight" first. ANY_TWICE at
the foot re-derives this from scripts.py and fails the build rather than letting
a reworded line silently move a cue onto the wrong second.
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
sys.path.insert(0, FILMS_DIR)
from scripts import FILMS                                            # noqa: E402

SHELL = os.path.join(FILMS_DIR, 'two-ways', 'index.html')
CARRY = ('hyperframes.json', 'package.json', 'AGENTS.md', 'CLAUDE.md')

# ── per film: the problem panel, the two lanes, and the words they ride on ───
# slots:  (label, kind) — kind "you" is the ember cell, "bad" the red one.
# lane:   (tag, line, icon, [(bullet, anchor), (bullet, anchor)], enter, pulse)
SPEC = {
    'the-leaver': dict(
        head='Your ranked queue', foot='Gone at minute four',
        slots=[('You', 'you'), ('Stranger', ''), ('Stranger', ''),
               ('Stranger', ''), ('Stranger', 'bad')],
        slot_at='them', foot_at='minute',
        a=('Duo', 'A top player with you', 'pair',
           [('Every game', ('game', 3)), ('He does not leave', ('leave', 0))], 'duo', 'top'),
        b=('Solo', 'Not in the lobby', 'moon',
           [('Not your problem', ('lobby', 0)), ('It happens anyway', ('climb', 4))], 'solo', '')),
    'couple-of-hours': dict(
        head='Your night', foot='A couple of hours, one game played',
        slots=[('You', 'you'), ('Queue', ''), ('Queue', ''),
               ('Dodge', 'bad'), ('1 game', '')],
        slot_at='hours', foot_at='eats',
        a=('Solo', 'You close the laptop', 'moon',
           [('We climb it', ('climb', 3)), ('While you sleep', ('sleep', 0))], 'solo', 'laptop'),
        b=('Net wins', 'The games you drop', 'pair',
           [('Wins only', ('dropping', 0)), ('Nothing else', ('nothing', 0))], 'net', '')),
    'the-wall': dict(
        head='Your climb', foot='Close, then straight back down',
        slots=[('You', 'you'), ('Up', ''), ('Up', ''), ('Back', 'bad'), ('Back', 'bad')],
        slot_at='time', foot_at='down',
        a=('Duo', 'A top player with you', 'pair',
           [("Until you're through it", ('through', 0)),
            ('Hands on the keyboard', ('hands', 0))], 'duo', 'top'),
        b=('Solo', 'You close the laptop', 'moon',
           [('We climb it', ('laptop', 0)), ('You wake up past it', ('wake', 0))], 'solo', '')),
    'before-the-season-ends': dict(
        head='The season', foot='At this rate, not this season',
        slots=[('Now', 'you'), ('Week', ''), ('Week', ''), ('Week', ''), ('Ends', 'bad')],
        slot_at='rate', foot_at='there',
        a=('Solo', 'You close the laptop', 'moon',
           [('We climb it tonight', ('tonight', 3)), ('It runs without you', ('runs', 0))],
           'solo', 'laptop'),
        b=('Duo', 'A top player with you', 'pair',
           [('Starting tonight', ('starting', 0)),
            ('Hands on the keyboard', ('hands', 0))], 'duo', '')),

    # ── 106-111 · THE FRAMEWORKS. Same shell, same hook, same last four lines;
    # what moves is lines 2-5, and therefore the panel and the two cards. Two
    # AIDA (106, 107), two PAS (108, 110), two BAB (109, 111). Each carries its
    # own `pivot` — see score() for why it must sit late in line 3.
    'one-seat': dict(                                              # 106 · AIDA
        head='Your lobby', foot='One seat is yours. The rest is luck.',
        slots=[('You', 'you'), ('Random', ''), ('Random', ''),
               ('Random', ''), ('Random', '')],
        you_at='skill', slot_at='control', foot_at='shows', pivot=('two', 3),
        a=('Duo', 'A top player with you', 'pair',
           [('The seat next to yours', ('beside', 0)), ('Every game', ('game', 3))], 'duo', 'top'),
        b=('Solo', 'You close the laptop', 'moon',
           [('We climb it', ('laptop', 0)), ('It runs without you', ('runs', 0))], 'solo', '')),
    'first-four-minutes': dict(                                    # 107 · AIDA
        head='Your game', foot='Decided at four. You play thirty.',
        slots=[('Min 1', 'you'), ('Min 4', 'bad'), ('Min 10', ''),
               ('Min 20', ''), ('Min 30', '')],
        you_at='losses', slot_at='decided', foot_at='thirty', pivot=('two', 3),
        a=('Duo', 'A top player with you', 'pair',
           [('On your team', ('team', 3)), ('From minute one', ('minute', 0))], 'duo', 'top'),
        b=('Solo', 'You do not play them', 'moon',
           [('You skip them', ('play', 4)), ('The rank still arrives', ('arrives', 0))], 'solo', '')),
    'the-smurf': dict(                                             # 108 · PAS
        head='Every lobby', foot='Three ranks up, on the other team.',
        slots=[('You', 'you'), ('Random', ''), ('Random', ''),
               ('Random', ''), ('Smurf', 'bad')],
        you_at='has', slot_at='someone', foot_at='above', pivot=('two', 3),
        a=('Duo', 'One of them with you', 'pair',
           [('On your side', ('side', 0)), ('Every game', ('game', 3))], 'duo', 'put'),
        b=('Solo', 'Not in the lobby', 'moon',
           [('He plays it', ('plays', 0)), ('You are not there', ('lobby', 4))], 'solo', '')),
    # ⚠ the odd cell is FIRST here and it is the viewer. Every other panel in
    # the batch opens on an ember "You"; this one opens on a red one, because
    # the before state of a BAB is being the person outside the lobby.
    'the-invite': dict(                                            # 109 · BAB
        head='Their lobby', foot='They moved up. The invites stopped.',
        slots=[('You', 'bad'), ('Friend', ''), ('Friend', ''),
               ('Friend', ''), ('Friend', '')],
        you_at='friends', slot_at='moved', foot_at='stopped', pivot=('two', 3),
        a=('Duo', 'A top player with you', 'pair',
           [('On your team', ('team', 3)), ('Until you are in it', ('until', 3))], 'duo', 'top'),
        b=('Solo', 'You close the laptop', 'moon',
           [('We climb it', ('laptop', 0)), ('You get there', ('there', 4))], 'solo', '')),
    'one-more-game': dict(                                         # 110 · PAS
        head='One more game', foot='Three hours later, lower than you started.',
        slots=[('You', 'you'), ('Loss', 'bad'), ('Loss', 'bad'),
               ('One more', ''), ('Lower', 'bad')],
        you_at='lose', slot_at='more', foot_at='lower', pivot=('two', 3),
        a=('Duo', 'A top player with you', 'pair',
           [('On your team', ('team', 3)), ('The losses stop', ('losses', 0))], 'duo', 'top'),
        b=('Solo', 'You stop queueing', 'moon',
           [('You stop', ('queueing', 0)), ('The rank goes up', ('anyway', 0))], 'solo', '')),
    'your-week': dict(                                             # 111 · BAB
        head='Your week', foot='Ends exactly where it started.',
        slots=[('Mon', 'you'), ('Tue', ''), ('Wed', ''), ('Thu', ''), ('Sun', 'bad')],
        you_at='right', slot_at='now', foot_at='started', pivot=('two', 3),
        a=('Duo', 'A top player with you', 'pair',
           [('You keep playing', ('team', 3)), ('Every night of it', ('night', 0))], 'duo', 'top'),
        b=('Solo', 'You get the week back', 'moon',
           [('The week is yours', ('back', 4)), ('The rank moves anyway', ('moves', 0))], 'solo', '')),
}

ICON = {'pair': '<span class="pair"><span class="dot"></span><span class="dot b"></span></span>',
        'moon': '<span id="moon"></span>'}


def anchor(a):
    """A spoken word plus the line it must not be taken from before."""
    w, floor = a if isinstance(a, tuple) else (a, 0)
    return 'W("%s")' % w if not floor else 'W("%s", Ls[%d])' % (w, floor)


def panel(s):
    rows = []
    for i, (label, kind) in enumerate(s['slots']):
        sid = 'sYou' if i == 0 else 's%d' % (i + 1)
        cls = 'slot bad' if kind == 'bad' else 'slot'
        rows.append('          <div class="%s" id="%s"><span class="f"></span>'
                    '<span class="n">%s</span></div>' % (cls, sid, label))
    return ('      <div id="queue" class="abs" data-layout-allow-overlap>\n'
            '        <div id="qHead">%s</div>\n        <div id="qRow">\n%s\n        </div>\n'
            '        <div id="qFoot">%s</div>\n      </div>'
            % (s['head'], '\n'.join(rows), s['foot']))


# ⚠ A LANE LINE IS ONE LINE, AND 22 CHARACTERS IS THE BUDGET. The two cards
# sit side by side in 900px, so each gets about 390px of inner width; at the
# .lTxt size that is ~22 characters. Past it the line wraps and the pair stops
# sharing a baseline — one card says its promise on one line and the other on
# two, which reads as a layout fault rather than as two equal options. The
# owner caught exactly that on 109 (2026-12-12). The text is on screen only,
# never spoken, so shortening one costs a rebuild and no take.
LANE_LINE_MAX = 22
BULLET_MAX = 23


def lane(lid, bul_ids, L):
    tag, line, icon, bullets, _enter, _pulse = L
    if len(line) > LANE_LINE_MAX:
        raise SystemExit('lane line %r is %d chars, over the %d that fit on one line'
                         % (line, len(line), LANE_LINE_MAX))
    for b, _a in bullets:
        # a bullet gives up the tick and its gap, so it has ~32px less to play with
        if len(b) > BULLET_MAX:
            raise SystemExit('bullet %r is %d chars, over the %d that fit on one line'
                             % (b, len(b), BULLET_MAX))
    bs = '\n'.join('            <div class="bul" id="%s"><b>&#10003;</b>%s</div>' % (i, b)
                   for i, (b, _a) in zip(bul_ids, bullets))
    return ('        <div class="lane" id="%s">\n          <div class="lIco">%s</div>\n'
            '          <div class="lTag">%s</div>\n          <div class="lTxt">%s</div>\n'
            '          <div class="lBul">\n%s\n          </div>\n        </div>'
            % (lid, ICON[icon], tag, line, bs))


def lanes(s):
    return ('      <div id="lanes" class="abs" data-layout-allow-overlap>\n%s\n%s\n      </div>'
            % (lane('lDuo', ('d1', 'd2'), s['a']), lane('lSolo', ('s1b', 's2b'), s['b'])))


def score(s):
    a, b = s['a'], s['b']
    # ⚠ THE PIVOT IS A WORD LATE IN LINE 3, AND IT IS PER FILM. The two-ways
    # set says "two ways out of it" there and rides on "two"; the framework
    # films (106-111) never say it, so each names its own. It has to sit LATE
    # in that line: the lanes CONTAINER is unhidden at pivot - 0.2 while the
    # first lane starts fading in at its own word in line 4. A pivot early in
    # line 3 therefore puts two labelled cards on screen before the voice has
    # introduced them, and one taken from line 4 unhides the container after
    # the card has already begun to fade in — which draws nothing at all.
    piv = anchor(s.get('pivot', ('two', 2)))
    # ⚠ 106-111 ride on ('two', 3): the bridge opens LINE 4, not line 3, so the
    # floor is what keeps 110 off the "two" in "You lose two" two lines earlier.
    # The ordering still holds because "two" and "Duo" are in the same spoken
    # line, about a second and a half apart: container at pivot - 0.2, first
    # lane at its own word well after it.
    o = ['        /* --- the problem, and the panel that shows it --- */',
         '        tl.to("#title", { opacity: 0, y: -46, duration: 0.5, ease: "power2.in" }, Ls[1] - 0.25);',
         '        tl.to("#queue", { opacity: 1, y: 0, scale: 1, duration: 0.8, ease: "power3.out" }, Ls[1] - 0.2);',
         '        LIT("#sYou", W("%s") - 0.15);' % s.get('you_at', 'stuck')]
    for i, d in enumerate((-0.05, 0.22, 0.44, 0.66)):
        o.append('        LIT("#s%d", W("%s") %s %.2f);'
                 % (i + 2, s['slot_at'], '-' if d < 0 else '+', abs(d)))
    o += ['        tl.fromTo("#qFoot", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.45,'
          ' ease: "power3.out" }, W("%s") - 0.15);' % s['foot_at'], '',
          '        /* --- the queue lifts, the two lanes take the middle --- */',
          '        /* the pivot: the word that lifts the panel and brings the lanes in */',
          '        tl.to("#queue", { y: -400, scale: 0.88, opacity: 0.4, duration: 0.85,'
          ' ease: "power2.inOut" }, %s - 0.4);' % piv,
          '        tl.to("#lanes", { opacity: 1, duration: 0.01 }, %s - 0.2);' % piv,
          '        tl.fromTo("#lDuo", { opacity: 0, y: 56 }, { opacity: 1, y: 0, duration: 0.55,'
          ' ease: "power3.out" }, W("%s") - 0.3);' % a[4]]
    if a[5]:
        o.append('        tl.fromTo("#lDuo .lIco", { scale: 1 }, { scale: 1.12, duration: 0.3,'
                 ' ease: "power2.out", yoyo: true, repeat: 1 }, W("%s") - 0.1);' % a[5])
    o += ['        BUL("#d1", %s - 0.1);' % anchor(a[3][0][1]),
          '        BUL("#d2", %s - 0.1);' % anchor(a[3][1][1]),
          '        tl.fromTo("#lSolo", { opacity: 0, y: 56 }, { opacity: 1, y: 0, duration: 0.55,'
          ' ease: "power3.out" }, W("%s") - 0.3);' % b[4],
          '        BUL("#s1b", %s - 0.1);' % anchor(b[3][0][1]),
          '        BUL("#s2b", %s - 0.1);' % anchor(b[3][1][1])]
    moon = a if a[2] == 'moon' else (b if b[2] == 'moon' else None)
    if moon:
        o.append('        tl.fromTo("#moon", { scale: 0.6, opacity: 0.4 }, { scale: 1, opacity: 1,'
                 ' duration: 0.5, ease: "back.out(1.8)" }, %s + 0.05);' % anchor(moon[3][1][1]))
    return '\n'.join(o) + '\n'


SFX = '''# -*- coding: utf-8 -*-
"""Cues for "%(title)s" — generated by _batch9/make9.py. The shape is two-ways':
five taps down the panel, a boom on the line that names the problem, then one
pop per lane and a check per bullet, and the handset keeps the only sparkle."""


def cues(W, L, lines, total):
    f = W(%(slot_at)r) - 0.05
    return [
        ('riser', 0.0, 0.26),
        ('tap', W(%(you_at)r) - 0.15, 0.45),
        *[('tap', f + d, 0.4) for d in (0, 0.22, 0.44, 0.66)],
        ('boom', W(%(foot_at)r) - 0.15, 0.5),
        ('pop', W(%(a_enter)r) - 0.3, 0.5),
        ('check', %(a1)s - 0.1, 0.4),
        ('check', %(a2)s - 0.1, 0.4),
        ('pop', W(%(b_enter)r) - 0.3, 0.5),
        ('check', %(b1)s - 0.1, 0.4),
        ('check', %(b2)s - 0.1, 0.4),
        ('ding', W('watch', L[5]) - 0.35, 0.55),
        ('sparkle', W('live', L[5]) - 0.2, 0.6),
        ('pop', L[7] + 0.3, 0.6),
        ('ding', L[8] - 0.3, 0.55),
    ]
'''


def sfx_src(name, s):
    def A(a):
        w, floor = a if isinstance(a, tuple) else (a, 0)
        return 'W(%r)' % w if not floor else 'W(%r, L[%d])' % (w, floor)
    return SFX % dict(title=FILMS[name]['title'], slot_at=s['slot_at'], foot_at=s['foot_at'],
                      you_at=s.get('you_at', 'stuck'),
                      a_enter=s['a'][4], b_enter=s['b'][4],
                      a1=A(s['a'][3][0][1]), a2=A(s['a'][3][1][1]),
                      b1=A(s['b'][3][0][1]), b2=A(s['b'][3][1][1]))


def cut(html, start, end, new, what):
    i, j = html.index(start), html.index(end)
    assert i < j, what
    return html[:i] + new + '\n\n' + html[j:]


def build(name):
    s = SPEC[name]
    html = open(SHELL, encoding='utf-8').read()
    # the red cell the problem panels need and two-ways never did
    html = html.replace(
        '      #qFoot {',
        '      /* ⚠ one cell may be the thing that is wrong — the one who left, the\n'
        '         dodge, the slide back, the week the season runs out. Red, not dimmed:\n'
        '         a dimmed cell reads as "not yet", which is the opposite. */\n'
        '      .slot.bad { border-color: rgba(224,87,79,.55); background: rgba(34,14,13,.85); }\n'
        '      .slot.bad .f { background: rgba(224,87,79,.38); }\n'
        '      .slot.bad .n { color: #ffd9d3; }\n'
        # ⚠ THE FIRST CELL IS #sYou AND AN ID BEATS A CLASS, so `.slot.bad`
        # alone could never colour it — 109 asked for a red first cell (being
        # the one outside the lobby IS its before-state) and silently got the
        # ember one, which says the opposite.
        '      #sYou.bad { border-color: rgba(224,87,79,.6); background: rgba(34,14,13,.9); }\n'
        '      #sYou.bad .f { background: rgba(224,87,79,.45); }\n'
        '      #sYou.bad .n { color: #ffd9d3; }\n'
        '      #qFoot {', 1)
    html = cut(html, '      <div id="queue"', '      <div id="lanes"', panel(s), 'queue')
    html = cut(html, '      <div id="lanes"', '      <div id="phone"', lanes(s), 'lanes')
    html = cut(html, '        /* --- a team of strangers', '        /* --- the one handset',
               score(s), 'score')
    proj = os.path.join(FILMS_DIR, name)
    os.makedirs(proj, exist_ok=True)
    for f in CARRY:
        src = os.path.join(FILMS_DIR, 'two-ways', f)
        if os.path.exists(src):
            shutil.copy(src, os.path.join(proj, f))
    json.dump({'id': 'esb-%s' % name, 'name': 'esb-%s' % name},
              open(os.path.join(proj, 'meta.json'), 'w'), indent=2)
    open(os.path.join(proj, 'index.html'), 'w', encoding='utf-8').write(html)
    open(os.path.join(proj, 'sfx.py'), 'w', encoding='utf-8').write(sfx_src(name, s))
    return proj, html


def guard(name, html):
    """⚠ An anchor that occurs twice in the take is read as the earlier one.

    Checked against the script rather than the recording, so it fails before a
    paid take is spent. A word is only reported when the cue that uses it has
    no floor past the duplicate.
    """
    # ⚠ TWO DUPLICATES ARE DELIBERATE AND BOTH ARE IN THE SHARED HOOK, so
    # they are named here rather than left to be rediscovered per film:
    #   "league"  — "League of Legends" and "Rocket League" are both in line 1,
    #               and first-wins is exactly what row 2 wants. Row 4 anchors on
    #               "rocket" for this reason and must never be moved to "league".
    #   "or"      — the hook's "or any other ranked game" and line 5's "Or solo".
    #               First-wins puts the closing line of the hook where it belongs.
    INTENDED = ('league', 'or')
    lines = FILMS[name]['lines']
    seen, bad = {}, []
    for i, l in enumerate(lines):
        for w in re.findall(r"[a-z']+", l.lower()):
            seen.setdefault(w, []).append(i)
    for m in re.finditer(r'W\("([a-z\']+)"(?:,\s*Ls\[(\d+)\])?\)', html):
        w, floor = m.group(1), int(m.group(2) or 0)
        at = [i for i in seen.get(w, []) if i >= floor]
        # A FLOOR IS THE STATEMENT OF INTENT. Anchoring to Ls[n] says "the first
        # one from this line on", so a duplicate past it is answered, not an
        # accident; only an unfloored word with two readings is a real finding.
        if len(at) > 1 and not floor and w not in INTENDED:
            bad.append('%s -> lines %s' % (w, at))
    if bad:
        raise SystemExit('%s: ambiguous anchors\n  %s' % (name, '\n  '.join(bad)))


if __name__ == '__main__':
    for n in (sys.argv[1:] or list(SPEC)):
        proj, html = build(n)
        guard(n, html)
        print('%-24s %s' % (n, proj))
