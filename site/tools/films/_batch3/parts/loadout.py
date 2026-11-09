# -*- coding: utf-8 -*-
"""20 · "Your build this season" — 3D.

THE SCENE: six slots floating in a grid. Three fill with what the season cost and three stay hollow; after the cut the hollow ones fill and the grid turns to face camera.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: six slots floating in a grid. Three fill with what the season cost and three stay hollow; after the cut the hollow ones fill and the grid turns to face camera."""
SUB = "PICK YOUR RANK"
NOTE = "Your name never shows"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Three hundred hours. Four hundred games.<small>zero divisions, and three empty slots</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Built a different way</div><div id="bigS">one verified booster, about a day</div></div>
        <div id="terms" class="abs">Your account<i>&middot;</i>your region<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("three") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("built") - 0.4);
        F.flash("#flash", W("built") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("built") + 0.05 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("built") + 0.05);
        F.up("#terms", W("watch") - 0.16, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
const slots = [];
for (let i = 0; i < 6; i++) {
  const g = new THREE.Group();
  g.position.set(((i % 3) - 1) * 4.3, 2.0 - Math.floor(i / 3) * 4.3, 0);
  const sh = new THREE.Mesh(new THREE.BoxGeometry(3.4, 3.4, 0.5),
    new THREE.MeshStandardMaterial({ color: 0x1a1a28, roughness: 0.6, metalness: 0.2,
                                     wireframe: true, transparent: true, opacity: 0.6 }));
  const core = new THREE.Mesh(new THREE.BoxGeometry(2.5, 2.5, 0.9),
    mat(i < 3 ? 0xff7a3a : 0x3fa06c, { emissive: i < 3 ? ACC : 0x2a7a50, emissiveIntensity: 1.0 }));
  core.visible = false;
  g.add(sh, core);
  g.userData = { core: core, i: i };
  scene.add(g); slots.push(g);
}
const gGrid = glow(ACC, 16);
const T_F = at("three"), T_B = at("built");"""

UPDATE = r"""  slots.forEach((g, i) => {
    const bad = i < 3;
    const p = bad ? back(cl(seg(t, T_F - 0.2 + i * 0.3, 0.5))) : back(cl(seg(t, T_B + 0.1 + (i - 3) * 0.16, 0.5)));
    g.userData.core.visible = p > 0.01;
    g.userData.core.scale.setScalar(Math.max(0.02, p));
    g.userData.core.material.emissiveIntensity = 0.8 + 0.4 * Math.sin(t * 2 + i);
    if (bad && t > T_B) {   /* the old build empties out as the new one lands */
      const o = 1 - ease(seg(t, T_B, 0.4));
      g.userData.core.scale.setScalar(Math.max(0.02, o));
      g.userData.core.visible = o > 0.02;
    }
    g.rotation.y = Math.sin(t * 0.3 + i) * 0.12 + ease(seg(t, T_B, 1.4)) * 0.0;
    g.position.z = Math.sin(t * 0.4 + i * 1.2) * 0.3;
  });
  gGrid.position.set(0, 0, 2.5); gGrid.quaternion.copy(camera.quaternion);
  gGrid.material.opacity = 0.26 + 0.5 * seg(t, T_B, 1.2);"""

CAMERA = r"""
    /* An angled grid that squares up to camera after the cut. */
    const sq = ease(seg(t, at("built"), 1.8));
    camera.position.set(lerp(7.5, 0, sq), lerp(4.0, 0.2, sq) + Math.sin(t * 0.2) * 0.5,
                        19.5 - ease(seg(t, 0, 11)) * 2.4);
    camera.lookAt(0, 0, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
