# -*- coding: utf-8 -*-
"""25 · "Two versions of tonight" — 3D.

THE SCENE: the frame split by a lit wall. Left of it a cluster of dim blocks sinks; right of it a column climbs through the night. The camera cranes over the divide.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: the frame split by a lit wall. Left of it a cluster of dim blocks sinks; right of it a column climbs through the night. The camera cranes over the divide."""
SUB = "PICK YOUR RANK"
NOTE = "A VPN in your own region"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Four games, three losses, bed at two.<small>on the other side, you are asleep</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">The rank you were grinding for</div><div id="bigS">a verified booster, on your account</div></div>
        <div id="terms" class="abs">Your region<i>&middot;</i>your hours<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("four") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("properly") - 0.4);
        F.flash("#flash", W("properly") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("properly") - 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("properly") - 0.05);
        F.up("#terms", W("verified") - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_L = at("four"), T_R = at("asleep"), T_OK = at("properly");"""

UPDATE = r"""  wall.material.emissiveIntensity = 1.0 + 0.4 * Math.sin(t * 1.4);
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
  gCol.material.opacity = 0.35 + 0.5 * rise;"""

CAMERA = r"""
    /* A crane that starts on the losing side and ends on the climbing one. */
    const over = ease(seg(t, at("right") - 0.4, 6.5));
    camera.position.set(lerp(-7.5, 7.5, over), lerp(1.2, 6.5, over) + Math.sin(t * 0.22) * 0.6,
                        20 - ease(seg(t, 0, 11)) * 2.2 - ease(seg(t, at("properly"), 2.2)) * 2.6);
    camera.lookAt(lerp(-4, 4, over), lerp(0, 2, over), 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
