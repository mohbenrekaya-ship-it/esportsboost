# -*- coding: utf-8 -*-
"""26 · "What you unlocked" — 3D.

THE SCENE: a vault — a ring of segments around a locked core. Segments light for what the season cost, the core stays shut, and after the cut the ring throws open.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a vault — a ring of segments around a locked core. Segments light for what the season cost, the core stays shut, and after the cut the ring throws open."""
SUB = "PICK YOUR RANK"
NOTE = "Pause it whenever you like"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Four hundred games. Three hundred hours.<small>and nothing at all for the hours</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">The thing you buy</div><div id="bigS">a verified booster, about a day</div></div>
        <div id="terms" class="abs">Your account<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("four") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("rank") - 0.4);
        F.flash("#flash", W("rank") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("buy") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("buy") - 0.1);
        F.up("#terms", W("watch") - 0.16, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_S = [at("four"), at("three"), at("zero")], T_OPEN = at("buy");"""

UPDATE = r"""  const op = ease(seg(t, T_OPEN, 1.0));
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
  gCore.material.opacity = 0.9 * op;"""

CAMERA = r"""
    const push2 = ease(seg(t, at("buy"), 2.2));
    camera.position.set(Math.sin(t * 0.17) * 2.6, Math.sin(t * 0.21) * 1.4,
                        20 - ease(seg(t, 0, 11)) * 2.6 - push2 * 3.4);
    camera.lookAt(0, 0, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
