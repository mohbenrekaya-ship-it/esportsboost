#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 6 (84-86, the AIDA/PAS/BAB test) as ONE 3D SHOT, no footage at all.

    python3 _batch6/make6.py            # write the parts
    python3 _batch3/build_pages.py frame-aida frame-pas frame-bab

⚠ THESE THREE WERE BUILT IN BATCH 5'S MEDIUM FIRST AND THE MONTAGE WAS REJECTED.
The verdict was the owner's and it is the rule for anything after it: USE 3D
UNLESS THE REAL FOOTAGE IS GENUINELY GOOD. Six licensed stock slots cut against
a voice is a library reel whatever the clips are — the faces are nobody's, the
rooms are nobody's, and the cuts are the only thing holding it together. A
single continuous 3D shot of one object is not better because it is 3D; it is
better because there is no montage in it to be bad.

⚠ SO THERE IS ONE SHOT AND ONE OBJECT, AND THE FILM NEVER CUTS. The camera rides
a climber up a rank ladder for the whole take: it starts low, the climber rises
and falls back once per problem line, and on the line where the script turns the
rungs ignite under it and it goes up. The close floats over the same shot still
running. Nothing is edited, so nothing can be edited badly.

⚠ THE SCENE IS SCORED TO THE SCRIPT, NOT TO A FIXED CLOCK — which is the thing
batch 5 could not do for these three. There the cut to 3D was nailed to line 3
for every film, so PAS (whose turn is line 4) showed the answer under its own
agitate line. Here `turn` is per film, read off that film's own take, and the
number of falls is the number of problem lines it has. The structure being
tested is what drives the picture.

⚠ EVERYTHING ELSE IS STILL HELD IDENTICAL on purpose — same tower, same camera
move, same lighting, same close, same music. The variable under test is the
script structure. See the batch header in scripts.py.

The look is stage3d's and is NOT this batch's to change: the site's ember key,
its diamond rim, its embers, its type layer. "Style" here means the medium and
the move, never the palette.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
B3 = os.path.join(FILMS_DIR, "_batch3")
sys.path.insert(0, B3)
import stage3d as S                                                   # noqa: E402

PARTS = os.path.join(B3, "parts")

PLACE = ("THE SCENE: a rank ladder standing in the dark as one tower — a spine, eleven rungs "
         "and a climber on it. The camera rides the climber for the whole film. It rises a "
         "rung or two and slides back on every line about being stuck; on the line where the "
         "script turns, the rungs ignite under it and it goes all the way up to the crown. "
         "One continuous shot: the film never cuts, and the close floats over it still running.")

# ⚠ 0.52, not batch 3's 0.2. The canvas is OUTSIDE #stage, so the shot keeps
# running under the lockup — but this scene is a lit tower on a dark ground, not
# a busy one, and at 0.2 the last six seconds of the film were a black card with
# a logo on it. The close is only part of the film while you can still see it.
# ⚠ The canvas is OUTSIDE #stage, so the shot keeps running under the lockup —
# that is what makes the close part of the film rather than a card dropped on
# the end. Taken from batch 3, where it is the 3D films' close.
CLOSE_SCORE = '''        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);
        tl.to("#gl", { opacity: 0.52, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);
        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);
        F.rise("#endSub", tEnd + 0.18, 0.44);
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);
        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);
        F.shine("#ctaShine", tCta + 0.55);
        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);
        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,
          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'''

# ── the tower ────────────────────────────────────────────────────────────────
# ⚠ climbAt() is a FUNCTION rather than a value because the camera block runs
# BEFORE the update block inside renderAt, and the camera has to know where the
# climber is to ride it. Two copies of this arithmetic would drift apart the
# first time the rise was re-eased, and the camera would float off the subject.
OBJECTS = r'''
/* ── the ladder, as one object ──────────────────────────────────────────────
   Eleven rungs narrowing as they rise, a crown above the last one, and a
   climber that sits on the rung it has reached. Dark until the script turns. */
const RUNGS = 14, SP = 1.25, BASE = -7.2;
const rungs = [], rGlow = [];
const spine = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 34, 10),
  new THREE.MeshStandardMaterial({ color: 0x0b0b12, roughness: 0.95, metalness: 0.0,
                                   emissive: 0x05050a, flatShading: true }));
spine.position.y = BASE + 7.0;
scene.add(spine);
for (let i = 0; i < RUNGS; i++) {
  /* ⚠ 4.4 at the base is a FRAMING constraint, not a taste: fov is vertical, so
     at 0.5625 aspect the visible width is about 0.43 x the camera distance, and
     this camera comes in to 14. A wider rung runs off both edges of the frame.
     ⚠ And the base colour has to be nearly BLACK with the roughness up: the
     stage's key light is the brand ember at intensity 3, so a mid-grey slab is
     already warm and lit, and the ignition it is supposed to read as then has
     nothing to travel from. The first cut of this scene was eleven brown planks
     that looked identical before and after the turn. */
  const m = new THREE.Mesh(new THREE.BoxGeometry(4.4 - i * 0.11, 0.34, 0.8),
    new THREE.MeshStandardMaterial({ color: 0x0c0c14, roughness: 0.88, metalness: 0.05,
                                     emissive: ACC, emissiveIntensity: 0.02, flatShading: true }));
  m.position.set(0, BASE + i * SP, 0);
  scene.add(m);
  rungs.push(m);
  rGlow.push(glow(ACC, 5.2));
}
/* The rank being climbed to. It is lit enough to read as a destination from the
   first frame — a grey octahedron hanging over the tower is a rock. */
const crown = new THREE.Mesh(new THREE.OctahedronGeometry(1.4, 0),
  mat(0xaec8ee, { emissive: ICE, emissiveIntensity: 0.38 }));
crown.position.y = BASE + (RUNGS - 1) * SP + 2.5;
scene.add(crown);
const gCrown = glow(ICE, 13);
/* ⚠ Emissive EMBER on a near-white body, and a glow no wider than the rung it
   stands on. The first cut lit it 0xffa040 under a 13-unit sprite and it read as
   a pale yellow-green lump — an additive wash that size takes the hue off the
   body underneath it, and yellow-green is not a colour this brand has. */
const pip = new THREE.Mesh(new THREE.IcosahedronGeometry(0.8, 0),
  mat(0xfff4e8, { emissive: 0xff6a3d, emissiveIntensity: 2.2 }));
scene.add(pip);
const gPip = glow(0xff8a3d, 8.5);

/* The film's own clock, read off its own take. FALLS is one climb-and-slide per
   PROBLEM line, and T_TURN is the line where this script stops describing the
   problem — line 3 in AIDA and BAB, line 4 in PAS. */
const FALLS = __FALLS__;
const T_TURN = __TURN__, T_TOP = L[6] - 0.25;
const START_H = 2.0, TOP_H = RUNGS - 1;

function climbAt(t) {
  let h = START_H;
  for (let i = 0; i < FALLS.length; i++) {
    const a = FALLS[i];
    h += 1.9 * (ease(seg(t, a, 0.85)) - ease(seg(t, a + 1.05, 0.55)));   /* up, then back */
  }
  h += (TOP_H - START_H) * ease(seg(t, T_TURN, Math.max(1.6, T_TOP - T_TURN)));
  return h + Math.sin(t * 1.6) * 0.05;
}
'''

UPDATE = r'''  /* The climber, and the rungs it has passed. */
  const h = climbAt(t), py = BASE + h * SP;
  const rise = ease(seg(t, T_TURN, Math.max(1.6, T_TOP - T_TURN)));
  /* ⚠ Is it sliding back RIGHT NOW? Derived from t like everything else, never
     from the last frame's height: the shot has to be the same on a seek as on a
     play-through. This is what makes the first half read as failure rather than
     as a lamp sitting on a plank. */
  let slip = 0;
  for (let i = 0; i < FALLS.length; i++) {
    const d = seg(t, FALLS[i] + 1.05, 0.55);
    if (d > 0.001 && d < 0.999) slip = Math.sin(d * Math.PI);
  }
  pip.position.set(Math.sin(t * 41) * 0.07 * slip, py, 0);
  pip.rotation.set(t * 0.8, t * 1.1, 0);
  pip.material.emissive.setHex(slip > 0.25 ? 0xff2a10 : 0xff6a3d);
  pip.material.emissiveIntensity = 1.9 + 1.3 * rise + 0.3 * Math.sin(t * 3.1) - 0.7 * slip;
  pip.scale.setScalar(1 + 0.22 * rise);
  gPip.position.set(0, py, 0.7);
  gPip.quaternion.copy(camera.quaternion);
  gPip.material.opacity = 0.42 + 0.34 * rise - 0.18 * slip;

  /* ⚠ A rung lights only once the climb has PASSED it and only after the turn:
     before it, the same climber on the same ladder gets nowhere, which is the
     whole first half of every one of these scripts. `edge` is the white-hot
     rung the climber is on — the ignition travelling up is the single most
     important thing in the film and a flat emissive ramp did not show it. */
  const on = seg(t, T_TURN, 0.45);
  for (let i = 0; i < RUNGS; i++) {
    const passed = cl((h - i) * 1.6);
    const edge = Math.max(0, 1 - Math.abs(h - i) * 0.8);
    rungs[i].material.emissiveIntensity = 0.02 + (2.8 * passed + 3.4 * edge * edge) * on;
    rungs[i].scale.set(1, 1 + 0.5 * edge * on, 1 + 0.75 * passed * on);
    rungs[i].position.y = BASE + i * SP + Math.sin(t * 0.6 + i) * 0.03;
    rGlow[i].position.set(0, BASE + i * SP, 0.45);
    rGlow[i].quaternion.copy(camera.quaternion);
    rGlow[i].material.opacity = (0.3 * passed + 0.55 * edge * edge) * on;
  }

  const crownOn = ease(seg(t, T_TOP - 0.2, 0.9));
  crown.rotation.set(0.3 + t * 0.25, t * 0.42, 0);
  crown.material.emissiveIntensity = 0.38 + 2.3 * crownOn;
  crown.scale.setScalar(1 + 0.2 * crownOn);
  gCrown.position.copy(crown.position);
  gCrown.quaternion.copy(camera.quaternion);
  gCrown.material.opacity = 0.16 + 0.72 * crownOn;'''

# ⚠ A CIRCULAR orbit, not an ellipse. The first version scaled x by 0.45 to keep
# the tower centred, which meant the camera was 0.45r from the axis a quarter of
# the way round — inside the rungs — while the lookAt still claimed to frame
# them. A constant radius is the only version where the framing above holds.
CAMERA = r'''
    /* One move for the whole film: the camera rides the climber and drifts
       around the tower. It never cuts, so it must never arrive either. */
    const hc = climbAt(t), pyc = BASE + hc * SP;
    /* ⚠ It pulls BACK on the rise, it does not close in. Riding the climber on a
       tightening lens put the camera above the rungs it had just lit, so the
       back half of the film was a crown in an empty sky — and what the viewer is
       owed there is the ladder underneath, which is the thing that moved.
       `pull` and not `back`: stage3d already has a back() easing in scope. */
    const pull = ease(seg(t, T_TURN, 3.4));
    const r = 16.6 - 1.4 * ease(seg(t, 0, 9)) + 4.2 * pull;
    const orb = 0.42 + t * 0.052;
    camera.position.set(Math.sin(orb) * r, pyc + 2.4, Math.cos(orb) * r);
    camera.lookAt(0, pyc + 0.6 - 2.4 * pull, 0);'''


def body(cap, capsub, bign, bigs, terms):
    return ('''        <div id="cap" class="abs">%s<small>%s</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">%s</div><div id="bigS">%s</div></div>
        <div id="terms" class="abs">%s</div>''' % (cap, capsub, bign, bigs, terms))


def score(turn, proof):
    """Three type beats, identical in all three films: the problem card, the
    turn, the proof line. Hung on LINE STARTS rather than on W("word") — the
    three takes say different words, and the test needs the cards to arrive at
    the same point in the ARGUMENT, not on a word one script happens to use."""
    return '''        F.up("#cap", Ls[1] - 0.12, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.26, ease: "power2.in",
          immediateRender: false }, %(turn)s - 0.44);
        F.flash("#flash", %(turn)s - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          %(turn)s - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, %(turn)s);
        F.up("#terms", %(proof)s - 0.12, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);''' % dict(turn=turn, proof=proof)


# ── the three films ──────────────────────────────────────────────────────────
# `turn` is the line the script stops describing the problem on; `falls` is one
# per problem line before it. Everything else is identical by design.
SPECS = {
    "frame-aida": dict(
        n=84, title="AIDA", turn="Ls[3]", proof="Ls[4]", falls="[L[1] + 0.7, L[2] + 0.7]",
        cap="Same rank. Four hundred games.", capsub="somebody does this for a living",
        bign="A Master plays it", bigs="your account, your rank",
        terms="Your region<i>&middot;</i>your own hours<i>&middot;</i>price before you pay"),
    "frame-pas": dict(
        n=85, title="PAS", turn="Ls[4]", proof="Ls[5]",
        falls="[L[1] + 0.6, L[2] + 0.6, L[3] + 0.6]",
        cap="Same division as last season.", capsub="and the rank comes straight back down",
        bign="A Master closes it", bigs="in days, not another season",
        # ⚠ "your hours", not "your normal hours": the longer line runs 986px in a
        # 940px box and wraps as "refundable until / claimed".
        terms="Your region<i>&middot;</i>your hours<i>&middot;</i>refundable until claimed"),
    "frame-bab": dict(
        n=86, title="BAB", turn="Ls[3]", proof="Ls[5]", falls="[L[1] + 0.7, L[2] + 0.7]",
        cap="Same rank in the morning.", capsub="every week has looked like that one",
        bign="Now it opens higher", bigs="same account, nothing moved",
        terms="Pick the rank<i>&middot;</i>read the price<i>&middot;</i>a Master plays it"),
}


def write(name, sp):
    q = '"' * 3
    objects = OBJECTS.replace("__FALLS__", sp["falls"]).replace("__TURN__", sp["turn"].replace("Ls[", "L["))
    out = [
        "# -*- coding: utf-8 -*-",
        '%s%d · "%s" — 3D, one shot, written by _batch6/make6.py.' % (q, sp["n"], sp["title"]),
        "",
        PLACE,
        "",
        "⚠ Do not hand-edit: re-run _batch6/make6.py. The look is the brand's and is",
        "shared with every 3D film (see _batch3/stage3d.py); what is this batch's own is",
        "the tower, the ride and the fact that there is no cut in it.%s" % q,
        "import stage3d as S",
        "",
        "PLACE = %s%s%s" % (q, PLACE, q),
        'SUB = "PICK YOUR RANK"',
        'NOTE = "Money back until a booster takes it"',
        'FONTS = ["700 100px Inter", "600 46px Inter"]',
        "",
        "HEAD = S.HEAD",
        "STYLE = S.STYLE",
        "OVERLAYS = S.OVERLAYS",
        "TAIL = S.TAIL",
        "",
        "BODY = %s%s%s" % (q, body(sp["cap"], sp["capsub"], sp["bign"], sp["bigs"], sp["terms"]), q),
        "",
        "SCORE = S.DRIVER + %s%s%s" % (q, score(sp["turn"], sp["proof"]), q),
        "",
        "CLOSE_SCORE = " + repr(CLOSE_SCORE),
        "",
        "OBJECTS = r%s%s%s" % (q, objects, q),
        "",
        "UPDATE = r%s%s%s" % (q, UPDATE, q),
        "",
        "CAMERA = r%s%s%s" % (q, CAMERA, q),
        "",
        '# ⚠ Fog is distance-squared and this camera sits at 14-17, closer than the',
        '# batch-3 default was tuned for; 0.019 there buries the top of the tower.',
        '# ⚠ 0.011 rather than 0.015 because the fog colour is warm and the unlit tower',
        '# is warm too: more of it does not read as depth here, it reads as brown murk,',
        '# and the unlit tower is the whole first half of the film.',
        'MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA, fog="0.011")',
        "",
    ]
    p = os.path.join(PARTS, name.replace("-", "_") + ".py")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    return p


if __name__ == "__main__":
    for nm in (sys.argv[1:] or list(SPECS)):
        print("wrote", write(nm, SPECS[nm]))
