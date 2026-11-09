#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write batch-3 parts as 3D scenes.

⚠ EVERY FILM SHARES THE BRAND AND DIFFERS IN THE SCENE. The lighting, the fog,
the embers, the type layer and the close come from stage3d and are identical in
all twenty — that is the brand, and it does not move. What makes one film unlike
another is the OBJECTS it builds, the CAMERA it is shot on and the MOTION in its
update. "Style" here means the medium and the move, never the palette.

Each spec supplies:
    place     one line for the file header
    sub/note  the close's two strings
    body      the type slots over the shot (ids the score drives)
    score     the type choreography, appended to stage3d.DRIVER
    objects   the film's geometry, added to `scene`
    update    a PURE function of t that poses it
    camera    optional: the shot. Omit for the default slow push.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stage3d as S                                                   # noqa: E402

CLOSE_SCORE = '''        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);
        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);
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


def write(name, spec, n, title):
    """Emit one part file, in an order Python can actually execute."""
    q = '"' * 3
    out = [
        '# -*- coding: utf-8 -*-',
        '%s%d · "%s" — 3D.' % (q, n, title),
        '',
        spec["place"].strip(),
        '',
        '⚠ The look is the brand\'s and is shared with every film in the batch (see',
        'stage3d.py): the same ember key, the same diamond rim, the same embers and the',
        'same type layer. What is this film\'s own is the SCENE, the CAMERA and the',
        'MOTION. "Style" here means the medium and the move, never the palette.%s' % q,
        'import stage3d as S',
        '',
        'PLACE = %s%s%s' % (q, spec["place"].strip(), q),
        'SUB = "%s"' % spec["sub"],
        'NOTE = "%s"' % spec["note"],
        'FONTS = ["700 100px Inter", "600 46px Inter"]',
        '',
        'HEAD = S.HEAD',
        'STYLE = S.STYLE',
        'OVERLAYS = S.OVERLAYS',
        'TAIL = S.TAIL',
        '',
        'BODY = %s%s%s' % (q, spec["body"], q),
        '',
        'SCORE = S.DRIVER + %s%s%s' % (q, spec["score"], q),
        '',
        '# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,',
        '# so the shot keeps running behind the lockup. That is what makes the close read',
        '# as part of the film rather than as a card dropped on the end.',
        'CLOSE_SCORE = ' + repr(CLOSE_SCORE),
        '',
        'OBJECTS = r%s%s%s' % (q, spec["objects"], q),
        '',
        'UPDATE = r%s%s%s' % (q, spec["update"], q),
        '',
    ]
    if spec.get("camera"):
        out += ['CAMERA = r%s%s%s' % (q, spec["camera"], q), '',
                'MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)', '']
    else:
        out += ['MODULE = S.module(OBJECTS, UPDATE)', '']
    p = os.path.join(HERE, "parts", name.replace("-", "_") + ".py")
    open(p, "w", encoding="utf-8").write("\n".join(out))
    return p


# ── the scenes ───────────────────────────────────────────────────────────────
SPECS = {}

SPECS["killfeed"] = dict(
    place="THE SCENE: a wall of floating slabs, the shape a killfeed has. Two of them turn and "
          "shatter outward; after the cut the wall reassembles and runs the other way.",
    sub="PICK YOUR RANK", note="Money back until a booster takes it",
    body='''        <div id="cap" class="abs">Killed by a jungler who was never there.<small>four hundred of those, in one season</small></div>
        <div id="big" class="abs"><div id="bigN">Your call</div><div id="bigS">duo, or while you sleep</div></div>
        <div id="terms" class="abs">Verified booster<i>&middot;</i>your account<i>&middot;</i>live on your phone</div>''',
    score='''        F.up("#cap", W("killed") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.4, ease: "power2.in",
          immediateRender: false }, W("change") - 0.4);
        F.flash("#flash", W("change") - 0.14, { peak: 0.8, d: 0.3 });
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.93 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("call") - 0.2);
        F.up("#terms", W("watch") - 0.14, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);''',
    objects='''
/* Five slabs hanging in space — a killfeed, built as objects rather than rows. */
const slabs = [], shards = [];
for (let i = 0; i < 5; i++) {
  const bad = i === 1 || i === 4;
  const m = new THREE.Mesh(new THREE.BoxGeometry(7.4, 1.05, 0.5),
    mat(bad ? 0x3a1414 : 0x191926, { emissive: bad ? 0x2a0c0c : 0x0b0b14, emissiveIntensity: 0.6 }));
  m.position.set(0, 3.4 - i * 1.7, 0);
  m.userData = { bad: bad, y: m.position.y, i: i };
  scene.add(m);
  slabs.push(m);
  if (bad) for (let k = 0; k < 14; k++) {              /* its pieces, pre-placed */
    const s = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.5, 0.5), mat(0x5a1c1c, { emissive: 0x4a1010, emissiveIntensity: 1.1 }));
    s.userData = { host: m, a: hash(k, i) * Math.PI * 2, r: 0.4 + hash(k, i + 9) * 1.1, sp: 0.6 + hash(k, i + 3) };
    s.visible = false;
    scene.add(s);
    shards.push(s);
  }
}
const gKill = glow(ACC, 13), gGood = glow(ICE, 15);
const T_K1 = at("killed"), T_K2 = at("twice"), T_CUT = at("change"), T_CALL = at("call");''',
    update='''  /* The two bad slabs break apart on their own word; the rest hold the wall. */
  slabs.forEach((m) => {
    const hit = m.userData.bad ? (m.userData.i === 1 ? T_K1 : T_K2) : 0;
    const brk = hit ? seg(t, hit, 0.5) : 0;
    m.position.y = m.userData.y + Math.sin(t * 0.7 + m.userData.i) * 0.14;
    m.position.z = -brk * 5;
    m.rotation.z = brk * (m.userData.i === 1 ? 0.3 : -0.34);
    m.material.opacity = 1;
    /* after the cut the wall is ours: it closes up and lights cool */
    const good = ease(seg(t, T_CUT, 0.8));
    m.material.color.setHex(m.userData.bad && good < 0.5 ? 0x3a1414 : (good > 0.5 ? 0x14202e : 0x191926));
    m.material.emissive.setHex(good > 0.5 ? 0x16324e : (m.userData.bad ? 0x2a0c0c : 0x0b0b14));
    m.position.x = good > 0.01 ? lerp(m.position.x, 0, 0.5) : 0;
    if (good > 0.5) { m.position.z = 0; m.rotation.z = 0; }
  });
  shards.forEach((s, k) => {
    const hit = s.userData.host.userData.i === 1 ? T_K1 : T_K2;
    const p = seg(t, hit, 1.1);
    s.visible = p > 0.001 && t < T_CUT;
    const d = p * s.userData.sp * 7;
    s.position.set(Math.cos(s.userData.a) * d * s.userData.r,
                   s.userData.host.userData.y + Math.sin(s.userData.a) * d * 0.5 - p * p * 3,
                   -p * 4);
    s.rotation.set(p * 6 * s.userData.sp, p * 5, p * 4);
    s.scale.setScalar(Math.max(0.01, 1 - p));
  });
  gKill.position.set(0, 1.7, 1.5); gKill.quaternion.copy(camera.quaternion);
  gKill.material.opacity = 0.8 * (seg(t, T_K1, 0.2) * (1 - seg(t, T_K1 + 0.5, 0.7))
                                + seg(t, T_K2, 0.2) * (1 - seg(t, T_K2 + 0.5, 0.7)));
  gGood.position.set(0, 0, 1.2); gGood.quaternion.copy(camera.quaternion);
  gGood.material.opacity = 0.7 * seg(t, T_CUT, 0.5) * (1 - 0.4 * seg(t, T_CALL, 3));
  embers.material.opacity = 0.42 + 0.3 * seg(t, T_CUT, 1);''',
    camera='''
    /* A slow track across the wall, pushing in through the cut. */
    const push = ease(seg(t, 0, 10)) * 2.2 + ease(seg(t, at("change"), 2.2)) * 2.4;
    camera.position.set(lerp(5.5, -2.0, ease(seg(t, 0, 24))), 1.0 + Math.sin(t * 0.17) * 0.9, 21 - push);
    camera.lookAt(0, 0.1, 0);''')

SPECS["lp-wall"] = dict(
    place="THE SCENE: one colossal column, the LP bar built as a tower. It fills and drains with "
          "every win and loss, the camera rising along it, and at the promotion it overflows.",
    sub="PICK YOUR RANK", note="Money back until a booster takes it",
    body='''        <div id="cap" class="abs">Win two, lose two, win one, lose three.<small>all season, every season</small></div>
        <div id="big" class="abs"><div id="bigN">Promoted</div><div id="bigS">and it stops there</div></div>
        <div id="terms" class="abs">A Master plays it until it promotes<i>&middot;</i>live on your phone</div>''',
    score='''        F.up("#cap", W("win") - 0.2, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.4, ease: "power2.in",
          immediateRender: false }, W("only") - 0.4);
        F.flash("#flash", W("only") - 0.14, { peak: 0.82, d: 0.3 });
        F.flash("#flash", W("promotes") - 0.1, { peak: 0.9, d: 0.34 });
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "back.out(1.6)",
            immediateRender: false }, W("promotes") + 0.1);
        F.up("#terms", W("live") - 0.3, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);''',
    objects='''
/* The bar as a tower: an open shell with a fill that rises inside it. */
const tube = new THREE.Mesh(new THREE.BoxGeometry(3.4, 20, 3.4),
  new THREE.MeshStandardMaterial({ color: 0x14141f, roughness: 0.6, metalness: 0.2,
                                   wireframe: true, transparent: true, opacity: 0.45 }));
tube.position.y = 4;
scene.add(tube);
const fill = new THREE.Mesh(new THREE.BoxGeometry(2.9, 20, 2.9),
  mat(0xff5a2a, { emissive: ACC, emissiveIntensity: 0.8 }));
fill.position.y = -6;
scene.add(fill);
const cap = new THREE.Mesh(new THREE.BoxGeometry(3.9, 0.34, 3.9), mat(0xffb046, { emissive: 0xffb046, emissiveIntensity: 1.4 }));
scene.add(cap);
const gFill = glow(ACC, 16), gTop = glow(0xffd2a0, 11);
/* the overflow burst at the promotion */
const burst = [];
for (let i = 0; i < 26; i++) {
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.34, 0.34), mat(0xffc266, { emissive: 0xffa040, emissiveIntensity: 1.6 }));
  b.userData = { a: hash(i, 2) * Math.PI * 2, r: 0.5 + hash(i, 5), sp: 0.7 + hash(i, 7) };
  b.visible = false;
  scene.add(b);
  burst.push(b);
}
/* Every beat the voice names, as a level this tower stands at. */
const LV = [[at("eighty"), 0.80], [at("win"), 0.90], [at("two"), 0.98],
            [at("lose"), 0.74], [at("two", 8.9), 0.50], [at("win", 9.5), 0.64],
            [at("lose", 10.2), 0.44], [at("three"), 0.24], [at("three") + 0.22, 0.06],
            [at("fills"), 0.95], [at("empties"), 0.03], [at("only"), 0.10],
            [at("master"), 0.55], [at("promotes"), 1.14], [at("stops"), 1.14]];
const T_PROM = at("promotes"), T_ONLY = at("only"), T_LP = at("eighty");''',
    update='''  /* The level is read off the beat table and eased between entries, so the tower
     is always exactly where the voice says it is. */
  let lv = LV[0][1];
  for (let i = 0; i < LV.length; i++) {
    if (t >= LV[i][0]) {
      const nx = LV[i + 1];
      lv = nx ? lerp(LV[i][1], nx[1], ease(seg(t, LV[i][0], Math.min(1.4, nx[0] - LV[i][0] || 0.3)))) : LV[i][1];
    }
  }
  const lit = t > T_LP - 0.45;        /* dark until the LP is named */
  fill.visible = cap.visible = lit;
  const h = Math.max(0.02, lv) * 19;
  fill.scale.y = h / 20;
  fill.position.y = -6 + h / 2;
  fill.material.color.setHex(t > T_ONLY ? 0xff7a3a : 0xff5a2a);
  fill.material.emissiveIntensity = 0.8 + 0.6 * seg(t, T_ONLY, 1);
  cap.position.y = -6 + h;
  cap.visible = lit && lv > 0.03;
  cap.material.emissiveIntensity = 1.2 + 0.9 * Math.sin(t * 5) * seg(t, T_PROM, 0.4);
  gFill.position.set(0, -6 + h * 0.6, 2.2); gFill.quaternion.copy(camera.quaternion);
  gFill.material.opacity = (lit ? 1 : 0) * (0.34 + 0.4 * seg(t, T_ONLY, 1.4));
  gTop.position.set(0, -6 + h, 2.2); gTop.quaternion.copy(camera.quaternion);
  gTop.material.opacity = (lit ? 0.7 : 0) * (lv > 0.03 ? 1 : 0);
  const bp = seg(t, T_PROM, 1.3);
  burst.forEach((b) => {
    b.visible = bp > 0.001;
    const d = bp * b.userData.sp * 9;
    b.position.set(Math.cos(b.userData.a) * d * b.userData.r, -6 + h + bp * 5 - bp * bp * 5,
                   Math.sin(b.userData.a) * d * b.userData.r);
    b.rotation.set(bp * 7, bp * 5, 0);
    b.scale.setScalar(Math.max(0.01, 1 - bp));
  });
  embers.material.opacity = 0.4 + 0.45 * seg(t, T_PROM, 0.6);''',
    camera='''
    /* The camera rides UP the tower with the level, which is the whole film. */
    let lvc = 0;
    for (let i = 0; i < LV.length; i++) if (t >= LV[i][0]) lvc = LV[i][1];
    const ride = lerp(1.2, 11.5, cl(lvc) * ease(seg(t, at("eighty") - 0.6, 1.2)));
    camera.position.set(Math.sin(t * 0.22) * 6.5, ride + Math.sin(t * 0.3) * 0.5,
                        17.5 - ease(seg(t, 0, 12)) * 2.2);
    camera.lookAt(0, ride - 2.4, 0);''')


def _body(cap, capsub, bign, bigs, terms):
    return ('''        <div id="cap" class="abs">%s<small>%s</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">%s</div><div id="bigS">%s</div></div>
        <div id="terms" class="abs">%s</div>''' % (cap, capsub, bign, bigs, terms))


def _score(t_cap, t_out, t_big, t_terms, flash=None):
    f = ('        F.flash("#flash", %s, { peak: 0.82, d: 0.3 });\n' % flash) if flash else ''
    return ('''        F.up("#cap", %s, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, %s);
%s        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          %s);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, %s);
        F.up("#terms", %s, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);''' % (t_cap, t_out, f, t_big + " - 0.2", t_big, t_terms))


SPECS["loading"] = dict(
    place="THE SCENE: ten pylons standing in a ring, each filling with light as a lobby loads. "
          "One goes dark and stays dark; after the cut yours fills alone and the ring dims.",
    sub="PICK YOUR RANK", note="Your account, your region, your hours",
    body=_body("Nine other people.", "and one of them is already typing",
               "It loads without you", "a Master player, on your account",
               "A VPN in your region<i>&middot;</i>your normal hours<i>&middot;</i>live on your phone"),
    score=_score('W("nine") - 0.16', 'W("next") - 0.4', 'W("loads") - 0.1', 'W("watch") - 0.14',
                 flash='W("next") - 0.14'),
    objects='''
/* Ten pylons in a ring — a lobby, as architecture. */
const pyl = [], pfill = [];
for (let i = 0; i < 10; i++) {
  const a = (i / 10) * Math.PI * 2;
  const g = new THREE.Group();
  g.position.set(Math.cos(a) * 7.4, -2.2, Math.sin(a) * 7.4);
  g.rotation.y = -a;
  const sh = new THREE.Mesh(new THREE.BoxGeometry(1.5, 5.4, 1.5),
    new THREE.MeshStandardMaterial({ color: 0x14141f, roughness: 0.6, metalness: 0.2,
                                     wireframe: true, transparent: true, opacity: 0.5 }));
  sh.position.y = 2.7;
  const fl = new THREE.Mesh(new THREE.BoxGeometry(1.1, 5.0, 1.1),
    mat(i === 0 ? 0xff6a3d : 0x3a4a6a, { emissive: i === 0 ? ACC : 0x24344e, emissiveIntensity: 0.9 }));
  fl.position.y = 0.1;
  fl.userData = { you: i === 0, bad: i === 4, rate: 0.5 + hash(i, 3) * 0.45 };
  g.add(sh, fl);
  scene.add(g);
  pyl.push(g); pfill.push(fl);
}
const gYou = glow(ACC, 11);
const T_N = at("nine"), T_TYPE = at("typing"), T_CUT2 = at("next"), T_LOAD = at("loads");''',
    update='''  pfill.forEach((f, i) => {
    const up = seg(t, T_N - 0.4 + i * 0.05, 3.2 * f.userData.rate);
    let lv = 0.12 + up * 0.72;
    if (f.userData.bad && t > T_TYPE) lv = Math.max(0.1, lv - seg(t, T_TYPE, 0.4) * 0.8);
    if (t > T_CUT2) lv = f.userData.you ? lerp(lv, 1, ease(seg(t, T_LOAD - 0.2, 1.0))) : lerp(lv, 0.06, ease(seg(t, T_CUT2, 0.8)));
    f.scale.y = Math.max(0.02, lv);
    f.position.y = 0.1 - 2.5 + (lv * 5.0) / 2;
    f.material.emissiveIntensity = f.userData.you ? 1.1 + 0.7 * seg(t, T_LOAD, 1) : 0.75;
    if (f.userData.bad) f.material.emissive.setHex(t > T_TYPE ? 0x5a1414 : 0x24344e);
  });
  gYou.position.copy(pyl[0].position).add(new THREE.Vector3(0, 2.6, 0));
  gYou.quaternion.copy(camera.quaternion);
  gYou.material.opacity = 0.3 + 0.6 * seg(t, T_CUT2, 1);''',
    camera='''
    /* An orbit around the ring that tightens onto your pylon after the cut. */
    const orb = t * 0.16 + ease(seg(t, at("next"), 2.4)) * 1.1;
    const rr = 19 - ease(seg(t, 0, 11)) * 2.4 - ease(seg(t, at("next"), 2.6)) * 4.0;
    camera.position.set(Math.sin(orb) * rr * 0.42, 3.2 + Math.sin(t * 0.2) * 0.7, Math.cos(orb) * rr * 0.9);
    camera.lookAt(0, 0.4, 0);''')

SPECS["splits"] = dict(
    place="THE SCENE: two tracks running away from camera — yours long and broken, ours one short "
          "lit span. The camera flies along them and the two lengths are the whole argument.",
    sub="PICK YOUR RANK", note="Your evenings back, and the rank with them",
    body=_body("Three hundred hours. Four hundred games.", "zero divisions",
               "About a day", "same account, a verified booster",
               "Duo beside them<i>&middot;</i>or sleep through it<i>&middot;</i>live on your phone"),
    score=_score('W("three") - 0.16', 'W("ours") - 0.4', 'W("ours") - 0.05', 'W("either") - 0.2',
                 flash='W("ours") - 0.16'),
    objects='''
/* Two tracks: yours a long chain of dim ties, ours one lit span. */
const ties = [], NT = 44;
for (let i = 0; i < NT; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(3.0, 0.22, 0.7),
    mat(0x1c1c2a, { emissive: 0x101020, emissiveIntensity: 0.5 }));
  m.position.set(-2.6, -2.2, 4 - i * 1.5);
  scene.add(m);
  ties.push(m);
}
const span = new THREE.Mesh(new THREE.BoxGeometry(3.0, 0.3, 7.0),
  mat(0xff7a3a, { emissive: ACC, emissiveIntensity: 1.3 }));
span.position.set(2.6, -2.2, 0);
scene.add(span);
const gSpan = glow(ACC, 13);
const T_H = at("three"), T_O = at("ours");''',
    update='''  ties.forEach((m, i) => {
    const p = seg(t, T_H - 0.3 + i * 0.045, 0.4);
    m.scale.set(1, Math.max(0.02, p), 1);
    m.material.emissiveIntensity = 0.35 + 0.3 * Math.sin(t * 2 + i);
    m.material.color.setHex(t > T_O ? 0x16161f : 0x1c1c2a);
  });
  const sp = back(cl(seg(t, T_O - 0.1, 0.6)));
  span.visible = sp > 0.002;
  span.scale.set(1, Math.max(0.02, sp), Math.max(0.02, sp));
  span.material.emissiveIntensity = 1.1 + 0.5 * Math.sin(t * 3);
  gSpan.position.set(2.6, -1.6, 0); gSpan.quaternion.copy(camera.quaternion);
  gSpan.material.opacity = 0.8 * sp;''',
    camera='''
    /* A fly-along: the camera travels the long track, then swings to the short one. */
    const fly = ease(seg(t, at("three") - 0.5, 4.5));
    const sw = ease(seg(t, at("ours") - 0.3, 1.6));
    camera.position.set(lerp(-2.6, 2.6, sw), 2.4 + Math.sin(t * 0.2) * 0.5,
                        lerp(10, -34, fly) + sw * 34);
    camera.lookAt(lerp(-2.6, 2.6, sw), -1.4, camera.position.z - 12);''')

SPECS["minimap"] = dict(
    place="THE SCENE: a terrain seen from above — a lit grid with markers on it. Three allies pile "
          "into one corner, an objective pulses unanswered, and the camera tilts down onto the gap.",
    sub="PICK YOUR RANK", note="Stop carrying people who never carry you",
    body=_body("Three of them in one lane.", "nobody on the objective, nobody answering",
               "Stop depending on them", "a Master duos, or climbs it while you sleep",
               "Your account<i>&middot;</i>your region<i>&middot;</i>live on your phone"),
    score=_score('W("three") - 0.16', 'W("stop") - 0.4', 'W("stop") - 0.05', 'W("climb", 21.0) - 0.2',
                 flash='W("stop") - 0.14'),
    objects='''
/* A lit terrain and the markers standing on it. */
const terr = new THREE.Mesh(new THREE.PlaneGeometry(26, 26, 26, 26),
  new THREE.MeshStandardMaterial({ color: 0x10182a, roughness: 0.9, metalness: 0.1,
                                   wireframe: true, transparent: true, opacity: 0.55 }));
terr.rotation.x = -Math.PI / 2; terr.position.y = -2.6;
scene.add(terr);
const mk = (col, emi, x, z, h) => {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, h, 10),
    mat(col, { emissive: emi, emissiveIntensity: 1.1 }));
  m.position.set(x, -2.6 + h / 2, z);
  scene.add(m); return m;
};
const allies = [mk(0x4a7ad0, 0x2a5aa0, -7.0, 6.4, 1.5), mk(0x4a7ad0, 0x2a5aa0, -5.6, 7.6, 1.5),
                mk(0x4a7ad0, 0x2a5aa0, -7.8, 8.2, 1.5)];
const you = mk(0xff7a3a, ACC, 2.0, -1.0, 2.1);
const obj = mk(0x6a3a3a, 0x8a2a2a, 7.2, -7.0, 1.2);
const pings = [];
for (let i = 0; i < 7; i++) {
  const p = new THREE.Mesh(new THREE.TorusGeometry(0.8, 0.07, 8, 28),
    new THREE.MeshBasicMaterial({ color: 0xff5a4a, transparent: true, opacity: 0 }));
  p.rotation.x = -Math.PI / 2;
  p.position.set(-9 + hash(i, 2) * 18, -2.5, -8 + hash(i, 5) * 17);
  scene.add(p); pings.push(p);
}
const gYou = glow(ACC, 7);
const T_3 = at("three"), T_OBJ = at("objective"), T_ANS = at("answering"), T_STOP = at("stop");''',
    update='''  allies.forEach((m, i) => {
    const p = back(cl(seg(t, T_3 - 0.2 + i * 0.16, 0.5)));
    m.scale.setScalar(Math.max(0.02, p));
    m.material.emissiveIntensity = 0.7 + 0.4 * Math.sin(t * 2 + i);
  });
  you.scale.setScalar(Math.max(0.02, back(cl(seg(t, T_3 + 0.4, 0.5)))));
  /* your marker works the map while they sit in one corner */
  you.position.x = 2.0 + Math.sin(t * 0.55) * 4.2;
  you.position.z = -1.0 + Math.cos(t * 0.42) * 3.4;
  obj.scale.setScalar(Math.max(0.02, back(cl(seg(t, T_OBJ - 0.2, 0.5)))));
  obj.material.emissiveIntensity = 0.8 + 0.9 * Math.abs(Math.sin(t * 3));
  pings.forEach((p, i) => {
    const k = seg(t, T_ANS - 0.3 + i * 0.09, 0.9);
    p.material.opacity = 0.75 * k * (1 - k);
    p.scale.setScalar(0.4 + k * 2.6);
  });
  const good = seg(t, T_STOP, 0.9);
  allies.forEach((m) => { m.material.emissive.setHex(good > 0.5 ? 0x1a3a5a : 0x2a5aa0); });
  you.material.emissiveIntensity = 1.0 + 1.2 * good;
  gYou.position.copy(you.position).add(new THREE.Vector3(0, 1.0, 0));
  gYou.quaternion.copy(camera.quaternion);
  gYou.material.opacity = 0.4 + 0.5 * good;''',
    camera='''
    /* A tilt from a low angle down onto the map — the gap is only visible from above. */
    const tilt = ease(seg(t, at("three") - 0.6, 5.0));
    const pull = ease(seg(t, at("stop"), 2.2));
    camera.position.set(Math.sin(t * 0.14) * 4.0, lerp(1.6, 17.5, tilt) + pull * 3,
                        lerp(19, 7.5, tilt) + pull * 4);
    camera.lookAt(0, -2.2, 0);''')

SPECS["stuck"] = dict(
    place="THE SCENE: a rank crystal sealed inside a block of stone. It shivers, refuses, and the "
          "camera circles it; after the cut the block shatters and the crystal turns free.",
    sub="PICK YOUR RANK", note="Money back until a booster takes it",
    body=_body("This number has not moved since March.", "four strangers decide it, every game",
               "The number moves", "a Master player, on your account",
               "A VPN in your region<i>&middot;</i>your normal hours<i>&middot;</i>live on your phone"),
    score=_score('W("number") - 0.16', 'W("number", 15.5) - 0.4', 'W("moves") - 0.1',
                 'W("watch") - 0.16', flash='W("number", 15.5) - 0.14'),
    objects='''
/* A crystal sealed in stone. The block is what the film is about. */
const gem = new THREE.Mesh(new THREE.IcosahedronGeometry(1.25, 0),
  mat(0xd6ecff, { emissive: 0x5aa0ff, emissiveIntensity: 0.5 }));
scene.add(gem);
const block = new THREE.Mesh(new THREE.BoxGeometry(3.5, 3.5, 3.5),
  new THREE.MeshStandardMaterial({ color: 0x2a2a3a, roughness: 0.85, metalness: 0.15,
                                   transparent: true, opacity: 0.92, flatShading: true }));
scene.add(block);
const chunks = [];
for (let i = 0; i < 26; i++) {
  const c = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 0.8),
    new THREE.MeshStandardMaterial({ color: 0x33334a, roughness: 0.85, metalness: 0.15, flatShading: true }));
  c.userData = { a: hash(i, 3) * Math.PI * 2, e: (hash(i, 6) - 0.5) * 2, sp: 0.6 + hash(i, 9) };
  c.visible = false;
  scene.add(c); chunks.push(c);
}
const gGem = glow(0x9fd0ff, 11);
const T_BRK = at("number", 15.5), T_MOV = at("moves");''',
    update='''  const brk = seg(t, T_BRK, 0.5);
  block.visible = brk < 0.99;
  block.material.opacity = 0.92 * (1 - brk);
  /* it refuses before it breaks: a shiver that gets worse */
  const shiv = seg(t, at("march"), 8) * (1 - brk);
  block.position.set(Math.sin(t * 46) * 0.05 * shiv, Math.cos(t * 39) * 0.04 * shiv, 0);
  block.rotation.set(0.3 + t * 0.12, t * 0.16, 0);
  gem.rotation.set(0.4 + t * 0.3, t * (0.4 + 1.4 * seg(t, T_MOV, 1.2)), 0.2);
  gem.scale.setScalar(1 + 0.22 * ease(seg(t, T_MOV, 1.0)));
  gem.material.emissiveIntensity = 0.3 + 0.9 * seg(t, T_MOV, 1.2) + 0.15 * Math.sin(t * 2.4);
  gem.position.y = ease(seg(t, T_MOV, 1.4)) * 1.1;
  chunks.forEach((c, i) => {
    c.visible = brk > 0.002;
    const d = brk * c.userData.sp * 11;
    c.position.set(Math.cos(c.userData.a) * d, c.userData.e * d * 0.5 - brk * brk * 4,
                   Math.sin(c.userData.a) * d);
    c.rotation.set(brk * 5 * c.userData.sp, brk * 4, brk * 3);
    c.scale.setScalar(Math.max(0.01, 1 - brk * 0.9));
  });
  gGem.position.copy(gem.position); gGem.quaternion.copy(camera.quaternion);
  gGem.material.opacity = 0.25 + 0.7 * seg(t, T_MOV, 1.0);''',
    camera='''
    /* A full circle around the block: the only film in the batch shot as an orbit. */
    const orb = 0.6 + t * 0.21;
    const r = 15.5 - ease(seg(t, 0, 10)) * 1.8 - ease(seg(t, at("moves"), 2.4)) * 2.6;
    camera.position.set(Math.sin(orb) * r * 0.5, 1.4 + Math.sin(t * 0.26) * 1.3, Math.cos(orb) * r);
    camera.lookAt(0, 0.3, 0);''')

SPECS["queue"] = dict(
    place="THE SCENE: a ring of ten empty seats around a lit floor. Two fill and snap away — found, "
          "dodged — and after the cut one fills and stays while the camera settles on it.",
    sub="PICK YOUR RANK", note="Pick your rank, we climb it",
    body=_body("Searching. Found. Dodged.", "six minutes, and no game",
               "Somebody else sits in it", "a Master player, in your region",
               "Your account<i>&middot;</i>your normal hours"),
    score=_score('W("searching") - 0.16', 'W("somebody") - 0.4', 'W("queue") - 0.1',
                 'W("notification") - 0.1', flash='W("somebody") - 0.14'),
    objects='''
const seats = [];
for (let i = 0; i < 10; i++) {
  const a = (i / 10) * Math.PI * 2;
  const m = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.3, 1.5),
    mat(0x191926, { emissive: 0x0d0d18, emissiveIntensity: 0.5 }));
  m.position.set(Math.cos(a) * 6.6, -2.4, Math.sin(a) * 6.6);
  m.userData = { a: a, i: i };
  scene.add(m); seats.push(m);
}
const occ = [];
for (let i = 0; i < 10; i++) {
  const a = (i / 10) * Math.PI * 2;
  const m = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.46, 1.9, 10),
    mat(0xff7a3a, { emissive: ACC, emissiveIntensity: 1.2 }));
  m.position.set(Math.cos(a) * 6.6, -1.4, Math.sin(a) * 6.6);
  m.visible = false;
  scene.add(m); occ.push(m);
}
const gSeat = glow(ACC, 9);
const T_F1 = at("found"), T_D1 = at("dodged"), T_F2 = at("found", 7.5), T_D2 = at("dodged", 8.3),
      T_SOME = at("somebody"), T_Q = at("queue");''',
    update='''  seats.forEach((m, i) => {
    m.position.y = -2.4 + Math.sin(t * 0.8 + i) * 0.05;
    m.material.emissiveIntensity = 0.3 + 0.25 * Math.sin(t * 1.6 + i * 0.8);
  });
  /* two seats fill then snap empty; after the cut one fills and holds */
  const fill = (k, tin, tout) => {
    const p = seg(t, tin, 0.22) * (tout ? 1 - seg(t, tout, 0.14) : 1);
    occ[k].visible = p > 0.01;
    occ[k].scale.setScalar(Math.max(0.02, p));
    occ[k].position.y = -1.4 - (1 - p) * 0.8;
  };
  fill(3, T_F1, T_D1); fill(7, T_F2, T_D2);
  const hold = seg(t, T_SOME + 0.2, 0.4);
  occ[0].visible = hold > 0.01;
  occ[0].scale.setScalar(Math.max(0.02, hold));
  occ[0].material.emissiveIntensity = 1.0 + 0.7 * seg(t, T_Q, 1.2);
  gSeat.position.copy(occ[0].position).add(new THREE.Vector3(0, 0.8, 0));
  gSeat.quaternion.copy(camera.quaternion);
  gSeat.material.opacity = 0.75 * hold;''',
    camera='''
    /* Spinning while it searches, settling once a seat is taken. */
    const spin = t * (0.42 - 0.3 * ease(seg(t, at("somebody"), 2.6)));
    const r = 17 - ease(seg(t, 0, 10)) * 2.0 - ease(seg(t, at("somebody"), 2.6)) * 3.4;
    camera.position.set(Math.sin(spin) * r * 0.55, 5.4 - ease(seg(t, at("somebody"), 2.6)) * 2.6,
                        Math.cos(spin) * r * 0.85);
    camera.lookAt(0, -1.6, 0);''')

SPECS["tilt"] = dict(
    place="THE SCENE: a column overheating. Rings stack up it and glow hotter with every line of "
          "abuse until the whole shot is red, then the heat drains and it cools to ember.",
    sub="PICK YOUR RANK", note="Your account either way",
    body=_body("Somebody flames the jungler and stops playing.", "you never had a say",
               "The rank without the evenings", "duo beside you, or while you sleep",
               "Your own account<i>&middot;</i>live on your phone"),
    score=_score('W("flames") - 0.16', 'W("rank") - 0.4', 'W("evenings") - 0.1',
                 'W("watch") - 0.16', flash='W("rank") - 0.14'),
    objects='''
const rings = [];
for (let i = 0; i < 16; i++) {
  const m = new THREE.Mesh(new THREE.TorusGeometry(2.3, 0.17, 8, 34),
    mat(0x2a2a3a, { emissive: 0x15151f, emissiveIntensity: 0.6 }));
  m.rotation.x = Math.PI / 2;
  m.position.y = -4 + i * 0.86;
  m.userData = { i: i };
  scene.add(m); rings.push(m);
}
const gHeat = glow(0xff3a1a, 20);
const T_HOT = [at("flames"), at("jungler"), at("stops"), at("tilted"), at("tilted", 13.0), at("never")];
const T_COOL = at("rank");''',
    update='''  /* Heat is how many lines have landed; it climbs the column and then drains. */
  let heat = 0;
  T_HOT.forEach((h) => { heat += seg(t, h, 0.35) * (1 / T_HOT.length); });
  heat *= 1 - 0.78 * ease(seg(t, T_COOL, 1.4));
  rings.forEach((m, i) => {
    const lv = cl(heat * 16 - i);
    m.material.color.setHex(t > T_COOL ? 0x3a2a24 : 0x2a2a3a);
    m.material.emissive.setRGB(0.1 + lv * (t > T_COOL ? 0.95 : 1.0),
                               0.05 + lv * (t > T_COOL ? 0.38 : 0.1),
                               0.08 + lv * 0.04);
    m.material.emissiveIntensity = 0.5 + lv * 2.4;
    m.scale.setScalar(1 + lv * 0.08 + Math.sin(t * 7 + i) * 0.014 * lv);
    m.rotation.z = i * 0.1 + t * 0.12 * (1 + lv);
  });
  gHeat.position.set(0, -4 + heat * 14, 0); gHeat.quaternion.copy(camera.quaternion);
  gHeat.material.opacity = 0.5 * heat;
  embers.material.opacity = 0.35 + 0.5 * heat;''',
    camera='''
    /* The shake IS the camera here: it gets worse with the heat, then stops dead. */
    let hv = 0;
    [at("flames"), at("jungler"), at("stops"), at("tilted"), at("tilted", 13.0), at("never")]
      .forEach((h) => { hv += seg(t, h, 0.35) / 6; });
    hv *= 1 - ease(seg(t, at("rank"), 0.5));
    camera.position.set(Math.sin(t * 0.2) * 2.4 + Math.sin(t * 47) * 0.16 * hv,
                        2.0 + Math.sin(t * 0.3) * 1.2 + Math.cos(t * 41) * 0.14 * hv,
                        18.5 - ease(seg(t, 0, 11)) * 2.2);
    camera.lookAt(0, 1.4 + hv * 3.2, 0);''')

SPECS["loadout"] = dict(
    place="THE SCENE: six slots floating in a grid. Three fill with what the season cost and three "
          "stay hollow; after the cut the hollow ones fill and the grid turns to face camera.",
    sub="PICK YOUR RANK", note="Your name never shows",
    body=_body("Three hundred hours. Four hundred games.", "zero divisions, and three empty slots",
               "Built a different way", "one verified booster, about a day",
               "Your account<i>&middot;</i>your region<i>&middot;</i>live on your phone"),
    score=_score('W("three") - 0.16', 'W("built") - 0.4', 'W("built") + 0.05',
                 'W("watch") - 0.16', flash='W("built") - 0.14'),
    objects='''
const slots = [];
for (let i = 0; i < 6; i++) {
  const g = new THREE.Group();
  g.position.set(((i % 3) - 1) * 4.3, 2.0 - Math.floor(i / 3) * 4.3, 0);
  const sh = new THREE.Mesh(new THREE.BoxGeometry(3.4, 3.4, 0.5),
    new THREE.MeshStandardMaterial({ color: 0x1a1a28, roughness: 0.6, metalness: 0.2,
                                     wireframe: true, transparent: true, opacity: 0.6 }));
  const core = new THREE.Mesh(new THREE.BoxGeometry(2.5, 2.5, 0.9),
    mat(i < 3 ? 0xff7a3a : 0x3fa06c, { emissive: i < 3 ? ACC : 0x2a7a50, emissiveIntensity: 1.0 }));
  core.visible = false;
  g.add(sh, core);
  g.userData = { core: core, i: i };
  scene.add(g); slots.push(g);
}
const gGrid = glow(ACC, 16);
const T_F = at("three"), T_B = at("built");''',
    update='''  slots.forEach((g, i) => {
    const bad = i < 3;
    const p = bad ? back(cl(seg(t, T_F - 0.2 + i * 0.3, 0.5))) : back(cl(seg(t, T_B + 0.1 + (i - 3) * 0.16, 0.5)));
    g.userData.core.visible = p > 0.01;
    g.userData.core.scale.setScalar(Math.max(0.02, p));
    g.userData.core.material.emissiveIntensity = 0.8 + 0.4 * Math.sin(t * 2 + i);
    if (bad && t > T_B) {   /* the old build empties out as the new one lands */
      const o = 1 - ease(seg(t, T_B, 0.4));
      g.userData.core.scale.setScalar(Math.max(0.02, o));
      g.userData.core.visible = o > 0.02;
    }
    g.rotation.y = Math.sin(t * 0.3 + i) * 0.12 + ease(seg(t, T_B, 1.4)) * 0.0;
    g.position.z = Math.sin(t * 0.4 + i * 1.2) * 0.3;
  });
  gGrid.position.set(0, 0, 2.5); gGrid.quaternion.copy(camera.quaternion);
  gGrid.material.opacity = 0.26 + 0.5 * seg(t, T_B, 1.2);''',
    camera='''
    /* An angled grid that squares up to camera after the cut. */
    const sq = ease(seg(t, at("built"), 1.8));
    camera.position.set(lerp(7.5, 0, sq), lerp(4.0, 0.2, sq) + Math.sin(t * 0.2) * 0.5,
                        19.5 - ease(seg(t, 0, 11)) * 2.4);
    camera.lookAt(0, 0, 0);''')

SPECS["skill-tree"] = dict(
    place="THE SCENE: a constellation of nodes in space, wired together. Four light along their "
          "branches into a fifth that stays dark — and after the cut that one ignites.",
    sub="PICK YOUR RANK", note="Pick your rank, we climb it",
    body=_body("You have maxed everything.", "and the one node that will not unlock",
               "Unlocked for you", "a Master takes it, or duos beside you",
               "About a day<i>&middot;</i>your account<i>&middot;</i>live on your phone"),
    score=_score('W("maxed") - 0.16', 'W("one", 17.5) - 0.4', 'W("unlocked") - 0.1',
                 'W("live") - 0.3', flash='W("one", 17.5) - 0.14'),
    objects='''
const NODE = [[-6.2, -3.4], [-2.1, -4.4], [2.1, -4.4], [6.2, -3.4]];
const leaves = [], wires = [];
NODE.forEach((q, i) => {
  const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.92, 0),
    mat(0x2a3a4a, { emissive: 0x16303f, emissiveIntensity: 0.5 }));
  m.position.set(q[0], q[1], 0);
  scene.add(m); leaves.push(m);
  /* the branch, drawn as a thin box stretched between the node and the top */
  const dx = -q[0], dy = 4.2 - q[1], len = Math.hypot(dx, dy);
  const w = new THREE.Mesh(new THREE.BoxGeometry(0.1, len, 0.1),
    mat(0x2a3a4a, { emissive: 0x16303f, emissiveIntensity: 0.6 }));
  w.position.set(q[0] + dx / 2, q[1] + dy / 2, 0);
  w.rotation.z = Math.atan2(dx, dy) * -1;
  w.scale.y = 0;
  scene.add(w); wires.push(w);
});
const top = new THREE.Mesh(new THREE.IcosahedronGeometry(1.9, 0),
  mat(0x3a3a46, { emissive: 0x1a1a22, emissiveIntensity: 0.4 }));
top.position.set(0, 4.2, 0);
scene.add(top);
const gTop = glow(ACC, 14);
const T_LEAF = [at("mechanics"), at("macro"), at("reviewing"), at("patch")];
const T_UN = at("unlocked"), T_LOCK = at("unlock");''',
    update='''  leaves.forEach((m, i) => {
    const p = back(cl(seg(t, T_LEAF[i] - 0.2, 0.5)));
    m.scale.setScalar(Math.max(0.02, p));
    m.rotation.set(t * 0.4 + i, t * 0.3, 0);
    m.material.emissiveIntensity = 0.4 + 0.8 * seg(t, T_LEAF[i], 0.6);
    wires[i].scale.y = ease(seg(t, T_LEAF[i] + 0.1, 0.6));
    wires[i].material.emissiveIntensity = 0.3 + 0.9 * seg(t, T_LEAF[i] + 0.1, 0.8);
  });
  const un = seg(t, T_UN, 0.7);
  top.rotation.set(0.3 + t * 0.26, t * (0.3 + 1.5 * un), 0);
  top.scale.setScalar(1 + 0.26 * ease(un));
  top.material.color.setHex(un > 0.1 ? 0xff8a4a : 0x3a3a46);
  top.material.emissive.setHex(un > 0.1 ? 0xff5a20 : 0x1a1a22);
  top.material.emissiveIntensity = 0.4 + 2.0 * un;
  /* it refuses before it opens */
  const sh = seg(t, T_LOCK, 0.6) * (1 - seg(t, T_UN, 0.3));
  top.position.set(Math.sin(t * 44) * 0.09 * sh, 4.2 + Math.cos(t * 38) * 0.07 * sh, 0);
  gTop.position.copy(top.position); gTop.quaternion.copy(camera.quaternion);
  gTop.material.opacity = 0.9 * un;''',
    camera='''
    /* A rise from the leaves up to the node that will not open. */
    const rise = ease(seg(t, at("maxed") - 0.4, 9));
    camera.position.set(Math.sin(t * 0.18) * 3.2, lerp(-3.4, 4.0, rise) + Math.sin(t * 0.24) * 0.6,
                        20 - ease(seg(t, 0, 11)) * 2.4 - ease(seg(t, at("unlocked"), 2.2)) * 2.8);
    camera.lookAt(0, lerp(-3.0, 4.2, rise), 0);''')

SPECS["versus"] = dict(
    place="THE SCENE: two crystals on plinths, facing off across a lit floor — yours dull, theirs "
          "bright. After the cut theirs crosses the floor and takes station beside yours.",
    sub="PICK YOUR RANK", note="Your hands, or theirs",
    body=_body("Same champion. Same patch. Same lobby.", "the difference is years of games",
               "On your side", "or duo, with your hands on the keyboard",
               "Your account<i>&middot;</i>live on your phone"),
    score=_score('W("same") - 0.16', 'W("put") - 0.4', 'W("account") - 0.1',
                 'W("watch", 19.8) - 0.16', flash='W("put") - 0.2'),
    objects='''
const plinth = (x) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.0, 2.6),
    mat(0x1a1a28, { emissive: 0x0d0d18, emissiveIntensity: 0.5 }));
  m.position.set(x, -2.6, 0);
  scene.add(m); return m;
};
const pA = plinth(-4.6), pB = plinth(4.6);
const crys = (x, col, emi, ei) => {
  const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1.1, 0), mat(col, { emissive: emi, emissiveIntensity: ei }));
  m.position.set(x, -0.6, 0);
  scene.add(m); return m;
};
const you = crys(-4.6, 0x8a8a96, 0x2a2a34, 0.3);
const them = crys(4.6, 0xd6ecff, 0x5aa0ff, 0.9);
const gThem = glow(0x9fd0ff, 10);
const T_PUT = at("put"), T_ACC = at("account");''',
    update='''  you.rotation.set(0.4 + t * 0.3, t * 0.4, 0.2);
  them.rotation.set(0.4 + t * 0.34, t * 0.6, 0.2);
  you.position.y = -0.6 + Math.sin(t * 1.2) * 0.1;
  /* theirs crosses the floor and takes station beside yours */
  const cross = ease(seg(t, T_PUT, 1.5));
  them.position.x = lerp(4.6, -2.4, cross);
  them.position.y = -0.6 + Math.sin(t * 1.4) * 0.1 + cross * (1 - cross) * 2.4;
  them.material.emissiveIntensity = 0.8 + 0.8 * seg(t, T_ACC, 1.2);
  pB.material.emissiveIntensity = 0.5 * (1 - cross);
  pB.scale.setScalar(1 - 0.4 * cross);
  gThem.position.copy(them.position); gThem.quaternion.copy(camera.quaternion);
  gThem.material.opacity = 0.5 + 0.4 * cross;''',
    camera='''
    /* A side-on two-shot that pushes in as they close the gap. */
    const close = ease(seg(t, at("put"), 2.0));
    camera.position.set(lerp(0, -1.8, close), 1.2 + Math.sin(t * 0.22) * 0.7,
                        lerp(20, 13.5, close) - ease(seg(t, 0, 10)) * 1.6);
    camera.lookAt(lerp(0, -3.4, close), -0.6, 0);''')

SPECS["replay"] = dict(
    place="THE SCENE: a timeline ribbon stretched through space with two red markers on it. The "
          "camera scrubs back and forth along it and lands on the same marker every time.",
    sub="PICK YOUR RANK", note="Same account, your hands on the keyboard",
    body=_body("Minute four, he walks away.", "minute twenty, surrender vote",
               "Stop being in it", "a verified booster plays the climb",
               "Or duo beside them<i>&middot;</i>live on your phone"),
    score=_score('W("minute") - 0.16', 'W("stop") - 0.4', 'W("stop") - 0.05',
                 'W("verified") - 0.2', flash='W("stop") - 0.14'),
    objects='''
const ribbon = new THREE.Mesh(new THREE.BoxGeometry(76, 0.5, 2.4),
  mat(0x1a1a28, { emissive: 0x10101c, emissiveIntensity: 0.6 }));
scene.add(ribbon);
const ticks = [];
for (let i = 0; i < 40; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.14, 1.2, 2.6),
    mat(0x2a2a3a, { emissive: 0x18182a, emissiveIntensity: 0.6 }));
  m.position.set(-36 + i * 1.86, 0, 0);
  scene.add(m); ticks.push(m);
}
const mark = (x) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.7, 3.0, 3.0),
    mat(0x7a2020, { emissive: 0xaa2020, emissiveIntensity: 1.4 }));
  m.position.set(x, 0, 0);
  scene.add(m); return m;
};
const m4 = mark(-21), m20 = mark(20);
const gM = glow(0xff5a3a, 12);
const T_M4 = at("four"), T_M20 = at("twenty"), T_STOP2 = at("stop");''',
    update='''  ticks.forEach((m, i) => { m.material.emissiveIntensity = 0.4 + 0.3 * Math.sin(t * 2 + i * 0.5); });
  m4.scale.setScalar(Math.max(0.02, back(cl(seg(t, T_M4 - 0.2, 0.5)))));
  m20.scale.setScalar(Math.max(0.02, back(cl(seg(t, T_M20 - 0.2, 0.5)))));
  const cool = seg(t, T_STOP2, 0.8);
  [m4, m20].forEach((m) => {
    m.material.emissiveIntensity = 1.4 * (1 - cool) + 0.2;
    m.scale.y = Math.max(0.02, m.scale.x * (1 - 0.6 * cool));
  });
  ribbon.material.emissive.setHex(cool > 0.5 ? 0x2a1a10 : 0x10101c);
  gM.position.set(window.__sx || 0, 0, 2); gM.quaternion.copy(camera.quaternion);
  gM.material.opacity = 0.45 * (1 - cool);''',
    camera='''
    /* The camera IS the playhead: it scrubs the ribbon and keeps landing on the
       same marker, which is the line this film is built on. */
    const SCRUB = [[0, -30], [at("minute"), -21], [at("twenty"), 20], [at("watch"), -28],
                   [at("watch") + 0.5, 22], [at("hundred"), -24], [at("ends"), 20],
                   [at("stop"), 0]];
    let sx = -30;
    for (let i = 0; i < SCRUB.length; i++) {
      if (t >= SCRUB[i][0]) {
        const nx = SCRUB[i + 1];
        sx = nx ? lerp(SCRUB[i][1], nx[1], ease(seg(t, SCRUB[i][0], Math.max(0.25, Math.min(1.1, nx[0] - SCRUB[i][0]))))) : SCRUB[i][1];
      }
    }
    window.__sx = sx;
    camera.position.set(sx, 2.6 + Math.sin(t * 0.3) * 0.7, 15 - ease(seg(t, at("stop"), 2.2)) * 3.4);
    camera.lookAt(sx, 0, 0);''')

SPECS["split-night"] = dict(
    place="THE SCENE: the frame split by a lit wall. Left of it a cluster of dim blocks sinks; "
          "right of it a column climbs through the night. The camera cranes over the divide.",
    sub="PICK YOUR RANK", note="A VPN in your own region",
    body=_body("Four games, three losses, bed at two.", "on the other side, you are asleep",
               "The rank you were grinding for", "a verified booster, on your account",
               "Your region<i>&middot;</i>your hours<i>&middot;</i>live on your phone"),
    score=_score('W("four") - 0.16', 'W("properly") - 0.4', 'W("properly") - 0.05',
                 'W("verified") - 0.2', flash='W("properly") - 0.14'),
    objects='''
const wall = new THREE.Mesh(new THREE.BoxGeometry(0.22, 26, 26),
  mat(0xff7a3a, { emissive: ACC, emissiveIntensity: 1.3 }));
scene.add(wall);
const losses = [];
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(2.2, 2.2, 2.2),
    mat(i === 0 ? 0x2a4a3a : 0x4a2020, { emissive: i === 0 ? 0x1a6a4a : 0x6a1a1a, emissiveIntensity: 0.9 }));
  m.position.set(-5.6, 3.4 - i * 2.6, 0);
  m.userData = { y: 3.4 - i * 2.6, i: i };
  scene.add(m); losses.push(m);
}
const col = new THREE.Mesh(new THREE.BoxGeometry(2.6, 18, 2.6),
  mat(0x9fd0ff, { emissive: 0x3f7fd0, emissiveIntensity: 1.0 }));
col.position.set(5.6, -4, 0);
scene.add(col);
const gCol = glow(0x9fd0ff, 14);
const T_L = at("four"), T_R = at("asleep"), T_OK = at("properly");''',
    update='''  wall.material.emissiveIntensity = 1.0 + 0.4 * Math.sin(t * 1.4);
  losses.forEach((m, i) => {
    const p = back(cl(seg(t, T_L - 0.2 + i * 0.24, 0.5)));
    m.scale.setScalar(Math.max(0.02, p));
    m.rotation.set(t * 0.3 + i, t * 0.24, 0);
    m.position.y = m.userData.y - ease(seg(t, T_L + 1.2, 6)) * 3.4;
    m.material.emissiveIntensity = 0.8 * (1 - 0.6 * seg(t, T_L + 1.2, 6));
  });
  const rise = ease(seg(t, T_R - 0.2, 7.5));
  col.scale.y = Math.max(0.02, 0.1 + rise * 0.9);
  col.position.y = -4 + (18 * col.scale.y) / 2 - 5;
  col.material.emissiveIntensity = 0.7 + 1.1 * seg(t, T_OK, 1.2);
  gCol.position.set(5.6, col.position.y + 9 * col.scale.y, 2);
  gCol.quaternion.copy(camera.quaternion);
  gCol.material.opacity = 0.35 + 0.5 * rise;''',
    camera='''
    /* A crane that starts on the losing side and ends on the climbing one. */
    const over = ease(seg(t, at("right") - 0.4, 6.5));
    camera.position.set(lerp(-7.5, 7.5, over), lerp(1.2, 6.5, over) + Math.sin(t * 0.22) * 0.6,
                        20 - ease(seg(t, 0, 11)) * 2.2 - ease(seg(t, at("properly"), 2.2)) * 2.6);
    camera.lookAt(lerp(-4, 4, over), lerp(0, 2, over), 0);''')

SPECS["unlocked"] = dict(
    place="THE SCENE: a vault — a ring of segments around a locked core. Segments light for what "
          "the season cost, the core stays shut, and after the cut the ring throws open.",
    sub="PICK YOUR RANK", note="Pause it whenever you like",
    body=_body("Four hundred games. Three hundred hours.", "and nothing at all for the hours",
               "The thing you buy", "a verified booster, about a day",
               "Your account<i>&middot;</i>live on your phone"),
    score=_score('W("four") - 0.16', 'W("rank") - 0.4', 'W("buy") - 0.1',
                 'W("watch") - 0.16', flash='W("rank") - 0.14'),
    objects='''
const segs = [];
for (let i = 0; i < 12; i++) {
  const a = (i / 12) * Math.PI * 2;
  const m = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.9, 3.0),
    mat(0x24243a, { emissive: 0x12121f, emissiveIntensity: 0.6 }));
  m.position.set(Math.cos(a) * 5.4, Math.sin(a) * 5.4, 0);
  m.rotation.z = a;
  m.userData = { a: a, i: i };
  scene.add(m); segs.push(m);
}
const core = new THREE.Mesh(new THREE.IcosahedronGeometry(2.1, 0),
  mat(0x3a3a46, { emissive: 0x1a1a22, emissiveIntensity: 0.4 }));
scene.add(core);
const gCore = glow(ACC, 16);
const T_S = [at("four"), at("three"), at("zero")], T_OPEN = at("buy");''',
    update='''  const op = ease(seg(t, T_OPEN, 1.0));
  segs.forEach((m, i) => {
    const lit = T_S.some((x, k) => t > x - 0.2 && i % 4 === k);
    m.material.emissiveIntensity = lit ? 1.1 + 0.4 * Math.sin(t * 2 + i) : 0.35;
    m.material.emissive.setHex(op > 0.3 ? 0xff5a20 : (lit ? 0x6a2a12 : 0x12121f));
    const a = m.userData.a + t * (0.12 + 0.9 * op);
    const r = 5.4 + op * 5.5;
    m.position.set(Math.cos(a) * r, Math.sin(a) * r, 0);
    m.rotation.z = a;
    m.scale.setScalar(1 - 0.3 * op);
  });
  core.rotation.set(0.3 + t * 0.3, t * (0.3 + 1.8 * op), 0);
  core.scale.setScalar(1 + 0.3 * op);
  core.material.color.setHex(op > 0.2 ? 0xff8a4a : 0x3a3a46);
  core.material.emissive.setHex(op > 0.2 ? 0xff5a20 : 0x1a1a22);
  core.material.emissiveIntensity = 0.4 + 2.2 * op;
  gCore.position.set(0, 0, 0); gCore.quaternion.copy(camera.quaternion);
  gCore.material.opacity = 0.9 * op;''',
    camera='''
    const push2 = ease(seg(t, at("buy"), 2.2));
    camera.position.set(Math.sin(t * 0.17) * 2.6, Math.sin(t * 0.21) * 1.4,
                        20 - ease(seg(t, 0, 11)) * 2.6 - push2 * 3.4);
    camera.lookAt(0, 0, 0);''')

SPECS["chat"] = dict(
    place="THE SCENE: a swarm of message slabs streaming past the camera, thickening until the "
          "frame is full of them — then one sweep clears the lot and the space is empty.",
    sub="PICK YOUR RANK", note="Without reading a word of it",
    body=_body("Minute two, blaming. Minute four, afk.", "minute twenty, surrender",
               "Mute the whole thing", "a booster climbs it while you sleep",
               "Your account<i>&middot;</i>live on your phone"),
    score=_score('W("minute") - 0.16', 'W("mute") - 0.4', 'W("mute") - 0.05',
                 'W("watch") - 0.16', flash='W("mute") - 0.14'),
    objects='''
const msgs = [];
for (let i = 0; i < 90; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(3.6 + hash(i, 1) * 2.6, 0.62, 0.3),
    mat(0x3a1a1a, { emissive: 0x5a1414, emissiveIntensity: 0.9 }));
  m.userData = { x: (hash(i, 2) - 0.5) * 16, y: (hash(i, 3) - 0.5) * 20,
                 z0: -60 - hash(i, 4) * 60, sp: 5 + hash(i, 5) * 7, i: i };
  m.visible = false;
  scene.add(m); msgs.push(m);
}
const gMute = glow(ACC, 22);
const T_START = at("minute"), T_MUTE = at("mute");''',
    update='''  const flow = seg(t, T_START - 0.3, 10);
  const wipe = ease(seg(t, T_MUTE, 0.55));
  msgs.forEach((m, i) => {
    const on = i / msgs.length < flow;
    const z = m.userData.z0 + ((t - T_START) * m.userData.sp) % 90;
    m.visible = on && wipe < 0.98 && z < 14;
    m.position.set(m.userData.x + wipe * (m.userData.x > 0 ? 34 : -34), m.userData.y, z);
    m.rotation.z = Math.sin(t * 0.6 + i) * 0.1 + wipe * 0.6;
    m.scale.setScalar(Math.max(0.02, 1 - wipe));
    m.material.emissiveIntensity = 0.7 + 0.4 * Math.sin(t * 3 + i);
  });
  gMute.position.set(0, 0, 4); gMute.quaternion.copy(camera.quaternion);
  gMute.material.opacity = 0.85 * seg(t, T_MUTE, 0.25) * (1 - seg(t, T_MUTE + 0.5, 1.2));
  embers.material.opacity = 0.3 + 0.45 * wipe;''',
    camera='''
    /* Head-on into the stream, then it clears and the camera breathes out. */
    camera.position.set(Math.sin(t * 0.14) * 1.6, Math.sin(t * 0.19) * 1.0,
                        16 + ease(seg(t, at("mute"), 2.0)) * 5.0);
    camera.lookAt(0, 0, -10);''')

SPECS["receipt"] = dict(
    place="THE SCENE: a long ribbon of ticks unrolling down through the frame, a ledger as a "
          "falling tape. It runs out to nothing, then one short lit span replaces the whole roll.",
    sub="PICK YOUR RANK", note="Money back until a booster takes it",
    body=_body("Three hundred hours. Four hundred games.", "total: nothing",
               "You pay once", "and the rank arrives",
               "Your name never shows<i>&middot;</i>live on your phone"),
    score=_score('W("three") - 0.16', 'W("pay") - 0.4', 'W("pay") - 0.05',
                 'W("money") - 0.2', flash='W("pay") - 0.2'),
    objects='''
const tape = new THREE.Group();
scene.add(tape);
for (let i = 0; i < 54; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(5.4, 0.16, 0.26),
    mat(0x2a2a36, { emissive: 0x16161f, emissiveIntensity: 0.6 }));
  m.position.set(0, -i * 0.78, 0);
  m.userData = { i: i };
  tape.add(m);
}
const span = new THREE.Mesh(new THREE.BoxGeometry(5.8, 1.5, 0.5),
  mat(0xff7a3a, { emissive: ACC, emissiveIntensity: 1.4 }));
span.visible = false;
scene.add(span);
const gSpan = glow(ACC, 13);
const T_R = at("three"), T_P = at("pay");''',
    update='''  const roll = seg(t, T_R - 0.3, 7.5);
  tape.position.y = 14 - roll * 34;
  tape.children.forEach((m, i) => {
    const on = i / 54 < roll * 1.2;
    m.visible = on && t < T_P;
    m.material.emissiveIntensity = 0.35 + 0.3 * Math.sin(t * 2.4 + i * 0.4);
    m.scale.x = 1 - 0.3 * (i / 54);
  });
  const sp = back(cl(seg(t, T_P, 0.6)));
  span.visible = sp > 0.01;
  span.scale.setScalar(Math.max(0.02, sp));
  span.material.emissiveIntensity = 1.1 + 0.5 * Math.sin(t * 3);
  gSpan.position.set(0, 0, 2); gSpan.quaternion.copy(camera.quaternion);
  gSpan.material.opacity = 0.75 * sp;''',
    camera='''
    /* Static and square-on while the tape falls past — the only locked-off shot
       in the batch, which is what makes the length of the roll read. */
    camera.position.set(0, 0.4 + Math.sin(t * 0.18) * 0.4,
                        17.5 - ease(seg(t, at("pay"), 2.2)) * 3.0);
    camera.lookAt(0, 0, 0);''')

SPECS["one-night"] = dict(
    place="THE SCENE: a ring standing in space with a light travelling it — one night as a full "
          "revolution. It goes round once the hard way, then once with somebody else driving it.",
    sub="PICK YOUR RANK", note="A VPN in your own region",
    body=_body("Eleven. Midnight. One.", "four games, three of them lost",
               "Morning, and the rank moved", "a verified booster, on your account",
               "Open your phone at any point<i>&middot;</i>it is live"),
    score=_score('W("eleven") - 0.16', 'W("now") - 0.4', 'W("morning") - 0.1',
                 'W("verified") - 0.2', flash='W("now") - 0.14'),
    objects='''
const ring = new THREE.Mesh(new THREE.TorusGeometry(6.2, 0.18, 10, 90),
  mat(0x2a2a3a, { emissive: 0x16161f, emissiveIntensity: 0.7 }));
scene.add(ring);
const marks = [];
for (let i = 0; i < 12; i++) {
  const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.8, 0.3),
    mat(0x3a3a4a, { emissive: 0x1a1a26, emissiveIntensity: 0.7 }));
  m.position.set(Math.cos(a) * 6.2, Math.sin(a) * 6.2, 0);
  m.rotation.z = a + Math.PI / 2;
  scene.add(m); marks.push(m);
}
const head = new THREE.Mesh(new THREE.IcosahedronGeometry(0.72, 0),
  mat(0xff8a4a, { emissive: ACC, emissiveIntensity: 1.6 }));
scene.add(head);
const gHead = glow(ACC, 9);
const T_11 = at("eleven"), T_NOW = at("now"), T_MORN = at("morning");''',
    update='''  /* One revolution is one night. The first is slow and dim, the second is ours. */
  const n1 = seg(t, T_11 - 0.2, T_NOW - T_11);
  const n2 = seg(t, T_NOW, T_MORN - T_NOW + 0.6);
  const turn = (t < T_NOW ? n1 : 1 + n2) * Math.PI * 2 - Math.PI / 2;
  head.position.set(Math.cos(turn) * 6.2, Math.sin(turn) * 6.2, 0);
  head.rotation.set(t * 0.8, t * 0.6, 0);
  head.material.emissiveIntensity = 1.2 + 0.9 * n2;
  head.scale.setScalar(0.8 + 0.5 * n2);
  marks.forEach((m, i) => {
    const passed = ((turn + Math.PI / 2) / (Math.PI * 2)) % 1 > i / 12;
    m.material.emissiveIntensity = passed ? (t > T_NOW ? 1.5 : 0.8) : 0.3;
    m.material.emissive.setHex(t > T_NOW ? 0x8a3a10 : 0x2a2a3a);
  });
  ring.material.emissiveIntensity = 0.5 + 0.9 * seg(t, T_MORN, 1.2);
  ring.material.emissive.setHex(t > T_NOW ? 0x3a2010 : 0x16161f);
  gHead.position.copy(head.position); gHead.quaternion.copy(camera.quaternion);
  gHead.material.opacity = 0.5 + 0.4 * n2;''',
    camera='''
    /* The ring tips from edge-on to face-on as the second night runs. */
    const face = ease(seg(t, at("now"), 3.0));
    camera.position.set(Math.sin(t * 0.12) * 2.2, lerp(-6.5, 0.4, face),
                        lerp(13, 19, face) - ease(seg(t, at("morning"), 2.0)) * 2.4);
    camera.lookAt(0, 0, 0);''')

SPECS["handheld"] = dict(
    place="THE SCENE: a single phone slab turning in space, its screen the brightest thing in the "
          "frame. The camera orbits it the whole film — this one is a product shot.",
    sub="PICK YOUR RANK", note="Money back until a booster takes it",
    body=_body("Your booster is playing your account right now.", "and this is their screen, live",
               "Every game. Every rank up.", "pause it whenever you want",
               "Your name never shows<i>&middot;</i>or duo beside them"),
    score=_score('W("booster") - 0.16', 'W("every") - 0.4', 'W("every") - 0.05',
                 'W("name") - 0.2', flash='W("screen") - 0.14'),
    objects='''
const phone = new THREE.Group();
scene.add(phone);
const shell = new THREE.Mesh(new THREE.BoxGeometry(5.2, 10.4, 0.6),
  mat(0x15151f, { emissive: 0x0a0a12, emissiveIntensity: 0.5 }));
phone.add(shell);
const scr = new THREE.Mesh(new THREE.BoxGeometry(4.7, 9.7, 0.66),
  mat(0x1a2a3a, { emissive: 0x2a6aa0, emissiveIntensity: 1.1 }));
phone.add(scr);
/* bars inside the screen, so it reads as a live game rather than a lit panel */
const hud = [];
for (let i = 0; i < 7; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.34, 0.72),
    mat(0x9fd0ff, { emissive: 0x6aa8ff, emissiveIntensity: 1.5 }));
  m.position.set(-0.3, 3.6 - i * 1.1, 0.04);
  m.userData = { i: i };
  phone.add(m); hud.push(m);
}
const gScr = glow(0x7fb6ff, 15);
const T_B = at("booster"), T_SC = at("screen"), T_EV = at("every"), T_PA = at("want");''',
    update='''  const on = seg(t, T_B - 0.3, 0.8);
  scr.material.emissiveIntensity = (0.3 + 1.3 * on) * (1 - 0.55 * seg(t, T_PA, 0.5));
  hud.forEach((m, i) => {
    const k = seg(t, T_SC - 0.2 + i * 0.12, 0.5);
    m.visible = k > 0.02;
    m.scale.x = Math.max(0.02, k * (0.5 + 0.5 * Math.abs(Math.sin(t * 1.4 + i))));
    m.material.emissiveIntensity = (1.0 + 0.8 * Math.sin(t * 2.6 + i)) * (1 - 0.7 * seg(t, T_PA, 0.5));
  });
  /* the slab turns with the camera rather than against it */
  phone.rotation.set(Math.sin(t * 0.22) * 0.12, -0.5 + Math.sin(t * 0.3) * 0.5, Math.sin(t * 0.18) * 0.05);
  phone.position.y = Math.sin(t * 0.8) * 0.22;
  phone.scale.setScalar(1 + 0.05 * ease(seg(t, T_EV, 1.2)));
  gScr.position.set(0, 0, 1.6); gScr.quaternion.copy(camera.quaternion);
  gScr.material.opacity = 0.42 * on * (1 - 0.5 * seg(t, T_PA, 0.5));''',
    camera='''
    /* A continuous orbit — the product shot. It never cuts, it only circles. */
    const orb = -0.6 + t * 0.2;
    /* ⚠ Far enough back that the slab reads as an OBJECT in space. At 20 the
       phone filled the frame as a flat lit field — visible width is only about
       0.47 x distance at this fov, and the slab is 5.2 wide. */
    const r = 27 - ease(seg(t, 0, 12)) * 3.0 - ease(seg(t, at("every"), 2.4)) * 2.0;
    camera.position.set(Math.sin(orb) * r * 0.5, 0.6 + Math.sin(t * 0.24) * 1.2, Math.cos(orb) * r * 0.85);
    camera.lookAt(0, 0, 0);''')

SPECS["three-taps"] = dict(
    place="THE SCENE: three panels stacking in space, one per tap, each landing with a ring out of "
          "the point it was touched. The third becomes the live screen.",
    sub="PICK YOUR RANK", note="Pick your rank, we climb it",
    body=_body("Where you are. Where you want to be.", "then pay",
               "Three taps", "and you watch the climb live",
               "Your region<i>&middot;</i>your hours<i>&middot;</i>your name hidden"),
    score=_score('W("one") - 0.16', 'W("watch") - 0.4', 'W("takes") - 0.1',
                 'W("account") - 0.2', flash='W("pay") - 0.14'),
    objects='''
const panels = [];
const PT = [at("now"), at("be"), at("pay")];
for (let i = 0; i < 3; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(7.2, 2.6, 0.5),
    mat(i === 2 ? 0xff7a3a : 0x1e2a3a, { emissive: i === 2 ? ACC : 0x2a5a8a, emissiveIntensity: 1.0 }));
  m.position.set(0, 2.8 - i * 2.9, 0);
  m.userData = { y: 2.8 - i * 2.9, i: i };
  scene.add(m); panels.push(m);
}
const rings3 = [];
for (let i = 0; i < 3; i++) {
  const r = new THREE.Mesh(new THREE.TorusGeometry(1.4, 0.07, 8, 34),
    new THREE.MeshBasicMaterial({ color: 0xffb046, transparent: true, opacity: 0 }));
  r.position.set(0, 2.8 - i * 2.9, 0.6);
  scene.add(r); rings3.push(r);
}
const gP = glow(ACC, 13);''',
    update='''  panels.forEach((m, i) => {
    const p = back(cl(seg(t, PT[i] - 0.18, 0.46)));
    m.scale.setScalar(Math.max(0.02, p));
    m.position.y = m.userData.y + (1 - p) * 3.2;
    m.rotation.x = (1 - p) * 0.7;
    m.material.emissiveIntensity = 0.7 + 0.5 * Math.sin(t * 2 + i) + (i === 2 ? seg(t, PT[2], 1.4) : 0);
    const k = seg(t, PT[i], 0.7);
    rings3[i].material.opacity = 0.9 * k * (1 - k);
    rings3[i].scale.setScalar(0.4 + k * 3.2);
  });
  gP.position.set(0, -3, 2); gP.quaternion.copy(camera.quaternion);
  gP.material.opacity = 0.6 * seg(t, PT[2], 0.8);''',
    camera='''
    /* Each tap pushes the camera a step closer — three moves, one per tap. */
    let step = 0;
    [at("now"), at("be"), at("pay")].forEach((x) => { step += ease(seg(t, x, 0.8)); });
    camera.position.set(Math.sin(t * 0.16) * 1.8, 1.4 - step * 0.5 + Math.sin(t * 0.22) * 0.4,
                        21 - step * 2.2 - ease(seg(t, 0, 10)) * 1.6);
    camera.lookAt(0, lerp(0.6, -1.4, cl(step / 3)), 0);''')



if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(HERE))
    from scripts import FILMS
    names = sys.argv[1:] or list(SPECS)
    for nm in names:
        f = FILMS[nm]
        write(nm, SPECS[nm], f["n"], f["title"])
        print("%-12s -> parts/%s.py  (3D scene)" % (nm, nm.replace("-", "_")))
