#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Re-theme a batch-3 part onto the neon kit, in place.

A part is written against TOKENS, so a theme that redefines them re-skins the
whole film — its rows, cards, chips, bars and handset — without touching the
geometry or the voice-timed choreography. This wires that up: it prepends the
theme to STYLE, appends the theme's close, and swaps in one of five hook
treatments. The film's BODY and SCORE are left exactly as they were.

⚠ Every film gets its OWN palette and its own ground structure, and neighbours
never share a hook treatment. Eighteen films on one cyan-and-magenta grid is the
mistake this batch exists to fix.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# film -> (neon A, neon B, ground structure, hook treatment)
PLAN = {
    "killfeed":    ("#ff2d55", "#ffd166", "bars",    "glitch"),
    "loading":     ("#8f7bff", "#00d4ff", "hex",     "scan"),
    "lp-wall":     ("#ffb020", "#ff3d6e", "columns", "bars"),
    "splits":      ("#00ffc8", "#ff00a8", "tunnel",  "ring"),
    "minimap":     ("#39ff88", "#00c2ff", "grid",    "stack"),
    "loadout":     ("#ffcf4d", "#b14dff", "hex",     "ring"),
    "stuck":       ("#b14dff", "#00e5ff", "mesh",    "glitch"),
    "tilt":        ("#ff2a2a", "#ff8a00", "mesh",    "glitch"),
    "queue":       ("#00e5ff", "#7c4dff", "rings",   "scan"),
    "replay":      ("#ff6ad5", "#00e5ff", "mesh",    "scan"),
    "split-night": ("#6f8cff", "#ffb86b", "grid",    "bars"),
    "unlocked":    ("#ffd166", "#ff6ad5", "rings",   "ring"),
    "skill-tree":  ("#7cffb2", "#ffd166", "tunnel",  "stack"),
    "chat":        ("#ff3b3b", "#f2f4ff", "bars",    "glitch"),
    "receipt":     ("#00ff9d", "#c9ffe8", "columns", "stack"),
    "versus":      ("#ff4d4d", "#4dd2ff", "columns", "bars"),
    "one-night":   ("#5f7cff", "#ffd9a0", "rings",   "scan"),
    "three-taps":  ("#00e5ff", "#39ff88", "hex",     "bars"),
    "handheld":    ("#ff9e00", "#00d4ff", "tunnel",  "ring"),
}


def retheme(name):
    a, b, ground, hk = PLAN[name]
    p = os.path.join(HERE, "parts", name.replace("-", "_") + ".py")
    s = open(p, encoding="utf-8").read()
    if "import themes as TH" in s:
        return "already themed"

    # import the kit after the part's own imports (or after its docstring)
    m = re.search(r'^import blocks as B\n', s, re.M)
    if not m:
        m = re.search(r'^"""(?:.|\n)*?"""\n', s, re.M)
    s = s[:m.end()] + "import themes as TH\n" + s[m.end():]

    # STYLE: the theme first (tokens + ground), the film's own geometry next, then
    # the theme's close and hook CSS last, so those win on source order.
    s = s.replace('STYLE = """',
                  'STYLE = TH.neon("%s", "%s", ground="%s") + """' % (a, b, ground), 1)
    start = s.index('+ """', s.index('STYLE = TH.neon')) + 5
    close = s.index('"""', start) + 3
    s = s[:close] + ' + TH.NEON_CLOSE + TH.hook("%s")["css"]' % hk + s[close:]

    # the hook and the full-frame layers come from the kit
    extra = ''
    if 'id="speed"' in s:
        extra = '\n      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'
    block = ('\nHOOK = TH.hook("%s")["markup"]\nHOOK_SCORE = TH.hook("%s")["score"]\n'
             'OVERLAYS = TH.NEON_OVERLAYS%s\n' % (hk, hk, (" + '''%s'''" % extra) if extra else ""))
    # drop any OVERLAYS / HOOK / HOOK_SCORE the part already declared
    for key in ("OVERLAYS", "HOOK_SCORE", "HOOK"):
        s = re.sub(r'^%s = (?:TH\.[^\n]*|\'\'\'(?:.|\n)*?\'\'\'|"""(?:.|\n)*?""")\n' % key,
                   '', s, flags=re.M)
    s = s.replace('\nBODY = ', block + '\nBODY = ', 1)
    # the film's scene moves inside #stage; the kit's layers are outside it
    s = s.replace('        <div class="fx-bloom" data-layout-ignore></div>\n', '', 1)
    s = re.sub(r'^        <div id="speed" class="fx-speed"[^\n]*\n', '', s, flags=re.M)
    open(p, "w", encoding="utf-8").write(s)
    return "themed %s/%s" % (ground, hk)


if __name__ == "__main__":
    for n in (sys.argv[1:] or list(PLAN)):
        print("%-12s %s" % (n, retheme(n)))
