# -*- coding: utf-8 -*-
"""19 · "Look where your team is" — 3D.

THE SCENE: a terrain seen from above — a lit grid with markers on it. Three allies pile into one corner, an objective pulses unanswered, and the camera tilts down onto the gap.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a terrain seen from above — a lit grid with markers on it. Three allies pile into one corner, an objective pulses unanswered, and the camera tilts down onto the gap."""
SUB = "PICK YOUR RANK"
NOTE = "Stop carrying people who never carry you"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Three of them in one lane.<small>nobody on the objective, nobody answering</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Stop depending on them</div><div id="bigS">a Master duos, or climbs it while you sleep</div></div>
        <div id="terms" class="abs">Your account<i>&middot;</i>your region<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("three") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("stop") - 0.4);
        F.flash("#flash", W("stop") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("stop") - 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("stop") - 0.05);
        F.up("#terms", W("climb", 21.0) - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_3 = at("three"), T_OBJ = at("objective"), T_ANS = at("answering"), T_STOP = at("stop");"""

UPDATE = r"""  allies.forEach((m, i) => {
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
  gYou.material.opacity = 0.4 + 0.5 * good;"""

CAMERA = r"""
    /* A tilt from a low angle down onto the map — the gap is only visible from above. */
    const tilt = ease(seg(t, at("three") - 0.6, 5.0));
    const pull = ease(seg(t, at("stop"), 2.2));
    camera.position.set(Math.sin(t * 0.14) * 4.0, lerp(1.6, 17.5, tilt) + pull * 3,
                        lerp(19, 7.5, tilt) + pull * 4);
    camera.lookAt(0, -2.2, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
