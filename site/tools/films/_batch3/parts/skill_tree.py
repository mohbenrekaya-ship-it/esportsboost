# -*- coding: utf-8 -*-
"""27 · "The last node" — 3D.

THE SCENE: a constellation of nodes in space, wired together. Four light along their branches into a fifth that stays dark — and after the cut that one ignites.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: a constellation of nodes in space, wired together. Four light along their branches into a fifth that stays dark — and after the cut that one ignites."""
SUB = "PICK YOUR RANK"
NOTE = "Pick your rank, we climb it"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">You have maxed everything.<small>and the one node that will not unlock</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">Unlocked for you</div><div id="bigS">a Master takes it, or duos beside you</div></div>
        <div id="terms" class="abs">About a day<i>&middot;</i>your account<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("maxed") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("one", 17.5) - 0.4);
        F.flash("#flash", W("one", 17.5) - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("unlocked") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("unlocked") - 0.1);
        F.up("#terms", W("live") - 0.3, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
const NODE = [[-6.2, -3.4], [-2.1, -4.4], [2.1, -4.4], [6.2, -3.4]];
const leaves = [], wires = [];
NODE.forEach((q, i) => {
  const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.92, 0),
    mat(0x2a3a4a, { emissive: 0x16303f, emissiveIntensity: 0.5 }));
  m.position.set(q[0], q[1], 0);
  scene.add(m); leaves.push(m);
  /* the branch, drawn as a thin box stretched between the node and the top */
  const dx = -q[0], dy = 4.2 - q[1], len = Math.hypot(dx, dy);
  const w = new THREE.Mesh(new THREE.BoxGeometry(0.1, len, 0.1),
    mat(0x2a3a4a, { emissive: 0x16303f, emissiveIntensity: 0.6 }));
  w.position.set(q[0] + dx / 2, q[1] + dy / 2, 0);
  w.rotation.z = Math.atan2(dx, dy) * -1;
  w.scale.y = 0;
  scene.add(w); wires.push(w);
});
const top = new THREE.Mesh(new THREE.IcosahedronGeometry(1.9, 0),
  mat(0x3a3a46, { emissive: 0x1a1a22, emissiveIntensity: 0.4 }));
top.position.set(0, 4.2, 0);
scene.add(top);
const gTop = glow(ACC, 14);
const T_LEAF = [at("mechanics"), at("macro"), at("reviewing"), at("patch")];
const T_UN = at("unlocked"), T_LOCK = at("unlock");"""

UPDATE = r"""  leaves.forEach((m, i) => {
    const p = back(cl(seg(t, T_LEAF[i] - 0.2, 0.5)));
    m.scale.setScalar(Math.max(0.02, p));
    m.rotation.set(t * 0.4 + i, t * 0.3, 0);
    m.material.emissiveIntensity = 0.4 + 0.8 * seg(t, T_LEAF[i], 0.6);
    wires[i].scale.y = ease(seg(t, T_LEAF[i] + 0.1, 0.6));
    wires[i].material.emissiveIntensity = 0.3 + 0.9 * seg(t, T_LEAF[i] + 0.1, 0.8);
  });
  const un = seg(t, T_UN, 0.7);
  top.rotation.set(0.3 + t * 0.26, t * (0.3 + 1.5 * un), 0);
  top.scale.setScalar(1 + 0.26 * ease(un));
  top.material.color.setHex(un > 0.1 ? 0xff8a4a : 0x3a3a46);
  top.material.emissive.setHex(un > 0.1 ? 0xff5a20 : 0x1a1a22);
  top.material.emissiveIntensity = 0.4 + 2.0 * un;
  /* it refuses before it opens */
  const sh = seg(t, T_LOCK, 0.6) * (1 - seg(t, T_UN, 0.3));
  top.position.set(Math.sin(t * 44) * 0.09 * sh, 4.2 + Math.cos(t * 38) * 0.07 * sh, 0);
  gTop.position.copy(top.position); gTop.quaternion.copy(camera.quaternion);
  gTop.material.opacity = 0.9 * un;"""

CAMERA = r"""
    /* A rise from the leaves up to the node that will not open. */
    const rise = ease(seg(t, at("maxed") - 0.4, 9));
    camera.position.set(Math.sin(t * 0.18) * 3.2, lerp(-3.4, 4.0, rise) + Math.sin(t * 0.24) * 0.6,
                        20 - ease(seg(t, 0, 11)) * 2.4 - ease(seg(t, at("unlocked"), 2.2)) * 2.8);
    camera.lookAt(0, lerp(-3.0, 4.2, rise), 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
