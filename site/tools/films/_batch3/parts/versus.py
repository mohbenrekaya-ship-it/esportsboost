# -*- coding: utf-8 -*-
"""30 · "Same lobby, different player" — 3D.

THE SCENE: two crystals on plinths, facing off across a lit floor — yours dull, theirs bright. After the cut theirs crosses the floor and takes station beside yours.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: two crystals on plinths, facing off across a lit floor — yours dull, theirs bright. After the cut theirs crosses the floor and takes station beside yours."""
SUB = "PICK YOUR RANK"
NOTE = "Your hands, or theirs"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Same champion. Same patch. Same lobby.<small>the difference is years of games</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">On your side</div><div id="bigS">or duo, with your hands on the keyboard</div></div>
        <div id="terms" class="abs">Your account<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("same") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("put") - 0.4);
        F.flash("#flash", W("put") - 0.2, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("account") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("account") - 0.1);
        F.up("#terms", W("watch", 19.8) - 0.16, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
const plinth = (x) => {
  const m = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.0, 2.6),
    mat(0x1a1a28, { emissive: 0x0d0d18, emissiveIntensity: 0.5 }));
  m.position.set(x, -2.6, 0);
  scene.add(m); return m;
};
const pA = plinth(-4.6), pB = plinth(4.6);
const crys = (x, col, emi, ei) => {
  const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1.1, 0), mat(col, { emissive: emi, emissiveIntensity: ei }));
  m.position.set(x, -0.6, 0);
  scene.add(m); return m;
};
const you = crys(-4.6, 0x8a8a96, 0x2a2a34, 0.3);
const them = crys(4.6, 0xd6ecff, 0x5aa0ff, 0.9);
const gThem = glow(0x9fd0ff, 10);
const T_PUT = at("put"), T_ACC = at("account");"""

UPDATE = r"""  you.rotation.set(0.4 + t * 0.3, t * 0.4, 0.2);
  them.rotation.set(0.4 + t * 0.34, t * 0.6, 0.2);
  you.position.y = -0.6 + Math.sin(t * 1.2) * 0.1;
  /* theirs crosses the floor and takes station beside yours */
  const cross = ease(seg(t, T_PUT, 1.5));
  them.position.x = lerp(4.6, -2.4, cross);
  them.position.y = -0.6 + Math.sin(t * 1.4) * 0.1 + cross * (1 - cross) * 2.4;
  them.material.emissiveIntensity = 0.8 + 0.8 * seg(t, T_ACC, 1.2);
  pB.material.emissiveIntensity = 0.5 * (1 - cross);
  pB.scale.setScalar(1 - 0.4 * cross);
  gThem.position.copy(them.position); gThem.quaternion.copy(camera.quaternion);
  gThem.material.opacity = 0.5 + 0.4 * cross;"""

CAMERA = r"""
    /* A side-on two-shot that pushes in as they close the gap. */
    const close = ease(seg(t, at("put"), 2.0));
    camera.position.set(lerp(0, -1.8, close), 1.2 + Math.sin(t * 0.22) * 0.7,
                        lerp(20, 13.5, close) - ease(seg(t, 0, 10)) * 1.6);
    camera.lookAt(lerp(0, -3.4, close), -0.6, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
