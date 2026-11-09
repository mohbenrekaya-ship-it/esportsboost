# -*- coding: utf-8 -*-
"""33 · "Three taps" — 3D.

THE SCENE: three panels stacking in space, one per tap, each landing with a ring out of the point it was touched. The third becomes the live screen.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: three panels stacking in space, one per tap, each landing with a ring out of the point it was touched. The third becomes the live screen."""
SUB = "PICK YOUR RANK"
NOTE = "Pick your rank, we climb it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Where you are. Where you want to be.<small>then pay</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Three taps</div><div id="bigS">and you watch the climb live</div></div>
        <div id="terms" class="abs">Your region<i>&middot;</i>your hours<i>&middot;</i>your name hidden</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("one") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("watch") - 0.4);
        F.flash("#flash", W("pay") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("takes") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("takes") - 0.1);
        F.up("#terms", W("account") - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const gP = glow(ACC, 13);"""

UPDATE = r"""  panels.forEach((m, i) => {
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
  gP.material.opacity = 0.6 * seg(t, PT[2], 0.8);"""

CAMERA = r"""
    /* Each tap pushes the camera a step closer — three moves, one per tap. */
    let step = 0;
    [at("now"), at("be"), at("pay")].forEach((x) => { step += ease(seg(t, x, 0.8)); });
    camera.position.set(Math.sin(t * 0.16) * 1.8, 1.4 - step * 0.5 + Math.sin(t * 0.22) * 0.4,
                        21 - step * 2.2 - ease(seg(t, 0, 10)) * 1.6);
    camera.lookAt(0, lerp(0.6, -1.4, cl(step / 3)), 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
