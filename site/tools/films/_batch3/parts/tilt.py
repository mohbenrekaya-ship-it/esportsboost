# -*- coding: utf-8 -*-
"""22 · "Tilt" — 3D.

THE SCENE: a column overheating. Rings stack up it and glow hotter with every line of abuse until the whole shot is red, then the heat drains and it cools to ember.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a column overheating. Rings stack up it and glow hotter with every line of abuse until the whole shot is red, then the heat drains and it cools to ember."""
SUB = "PICK YOUR RANK"
NOTE = "Your account either way"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Somebody flames the jungler and stops playing.<small>you never had a say</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">The rank without the evenings</div><div id="bigS">duo beside you, or while you sleep</div></div>
        <div id="terms" class="abs">Your own account<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("flames") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("rank") - 0.4);
        F.flash("#flash", W("rank") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("evenings") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("evenings") - 0.1);
        F.up("#terms", W("watch") - 0.16, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
const rings = [];
for (let i = 0; i < 16; i++) {
  const m = new THREE.Mesh(new THREE.TorusGeometry(2.3, 0.17, 8, 34),
    mat(0x2a2a3a, { emissive: 0x15151f, emissiveIntensity: 0.6 }));
  m.rotation.x = Math.PI / 2;
  m.position.y = -4 + i * 0.86;
  m.userData = { i: i };
  scene.add(m); rings.push(m);
}
const gHeat = glow(0xff3a1a, 20);
const T_HOT = [at("flames"), at("jungler"), at("stops"), at("tilted"), at("tilted", 13.0), at("never")];
const T_COOL = at("rank");"""

UPDATE = r"""  /* Heat is how many lines have landed; it climbs the column and then drains. */
  let heat = 0;
  T_HOT.forEach((h) => { heat += seg(t, h, 0.35) * (1 / T_HOT.length); });
  heat *= 1 - 0.78 * ease(seg(t, T_COOL, 1.4));
  rings.forEach((m, i) => {
    const lv = cl(heat * 16 - i);
    m.material.color.setHex(t > T_COOL ? 0x3a2a24 : 0x2a2a3a);
    m.material.emissive.setRGB(0.1 + lv * (t > T_COOL ? 0.95 : 1.0),
                               0.05 + lv * (t > T_COOL ? 0.38 : 0.1),
                               0.08 + lv * 0.04);
    m.material.emissiveIntensity = 0.5 + lv * 2.4;
    m.scale.setScalar(1 + lv * 0.08 + Math.sin(t * 7 + i) * 0.014 * lv);
    m.rotation.z = i * 0.1 + t * 0.12 * (1 + lv);
  });
  gHeat.position.set(0, -4 + heat * 14, 0); gHeat.quaternion.copy(camera.quaternion);
  gHeat.material.opacity = 0.5 * heat;
  embers.material.opacity = 0.35 + 0.5 * heat;"""

CAMERA = r"""
    /* The shake IS the camera here: it gets worse with the heat, then stops dead. */
    let hv = 0;
    [at("flames"), at("jungler"), at("stops"), at("tilted"), at("tilted", 13.0), at("never")]
      .forEach((h) => { hv += seg(t, h, 0.35) / 6; });
    hv *= 1 - ease(seg(t, at("rank"), 0.5));
    camera.position.set(Math.sin(t * 0.2) * 2.4 + Math.sin(t * 47) * 0.16 * hv,
                        2.0 + Math.sin(t * 0.3) * 1.2 + Math.cos(t * 41) * 0.14 * hv,
                        18.5 - ease(seg(t, 0, 11)) * 2.2);
    camera.lookAt(0, 1.4 + hv * 3.2, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
