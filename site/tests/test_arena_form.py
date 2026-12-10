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
      && (end === "from" ? S.to === t : S.from === f);
    if (!ok) bad.push([f, t, end, i, S.from, S.to]);
  }
out.setEndBad = bad.slice(0, 5); out.setEndBadN = bad.length;

S.svc = "division"; S.from = 4; S.to = 12; setEnd("to", 5);
out.adjacent = [S.from, S.to];
S.from = 4; S.to = 12; setEnd("to", 2); out.toBelow = [S.from, S.to];
S.from = 4; S.to = 12; setEnd("from", 20); out.fromAbove = [S.from, S.to];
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
    print("setEnd: clamp the end touched, never move the other")
    check(o["setEndBadN"] == 0,
          "every from/to/index on a %d-rung ladder stays orderable (bad: %s)"
          % (len(LADDER), o["setEndBad"]))
    check(o["adjacent"] == [4, 5], "Bronze IV -> Bronze III is orderable")
    check(o["toBelow"] == [4, 5], "target below current clamps to one above it")
    check(o["fromAbove"] == [11, 12], "current above target clamps to one below it")
    check(o["toHuge"] == [4, len(LADDER) - 1], "target past the top clamps to the top")
    check(o["fromNeg"] == [0, 12], "current below the bottom clamps to the bottom")
    check(o["wins"] == [30, 12], "unit services set the rank only, target untouched")
    check(o["winsClamp"] == len(LADDER) - 1, "unit services still clamp to the ladder")


def test_rank_picker(o):
    print("rankPicker")
    for end, idx, html, label in [("from", 4, o["pickFrom"], "Current rank"),
                                  ("to", 12, o["pickTo"], "Target rank")]:
        opts = re.findall(r'<option value="(\d+)"( selected)?>([^<]*)</option>', html)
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
    print()
    if FAILS:
        print("%d FAILED" % len(FAILS))
        sys.exit(1)
    print("all arena form tests passed")


if __name__ == "__main__":
    main()
