# -*- coding: utf-8 -*-
"""14 · "The feed nobody posts" — 3D.

THE SCENE: a wall of floating slabs, the shape a killfeed has. Two of them turn and shatter outward; after the cut the wall reassembles and runs the other way.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a wall of floating slabs, the shape a killfeed has. Two of them turn and shatter outward; after the cut the wall reassembles and runs the other way."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Killed by a jungler who was never there.<small>four hundred of those, in one season</small></div>
        <div id="big" class="abs"><div id="bigN">Your call</div><div id="bigS">duo, or while you sleep</div></div>
        <div id="terms" class="abs">Verified booster<i>&middot;</i>your account<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("killed") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.4, ease: "power2.in",
          immediateRender: false }, W("change") - 0.4);
        F.flash("#flash", W("change") - 0.14, { peak: 0.8, d: 0.3 });
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.93 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("call") - 0.2);
        F.up("#terms", W("watch") - 0.14, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_K1 = at("killed"), T_K2 = at("twice"), T_CUT = at("change"), T_CALL = at("call");"""

UPDATE = r"""  /* The two bad slabs break apart on their own word; the rest hold the wall. */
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
  embers.material.opacity = 0.42 + 0.3 * seg(t, T_CUT, 1);"""

CAMERA = r"""
    /* A slow track across the wall, pushing in through the cut. */
    const push = ease(seg(t, 0, 10)) * 2.2 + ease(seg(t, at("change"), 2.2)) * 2.4;
    camera.position.set(lerp(5.5, -2.0, ease(seg(t, 0, 24))), 1.0 + Math.sin(t * 0.17) * 0.9, 21 - push);
    camera.lookAt(0, 0.1, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
