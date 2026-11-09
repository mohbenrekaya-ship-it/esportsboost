# -*- coding: utf-8 -*-
"""28 · "Mute all" — 3D.

THE SCENE: a swarm of message slabs streaming past the camera, thickening until the frame is full of them — then one sweep clears the lot and the space is empty.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a swarm of message slabs streaming past the camera, thickening until the frame is full of them — then one sweep clears the lot and the space is empty."""
SUB = "PICK YOUR RANK"
NOTE = "Without reading a word of it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Minute two, blaming. Minute four, afk.<small>minute twenty, surrender</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Mute the whole thing</div><div id="bigS">a booster climbs it while you sleep</div></div>
        <div id="terms" class="abs">Your account<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("minute") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("mute") - 0.4);
        F.flash("#flash", W("mute") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("mute") - 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("mute") - 0.05);
        F.up("#terms", W("watch") - 0.16, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
const msgs = [];
for (let i = 0; i < 90; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(3.6 + hash(i, 1) * 2.6, 0.62, 0.3),
    mat(0x3a1a1a, { emissive: 0x5a1414, emissiveIntensity: 0.9 }));
  m.userData = { x: (hash(i, 2) - 0.5) * 16, y: (hash(i, 3) - 0.5) * 20,
                 z0: -60 - hash(i, 4) * 60, sp: 5 + hash(i, 5) * 7, i: i };
  m.visible = false;
  scene.add(m); msgs.push(m);
}
const gMute = glow(ACC, 22);
const T_START = at("minute"), T_MUTE = at("mute");"""

UPDATE = r"""  const flow = seg(t, T_START - 0.3, 10);
  const wipe = ease(seg(t, T_MUTE, 0.55));
  msgs.forEach((m, i) => {
    const on = i / msgs.length < flow;
    const z = m.userData.z0 + ((t - T_START) * m.userData.sp) % 90;
    m.visible = on && wipe < 0.98 && z < 14;
    m.position.set(m.userData.x + wipe * (m.userData.x > 0 ? 34 : -34), m.userData.y, z);
    m.rotation.z = Math.sin(t * 0.6 + i) * 0.1 + wipe * 0.6;
    m.scale.setScalar(Math.max(0.02, 1 - wipe));
    m.material.emissiveIntensity = 0.7 + 0.4 * Math.sin(t * 3 + i);
  });
  gMute.position.set(0, 0, 4); gMute.quaternion.copy(camera.quaternion);
  gMute.material.opacity = 0.85 * seg(t, T_MUTE, 0.25) * (1 - seg(t, T_MUTE + 0.5, 1.2));
  embers.material.opacity = 0.3 + 0.45 * wipe;"""

CAMERA = r"""
    /* Head-on into the stream, then it clears and the camera breathes out. */
    camera.position.set(Math.sin(t * 0.14) * 1.6, Math.sin(t * 0.19) * 1.0,
                        16 + ease(seg(t, at("mute"), 2.0)) * 5.0);
    camera.lookAt(0, 0, -10);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
