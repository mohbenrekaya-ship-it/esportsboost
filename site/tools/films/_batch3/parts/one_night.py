# -*- coding: utf-8 -*-
"""31 · "One night" — 3D.

THE SCENE: a ring standing in space with a light travelling it — one night as a full revolution. It goes round once the hard way, then once with somebody else driving it.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a ring standing in space with a light travelling it — one night as a full revolution. It goes round once the hard way, then once with somebody else driving it."""
SUB = "PICK YOUR RANK"
NOTE = "A VPN in your own region"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Eleven. Midnight. One.<small>four games, three of them lost</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Morning, and the rank moved</div><div id="bigS">a verified booster, on your account</div></div>
        <div id="terms" class="abs">Open your phone at any point<i>&middot;</i>it is live</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("eleven") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("now") - 0.4);
        F.flash("#flash", W("now") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("morning") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("morning") - 0.1);
        F.up("#terms", W("verified") - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_11 = at("eleven"), T_NOW = at("now"), T_MORN = at("morning");"""

UPDATE = r"""  /* One revolution is one night. The first is slow and dim, the second is ours. */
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
  gHead.material.opacity = 0.5 + 0.4 * n2;"""

CAMERA = r"""
    /* The ring tips from edge-on to face-on as the second night runs. */
    const face = ease(seg(t, at("now"), 3.0));
    camera.position.set(Math.sin(t * 0.12) * 2.2, lerp(-6.5, 0.4, face),
                        lerp(13, 19, face) - ease(seg(t, at("morning"), 2.0)) * 2.4);
    camera.lookAt(0, 0, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
