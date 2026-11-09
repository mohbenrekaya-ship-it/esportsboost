# -*- coding: utf-8 -*-
"""15 · "Nine other people" — 3D.

THE SCENE: ten pylons standing in a ring, each filling with light as a lobby loads. One goes dark and stays dark; after the cut yours fills alone and the ring dims.

⚠ The look is the brand's and is shared with every film in the batch (see
stage3d.py): the same ember key, the same diamond rim, the same embers and the
same type layer. What is this film's own is the SCENE, the CAMERA and the
MOTION. "Style" here means the medium and the move, never the palette."""
import stage3d as S

PLACE = """THE SCENE: ten pylons standing in a ring, each filling with light as a lobby loads. One goes dark and stays dark; after the cut yours fills alone and the ring dims."""
SUB = "PICK YOUR RANK"
NOTE = "Your account, your region, your hours"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = S.HEAD
STYLE = S.STYLE
OVERLAYS = S.OVERLAYS
TAIL = S.TAIL

BODY = """        <div id="cap" class="abs">Nine other people.<small>and one of them is already typing</small></div>
        <div id="big" class="abs"><div id="bigN" class="fit">It loads without you</div><div id="bigS">a Master player, on your account</div></div>
        <div id="terms" class="abs">A VPN in your region<i>&middot;</i>your normal hours<i>&middot;</i>live on your phone</div>"""

SCORE = S.DRIVER + """        F.up("#cap", W("nine") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("next") - 0.4);
        F.flash("#flash", W("next") - 0.14, { peak: 0.82, d: 0.3 });
        tl.to("#big", { visibility: "visible", duration: 0.01, immediateRender: false },
          W("loads") - 0.1 - 0.2);
        tl.fromTo("#big", { opacity: 0, y: 52, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out",
            immediateRender: false }, W("loads") - 0.1);
        F.up("#terms", W("watch") - 0.14, { d: 0.46, y: 24 });
        tl.to(["#big", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, Ls[7] - 0.6);"""

# ⚠ The stage fades at the close but the CANVAS does not — it is outside #stage,
# so the shot keeps running behind the lockup. That is what makes the close read
# as part of the film rather than as a card dropped on the end.
CLOSE_SCORE = '        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);\n        tl.to("#gl", { opacity: 0.2, duration: 0.7, ease: "power2.inOut", immediateRender: false }, tEnd - 0.3);\n        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);\n        F.rise("#endSub", tEnd + 0.18, 0.44);\n        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);\n        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },\n          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);\n        F.shine("#ctaShine", tCta + 0.55);\n        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);\n        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,\n          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'

OBJECTS = r"""
/* Ten pylons in a ring — a lobby, as architecture. */
const pyl = [], pfill = [];
for (let i = 0; i < 10; i++) {
  const a = (i / 10) * Math.PI * 2;
  const g = new THREE.Group();
  g.position.set(Math.cos(a) * 7.4, -2.2, Math.sin(a) * 7.4);
  g.rotation.y = -a;
  const sh = new THREE.Mesh(new THREE.BoxGeometry(1.5, 5.4, 1.5),
    new THREE.MeshStandardMaterial({ color: 0x14141f, roughness: 0.6, metalness: 0.2,
                                     wireframe: true, transparent: true, opacity: 0.5 }));
  sh.position.y = 2.7;
  const fl = new THREE.Mesh(new THREE.BoxGeometry(1.1, 5.0, 1.1),
    mat(i === 0 ? 0xff6a3d : 0x3a4a6a, { emissive: i === 0 ? ACC : 0x24344e, emissiveIntensity: 0.9 }));
  fl.position.y = 0.1;
  fl.userData = { you: i === 0, bad: i === 4, rate: 0.5 + hash(i, 3) * 0.45 };
  g.add(sh, fl);
  scene.add(g);
  pyl.push(g); pfill.push(fl);
}
const gYou = glow(ACC, 11);
const T_N = at("nine"), T_TYPE = at("typing"), T_CUT2 = at("next"), T_LOAD = at("loads");"""

UPDATE = r"""  pfill.forEach((f, i) => {
    const up = seg(t, T_N - 0.4 + i * 0.05, 3.2 * f.userData.rate);
    let lv = 0.12 + up * 0.72;
    if (f.userData.bad && t > T_TYPE) lv = Math.max(0.1, lv - seg(t, T_TYPE, 0.4) * 0.8);
    if (t > T_CUT2) lv = f.userData.you ? lerp(lv, 1, ease(seg(t, T_LOAD - 0.2, 1.0))) : lerp(lv, 0.06, ease(seg(t, T_CUT2, 0.8)));
    f.scale.y = Math.max(0.02, lv);
    f.position.y = 0.1 - 2.5 + (lv * 5.0) / 2;
    f.material.emissiveIntensity = f.userData.you ? 1.1 + 0.7 * seg(t, T_LOAD, 1) : 0.75;
    if (f.userData.bad) f.material.emissive.setHex(t > T_TYPE ? 0x5a1414 : 0x24344e);
  });
  gYou.position.copy(pyl[0].position).add(new THREE.Vector3(0, 2.6, 0));
  gYou.quaternion.copy(camera.quaternion);
  gYou.material.opacity = 0.3 + 0.6 * seg(t, T_CUT2, 1);"""

CAMERA = r"""
    /* An orbit around the ring that tightens onto your pylon after the cut. */
    const orb = t * 0.16 + ease(seg(t, at("next"), 2.4)) * 1.1;
    const rr = 19 - ease(seg(t, 0, 11)) * 2.4 - ease(seg(t, at("next"), 2.6)) * 4.0;
    camera.position.set(Math.sin(orb) * rr * 0.42, 3.2 + Math.sin(t * 0.2) * 0.7, Math.cos(orb) * rr * 0.9);
    camera.lookAt(0, 0.4, 0);"""

MODULE = S.module(OBJECTS, UPDATE, camera=CAMERA)
