# -*- coding: utf-8 -*-
"""24 · "Scrub it back" — 3D.

THE SCENE: a timeline ribbon stretched through space with two red markers on it. The camera scrubs back and forth along it and lands on the same marker every time.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a timeline ribbon stretched through space with two red markers on it. The camera scrubs back and forth along it and lands on the same marker every time."""
SUB = "PICK YOUR RANK"
NOTE = "Same account, your hands on the keyboard"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Minute four, he walks away.<small>minute twenty, surrender vote</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Stop being in it</div><div id="bigS">a verified booster plays the climb</div></div>
        <div id="terms" class="abs">Or duo beside them<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("minute") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("stop") - 0.4);
        F.flash("#flash", W("stop") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("stop") - 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("stop") - 0.05);
        F.up("#terms", W("verified") - 0.2, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
const ribbon = new THREE.Mesh(new THREE.BoxGeometry(76, 0.5, 2.4),
  mat(0x1a1a28, { emissive: 0x10101c, emissiveIntensity: 0.6 }));
scene.add(ribbon);
const ticks = [];
for (let i = 0; i < 40; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.14, 1.2, 2.6),
    mat(0x2a2a3a, { emissive: 0x18182a, emissiveIntensity: 0.6 }));
  m.position.set(-36 + i * 1.86, 0, 0);
  scene.add(m); ticks.push(m);
}
const mark = (x) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.7, 3.0, 3.0),
    mat(0x7a2020, { emissive: 0xaa2020, emissiveIntensity: 1.4 }));
  m.position.set(x, 0, 0);
  scene.add(m); return m;
};
const m4 = mark(-21), m20 = mark(20);
const gM = glow(0xff5a3a, 12);
const T_M4 = at("four"), T_M20 = at("twenty"), T_STOP2 = at("stop");"""

UPDATE = r"""  ticks.forEach((m, i) => { m.material.emissiveIntensity = 0.4 + 0.3 * Math.sin(t * 2 + i * 0.5); });
  m4.scale.setScalar(Math.max(0.02, back(cl(seg(t, T_M4 - 0.2, 0.5)))));
  m20.scale.setScalar(Math.max(0.02, back(cl(seg(t, T_M20 - 0.2, 0.5)))));
  const cool = seg(t, T_STOP2, 0.8);
  [m4, m20].forEach((m) => {
    m.material.emissiveIntensity = 1.4 * (1 - cool) + 0.2;
    m.scale.y = Math.max(0.02, m.scale.x * (1 - 0.6 * cool));
  });
  ribbon.material.emissive.setHex(cool > 0.5 ? 0x2a1a10 : 0x10101c);
  gM.position.set(window.__sx || 0, 0, 2); gM.quaternion.copy(camera.quaternion);
  gM.material.opacity = 0.45 * (1 - cool);"""

CAMERA = r"""
    /* The camera IS the playhead: it scrubs the ribbon and keeps landing on the
       same marker, which is the line this film is built on. */
    const SCRUB = [[0, -30], [at("minute"), -21], [at("twenty"), 20], [at("watch"), -28],
                   [at("watch") + 0.5, 22], [at("hundred"), -24], [at("ends"), 20],
                   [at("stop"), 0]];
    let sx = -30;
    for (let i = 0; i < SCRUB.length; i++) {
      if (t >= SCRUB[i][0]) {
        const nx = SCRUB[i + 1];
        sx = nx ? lerp(SCRUB[i][1], nx[1], ease(seg(t, SCRUB[i][0], Math.max(0.25, Math.min(1.1, nx[0] - SCRUB[i][0]))))) : SCRUB[i][1];
      }
    }
    window.__sx = sx;
    camera.position.set(sx, 2.6 + Math.sin(t * 0.3) * 0.7, 15 - ease(seg(t, at("stop"), 2.2)) * 3.4);
    camera.lookAt(sx, 0, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
