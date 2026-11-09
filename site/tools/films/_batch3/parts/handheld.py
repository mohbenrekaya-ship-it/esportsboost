# -*- coding: utf-8 -*-
"""32 · "This is their screen" — 3D.

THE SCENE: a single phone slab turning in space, its screen the brightest thing in the frame. The camera orbits it the whole film — this one is a product shot.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a single phone slab turning in space, its screen the brightest thing in the frame. The camera orbits it the whole film — this one is a product shot."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Your booster is playing your account right now.<small>and this is their screen, live</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Every game. Every rank up.</div><div id="bigS">pause it whenever you want</div></div>
        <div id="terms" class="abs">Your name never shows<i>&middot;</i>or duo beside them</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("booster") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("every") - 0.4);
        F.flash("#flash", W("screen") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("every") - 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("every") - 0.05);
        F.up("#terms", W("name") - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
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
const T_B = at("booster"), T_SC = at("screen"), T_EV = at("every"), T_PA = at("want");"""

UPDATE = r"""  const on = seg(t, T_B - 0.3, 0.8);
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
  gScr.material.opacity = 0.42 * on * (1 - 0.5 * seg(t, T_PA, 0.5));"""

CAMERA = r"""
    /* A continuous orbit — the product shot. It never cuts, it only circles. */
    const orb = -0.6 + t * 0.2;
    /* ⚠ Far enough back that the slab reads as an OBJECT in space. At 20 the
       phone filled the frame as a flat lit field — visible width is only about
       0.47 x distance at this fov, and the slab is 5.2 wide. */
    const r = 27 - ease(seg(t, 0, 12)) * 3.0 - ease(seg(t, at("every"), 2.4)) * 2.0;
    camera.position.set(Math.sin(orb) * r * 0.5, 0.6 + Math.sin(t * 0.24) * 1.2, Math.cos(orb) * r * 0.85);
    camera.lookAt(0, 0, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
