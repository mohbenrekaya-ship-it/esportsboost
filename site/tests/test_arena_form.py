#!/usr/bin/env python3
"""The arena's order form — the booth sheet's rank pickers and re-render.

Run:  python3 site/tests/test_arena_form.py   (exits non-zero on any failure)

Every control in the booth sheet calls renderSheet(), which rewrites the whole
panel, and keepPlace() puts the reader's scroll and focus back afterwards.
That restore is what broke the form on the phone: picking a rank fired
`change`, the sheet re-rendered, keepPlace() focused the NEW rank <select> —
and on iOS focusing a select OPENS its picker. So every rank pick asked twice.

The functions are pulled out of the shipped arena.js and RUN under node with
tiny DOM fakes, the same approach test_arena_checkout.py takes: a test that
greps for a line passes the day somebody keeps the line and changes the
meaning.
"""

import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ARENA_JS = os.path.join(ROOT, "proto", "arena", "assets", "arena.js")

FAILS = []


def check(cond, msg):
    print(("  ok  " if cond else "  FAIL  ") + msg)
    if not cond:
        FAILS.append(msg)


def _js_function(src, name):
    m = re.search(r"\nfunction %s\s*\(" % re.escape(name), src)
    if not m:
        return ""
    i = src.index("{", m.end())
    depth, j = 0, i
    while j < len(src):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                return src[m.start():j + 1]
        j += 1
    return ""


def _js_const(src, name):
    m = re.search(r"\nconst %s = .*?;\n" % re.escape(name), src, re.S)
    return m.group(0) if m else ""


def _node():
    for cand in (os.path.expanduser("~/.local/node/bin/node"), "node"):
        try:
            subprocess.run([cand, "-v"], capture_output=True, check=True)
            return cand
        except (OSError, subprocess.CalledProcessError):
            continue
    return ""


SRC = open(ARENA_JS, encoding="utf-8").read()
FUNCS = ["ctlKey", "keepPlace", "opensOnFocus", "setEnd", "rankPicker"]

# League's shape: 10 tiers, the last three single rungs.
LADDER = []
for t in ["Iron", "Bronze", "Silver", "Gold", "Platinum", "Emerald", "Diamond"]:
    LADDER += ["%s %s" % (t, d) for d in ("IV", "III", "II", "I")]
LADDER += ["Master", "Grandmaster", "Challenger"]

HARNESS = r"""
const out = {};
let COARSE = true;
globalThis.window = globalThis;
globalThis.matchMedia = (q) => ({ matches: q === "(pointer: coarse)" ? COARSE : false });
globalThis.document = { activeElement: null };
const S = { svc: "division", from: 4, to: 12 };
const LADDER = __LADDER__;
const G = () => ({ ladder: LADDER });
__ESC__
__FUNCS__

function el(tag, attrs, type) {
  const a = Object.entries(attrs || {}).map(([name, value]) => ({ name, value }));
  return { tagName: tag, type: type || "", attributes: a, focused: 0, opts: null,
           focus(o) { this.focused++; this.opts = o; } };
}
function scroller(active, replacement) {
  return { scrollTop: 340, contains: (n) => n === active,
           querySelector: (k) => (replacement && k === ctlKey(replacement) ? replacement : null) };
}
// One re-render: the old control is focused, write() swaps the panel, the
// new panel holds a fresh control under the same data-* key.
function rerender(tag, attrs, type, coarse) {
  COARSE = coarse;
  const old = el(tag, attrs, type), fresh = el(tag, attrs, type);
  document.activeElement = old;
  const before = scroller(old, null), after = scroller(null, fresh);
  after.scrollTop = 0;
  let wrote = false;
  keepPlace(before, () => { wrote = true; }, () => after);
  return { wrote, focused: fresh.focused, opts: fresh.opts, top: after.scrollTop };
}

out.phoneRank = rerender("SELECT", { "data-rank": "from" }, "", true);
out.phoneTarget = rerender("SELECT", { "data-rank": "to" }, "", true);
out.phoneRegion = rerender("SELECT", { "data-region": "" }, "", true);
out.phoneEmail = rerender("INPUT", { "data-email": "" }, "email", true);
out.phoneText = rerender("INPUT", { "data-q": "" }, "text", true);
out.phoneArea = rerender("TEXTAREA", { "data-note": "" }, "", true);
out.phoneCheck = rerender("INPUT", { "data-addon": "stream" }, "checkbox", true);
out.phoneRadio = rerender("INPUT", { "data-mode": "Solo" }, "radio", true);
out.phoneButton = rerender("BUTTON", { "data-svc": "wins" }, "", true);
out.deskRank = rerender("SELECT", { "data-rank": "from" }, "", false);
out.deskRegion = rerender("SELECT", { "data-region": "" }, "", false);
out.deskEmail = rerender("INPUT", { "data-email": "" }, "email", false);

// a scroller with nothing focused in it: scroll restored, nothing focused
COARSE = true; document.activeElement = null;
const s2 = scroller(null, null), s3 = scroller(null, null); s3.scrollTop = 0;
keepPlace(s2, () => {}, () => s3);
out.noFocusTop = s3.scrollTop;

// a different sheet (no scroller) starts at the top
const s4 = scroller(null, null); s4.scrollTop = 0;
keepPlace(null, () => {}, () => s4);
out.newSheetTop = s4.scrollTop;

// matchMedia missing entirely (old webview): never throws, behaves as desktop
const mm = globalThis.matchMedia; globalThis.matchMedia = undefined;
out.noMatchMedia = opensOnFocus(el("SELECT", {}));
globalThis.matchMedia = mm;

// ctlKey
out.keyNone = ctlKey(el("SELECT", { id: "x", class: "y" }));
out.keyQuote = ctlKey(el("BUTTON", { "data-q": 'a"b\\c' }));
out.keyNull = ctlKey(null);

// setEnd: every (end, idx) from every valid starting climb
const last = LADDER.length - 1;
let bad = [];
for (let f = 0; f < last; f++) for (let t = f + 1; t <= last; t++)
  for (const end of ["from", "to"]) for (let i = -3; i <= last + 3; i++) {
    S.svc = "division"; S.from = f; S.to = t;
    setEnd(end, i);
    const ok = S.from >= 0 && S.to <= last && S.from < S.to
      && (end === "to" ? S.from === f
          // the current rank is a fact: it lands where it was put (bar the top
          // rung) and the target only moves when it would be at or under it
          : S.from === Math.max(0, Math.min(last - 1, i)) && (i < t ? S.to === t : S.to > S.from));
    if (!ok) bad.push([f, t, end, i, S.from, S.to]);
  }
out.setEndBad = bad.slice(0, 5); out.setEndBadN = bad.length;

S.svc = "division"; S.from = 4; S.to = 12; setEnd("to", 5);
out.adjacent = [S.from, S.to]; out.noteOk = S.rankNote;
S.from = 4; S.to = 12; setEnd("to", 2); out.toBelow = [S.from, S.to]; out.noteBelow = S.rankNote;
S.from = 4; S.to = 12; setEnd("from", 20); out.fromAbove = [S.from, S.to]; out.noteAbove = S.rankNote;
S.from = 4; S.to = 12; setEnd("to", 999); out.toHuge = [S.from, S.to];
S.from = 4; S.to = 12; setEnd("from", -5); out.fromNeg = [S.from, S.to];
S.svc = "wins"; S.from = 4; S.to = 12; setEnd("from", 30); out.wins = [S.from, S.to];
S.svc = "wins"; S.from = 4; S.to = 12; setEnd("from", last + 9); out.winsClamp = S.from;

// rankPicker
S.svc = "division"; S.from = 4; S.to = 12;
out.pickFrom = rankPicker("from");
out.pickTo = rankPicker("to");
console.log(JSON.stringify(out));
"""


def run():
    node = _node()
    if not node:
        print("  --  node not found: cannot run the form tests")
        sys.exit(1)
    funcs = []
    for f in FUNCS:
        body = _js_function(SRC, f)
        check(bool(body), "%s() found in the shipped arena.js" % f)
        funcs.append(body)
    esc = _js_const(SRC, "esc")
    check(bool(esc), "esc() found in the shipped arena.js")
    h = (HARNESS.replace("__FUNCS__", "\n".join(funcs))
         .replace("__ESC__", esc).replace("__LADDER__", json.dumps(LADDER)))
    r = subprocess.run([node, "--input-type=module", "-e", h],
                       capture_output=True, text=True)
    if r.returncode:
        check(False, "harness ran: " + r.stderr.strip()[-400:])
        return None
    return json.loads(r.stdout)


def test_rerender_does_not_reopen_pickers_on_a_phone(o):
    print("phone: a re-render never re-opens a picker or the keyboard")
    for k, what in [("phoneRank", "current-rank select"),
                    ("phoneTarget", "target-rank select"),
                    ("phoneRegion", "region select"),
                    ("phoneEmail", "email field"),
                    ("phoneText", "text field"),
                    ("phoneArea", "textarea")]:
        check(o[k]["wrote"], "%s: the panel was rewritten" % what)
        check(o[k]["focused"] == 0, "%s: NOT re-focused (no second picker)" % what)
        check(o[k]["top"] == 340, "%s: scroll place kept" % what)


def test_buttons_keep_focus_on_a_phone(o):
    print("phone: controls that open nothing still keep their focus")
    for k, what in [("phoneCheck", "add-on checkbox"), ("phoneRadio", "queue radio"),
                    ("phoneButton", "service button")]:
        check(o[k]["focused"] == 1, "%s: re-focused" % what)
        check((o[k]["opts"] or {}).get("preventScroll") is True,
              "%s: focus does not scroll" % what)
        check(o[k]["top"] == 340, "%s: scroll place kept" % what)


def test_desktop_keeps_keyboard_focus(o):
    print("desktop: keyboard users keep their place in every control")
    for k, what in [("deskRank", "rank select"), ("deskRegion", "region select"),
                    ("deskEmail", "email field")]:
        check(o[k]["focused"] == 1, "%s: re-focused" % what)
        check((o[k]["opts"] or {}).get("preventScroll") is True,
              "%s: focus does not scroll" % what)
    check(o["noMatchMedia"] is False, "no matchMedia: behaves as desktop, no throw")


def test_scroll_rules(o):
    print("keepPlace scroll rules")
    check(o["noFocusTop"] == 340, "nothing focused: scroll still restored")
    check(o["newSheetTop"] == 0, "a different sheet opens at the top")


def test_ctlkey(o):
    print("ctlKey")
    check(o["keyNone"] is None, "no data-* attributes: no key")
    check(o["keyNull"] is None, "null node: no key")
    check(o["keyQuote"] == 'button[data-q="a\\"b\\\\c"]', "quotes and backslashes escaped")


def test_set_end(o):
    print("setEnd: the target is clamped; the current rank is taken as given")
    check(o["setEndBadN"] == 0,
          "every from/to/index on a %d-rung ladder stays orderable (bad: %s)"
          % (len(LADDER), o["setEndBad"]))
    check(o["adjacent"] == [4, 5], "Bronze IV -> Bronze III is orderable")
    check(o["toBelow"] == [4, 5], "target below current clamps to one above it")
    check(o["fromAbove"] == [20, 21], "current above target is kept, and the target follows it up")
    check(o["toHuge"] == [4, len(LADDER) - 1], "target past the top clamps to the top")
    check(o["fromNeg"] == [0, 12], "current below the bottom clamps to the bottom")
    check("must be higher" in o["noteBelow"], "a target under the current rank says why it moved")
    check("must be higher" in o["noteAbove"], "a current rank over the target says the target moved")
    check(o["noteOk"] == "", "an ordinary pick carries no note")
    check(o["wins"] == [30, 12], "unit services set the rank only, target untouched")
    check(o["winsClamp"] == len(LADDER) - 1, "unit services still clamp to the ladder")


def test_rank_picker(o):
    print("rankPicker")
    for end, idx, html, label in [("from", 4, o["pickFrom"], "Current rank"),
                                  ("to", 12, o["pickTo"], "Target rank")]:
        opts = re.findall(r'<option value="(\d+)"( selected)?(?: disabled)?>([^<]*)</option>', html)
        check(len(opts) == len(LADDER), "%s: one option per rung" % end)
        check([int(v) for v, _, _ in opts] == list(range(len(LADDER))),
              "%s: values are the rung indexes in order" % end)
        check([n for _, _, n in opts] == LADDER, "%s: names are the ladder's" % end)
        sel = [int(v) for v, s, _ in opts if s]
        check(sel == [idx], "%s: exactly the current rung is selected" % end)
        check('data-rank="%s"' % end in html, "%s: carries data-rank" % end)
        check('aria-label="%s"' % label in html, "%s: labelled %s" % (end, label))


def test_static_contract():
    print("arena.js wiring")
    check('on("[data-rank]", "change"' in SRC, "rank pickers re-render on change")
    # Net wins lets the rank be the top rung; returning to Climb from there
    # left from = to = last ("— $0", dead Add button). The svc handler has to
    # pull the start back inside the ladder.
    check("S.from = Math.max(0, Math.min(last - 1, S.from));" in SRC,
          "switching to Climb pulls a top-rung start back inside the ladder")
    check("if (S.to <= S.from || S.to > last) S.to = S.from + 1;" in SRC,
          "switching to Climb puts the target above the start, on the ladder")
    check("discount: Math.max(0, Math.round(c[2]))" in SRC,
          "a coaching row never shows a negative or fractional saving")
    # the trip to Stripe and back
    ret = _js_function(SRC, "returnFromStripe")
    check("p.order_id && !p.returned && S.cart.length && S.email" in ret,
          "browser Back from Stripe reopens the pay step, once")
    check("No payment was taken" not in ret.split("if (canceled)")[0],
          "the Back-button return never claims no payment was taken")
    check('window.addEventListener("pageshow"' in SRC and "e.persisted" in SRC,
          "a page restored from the back/forward cache releases the Pay button")
    fin = _js_function(SRC, "finishOrder")
    check("const unconfirmed = !S.paid && (!!S.payErr || S.confirming);" in fin
          and "if (!unconfirmed)" in fin,
          "an unconfirmed payment does not empty the cart")
    check('S.payErr = d.error ||' not in SRC,
          "the payment API's own error text is never shown to the buyer")
    check('e.key === "Enter" && q("[data-next]")' in SRC,
          "Enter in the email field advances the checkout")
    check("if (S.mystery && !S.promoOk) {" in SRC
          and "S.promoPct = S.mystery.pct / 100;" in SRC,
          "typing another code never forfeits a mystery card already won")
    wk = _js_function(SRC, "walkTo")
    check("S.scene.pending() !== id" in wk and "onInteract(id);" in wk
          and "WALK_MAX" in wk,
          "a walk that does not arrive in time still opens what was asked for")
    check(len(re.findall(r"S\.scene\.goTo\(", SRC)) == 1,
          "every walk goes through walkTo(), so every walk has the deadline")
    check('on("[data-region]", "change"' in SRC, "region select re-renders on change")
    body = _js_function(SRC, "keepPlace")
    check("opensOnFocus(" in body, "keepPlace guards focus with opensOnFocus()")
    # no other code path re-focuses the rank or region select
    check(not re.search(r"\[data-(rank|region)[^\]]*\]\"?\)?\.focus\(", SRC),
          "nothing else focuses a rank/region select directly")
    css = open(os.path.join(ROOT, "proto", "arena", "assets", "arena.css"),
               encoding="utf-8").read()
    m = re.search(r"select,input\[type=text\],input\[type=email\]\{([^}]*)\}", css)
    fs = re.search(r"font[^;]*?(\d+(?:\.\d+)?)px", m.group(1)) if m else None
    # iOS zooms any focused control under 16px; arena.css may set the size
    # in a media block, so accept either the base rule or a 16px override
    ok = bool(fs and float(fs.group(1)) >= 16) or re.search(
        r"select[^{]*\{[^}]*font-size:\s*16px", css) is not None
    check(ok, "form controls are >= 16px somewhere (no iOS focus zoom)")



# ── the 3D scene behind the form ────────────────────────────────────────────
# The lag on a phone was the arena rendering a full bloom frame every frame
# behind the open form. scene.js's tick() idles while `quiet` is on, and
# setBoothClimb() skips the canvas re-upload when the screen would not change.
SCENE_JS = os.path.join(ROOT, "proto", "arena", "assets", "scene.js")
SCENE = open(SCENE_JS, encoding="utf-8").read()


def _nested(src, start_pat):
    """Brace-matched source from the first match of `start_pat`."""
    m = re.search(start_pat, src)
    if not m:
        return ""
    i = src.index("{", m.end() - 1)
    depth, j = 0, i
    while j < len(src):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
            if depth == 0:
                return src[m.start():j + 1]
        j += 1
    return ""


SCENE_HARNESS = r"""
const out = {};
let hidden = false, rendered = [], maps = 0, redraws = 0, booths = [{ id: "lol", screenTex: {}, drawBooth: () => {} }];
const document = { get hidden() { return hidden; } };
let raf = 0; const requestAnimationFrame = () => 1;
let nextDt = 1 / 60; const clock = { getDelta: () => nextDt };
let frame = 0; const composer = { render() {} };
const renderer = { render() {} };
function update(dt) { rendered.push(+dt.toFixed(4)); }
function drawMap() { maps++; }
function redraw() { redraws++; }
function pace() {}
let soft = false;
const climbs = {}, climbKeys = {};
__QUIET__
__TICK__
const api = { __CLIMB__, __SETQUIET__ };
function run(n) { rendered = []; for (let i = 0; i < n; i++) tick(); return rendered.slice(); }

out.normal = run(6);
api.setQuiet(true);
out.quiet = run(9);
nextDt = 0.05; out.quietSlow = run(3);  nextDt = 1 / 60;
// a booth-screen change forces the very next frame through
run(1);                                   // skipped=1
api.setBoothClimb("lol", { label: "X", goal: "Gold IV", eta: "2 days" });
out.afterClimb = run(1);
api.setQuiet(false);
out.loud = run(3);
hidden = true; api.setQuiet(true); out.hidden = run(6); hidden = false;
api.setQuiet(false);
soft = true; run(1); out.soft = run(6); api.setQuiet(true); out.softQuiet = run(9);
api.setQuiet(false); soft = false; run(1);

redraws = 0; run(1);
const a = { label: "YOUR DESIRED RANK", goal: "Gold IV", eta: "2 days" };
api.setBoothClimb("lol", a);
out.inHandler = redraws;              // nothing painted inside the tap
run(1); out.afterFrame = redraws;
api.setBoothClimb("lol", { ...a });
run(1); out.sameTwice = redraws;
api.setBoothClimb("lol", { ...a, eta: "3 days" });
run(1); out.changed = redraws;
api.setBoothClimb("lol", null);
api.setBoothClimb("lol", null);
run(1); out.nulled = redraws;
api.setBoothClimb("nope", a);
run(1); out.unknownBooth = redraws;
out.climbStored = climbs.lol;
// three taps inside one frame repaint the screen once
api.setBoothClimb("lol", { ...a, goal: "Plat IV" });
api.setBoothClimb("lol", { ...a, goal: "Plat III" });
api.setBoothClimb("lol", { ...a, goal: "Plat II" });
run(1); out.burst = redraws;
run(3); out.settled = redraws;
// quiet + hidden: the repaint waits for a frame that is actually drawn
api.setQuiet(true); hidden = true;
api.setBoothClimb("lol", a); run(4); out.hiddenWait = redraws;
hidden = false; run(1); out.hiddenFlush = redraws;
api.setQuiet(false);
console.log(JSON.stringify(out));
"""


def run_scene(src=None):
    SCENE_SRC = src or SCENE
    node = _node()
    quiet_decl = re.search(r"\n  const QUIET_EVERY = \d+, SOFT_EVERY = \d+;\n  let quiet[^\n]*\n", SCENE_SRC)
    tick = _nested(SCENE_SRC, r"\n  function tick\(\) \{")
    climb = _nested(SCENE_SRC, r"setBoothClimb\(id, data\) \{")
    setq = re.search(r"setQuiet\(on\) \{[^\n]*\}", SCENE_SRC)
    check(bool(quiet_decl), "scene.js declares QUIET_EVERY and the quiet state")
    check(bool(tick), "scene.js tick() found")
    check(bool(climb), "scene.js setBoothClimb() found")
    check(bool(setq), "scene.js setQuiet() found")
    if not (node and quiet_decl and tick and climb and setq):
        return None
    tick = tick.replace("raf = requestAnimationFrame(tick);", "raf = 1;")
    h = (SCENE_HARNESS.replace("__QUIET__", quiet_decl.group(0))
         .replace("__TICK__", tick).replace("__CLIMB__", climb)
         .replace("__SETQUIET__", setq.group(0)))
    r = subprocess.run([node, "--input-type=module", "-e", h],
                       capture_output=True, text=True)
    if r.returncode:
        check(False, "scene harness ran: " + r.stderr.strip()[-400:])
        return None
    return json.loads(r.stdout)


def test_scene_idles_behind_the_form(o):
    print("scene: quiet mode behind the form")
    every = int(re.search(r"QUIET_EVERY = (\d+)", SCENE).group(1))
    check(every >= 2, "quiet mode skips frames (QUIET_EVERY = %d)" % every)
    check(len(o["normal"]) == 6, "normal: every tick renders")
    check(all(abs(d - 0.0167) < 0.001 for d in o["normal"]), "normal: real dt each frame")
    check(len(o["quiet"]) == 9 // every, "quiet: one frame in %d renders" % every)
    check(all(abs(d - every / 60) < 0.002 for d in o["quiet"]),
          "quiet: each render steps the time it skipped, so nothing slows down")
    check(all(d <= 0.1 for d in o["quietSlow"]), "quiet: a catch-up step is capped at 0.1s")
    check(len(o["afterClimb"]) == 1, "a changed booth screen forces the next frame")
    check(len(o["loud"]) == 3, "setQuiet(false): back to every frame at once")
    check(o["hidden"] == [], "a hidden tab draws nothing, quiet or not")
    soft_every = int(re.search(r"SOFT_EVERY = (\d+)", SCENE).group(1))
    check(len(o["soft"]) == 6 // soft_every,
          "software graphics: one frame in %d (30fps)" % soft_every)
    check(all(abs(d - soft_every / 60) < 0.002 for d in o["soft"]),
          "software graphics: the skipped time is still stepped, nothing slows")
    check(len(o["softQuiet"]) == 9 // every,
          "software graphics behind a form: the quieter rate wins")


def test_booth_screen_only_redraws_on_change(o):
    print("scene: booth screen redraw")
    check(o["inHandler"] == 0,
          "setBoothClimb() paints nothing inside the tap (the form paints first)")
    check(o["afterFrame"] == 1, "the screen is painted on the next frame")
    check(o["sameTwice"] == 1, "the same climb twice uploads the canvas once")
    check(o["changed"] == 2, "a changed ETA redraws")
    check(o["nulled"] == 3, "clearing the screen redraws once, not twice")
    check(o["unknownBooth"] == 3, "an unknown booth draws nothing and does not throw")
    check(o["burst"] == 4, "three taps in one frame cost one repaint")
    check(o["settled"] == 4, "nothing repaints once the screen is current")
    check(o["hiddenWait"] == 4, "a hidden tab does not repaint the screen")
    check(o["hiddenFlush"] == 5, "the due repaint lands on the first visible frame")
    check(o["climbStored"] is None, "the stored climb follows the last call")


PACE_HARNESS = r"""
let now = 0; const performance = { now: () => now };
let elapsed = 10, prs = [], sizes = 0;
const PR_CAP = __CAP__;
const renderer = { setPixelRatio(p) { prs.push(p); } };
const composer = { setPixelRatio(p) { this.p = p; } };
function resize() { sizes++; }
__DECL__
__PACE__
function frames(n, ms) { for (let i = 0; i < n; i++) { now += ms; pace(); } }
const out = {};
frames(1, 16); frames(PACE_N * 3, 16.7); out.fast = prs.slice();
frames(PACE_N, 30); out.slow1 = prs.slice();
frames(PACE_N * 10, 30); out.slowMany = prs.slice();
frames(PACE_N * 5, 10); out.neverBack = prs.slice();
out.composer = composer.p; out.sizes = sizes;
console.log(JSON.stringify(out));
"""

PACE_STALL = r"""
let now = 0; const performance = { now: () => now };
let elapsed = 10, prs = [];
const PR_CAP = 1.5;
const renderer = { setPixelRatio(p) { prs.push(p); } };
const composer = null;
function resize() {}
__DECL__
__PACE__
// stalls (a tab switch, a GC pause) are not frames and must not count
for (let i = 0; i < PACE_N * 4; i++) { now += (i % 2 ? 16 : 400); pace(); }
const stalls = prs.slice();
// the warm-up (shader compiles on load) is not measured either
elapsed = 0.5; for (let i = 0; i < PACE_N * 4; i++) { now += 40; pace(); }
console.log(JSON.stringify({ stalls, warm: prs.slice() }));
"""


def _pace_parts():
    decl = re.search(r"\n  const PACE_N = [^\n]*\n  let paceLast[^\n]*\n", SCENE)
    fn = _nested(SCENE, r"\n  function pace\(\) \{")
    return (decl.group(0) if decl else ""), fn


def _run_js(node, src):
    r = subprocess.run([node, "--input-type=module", "-e", src],
                       capture_output=True, text=True)
    if r.returncode:
        check(False, "harness ran: " + r.stderr.strip()[-400:])
        return None
    return json.loads(r.stdout)


def test_adaptive_resolution():
    print("scene: adaptive resolution")
    node = _node()
    decl, fn = _pace_parts()
    check(bool(decl) and bool(fn), "scene.js declares PACE_* and pace()")
    if not (node and decl and fn):
        return
    o = _run_js(node, PACE_HARNESS.replace("__CAP__", "1.5")
                .replace("__DECL__", decl).replace("__PACE__", fn))
    if not o:
        return
    check(o["fast"] == [], "a device holding 60fps keeps its full resolution")
    check(o["slow1"] == [1.25], "under the floor, the ratio steps down one notch")
    check(o["slowMany"] == [1.25, 1], "it keeps stepping, but never below 1")
    check(o["neverBack"] == [1.25, 1], "it never steps back up (no oscillation)")
    check(o["composer"] == 1, "the bloom composer follows the renderer")
    check(o["sizes"] == 2, "each step re-sizes the targets once")
    o = _run_js(node, PACE_HARNESS.replace("__CAP__", "1")
                .replace("__DECL__", decl).replace("__PACE__", fn))
    if o:
        check(o["slowMany"] == [], "a ratio already at 1 is left alone")
    o = _run_js(node, PACE_STALL.replace("__DECL__", decl).replace("__PACE__", fn))
    if o:
        check(o["stalls"] == [], "stalls over the gap limit are not counted as frames")
        check(o["warm"] == [], "the warm-up seconds are not measured")
    tick = _nested(SCENE, r"\n  function tick\(\) \{")
    check("if (!quiet) pace();" in tick,
          "only full-rate frames are measured (quiet frames are slow on purpose)")


def test_mobile_render_budget():
    print("scene + css: mobile render budget")
    check("antialias: !PP" in SCENE,
          "no canvas MSAA when the composer draws the scene (it bought nothing)")
    check("if (!mctx || !mapShown) return;" in SCENE,
          "the hidden minimap is not painted")
    check("mapShown = minimap.clientWidth > 0" in _nested(SCENE, r"\n  function resize\(\) \{"),
          "resize() tracks whether the minimap is on screen")
    css = open(os.path.join(os.path.dirname(ARENA_JS), "arena.css")).read()
    m = re.search(r"@media \(max-width:1000px\)\{(.*?)\n\}", css, re.S)
    block = m.group(1) if m else ""
    check(".sheet{backdrop-filter:none;-webkit-backdrop-filter:none" in block,
          "phone: the sheet does not blur the live canvas under it")
    check(".scrim{backdrop-filter:none;-webkit-backdrop-filter:none" in block,
          "phone: the modal scrim does not blur it either")


def test_the_tests_catch_the_old_slow_code():
    """Put each slow behaviour back and check the suite would notice."""
    print("regression guards: the old code fails these tests")
    sync = SCENE.replace("if (b) { screensDue.add(b); dirty = true; }",
                         "if (b) { redraw(b.screenTex, b.drawBooth); dirty = true; }")
    check(sync != SCENE, "found the deferred repaint to undo")
    o = run_scene(sync)
    check(bool(o) and o["inHandler"] == 1,
          "a repaint inside the tap handler is caught")
    nodedupe = SCENE.replace("if (climbKeys[id] === key) return;", "")
    check(nodedupe != SCENE, "found the unchanged-climb guard to undo")
    o = run_scene(nodedupe)
    check(bool(o) and o["sameTwice"] == 2,
          "re-uploading an unchanged booth screen is caught")
    loud = SCENE.replace("if (every > 1 && !dirty && ++skipped < every)",
                         "if (false)")
    check(loud != SCENE, "found the quiet skip to undo")
    o = run_scene(loud)
    check(bool(o) and len(o["quiet"]) == 9,
          "drawing every frame behind the form is caught")
    node = _node()
    decl, fn = _pace_parts()
    if node and decl and fn:
        up = fn.replace("if (avg > 1000 / PACE_FPS && pr > 1) {",
                        "if (avg < 1000 / 50 && pr < PR_CAP) { pr = PR_CAP; renderer.setPixelRatio(pr); }\n    if (avg > 1000 / PACE_FPS && pr > 1) {")
        o = _run_js(node, PACE_HARNESS.replace("__CAP__", "1.5")
                    .replace("__DECL__", decl).replace("__PACE__", up))
        check(bool(o) and o["neverBack"] != [1.25, 1],
              "a resolution that climbs back up (and flickers) is caught")


def test_software_graphics_tier():
    print("scene: software graphics get the light tier")
    node = _node()
    m = re.search(r"export const SOFT_GL = (/[^\n]*/i);", SCENE)
    check(bool(m), "scene.js exports the SOFT_GL pattern")
    if node and m:
        names = {
            "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (LLVM 10.0.0) (0x0000C0DE)), SwiftShader driver)": True,
            "Google SwiftShader": True,
            "llvmpipe (LLVM 15.0.7, 256 bits)": True,
            "Microsoft Basic Render Driver": True,
            "ANGLE (Apple, ANGLE Metal Renderer: Apple M2, Unspecified Version)": False,
            "Apple GPU": False,
            "Adreno (TM) 640": False,
            "Mali-G78 MC20": False,
            "PowerVR Rogue GE8320": False,
            "ANGLE (NVIDIA, NVIDIA GeForce RTX 3060 Direct3D11 vs_5_0 ps_5_0, D3D11)": False,
            "ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0, D3D11)": False,
            "": False,
        }
        js = "const re=%s;console.log(JSON.stringify(%s.map(n=>re.test(n))))" % (
            m.group(1), json.dumps(list(names)))
        r = subprocess.run([node, "-e", js], capture_output=True, text=True)
        got = json.loads(r.stdout or "[]")
        for (name, want), g in zip(names.items(), got):
            check(g == want, "%s -> %s" % (name or "(no renderer string)",
                                           "light tier" if want else "full look"))
    check("if (soft) PP = null;" in SCENE, "software graphics drop the bloom composer")
    check("PR_CAP = soft ? 1 :" in SCENE, "software graphics draw at a pixel ratio of 1")
    i_soft, i_comp = SCENE.find("if (soft) PP = null;"), SCENE.find("if (PP) {\n    composer")
    check(0 < i_soft < i_comp, "the tier is decided before the composer is built")
    check("await renderer.compileAsync(scene, camera)" in SCENE
          and SCENE.find("await renderer.compileAsync") < SCENE.find("\n  tick();\n"),
          "shaders compile asynchronously before the first frame")


def test_desktop_keeps_its_look():
    print("css: desktop is unchanged")
    css = open(os.path.join(os.path.dirname(ARENA_JS), "arena.css")).read()
    base = re.search(r"\n\.sheet\{[^}]*\}", css)
    check(bool(base) and "backdrop-filter:blur(16px)" in base.group(0),
          "desktop sheet keeps its blur")
    scrim = re.search(r"\n\.scrim\{[^}]*\}", css)
    check(bool(scrim) and "blur(3px)" in scrim.group(0), "desktop scrim keeps its blur")
    first_mq = css.index("@media")
    check(".sheet{backdrop-filter:none" not in css[:first_mq],
          "the blur is only removed inside a phone media query")
    check("antialias: !PP" in SCENE and "renderer.render(scene, camera)" in SCENE,
          "with no bloom, the scene is drawn straight to the canvas WITH antialias")
    check("coarse ? 1.5 : 1.75" in SCENE, "starting sharpness is unchanged (1.5 phone / 1.75 desktop)")


def test_quiet_is_wired_to_the_panels():
    print("arena.js: quiet follows the panels")
    for fn, want in [("openSheet", "setQuiet(isMobile())"),
                     ("closeSheet", "setQuiet(false)"),
                     ("openModal", "setQuiet(isMobile())"),
                     ("closeModal", "setQuiet(false)")]:
        body = _js_function(SRC, fn)
        check(want in body, "%s() calls %s" % (fn, want))
    # every place the sheet or modal is hidden must leave the scene awake
    # again, or the arena stays choppy after the form closes
    for fn in ("closeSheet", "closeModal"):
        check("setQuiet(false)" in _js_function(SRC, fn),
              "%s() wakes the scene" % fn)
    check("openModal" in SRC and "setQuiet(" in _js_function(SRC, "openModal"),
          "opening checkout from a booth keeps the scene quiet on a phone")

def main():
    o = run()
    if o:
        test_rerender_does_not_reopen_pickers_on_a_phone(o)
        test_buttons_keep_focus_on_a_phone(o)
        test_desktop_keeps_keyboard_focus(o)
        test_scroll_rules(o)
        test_ctlkey(o)
        test_set_end(o)
        test_rank_picker(o)
    test_static_contract()
    so = run_scene()
    if so:
        test_scene_idles_behind_the_form(so)
        test_booth_screen_only_redraws_on_change(so)
    test_quiet_is_wired_to_the_panels()
    test_adaptive_resolution()
    test_mobile_render_budget()
    test_desktop_keeps_its_look()
    test_software_graphics_tier()
    test_the_tests_catch_the_old_slow_code()
    print()
    if FAILS:
        print("%d FAILED" % len(FAILS))
        sys.exit(1)
    print("all arena form tests passed")


if __name__ == "__main__":
    main()
