# -*- coding: utf-8 -*-
"""29 · "The bill for last season" — 3D.

THE SCENE: a long ribbon of ticks unrolling down through the frame, a ledger as a falling tape. It runs out to nothing, then one short lit span replaces the whole roll.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a long ribbon of ticks unrolling down through the frame, a ledger as a falling tape. It runs out to nothing, then one short lit span replaces the whole roll."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Three hundred hours. Four hundred games.<small>total: nothing</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">You pay once</div><div id="bigS">and the rank arrives</div></div>
        <div id="terms" class="abs">Your name never shows<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("three") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("pay") - 0.4);
        F.flash("#flash", W("pay") - 0.2, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("pay") - 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("pay") - 0.05);
        F.up("#terms", W("money") - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_R = at("three"), T_P = at("pay");"""

UPDATE = r"""  const roll = seg(t, T_R - 0.3, 7.5);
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
  gSpan.material.opacity = 0.75 * sp;"""

CAMERA = r"""
    /* Static and square-on while the tape falls past — the only locked-off shot
       in the batch, which is what makes the length of the roll read. */
    camera.position.set(0, 0.4 + Math.sin(t * 0.18) * 0.4,
                        17.5 - ease(seg(t, at("pay"), 2.2)) * 3.0);
    camera.lookAt(0, 0, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
