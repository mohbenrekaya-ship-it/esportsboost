# -*- coding: utf-8 -*-
"""21 · "The number that will not move" — 3D.

THE SCENE: a rank crystal sealed inside a block of stone. It shivers, refuses, and the camera circles it; after the cut the block shatters and the crystal turns free.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a rank crystal sealed inside a block of stone. It shivers, refuses, and the camera circles it; after the cut the block shatters and the crystal turns free."""
SUB = "PICK YOUR RANK"
NOTE = "Money back until a booster takes it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">This number has not moved since March.<small>four strangers decide it, every game</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">The number moves</div><div id="bigS">a Master player, on your account</div></div>
        <div id="terms" class="abs">A VPN in your region<i>&middot;</i>your normal hours<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("number") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("number", 15.5) - 0.4);
        F.flash("#flash", W("number", 15.5) - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("moves") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("moves") - 0.1);
        F.up("#terms", W("watch") - 0.16, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
/* A crystal sealed in stone. The block is what the film is about. */
const gem = new THREE.Mesh(new THREE.IcosahedronGeometry(1.25, 0),
  mat(0xd6ecff, { emissive: 0x5aa0ff, emissiveIntensity: 0.5 }));
scene.add(gem);
const block = new THREE.Mesh(new THREE.BoxGeometry(3.5, 3.5, 3.5),
  new THREE.MeshStandardMaterial({ color: 0x2a2a3a, roughness: 0.85, metalness: 0.15,
                                   transparent: true, opacity: 0.92, flatShading: true }));
scene.add(block);
const chunks = [];
for (let i = 0; i < 26; i++) {
  const c = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.8, 0.8),
    new THREE.MeshStandardMaterial({ color: 0x33334a, roughness: 0.85, metalness: 0.15, flatShading: true }));
  c.userData = { a: hash(i, 3) * Math.PI * 2, e: (hash(i, 6) - 0.5) * 2, sp: 0.6 + hash(i, 9) };
  c.visible = false;
  scene.add(c); chunks.push(c);
}
const gGem = glow(0x9fd0ff, 11);
const T_BRK = at("number", 15.5), T_MOV = at("moves");"""

UPDATE = r"""  const brk = seg(t, T_BRK, 0.5);
  block.visible = brk < 0.99;
  block.material.opacity = 0.92 * (1 - brk);
  /* it refuses before it breaks: a shiver that gets worse */
  const shiv = seg(t, at("march"), 8) * (1 - brk);
  block.position.set(Math.sin(t * 46) * 0.05 * shiv, Math.cos(t * 39) * 0.04 * shiv, 0);
  block.rotation.set(0.3 + t * 0.12, t * 0.16, 0);
  gem.rotation.set(0.4 + t * 0.3, t * (0.4 + 1.4 * seg(t, T_MOV, 1.2)), 0.2);
  gem.scale.setScalar(1 + 0.22 * ease(seg(t, T_MOV, 1.0)));
  gem.material.emissiveIntensity = 0.3 + 0.9 * seg(t, T_MOV, 1.2) + 0.15 * Math.sin(t * 2.4);
  gem.position.y = ease(seg(t, T_MOV, 1.4)) * 1.1;
  chunks.forEach((c, i) => {
    c.visible = brk > 0.002;
    const d = brk * c.userData.sp * 11;
    c.position.set(Math.cos(c.userData.a) * d, c.userData.e * d * 0.5 - brk * brk * 4,
                   Math.sin(c.userData.a) * d);
    c.rotation.set(brk * 5 * c.userData.sp, brk * 4, brk * 3);
    c.scale.setScalar(Math.max(0.01, 1 - brk * 0.9));
  });
  gGem.position.copy(gem.position); gGem.quaternion.copy(camera.quaternion);
  gGem.material.opacity = 0.25 + 0.7 * seg(t, T_MOV, 1.0);"""

CAMERA = r"""
    /* A full circle around the block: the only film in the batch shot as an orbit. */
    const orb = 0.6 + t * 0.21;
    const r = 15.5 - ease(seg(t, 0, 10)) * 1.8 - ease(seg(t, at("moves"), 2.4)) * 2.6;
    camera.position.set(Math.sin(orb) * r * 0.5, 1.4 + Math.sin(t * 0.26) * 1.3, Math.cos(orb) * r);
    camera.lookAt(0, 0.3, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
