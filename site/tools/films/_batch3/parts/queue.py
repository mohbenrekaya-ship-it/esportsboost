# -*- coding: utf-8 -*-
"""23 · "Searching, found, dodged" — 3D.

THE SCENE: a ring of ten empty seats around a lit floor. Two fill and snap away — found, dodged — and after the cut one fills and stays while the camera settles on it.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a ring of ten empty seats around a lit floor. Two fill and snap away — found, dodged — and after the cut one fills and stays while the camera settles on it."""
SUB = "PICK YOUR RANK"
NOTE = "Pick your rank, we climb it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Searching. Found. Dodged.<small>six minutes, and no game</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Somebody else sits in it</div><div id="bigS">a Master player, in your region</div></div>
        <div id="terms" class="abs">Your account<i>&middot;</i>your normal hours</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("searching") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("somebody") - 0.4);
        F.flash("#flash", W("somebody") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("queue") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("queue") - 0.1);
        F.up("#terms", W("notification") - 0.1, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
      T_SOME = at("somebody"), T_Q = at("queue");"""

UPDATE = r"""  seats.forEach((m, i) => {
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
  gSeat.material.opacity = 0.75 * hold;"""

CAMERA = r"""
    /* Spinning while it searches, settling once a seat is taken. */
    const spin = t * (0.42 - 0.3 * ease(seg(t, at("somebody"), 2.6)));
    const r = 17 - ease(seg(t, 0, 10)) * 2.0 - ease(seg(t, at("somebody"), 2.6)) * 3.4;
    camera.position.set(Math.sin(spin) * r * 0.55, 5.4 - ease(seg(t, at("somebody"), 2.6)) * 2.6,
                        Math.cos(spin) * r * 0.85);
    camera.lookAt(0, -1.6, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
