# -*- coding: utf-8 -*-
"""18 · "Two runs" — 3D.

THE SCENE: two tracks running away from camera — yours long and broken, ours one short lit span. The camera flies along them and the two lengths are the whole argument.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: two tracks running away from camera — yours long and broken, ours one short lit span. The camera flies along them and the two lengths are the whole argument."""
SUB = "PICK YOUR RANK"
NOTE = "Your evenings back, and the rank with them"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Three hundred hours. Four hundred games.<small>zero divisions</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">About a day</div><div id="bigS">same account, a verified booster</div></div>
        <div id="terms" class="abs">Duo beside them<i>&middot;</i>or sleep through it<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("three") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("ours") - 0.4);
        F.flash("#flash", W("ours") - 0.16, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("ours") - 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("ours") - 0.05);
        F.up("#terms", W("either") - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_H = at("three"), T_O = at("ours");"""

UPDATE = r"""  ties.forEach((m, i) => {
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
  gSpan.material.opacity = 0.8 * sp;"""

CAMERA = r"""
    /* A fly-along: the camera travels the long track, then swings to the short one. */
    const fly = ease(seg(t, at("three") - 0.5, 4.5));
    const sw = ease(seg(t, at("ours") - 0.3, 1.6));
    camera.position.set(lerp(-2.6, 2.6, sw), 2.4 + Math.sin(t * 0.2) * 0.5,
                        lerp(10, -34, fly) + sw * 34);
    camera.lookAt(lerp(-2.6, 2.6, sw), -1.4, camera.position.z - 12);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
