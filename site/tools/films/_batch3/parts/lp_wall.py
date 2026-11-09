# -*- coding: utf-8 -*-
"""17 · "Eighty LP" — 3D.

THE SCENE: one colossal column, the LP bar built as a tower. It fills and drains with every win and loss, the camera rising along it, and at the promotion it overflows.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: one colossal column, the LP bar built as a tower. It fills and drains with every win and loss, the camera rising along it, and at the promotion it overflows."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Win two, lose two, win one, lose three.<small>all season, every season</small></div>
        <div id="big" class="abs"><div id="bigN">Promoted</div><div id="bigS">and it stops there</div></div>
        <div id="terms" class="abs">A Master plays it until it promotes<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("win") - 0.2, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.4, ease: "power2.in",
          immediateRender: false }, W("only") - 0.4);
        F.flash("#flash", W("only") - 0.14, { peak: 0.82, d: 0.3 });
        F.flash("#flash", W("promotes") - 0.1, { peak: 0.9, d: 0.34 });
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "back.out(1.6)",
            immediateRender: false }, W("promotes") + 0.1);
        F.up("#terms", W("live") - 0.3, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
/* The bar as a tower: an open shell with a fill that rises inside it. */
const tube = new THREE.Mesh(new THREE.BoxGeometry(3.4, 20, 3.4),
  new THREE.MeshStandardMaterial({ color: 0x14141f, roughness: 0.6, metalness: 0.2,
                                   wireframe: true, transparent: true, opacity: 0.45 }));
tube.position.y = 4;
scene.add(tube);
const fill = new THREE.Mesh(new THREE.BoxGeometry(2.9, 20, 2.9),
  mat(0xff5a2a, { emissive: ACC, emissiveIntensity: 0.8 }));
fill.position.y = -6;
scene.add(fill);
const cap = new THREE.Mesh(new THREE.BoxGeometry(3.9, 0.34, 3.9), mat(0xffb046, { emissive: 0xffb046, emissiveIntensity: 1.4 }));
scene.add(cap);
const gFill = glow(ACC, 16), gTop = glow(0xffd2a0, 11);
/* the overflow burst at the promotion */
const burst = [];
for (let i = 0; i < 26; i++) {
  const b = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.34, 0.34), mat(0xffc266, { emissive: 0xffa040, emissiveIntensity: 1.6 }));
  b.userData = { a: hash(i, 2) * Math.PI * 2, r: 0.5 + hash(i, 5), sp: 0.7 + hash(i, 7) };
  b.visible = false;
  scene.add(b);
  burst.push(b);
}
/* Every beat the voice names, as a level this tower stands at. */
const LV = [[at("eighty"), 0.80], [at("win"), 0.90], [at("two"), 0.98],
            [at("lose"), 0.74], [at("two", 8.9), 0.50], [at("win", 9.5), 0.64],
            [at("lose", 10.2), 0.44], [at("three"), 0.24], [at("three") + 0.22, 0.06],
            [at("fills"), 0.95], [at("empties"), 0.03], [at("only"), 0.10],
            [at("master"), 0.55], [at("promotes"), 1.14], [at("stops"), 1.14]];
const T_PROM = at("promotes"), T_ONLY = at("only"), T_LP = at("eighty");"""

UPDATE = r"""  /* The level is read off the beat table and eased between entries, so the tower
     is always exactly where the voice says it is. */
  let lv = LV[0][1];
  for (let i = 0; i < LV.length; i++) {
    if (t >= LV[i][0]) {
      const nx = LV[i + 1];
      lv = nx ? lerp(LV[i][1], nx[1], ease(seg(t, LV[i][0], Math.min(1.4, nx[0] - LV[i][0] || 0.3)))) : LV[i][1];
    }
  }
  const lit = t > T_LP - 0.45;        /* dark until the LP is named */
  fill.visible = cap.visible = lit;
  const h = Math.max(0.02, lv) * 19;
  fill.scale.y = h / 20;
  fill.position.y = -6 + h / 2;
  fill.material.color.setHex(t > T_ONLY ? 0xff7a3a : 0xff5a2a);
  fill.material.emissiveIntensity = 0.8 + 0.6 * seg(t, T_ONLY, 1);
  cap.position.y = -6 + h;
  cap.visible = lit && lv > 0.03;
  cap.material.emissiveIntensity = 1.2 + 0.9 * Math.sin(t * 5) * seg(t, T_PROM, 0.4);
  gFill.position.set(0, -6 + h * 0.6, 2.2); gFill.quaternion.copy(camera.quaternion);
  gFill.material.opacity = (lit ? 1 : 0) * (0.34 + 0.4 * seg(t, T_ONLY, 1.4));
  gTop.position.set(0, -6 + h, 2.2); gTop.quaternion.copy(camera.quaternion);
  gTop.material.opacity = (lit ? 0.7 : 0) * (lv > 0.03 ? 1 : 0);
  const bp = seg(t, T_PROM, 1.3);
  burst.forEach((b) => {
    b.visible = bp > 0.001;
    const d = bp * b.userData.sp * 9;
    b.position.set(Math.cos(b.userData.a) * d * b.userData.r, -6 + h + bp * 5 - bp * bp * 5,
                   Math.sin(b.userData.a) * d * b.userData.r);
    b.rotation.set(bp * 7, bp * 5, 0);
    b.scale.setScalar(Math.max(0.01, 1 - bp));
  });
  embers.material.opacity = 0.4 + 0.45 * seg(t, T_PROM, 0.6);"""

CAMERA = r"""
    /* The camera rides UP the tower with the level, which is the whole film. */
    let lvc = 0;
    for (let i = 0; i < LV.length; i++) if (t >= LV[i][0]) lvc = LV[i][1];
    const ride = lerp(1.2, 11.5, cl(lvc) * ease(seg(t, at("eighty") - 0.6, 1.2)));
    camera.position.set(Math.sin(t * 0.22) * 6.5, ride + Math.sin(t * 0.3) * 0.5,
                        17.5 - ease(seg(t, 0, 12)) * 2.2);
    camera.lookAt(0, ride - 2.4, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
