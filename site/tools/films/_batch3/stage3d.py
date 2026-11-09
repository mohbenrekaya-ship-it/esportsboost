# -*- coding: utf-8 -*-
"""The shared 3D stage for batch 3.

⚠ WHAT DIFFERS BETWEEN FILMS IS THE SCENE AND THE CAMERA, NEVER THE PALETTE.
That was the correction: "style" means the medium and the motion, not the colour.
Every film in this batch is lit the same way — the site's ember as the key, the
site's diamond blue as the rim, embers drifting through — because that is the
brand. What makes film 14 unlike film 22 is that one is a wall of shattering
slabs and the other is a column overheating, shot on a different camera move.

A film supplies three things and gets a complete ES module back:

    OBJECTS   its geometry and materials, added to `scene`
    UPDATE    a pure function of `t` that poses them (see the rules below)
    CAMERA    one of the rig presets, or its own expression

⚠ SEEK-SAFE BY CONSTRUCTION. `renderAt(t)` derives every position, rotation,
light level and material value from `t` alone and accumulates nothing between
calls, so a seek lands on the same frame as a play-through. It is driven from a
GSAP tween's onUpdate (which fires on a seek, where .call() would not), and
`__hf.buildReady.scene3d` holds the renderer until the scene exists.
preserveDrawingBuffer must stay true or the capture reads an empty canvas.

⚠ NO Math.random(). Scatter comes from `hash(i, seed)`, a sine hash, so two
renders of a film are the same film.

Core three only — no addons are vendored, so no EffectComposer and no bloom pass.
Glow is additive sprite planes and emissive materials.
"""

# The brand, in three dimensions. These are the site's own values: --ember,
# --diamond and --bg out of ashfall.css. ⚠ Do not re-point them per film.
BG = "0x06060a"
KEY = "0xff8a3d"      # --ember-lit, the warm key that does the work
RIM = "0x5f93de"      # --diamond, the cool rim that separates
KICK = "0xffd9b0"     # a low warm fill
EMBER = "0xffa040"    # the drifting particles
ACC = "0xff6a3d"      # the accent any film may make something glow with
ICE = "0xbcdcff"      # the payoff colour — a rank, a result


def module(objects, update, camera=None, fog="0.019", floor=True, embers=420):
    """Return the complete ES module for one film's scene."""
    cam = camera or """
    const push = ease(seg(t, 0, 11)) * 2.4;
    camera.position.set(Math.sin(t * 0.13) * 3.4, 1.2 + Math.sin(t * 0.09) * 0.8, 19.5 - push);
    camera.lookAt(0, 0.2, 0);"""
    return _TPL % dict(objects=objects.rstrip(), update=update.rstrip(), camera=cam.rstrip(),
                       fog=fog, bg=BG, key=KEY, rim=RIM, kick=KICK, ember=EMBER,
                       acc=ACC, ice=ICE,
                       floor="true" if floor else "false", n=embers)


_TPL = r'''import * as THREE from "three";

/* ── the stage ──────────────────────────────────────────────────────────────
   Shared by every film in the batch: the brand's own lighting, fog, floor and
   embers. What a film changes is its OBJECTS, its UPDATE and its CAMERA. */
const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({
  canvas: document.getElementById("gl"),
  antialias: true,
  alpha: false,
  preserveDrawingBuffer: true,   /* ⚠ or the renderer screenshots an empty canvas */
});
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.setClearColor(%(bg)s, 1);

const scene = new THREE.Scene();
/* ⚠ FogExp2 density is distance-squared. This is tuned for a camera ~20 units
   out, which is what framing a 9:16 shot needs; a closer camera wants more. */
scene.fog = new THREE.FogExp2(0x120c12, %(fog)s);
/* ⚠ fov is VERTICAL — at 0.5625 aspect the horizontal field is about half of it,
   so portrait needs roughly twice the distance landscape would. */
const camera = new THREE.PerspectiveCamera(42, W / H, 0.1, 220);

scene.add(new THREE.AmbientLight(0x4a4a6a, 1.1));
const key = new THREE.DirectionalLight(%(key)s, 3.0);   /* the site's ember */
key.position.set(5, 9, 6);
scene.add(key);
const rim = new THREE.DirectionalLight(%(rim)s, 1.9);   /* the site's diamond blue */
rim.position.set(-7, 3, -5);
scene.add(rim);
const kick = new THREE.DirectionalLight(%(kick)s, 1.0);
kick.position.set(2, -4, 7);
scene.add(kick);

/* A wireframe floor, so the camera move has parallax to read against. */
if (%(floor)s) {
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(120, 120, 44, 44),
    new THREE.MeshStandardMaterial({ color: 0x0d0d1a, roughness: 0.9, metalness: 0.1,
                                     wireframe: true, transparent: true, opacity: 0.34 })
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -3.6;
  scene.add(floor);
}

/* ── helpers every film's UPDATE may use ─────────────────────────────────── */
const cl = (v) => Math.min(1, Math.max(0, v));
const seg = (t, a, d) => cl((t - a) / d);
const ease = (p) => 1 - Math.pow(1 - p, 3);
const back = (p) => { const c = 2.70158; return 1 + c * Math.pow(p - 1, 3) + 1.70158 * Math.pow(p - 1, 2); };
const lerp = (a, b, p) => a + (b - a) * p;
/* ⚠ a sine hash, never Math.random: two renders must be the same film */
const hash = (i, s) => { const x = Math.sin((i + 1) * 127.1 + (s || 0) * 311.7) * 43758.5453; return x - Math.floor(x); };

/* An additive glow sprite — the stand-in for a bloom pass. */
function glow(col, size) {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const x = c.getContext("2d");
  const g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, "rgba(255,255,255,1)");
  g.addColorStop(0.34, "rgba(255,255,255,.42)");
  g.addColorStop(1, "rgba(255,255,255,0)");
  x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(size, size),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: col, transparent: true,
                                  opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false })
  );
  scene.add(m);
  return m;
}
/* A standard surface the lights can actually shade.
   ⚠ metalness stays LOW: at 0.9 a MeshStandardMaterial reflects only the
   environment, and no envMap is loaded, so a "metal" renders as one flat tone. */
const mat = (col, o) => new THREE.MeshStandardMaterial(Object.assign(
  { color: col, roughness: 0.42, metalness: 0.2, flatShading: true }, o || {}));

/* ⚠ AN ENVIRONMENT, NOT JUST A VOID. Without this the frame is literally black
   wherever a film's scene has not started or has cleared — chat ran 4.9s of black
   before its swarm arrived, queue 4.8s between beats, and the close of several
   films went black once the stage faded. A sphere rather than a backdrop plane
   because the cameras orbit: a plane is edge-on half the time. It also gives the
   brand's ember a presence in every shot, which is what the site's own bloom does. */
const skyTex = (() => {
  const c = document.createElement("canvas");
  c.width = 8; c.height = 256;
  const x = c.getContext("2d");
  const g = x.createLinearGradient(0, 256, 0, 0);
  g.addColorStop(0, "#07070e");
  g.addColorStop(0.42, "#120c12");
  g.addColorStop(0.72, "#2a1410");
  g.addColorStop(1, "#3a1a0e");
  x.fillStyle = g; x.fillRect(0, 0, 8, 256);
  return new THREE.CanvasTexture(c);
})();
scene.add(new THREE.Mesh(
  new THREE.SphereGeometry(95, 24, 16),
  new THREE.MeshBasicMaterial({ map: skyTex, side: THREE.BackSide, fog: false, depthWrite: false })
));

/* Embers, placed deterministically and recycled upward. */
const N = %(n)s, epos = new Float32Array(N * 3), eseed = new Float32Array(N);
for (let i = 0; i < N; i++) {
  epos[i * 3] = (hash(i, 1) - 0.5) * 30;
  epos[i * 3 + 1] = hash(i, 2) * 18 - 4;
  epos[i * 3 + 2] = (hash(i, 3) - 0.5) * 24;
  eseed[i] = hash(i, 4);
}
const egeo = new THREE.BufferGeometry();
egeo.setAttribute("position", new THREE.BufferAttribute(epos, 3));
const embers = new THREE.Points(egeo, new THREE.PointsMaterial({
  color: %(ember)s, size: 0.075, transparent: true, opacity: 0.5,
  blending: THREE.AdditiveBlending, depthWrite: false }));
scene.add(embers);
const ebase = epos.slice();

/* Word times, read off the take so a re-record moves the shot with the voice. */
const _words = VO.words, L = VO.lines.map((l) => l.start), TOTAL = VO.total;
const at = (w, after) => {
  const n = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}']/gu, "");
  for (const x of _words) if (x.s >= (after || 0) - 1e-6 && n(x.w) === w) return x.s;
  return after || 0;
};
const ACC = %(acc)s, ICE = %(ice)s, EMB = %(ember)s;

/* ── the film's own scene ───────────────────────────────────────────────── */
%(objects)s

/* ⚠ PURE FUNCTION OF TIME: nothing below accumulates between calls. */
function renderAt(t) {
%(camera)s

  const p = egeo.attributes.position.array;
  for (let i = 0; i < N; i++) {
    let y = ebase[i * 3 + 1] + t * (0.22 + eseed[i] * 0.5);
    p[i * 3 + 1] = ((y + 7) %% 22) - 7;
    p[i * 3] = ebase[i * 3] + Math.sin(t * 0.5 + eseed[i] * 9) * 0.6;
  }
  egeo.attributes.position.needsUpdate = true;

%(update)s

  renderer.render(scene, camera);
}

window.__renderAt = renderAt;
renderAt(0);
window.__scene3dReady();
'''

# The <head> block every 3D film needs: the import map and the readiness promise.
HEAD = '''    <script type="importmap">
      { "imports": { "three": "./assets/vendor/three.module.js" } }
    </script>
    <script>
      window.__hf.buildReady.scene3d = new Promise((r) => (window.__scene3dReady = r));
    </script>
'''

# ⚠ data-hold: the motion pass reads the DOM, and a WebGL canvas is one element
# whose attributes never change — a continuously moving 3D shot otherwise reports
# as a multi-second dead stretch. The stillness is in the markup, not the frame.
OVERLAYS = '''      <canvas id="gl" width="1080" height="1920" data-layout-ignore data-hold></canvas>
      <div id="grade" data-layout-ignore></div>
      <div id="flash" class="fx-flash"></div>
      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i><i data-layout-allow-overflow></i></div>'''

TAIL = '      <script type="module" src="assets/scene3d.js"></script>'

# The type layer over the shot. Brand values, identical in every film — the look
# is the brand's and only the SCENE changes.
STYLE = """
      /* ── the shot. The canvas is the film; HTML carries only type. ──────── */
      #root { background: #06060a; color: #f4f1ec; font-family: Inter, sans-serif; }
      #gl { position: absolute; inset: 0; z-index: 0; width: 1080px; height: 1920px; }
      /* The grade, plus a scrim under the type band. Without the scrim the caption
         lands on whatever geometry happens to be behind it and stops being readable
         — which is a real legibility fault, not a taste call. */
      #grade { position: absolute; inset: 0; z-index: 3; pointer-events: none;
               background: radial-gradient(130% 86% at 50% 42%, transparent 42%, rgba(0,0,0,.62) 100%),
                           linear-gradient(180deg, rgba(4,4,10,.9) 0%, rgba(4,4,10,.54) 16%, transparent 34%,
                                       transparent 44%, rgba(4,4,10,.74) 60%, rgba(4,4,10,.92) 78%,
                                       rgba(4,4,10,.97) 100%); }
      #cap, #big, #terms { text-shadow: 0 2px 20px rgba(0,0,0,.9), 0 0 54px rgba(0,0,0,.7); }

      #title { left: 70px; right: 70px; top: 300px; z-index: 30; text-align: center; }
      #t1 { font-size: 52px; font-weight: 500; letter-spacing: .02em; color: rgba(244,241,236,.86); }
      #t2 { font-size: 112px; font-weight: 700; letter-spacing: -.02em; line-height: 1.02;
            text-transform: uppercase;
            background: linear-gradient(180deg, #fff 10%, #ffb046 58%, #ff4a1f 100%);
            -webkit-background-clip: text; background-clip: text; color: transparent; }
      #t3 { font-size: 42px; font-weight: 500; letter-spacing: .04em; margin-top: 16px;
            color: rgba(244,241,236,.86); }
      #title .fx-m { padding: 24px 0 14px; margin: -24px 0 -14px; }

      /* One caption slot and one headline slot, used by every film. */
      #cap { left: 70px; right: 70px; top: 1192px; z-index: 30; text-align: center; opacity: 0;
             font-size: 54px; font-weight: 600; letter-spacing: -.01em; }
      #cap small { display: block; margin-top: 12px; font-size: 36px; font-weight: 500;
                   letter-spacing: .03em; color: rgba(244,241,236,.84); }
      /* ⚠ visibility, not just opacity: the layout pass reads each element's OWN
         computed opacity, so a hidden #big still reports its children as overlapping
         the caption that shares this band. visibility IS inherited. */
      #big { left: 70px; right: 70px; top: 1024px; z-index: 30; text-align: center;
             opacity: 0; visibility: hidden; }
      /* nowrap + .fit: a headline that wraps to two lines pushes its sub-line into
         the terms row below it. The generator shrinks .fit until it fits one line. */
      #bigN { font-size: 112px; font-weight: 700; letter-spacing: -.03em; color: #f4f1ec;
              white-space: nowrap; overflow: hidden; }
      #bigS { margin-top: 10px; font-size: 38px; font-weight: 600; letter-spacing: .1em;
              text-transform: uppercase; color: #ff8a3d; }
      #terms { left: 70px; right: 70px; top: 1392px; z-index: 30; text-align: center; opacity: 0;
               font-size: 34px; font-weight: 500; letter-spacing: .03em; color: rgba(244,241,236,.88); }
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
                 font-size: 30px; font-weight: 500; color: rgba(244,241,236,.8); }
      #chev { left: 490px; top: 1390px; width: 100px; height: 90px; z-index: 50; opacity: 0;
              color: #ff4a1f; }
"""

# The one tween that drives the scene. onUpdate fires on a SEEK; .call() would not.
DRIVER = '''        const clock3d = { t: 0 };
        tl.fromTo(clock3d, { t: 0 }, { t: T, duration: T, ease: "none",
          onUpdate: () => window.__renderAt && window.__renderAt(clock3d.t) }, 0);
'''
