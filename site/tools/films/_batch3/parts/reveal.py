# -*- coding: utf-8 -*-
"""16 · "What comes out of the box" — CINEMATIC 3D (Three.js).

STYLE: a real 3D scene, not a drawn one. Actual geometry, actual lights, actual
camera. A monolith opens in fog-lit space, embers drift through volumetric beams,
and a faceted rank crystal rises out of it with the key light raking across its
facets. The camera never stops moving. The only HTML is the type.

⚠ SEEK-SAFE BY CONSTRUCTION, and this is the whole trick with WebGL in a renderer
that SEEKS: `renderAt(t)` is a PURE function of time — it derives every position,
rotation, light level and material value from t alone and then draws one frame. It
is driven from a GSAP tween's onUpdate (which fires on a seek, where .call() would
not), never from requestAnimationFrame or a wall clock, so frame 912 is identical
whether the renderer arrived there by playing or by jumping.

⚠ preserveDrawingBuffer MUST stay true or the canvas reads back empty when the
renderer screenshots it, and `__hf.buildReady` is what stops it capturing before
the scene exists.

Core three only — no addons are vendored, so no EffectComposer and no bloom pass.
The glow is additive sprite planes and emissive materials, which is cheaper and,
at this scale, indistinguishable.
"""

PLACE = """THE PLACE: deep space with a lit floor. The film moves: the camera drifts onto a
         sealed monolith -> it cracks open on last year's rank, a dull grey shard that sinks back
         -> it seals -> it bursts properly, beams out, embers everywhere, and a Diamond crystal
         rises spinning -> the terms -> the close, with the crystal still turning behind it."""
SUB = "PICK YOUR RANK"
NOTE = "About a day, on your own account"
FONTS = ["700 100px Inter", "600 46px Inter"]

HEAD = '''    <script type="importmap">
      { "imports": { "three": "./assets/vendor/three.module.js" } }
    </script>
    <script>
      /* Tell the renderer to wait for the 3D scene before it captures anything. */
      window.__hf.buildReady.scene3d = new Promise((r) => (window.__scene3dReady = r));
    </script>
'''

STYLE = """
      /* ── CINEMATIC 3D. The canvas IS the film; HTML only carries type. ──── */
      #root { background: #04040a; color: #f4f1ec; font-family: Inter, sans-serif; }
      #gl { position: absolute; inset: 0; z-index: 0; width: 1080px; height: 1920px; }
      /* A graded vignette over the render, the way a shot is finished. */
      #grade { position: absolute; inset: 0; z-index: 3; pointer-events: none;
               background: radial-gradient(130% 86% at 50% 42%, transparent 42%, rgba(0,0,0,.62) 100%); }

      /* Type sits ON the shot: thin, wide-tracked, nothing boxed. */
      #title { left: 70px; right: 70px; top: 300px; z-index: 30; text-align: center; }
      #t1 { font-size: 52px; font-weight: 500; letter-spacing: .02em; color: rgba(244,241,236,.86); }
      #t2 { font-size: 118px; font-weight: 700; letter-spacing: -.02em; line-height: 1.02;
            text-transform: uppercase;
            background: linear-gradient(180deg, #fff 10%, #ffb046 60%, #ff4a1f 100%);
            -webkit-background-clip: text; background-clip: text; color: transparent; }
      #t3 { font-size: 42px; font-weight: 500; letter-spacing: .04em; margin-top: 16px;
            color: rgba(244,241,236,.6); }
      #title .fx-m { padding: 24px 0 14px; margin: -24px 0 -14px; }

      #cap { left: 70px; right: 70px; top: 1216px; z-index: 30; text-align: center; opacity: 0;
             font-size: 54px; font-weight: 600; letter-spacing: -.01em; }
      #cap small { display: block; margin-top: 12px; font-size: 36px; font-weight: 500;
                   letter-spacing: .03em; color: rgba(244,241,236,.6); }
      #rank { left: 70px; right: 70px; top: 1134px; z-index: 30; text-align: center; opacity: 0; }
      #rankN { font-size: 104px; font-weight: 700; letter-spacing: -.02em; color: #bcd8ff; }
      #rankS { margin-top: 10px; font-size: 38px; font-weight: 600; letter-spacing: .12em;
               text-transform: uppercase; color: #6ee7a8; }
      #terms { left: 70px; right: 70px; top: 1382px; z-index: 30; text-align: center; opacity: 0;
               font-size: 34px; font-weight: 500; letter-spacing: .03em; color: rgba(244,241,236,.66); }
      #terms i { font-style: normal; color: #ff8a3d; padding: 0 .45em; }

      /* ── the close, floating on the same shot ──────────────────────────── */
      #endLogo { left: 0; right: 0; top: 690px; text-align: center; z-index: 50; opacity: 0; }
      #lockup { display: inline-flex; align-items: center; gap: 22px; }
      #shard { width: 46px; height: 102px; flex: none; background: linear-gradient(#ffb046, #ff3d0f);
               clip-path: polygon(0 0, 100% 18%, 62% 100%, 18% 62%); }
      #wordmark { font-size: 78px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase;
                  color: #f2efec; }
      #wordmark b { color: #ff5a1f; }
      #endSub { display: inline-flex; margin-top: 16px; font-size: 30px; font-weight: 600;
                letter-spacing: .15em; color: rgba(244,241,236,.82); }
      #cta { left: 120px; top: 1110px; width: 840px; height: 140px; z-index: 50; opacity: 0; }
      .btn { position: relative; width: 100%; height: 100%; border-radius: 70px;
             background: linear-gradient(90deg, #ff6a3d, #ff4a1f); overflow: hidden; color: #06060a;
             font-size: 46px; font-weight: 700; display: flex; align-items: center;
             justify-content: center; box-shadow: 0 20px 60px rgba(255,74,31,.46); }
      #ctaShine { position: absolute; top: -30%; left: 0; width: 150px; height: 160%;
                  background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55), rgba(255,255,255,0)); }
      #endNote { left: 0; right: 0; top: 1286px; text-align: center; z-index: 50; opacity: 0;
                 font-size: 30px; font-weight: 500; color: rgba(244,241,236,.55); }
      #chev { left: 490px; top: 1390px; width: 100px; height: 90px; z-index: 50; opacity: 0;
              color: #ff4a1f; }
"""

OVERLAYS = '''      <!-- ⚠ data-hold: the motion pass reads the DOM, and a WebGL canvas is one element
           whose attributes never change — so a continuously moving 3D shot reports as a
           four-second dead stretch. The stillness is in the markup, not in the frame.
           Do NOT "fix" that warning by adding DOM animation this film does not want. -->
      <canvas id="gl" width="1080" height="1920" data-layout-ignore data-hold></canvas>
      <div id="grade" data-layout-ignore></div>
      <div id="flash" class="fx-flash"></div>'''

BODY = """        <div id="cap" class="abs">The same rank came out.<small>exactly where you finished last year</small></div>
        <div id="rank" class="abs"><div id="rankN">Diamond IV</div><div id="rankS">in about a day</div></div>
        <div id="terms" class="abs">Verified booster<i>&middot;</i>your account<i>&middot;</i>your region<i>&middot;</i>your hours</div>
"""

SCORE = """        /* One tween drives the whole 3D scene. onUpdate fires on a SEEK, where a
           .call() would not, so the shot is correct at any frame the renderer asks
           for. The scene itself is a pure function of this clock. */
        const clock3d = { t: 0 };
        tl.fromTo(clock3d, { t: 0 }, { t: T, duration: T, ease: "none",
          onUpdate: () => window.__renderAt && window.__renderAt(clock3d.t) }, 0);

        /* ── last year's rank ────────────────────────────────────────────── */
        F.up("#cap", W("same") - 0.16, { d: 0.5, y: 28 });
        tl.to("#cap", { opacity: 0, y: -30, duration: 0.4, ease: "power2.in",
          immediateRender: false }, W("somebody") - 0.3);

        /* ── and the one you were going for ──────────────────────────────── */
        F.flash("#flash", W("rank", 13.0) - 0.14, { peak: 0.72, d: 0.4 });
        tl.fromTo("#rank", { opacity: 0, y: 54, scale: 0.92 },
          { opacity: 1, y: 0, scale: 1, duration: 0.62, ease: "power3.out",
            immediateRender: false }, W("rank", 13.0) + 0.22);
        F.punch("#rankN", W("day") - 0.08, { to: 1.05, d: 0.42 });

        /* ── the terms ───────────────────────────────────────────────────── */
        F.up("#terms", W("verified") - 0.14, { d: 0.46, y: 24 });
        tl.to(["#rank", "#terms"], { opacity: 0, y: -40, duration: 0.45, ease: "power2.in",
          immediateRender: false }, W("watch") - 0.3);
"""

# ⚠ The stage fades at the close but the CANVAS must not — it is outside #stage, and
# the crystal keeps turning behind the lockup. That is the whole reason this film's
# close reads as a shot rather than a card.
CLOSE_SCORE = '''        tl.to("#stage", { opacity: 0, duration: 0.46, ease: "power2.in", immediateRender: false }, tEnd - 0.26);
        tl.fromTo("#endLogo", { opacity: 0, y: 40, scale: 0.94 },
          { opacity: 1, y: 0, scale: 1, duration: 0.6, ease: "power3.out", immediateRender: false }, tEnd);
        F.rise("#endSub", tEnd + 0.18, 0.44);
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.45, immediateRender: false }, tEnd + 1.1);
        tl.fromTo("#cta", { opacity: 0, y: 44, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, tCta - 0.28);
        F.shine("#ctaShine", tCta + 0.55);
        tl.fromTo("#chev", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, tCta + 0.46);
        tl.fromTo("#chevIn", { y: -6 }, { y: 10, duration: 0.32, ease: "sine.inOut", yoyo: true,
          repeat: Math.max(1, 2 * Math.floor((T - tCta - 1.0) / 0.64) - 1), immediateRender: false }, tCta + 0.76);'''

TAIL = '      <script type="module" src="assets/scene3d.js"></script>'

MODULE = r"""import * as THREE from "three";

/* ── the shot ───────────────────────────────────────────────────────
   Core three only: no addons are vendored, so there is no EffectComposer
   and no bloom pass. Glow is additive sprite planes plus emissive
   materials, which at this scale is indistinguishable and far cheaper. */
const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({
  canvas: document.getElementById("gl"),
  antialias: true,
  alpha: false,
  /* ⚠ or the renderer screenshots an empty canvas. */
  preserveDrawingBuffer: true,
});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(0x04040a, 1);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x070710, 0.019);
/* fov is VERTICAL; at 0.5625 aspect the horizontal field is roughly half of it,
   so a distance that frames this in landscape puts the camera inside the crate
   in portrait. Visible width is about 0.47 x distance at this fov. */
const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 200);

/* Lights: a warm key that does the work, a cool rim for separation, and a
   practical inside the monolith that only matters once it opens. */
scene.add(new THREE.AmbientLight(0x4a4a6a, 1.15));
const key = new THREE.DirectionalLight(0xff8a3d, 3.0);
key.position.set(5, 9, 6);
scene.add(key);
const rim = new THREE.DirectionalLight(0x6fa8ff, 1.9);
rim.position.set(-7, 3, -5);
scene.add(rim);
/* A low kicker: without it a facet rotating out of the key falls straight to
   ambient and the gem reads as one flat tone again. */
const kick = new THREE.DirectionalLight(0xffd9b0, 1.1);
kick.position.set(2, -4, 7);
scene.add(kick);
/* The hero's own practical: it travels WITH the crystal, so the payoff is the
   brightest thing in frame wherever the camera has got to. */
const heroLight = new THREE.PointLight(0x9fd0ff, 0, 18, 2);
scene.add(heroLight);
const core = new THREE.PointLight(0xffb046, 0, 34, 2);
core.position.set(0, -1.2, 0);
scene.add(core);

/* The floor: a dark plane with a grid, so the camera move has parallax to
   read against. Without it the monolith floats in nothing and the dolly
   does not land. */
const floorGeo = new THREE.PlaneGeometry(90, 90, 36, 36);
const floor = new THREE.Mesh(
  floorGeo,
  new THREE.MeshStandardMaterial({ color: 0x0b0b16, roughness: 0.92, metalness: 0.1,
                                   wireframe: true, transparent: true, opacity: 0.4 })
);
floor.rotation.x = -Math.PI / 2;
floor.position.y = -3.4;
scene.add(floor);

/* The monolith: a body and a lid that separate. Bevelled by stacking a
   slightly larger dark shell behind a brighter face. */
const crate = new THREE.Group();
const bodyMat = new THREE.MeshStandardMaterial({ color: 0x23233a, roughness: 0.55, metalness: 0.3 });
const body = new THREE.Mesh(new THREE.BoxGeometry(2.5, 1.7, 2.5), bodyMat);
body.position.y = -0.55;
crate.add(body);
const lid = new THREE.Mesh(new THREE.BoxGeometry(2.72, 0.42, 2.72), bodyMat.clone());
lid.position.y = 0.52;
crate.add(lid);
/* The seam light — the only thing that says the box can open. */
const seamMat = new THREE.MeshBasicMaterial({ color: 0xff6a3d, transparent: true, opacity: 0.0 });
const seam = new THREE.Mesh(new THREE.BoxGeometry(2.56, 0.07, 2.56), seamMat);
seam.position.y = 0.28;
crate.add(seam);
scene.add(crate);

/* Two crystals in one slot: last year's dull shard and this year's. */
const mkCrystal = (col, emi, emiI) =>
  new THREE.Mesh(
    new THREE.IcosahedronGeometry(0.92, 0),
    new THREE.MeshStandardMaterial({ color: col, emissive: emi, emissiveIntensity: emiI,
                                     roughness: 0.28, metalness: 0.18, flatShading: true })
  );
const oldC = mkCrystal(0x7b7b86, 0x1a1a20, 0.25);
const newC = mkCrystal(0xd6ecff, 0x5aa0ff, 0.9);
oldC.visible = newC.visible = false;
scene.add(oldC, newC);

/* Additive glow planes — the stand-in for a bloom pass. */
const mkGlow = (col, size) => {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d").createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, "rgba(255,255,255,1)");
  g.addColorStop(0.35, "rgba(255,255,255,.42)");
  g.addColorStop(1, "rgba(255,255,255,0)");
  const cx = c.getContext("2d");
  cx.fillStyle = g;
  cx.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(size, size),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: col,
                                  transparent: true, opacity: 0, blending: THREE.AdditiveBlending,
                                  depthWrite: false })
  );
  scene.add(m);
  return m;
};
const glowCore = mkGlow(0xffb046, 9);
const glowRank = mkGlow(0x7fb6ff, 9);

/* Embers. Deterministic placement — a sine hash, never Math.random, or two
   renders of this film are two different films. */
const N = 420, pos = new Float32Array(N * 3), seed = new Float32Array(N);
const hash = (i, s) => { const x = Math.sin((i + 1) * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
for (let i = 0; i < N; i++) {
  pos[i * 3] = (hash(i, 1) - 0.5) * 26;
  pos[i * 3 + 1] = hash(i, 2) * 16 - 3;
  pos[i * 3 + 2] = (hash(i, 3) - 0.5) * 22;
  seed[i] = hash(i, 4);
}
const emGeo = new THREE.BufferGeometry();
emGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
const embers = new THREE.Points(
  emGeo,
  new THREE.PointsMaterial({ color: 0xffa040, size: 0.07, transparent: true, opacity: 0.0,
                             blending: THREE.AdditiveBlending, depthWrite: false })
);
scene.add(embers);
const emBase = pos.slice();

/* Beams out of the open lid — thin additive planes, billboarded to camera. */
const beams = [];
const beamGrp = new THREE.Group();
scene.add(beamGrp);
/* A gradient down the beam's length: bright at the source, gone at the tip.
   Flat colour at low opacity reads as a grey stripe, not as light. */
const beamTex = (() => {
  const c = document.createElement("canvas");
  c.width = 4; c.height = 256;
  const x = c.getContext("2d");
  const g = x.createLinearGradient(0, 256, 0, 0);
  g.addColorStop(0, "rgba(255,255,255,0)");
  g.addColorStop(0.18, "rgba(255,255,255,.95)");
  g.addColorStop(0.55, "rgba(255,255,255,.35)");
  g.addColorStop(1, "rgba(255,255,255,0)");
  x.fillStyle = g; x.fillRect(0, 0, 4, 256);
  return new THREE.CanvasTexture(c);
})();
for (let i = 0; i < 9; i++) {
  const b = new THREE.Mesh(
    new THREE.PlaneGeometry(0.42, 26),
    new THREE.MeshBasicMaterial({ map: beamTex, color: 0xffc080, transparent: true, opacity: 0,
                                  blending: THREE.AdditiveBlending, depthWrite: false })
  );
  b.position.y = 11;
  b.rotation.z = (i / 9 - 0.5) * 0.9;        // a fan, not a star
  beamGrp.add(b);
  beams.push(b);
}

/* ── the edit, in seconds of take time ─────────────────────────────
   Read off the voice (assets/timing.js) the same way the HTML score is:
   hard-coding these would un-sync the shot the moment a line is re-recorded. */
const words = VO.words, lines = VO.lines.map((l) => l.start);
const at = (w, after = 0) => {
  const n = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}']/gu, "");
  for (const x of words) if (x.s >= after - 1e-6 && n(x.w) === w) return x.s;
  return after;
};
const T_BOX = at("box"), T_OPEN1 = at("opened"), T_SAME = at("same"),
      T_SEAL = at("somebody"), T_BIG = at("rank", 13.0), T_DAY = at("day"),
      T_END = lines[lines.length - 2];

const cl = (v) => Math.min(1, Math.max(0, v));
const seg = (t, a, d) => cl((t - a) / d);                 // 0→1 across a window
const ease = (p) => 1 - Math.pow(1 - p, 3);               // powerOut
const back = (p) => { const c = 1.70158 + 1; return 1 + c * Math.pow(p - 1, 3) + 1.70158 * Math.pow(p - 1, 2); };

/* ⚠ PURE FUNCTION OF TIME. Everything below is derived from t and nothing is
   accumulated between calls, which is what makes a seek land on the same
   frame as a play-through. */
function renderAt(t) {
  /* Camera: a continuous slow dolly with a lift on the big open. The shot
     never sits still — that is most of what makes it read as filmed. */
  /* The drift has to be VISIBLE: at 0.055 the shot read as static for four
     seconds at a stretch, which the motion pass flags as a dead stretch and a
     viewer reads as a still. */
  const drift = t * 0.13;
  const push = ease(seg(t, 0, 11)) * 2.2 + ease(seg(t, T_BIG - 0.3, 2.6)) * 2.0;
  const r = 20.5 - push;
  camera.position.set(
    Math.sin(drift * 0.62) * 3.8,
    1.1 + Math.sin(drift) * 0.9 + ease(seg(t, T_BIG, 2.4)) * 1.5,
    r
  );
  /* The look-at lifts with the crystal, which is what carries the eye up the
     frame — a 9:16 shot wants the subject travelling vertically, not across. */
  camera.lookAt(0, -0.35 + ease(seg(t, T_BIG, 2.2)) * 2.1, 0);

  /* The monolith turns the whole film, and shivers before it opens. */
  crate.rotation.y = 0.5 + t * 0.19;
  const shiver = seg(t, T_BIG - 0.5, 0.5) * (1 - seg(t, T_BIG, 0.18));
  crate.position.set(Math.sin(t * 60) * 0.035 * shiver, -1.6, 0);

  /* Open 1 — last year's. The lid lifts a little and drops back. */
  const o1 = seg(t, T_OPEN1 - 0.1, 0.5) * (1 - seg(t, T_SEAL - 0.25, 0.4));
  /* Open 2 — the real one. It leaves the frame. */
  const o2 = ease(seg(t, T_BIG - 0.1, 0.55));
  const open = Math.max(o1 * 0.5, o2);
  lid.position.y = 0.52 + open * (o2 > 0.01 ? 7.5 : 1.1);
  lid.rotation.z = open * (o2 > 0.01 ? 0.9 : 0.12);
  lid.rotation.x = open * (o2 > 0.01 ? 0.5 : 0.0);
  seamMat.opacity = 0.55 + 0.45 * Math.max(seg(t, T_BIG - 0.8, 0.8), o1);
  core.intensity = 9 + 30 * Math.max(o1 * 0.25, o2);

  /* Last year's crystal: rises, hangs, sinks back. Dull, and the light
     barely finds it — the disappointment has to be visible, not stated. */
  const c1 = seg(t, T_SAME - 0.25, 0.5) * (1 - seg(t, T_SEAL - 0.5, 0.5));
  oldC.visible = c1 > 0.002;
  oldC.position.y = -1.8 + back(cl(c1 * 1.4)) * 1.35;
  oldC.rotation.set(0.42 + t * 0.4, t * 0.55, 0.3);
  oldC.scale.setScalar(0.55 + c1 * 0.45);

  /* This year's: bursts out, spins down to a slow turn, and stays lit. */
  const c2 = seg(t, T_BIG + 0.08, 0.7);
  newC.visible = c2 > 0.002;
  newC.position.y = -1.9 + back(cl(c2 * 1.25)) * 5.0 + Math.sin(t * 1.4) * 0.12;
  newC.rotation.set(0.42 + t * 0.5, t * (2.4 - 1.7 * ease(c2)), 0.3);
  newC.scale.setScalar(0.25 + 1.1 * back(cl(c2 * 1.2)));
  newC.material.emissiveIntensity = 0.85 + 0.3 * Math.sin(t * 2.2) * c2;

  /* Glows track what they belong to. */
  glowCore.position.set(0, -1.1 + open * 0.9, 0);
  glowCore.quaternion.copy(camera.quaternion);
  glowCore.material.opacity = 0.16 * o1 + 0.92 * o2 * (1 - 0.45 * seg(t, T_BIG + 1.6, 3));
  heroLight.position.copy(newC.position).add(new THREE.Vector3(1.6, 1.2, 2.4));
  heroLight.intensity = 26 * c2;
  glowRank.position.copy(newC.position);
  glowRank.quaternion.copy(camera.quaternion);
  glowRank.material.opacity = 1.0 * c2;

  /* Beams: out of the lid on the big open, fading as the shot settles. */
  const bo = seg(t, T_BIG, 0.3) * (1 - seg(t, T_BIG + 1.1, 1.8));
  /* Billboarded to the camera, or they read as hard planes crossing the frame
     rather than as light. The group faces camera; each beam fans within it. */
  beamGrp.position.set(0, -1.1, 0);
  beamGrp.quaternion.copy(camera.quaternion);
  beams.forEach((b, i) => {
    b.material.opacity = 0.5 * bo;
    b.scale.set(0.6 + bo * 1.8, 0.5 + bo * 0.8, 1);
  });

  /* Embers rise and wrap — the only thing moving before the box does. */
  const p = emGeo.attributes.position.array;
  for (let i = 0; i < N; i++) {
    const sp = 0.22 + seed[i] * 0.5;
    let y = emBase[i * 3 + 1] + t * sp;
    y = ((y + 6) % 19) - 6;
    p[i * 3 + 1] = y;
    p[i * 3] = emBase[i * 3] + Math.sin(t * 0.5 + seed[i] * 9) * 0.5;
  }
  emGeo.attributes.position.needsUpdate = true;
  embers.material.opacity = 0.45 + 0.4 * seg(t, T_BOX - 1, 2) + 0.4 * bo;

  renderer.render(scene, camera);
}

window.__renderAt = renderAt;
renderAt(0);
window.__scene3dReady();
"""
