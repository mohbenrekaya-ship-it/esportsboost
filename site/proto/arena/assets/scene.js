/* The arena's three.js scene — ported from `design_handoff_arena_shop`'s
   shop-scene.js, which the handoff says can go across fairly directly. Three
   things changed and nothing else:

   1. three.js is VENDORED (r186) instead of pulled from esm.sh at runtime, so
      the page works offline and makes no third-party request. `three` resolves
      through the import map in index.html; the bloom addons import it by the
      same bare specifier plus their own relative siblings.
   2. Every figure and every line of copy drawn into a canvas texture is passed
      in through `o.copy` / `o.brand` / `o.jumbo`. The handoff hard-codes
      "4.7 / 5 TRUSTPILOT · 13,280 CLIENTS", "41 ORDERS CLOSED IN 24H",
      "12,400+" and a "97% SATISFIED" that no figure on this site backs — and
      the one rule this build will not bend is that a statistic is read, never
      typed. They come off `D.STATS` now, through gen_data.py.
   3. A booth's abbreviation rides on the game (`gm.abbr`) rather than in a
      lookup keyed by the handoff's own six ids, so the catalogue decides what
      is on the ring. */
const THREE_URL = './vendor/three.module.js';
const PP_DIR = './vendor/postprocessing/';
/* the renderer strings of a CPU rasteriser — see the software tier in createShop */
export const SOFT_GL = /swiftshader|llvmpipe|softpipe|software|basic render/i;

export async function createShop(o) {
  // the intro's loader: one call per stage that has actually finished
  const step = (p) => { try { o.onProgress && o.onProgress(p); } catch (e) {} };
  const THREE = await import(THREE_URL);
  step(50);
  let PP = null;
  if (o.bloom) {
    try {
      const names = ['EffectComposer', 'RenderPass', 'UnrealBloomPass', 'OutputPass'];
      const mods = await Promise.all(names.map(n => import(`${PP_DIR}${n}.js`)));
      PP = {}; names.forEach((n, i) => (PP[n] = mods[i][n]));
    } catch (e) { console.warn('[arena] bloom unavailable', e); PP = null; }
  }
  try {
    await Promise.all(['800 80px "Barlow Condensed"', '600 30px "Barlow"', '500 30px "JetBrains Mono"'].map(f => document.fonts.load(f)));
  } catch (e) {}
  step(64);

  const { container, minimap, games } = o;
  // Every string the scene paints into a texture. Defaults are shapes, not
  // claims: a missing key renders an empty line rather than inventing a figure.
  const COPY = Object.assign({
    ringBand: 'ESPORTSBOOST ARENA  /  THE RANK IS YOURS  /  ',
    stageTitle: '', reviewsHead: '', deliveredHead: '',
    trustLine: '', closedLine: '', mysteryTag: '', wallTitle: '',
    wallMeta: '', claimLine: '', cashierHead: '', emptyCart: '', emptyHint: '',
  }, o.copy || {});
  const ACC = o.accent || '#d4ff3a';
  const GLOW = o.glow || ACC;
  const C = c => new THREE.Color(c);
  const hexA = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };
  const neon = (c, k = 2.2) => new THREE.MeshBasicMaterial({ color: C(c).multiplyScalar(k) });
  const ADD = THREE.AdditiveBlending;
  const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
  function tex(w, h, draw) {
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d'); draw(g, w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    t.userData = { c, g }; return t;
  }
  function redraw(t, draw) { const { c, g } = t.userData; g.clearRect(0, 0, c.width, c.height); draw(g, c.width, c.height); t.needsUpdate = true; }

  // renderer
  let renderer;
  /* ⚠ `antialias` only multisamples the CANVAS, and with the bloom composer
     on the scene is drawn into the composer's own (unsampled) targets and
     the canvas only ever receives one full-screen quad. So MSAA there bought
     nothing visible and cost a multisampled resolve of the whole screen on
     every frame — real money on a phone. It stays on for the no-bloom path,
     where the scene IS drawn straight into the canvas. */
  try { renderer = new THREE.WebGLRenderer({ antialias: !PP, powerPreference: 'high-performance' }); }
  catch (e) { throw new Error('WebGL is not available on this device'); }
  const coarse = window.matchMedia && matchMedia('(pointer: coarse)').matches;
  /* ⚠ SOFTWARE GRAPHICS GET THE LIGHT TIER. With no usable GPU (a blocklisted
     driver, a cheap Android, a VM — and PageSpeed's own lab phone) every
     pixel is shaded on the CPU, and the bloom composer alone is ~10
     full-screen passes a frame. Measured there it is the difference between
     a usable page and a frozen one. So: no bloom (9 fewer shader programs to
     compile at load, too), a pixel ratio of 1, and 30fps (SOFT_EVERY in the
     loop). A device with a real GPU never matches and keeps the full look. */
  let soft = false;
  try {
    const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
    soft = SOFT_GL.test(ext ? String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)) : '');
  } catch (e) {}
  if (soft) PP = null;
  const PR_CAP = soft ? 1 : Math.min(window.devicePixelRatio || 1, coarse ? 1.5 : 1.75);
  renderer.setPixelRatio(PR_CAP);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  const dom = renderer.domElement;
  dom.style.cssText = 'display:block;width:100%;height:100%;touch-action:none;outline:none;-webkit-user-select:none;user-select:none';
  container.appendChild(dom);

  const scene = new THREE.Scene();
  scene.background = C('#0b0907');
  scene.fog = new THREE.FogExp2(0x0b0907, 0.02);
  const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 200);
  camera.position.set(24, 9, 0);

  scene.add(new THREE.HemisphereLight(0xffc9a0, 0x07070c, 0.7));
  scene.add(new THREE.AmbientLight(0xffffff, 0.12));
  const sun = new THREE.DirectionalLight(0xffffff, 0.5); sun.position.set(10, 20, 6); scene.add(sun);

  const dark = new THREE.MeshStandardMaterial({ color: 0x141110, roughness: 0.55, metalness: 0.45 });
  const darker = new THREE.MeshStandardMaterial({ color: 0x0c0a09, roughness: 0.8, metalness: 0.2 });

  // floor
  const gridTex = tex(512, 512, (g, w, h) => {
    g.fillStyle = '#0d0b09'; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(255,140,80,0.08)'; g.lineWidth = 2;
    for (let i = 0; i <= 8; i++) { const p = (i * w) / 8; g.beginPath(); g.moveTo(p, 0); g.lineTo(p, h); g.stroke(); g.beginPath(); g.moveTo(0, p); g.lineTo(w, p); g.stroke(); }
  });
  gridTex.wrapS = gridTex.wrapT = THREE.RepeatWrapping; gridTex.repeat.set(8, 8);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(31, 96), new THREE.MeshStandardMaterial({ map: gridTex, roughness: 0.35, metalness: 0.55 }));
  floor.rotation.x = -Math.PI / 2; scene.add(floor);
  function floorRing(r, w, color, k, op = 1) {
    const m = new THREE.Mesh(new THREE.RingGeometry(r - w / 2, r + w / 2, 160), new THREE.MeshBasicMaterial({ color: C(color).multiplyScalar(k), transparent: op < 1, opacity: op, side: THREE.DoubleSide }));
    m.rotation.x = -Math.PI / 2; m.position.y = 0.012; scene.add(m); return m;
  }
  floorRing(6.3, 0.08, ACC, 2.4);
  floorRing(13, 0.04, '#b8582a', 1.3, 0.6);
  floorRing(25.6, 0.05, '#b8582a', 1.3, 0.6);

  // center stage
  const stage = new THREE.Mesh(new THREE.CylinderGeometry(5, 5.25, 0.5, 64), dark); stage.position.y = 0.25; scene.add(stage);
  const stageTop = new THREE.Mesh(new THREE.CircleGeometry(4.96, 64), new THREE.MeshStandardMaterial({ color: 0x16120f, roughness: 0.2, metalness: 0.8 }));
  stageTop.rotation.x = -Math.PI / 2; stageTop.position.y = 0.505; scene.add(stageTop);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(5.02, 0.045, 8, 160), neon(ACC, 3)); lip.rotation.x = Math.PI / 2; lip.position.y = 0.5; scene.add(lip);
  const holo = new THREE.Group(); holo.position.set(0, 3.7, 0); scene.add(holo);
  const ico = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.IcosahedronGeometry(1.35, 1)), new THREE.LineBasicMaterial({ color: C(ACC).multiplyScalar(2.2) }));
  const core = new THREE.Mesh(new THREE.OctahedronGeometry(0.55, 0), neon(ACC, 3));
  holo.add(ico, core);
  const ringTex = tex(2048, 128, (g, w, h) => {
    const s = COPY.ringBand;
    g.font = '700 84px "Barlow Condensed"'; const sw = g.measureText(s).width; const n = Math.max(1, Math.round(w / sw));
    g.setTransform(w / (n * sw), 0, 0, 1, 0, 0); g.fillStyle = '#fff'; g.textBaseline = 'middle';
    for (let i = 0; i < n; i++) g.fillText(s, i * sw, h / 2 + 4);
  });
  const textRing = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.5, 0.6, 96, 1, true), new THREE.MeshBasicMaterial({ map: ringTex, color: C(ACC).multiplyScalar(1.6), transparent: true, depthWrite: false }));
  textRing.position.y = 1.7; scene.add(textRing);
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(1.6, 4.6, 7.6, 48, 1, true), new THREE.MeshBasicMaterial({ color: ACC, transparent: true, opacity: 0.05, blending: ADD, depthWrite: false, side: THREE.DoubleSide }));
  beam.position.y = 4.3; scene.add(beam);
  const stageLight = new THREE.PointLight(C(ACC), 40, 16, 2); stageLight.position.set(0, 2.2, 0); scene.add(stageLight);

  // center screen: reviews + delivered boosts
  // The jumbotron's reviews and its delivered feed. Both are passed in:
  // `jumbo` is this catalogue's own reviews (D.REVIEWS, filtered per ladder) and
  // `feed` is D.LIVE_FEED — which is four rows and nothing generates a fifth,
  // the same standing the homepage feed has.
  const jtReviews = (o.jumbo && o.jumbo.length) ? o.jumbo : [];
  const feed = o.feed || [];
  let feedOff = 0;
  const drawJT = (g, w, h) => {
    g.fillStyle = '#0c0a08'; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255,255,255,0.025)'; for (let y = 0; y < h; y += 4) g.fillRect(0, y, w, 1);
    g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    const page = feedOff % 2, idx = Math.floor(feedOff / 2);
    g.font = '500 26px "JetBrains Mono"'; g.fillStyle = ACC; g.fillText(page ? COPY.deliveredHead : COPY.reviewsHead, 48, 64);
    g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,0.7)';
    g.fillText(page ? COPY.closedLine : COPY.trustLine, w - 48, 64);
    g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(48, 88, w - 96, 2);
    g.textAlign = 'left';
    if (!page) {
      const r = jtReviews[idx % jtReviews.length];
      g.font = '600 40px "Barlow"'; g.fillStyle = ACC; g.fillText('★★★★★', 48, 150);
      g.font = '700 54px "Barlow Condensed"'; g.fillStyle = '#fff';
      const words = ('“' + r.q + '”').split(' '); let line = '', y = 220;
      words.forEach(wd => { const t = line ? line + ' ' + wd : wd; if (g.measureText(t).width > w - 96) { g.fillText(line, 48, y); line = wd; y += 62; } else line = t; });
      g.fillText(line, 48, y);
      g.fillStyle = r.c; g.fillRect(48, h - 74, 8, 34);
      g.font = '500 24px "JetBrains Mono"'; g.fillStyle = '#f3efe9'; g.fillText((r.g + ' · ' + r.climb).toUpperCase(), 70, h - 48);
      /* The two halves of this line share one row and were drawn without
         looking at each other: a long game name plus a long climb ran straight
         under "VERIFIED ORDER · EUW · YESTERDAY". The right half now takes
         only the room the left half leaves, shortest wording that fits. */
      const leftEnd = 70 + g.measureText((r.g + ' · ' + r.climb).toUpperCase()).width + 28;
      const tail = [ 'VERIFIED ORDER · ' + r.reg + ' · ' + r.d.toUpperCase(),
                     r.reg + ' · ' + r.d.toUpperCase(), r.d.toUpperCase() ]
        .find(t => w - 48 - g.measureText(t).width >= leftEnd);
      g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,0.6)';
      if (tail) g.fillText(tail, w - 48, h - 48);
    } else {
      feed.forEach((f, i) => {
        const y = 156 + i * 84;
        g.textAlign = 'left'; g.fillStyle = f.c; g.fillRect(48, y - 34, 6, 44);
        g.font = '500 24px "JetBrains Mono"'; g.fillText(f.g, 68, y);
        g.font = '700 50px "Barlow Condensed"'; g.fillStyle = '#fff'; g.fillText((f.a + '  →  ' + f.b).toUpperCase(), 160, y + 4);
        g.textAlign = 'right'; g.font = '500 22px "JetBrains Mono"'; g.fillStyle = '#5cff9d'; g.fillText('✓ DELIVERED', w - 48, y - 12);
        g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillText(f.who + ' · ' + f.reg + ' · ' + f.ago, w - 48, y + 16);
      });
    }
    g.textAlign = 'center'; g.font = '500 20px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.45)';
    g.fillText('CLICK TO READ ALL', w / 2, h - 14);
    g.strokeStyle = ACC; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
  };
  const jtTex = tex(1024, 512, drawJT);
  const jtScreen = new THREE.MeshBasicMaterial({ map: jtTex, color: C('#ffffff').multiplyScalar(0.85) });
  const jt = new THREE.Mesh(new THREE.BoxGeometry(8.4, 4.2, 8.4), [jtScreen, jtScreen, darker, darker, jtScreen, jtScreen]);
  jt.position.y = 8.6; jt.userData.interact = 'reviews'; scene.add(jt);
  jt.add(new THREE.LineSegments(new THREE.EdgesGeometry(jt.geometry), new THREE.LineBasicMaterial({ color: C(ACC).multiplyScalar(2) })));

  // outer wall & ceiling
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(32, 32, 15, 96, 1, true), new THREE.MeshStandardMaterial({ color: 0x0c0a09, roughness: 0.9, side: THREE.BackSide }));
  wall.position.y = 7.5; scene.add(wall);
  for (let i = 0; i < 28; i++) {
    const a = (i / 28) * Math.PI * 2;
    const s = new THREE.Mesh(new THREE.BoxGeometry(0.14, 9, 0.14), neon(i % 2 ? '#c4501c' : ACC, i % 2 ? 1.6 : 1.4));
    s.position.set(Math.cos(a) * 31.7, 6, Math.sin(a) * 31.7); scene.add(s);
  }
  [1.2, 10.8].forEach(y => { const t = new THREE.Mesh(new THREE.TorusGeometry(31.6, 0.05, 6, 200), neon('#c4501c', 1.8)); t.rotation.x = Math.PI / 2; t.position.y = y; scene.add(t); });
  const truss = new THREE.Mesh(new THREE.TorusGeometry(21, 0.12, 8, 160), neon('#ffd9bf', 0.9)); truss.rotation.x = Math.PI / 2; truss.position.y = 13; scene.add(truss);
  const ceil = new THREE.Mesh(new THREE.CircleGeometry(32, 64), darker); ceil.rotation.x = Math.PI / 2; ceil.position.y = 15; scene.add(ceil);

  // particles
  const PN = 500, pPos = new Float32Array(PN * 3);
  for (let i = 0; i < PN; i++) { const r = Math.sqrt(Math.random()) * 30, a = Math.random() * Math.PI * 2; pPos[i * 3] = Math.cos(a) * r; pPos[i * 3 + 1] = Math.random() * 13; pPos[i * 3 + 2] = Math.sin(a) * r; }
  const pGeo = new THREE.BufferGeometry(); pGeo.setAttribute('position', new THREE.BufferAttribute(pPos, 3));
  const particles = new THREE.Points(pGeo, new THREE.PointsMaterial({ size: 0.07, color: 0xffb27a, transparent: true, opacity: 0.7, blending: ADD, depthWrite: false }));
  scene.add(particles);

  // booths
  const climbs = {}, climbKeys = {};
  // The two figures on every booth screen. Read off D.STATS by gen_data.py —
  // the handoff types 4.9 / 12,400+ and flags both as invented.
  const brand = o.brand || { score: '', clients: '' };
  const booths = [], interacts = [], colliders = [], pickables = [], chevrons = [], bursts = [];
  /* ── the agents, as people ─────────────────────────────────────────────
     One figure per booth and Nova behind the counter. They are the only
     characters in the arena besides the player, so they are built from the
     same primitives the avatar is — a capsule body, a sphere head — and
     differ by the JACKET, which takes the game's own colour. A per-agent
     palette (which the handoff ships) would be a second colour per game and
     exactly the drift the catalogue note warns about. */
  const npcSkin = new THREE.MeshStandardMaterial({ color: 0xb9805f, roughness: 0.7 });
  const npcCloth = new THREE.MeshStandardMaterial({ color: 0x15120f, roughness: 0.75 });
  const npcTmp = new THREE.Vector3();
  const npcs = [];
  const npcBubbleTex = tex(256, 128, (g, w, h) => {
    g.fillStyle = '#fff'; rr(g, 8, 8, w - 16, h - 36, 40); g.fill();
    g.beginPath(); g.moveTo(w / 2 - 18, h - 30); g.lineTo(w / 2, h - 6); g.lineTo(w / 2 + 18, h - 30); g.fill();
    g.fillStyle = '#0b0a09';
    [-56, 0, 56].forEach(dx => { g.beginPath(); g.arc(w / 2 + dx, (h - 28) / 2 + 4, 14, 0, Math.PI * 2); g.fill(); });
  });

  function makeNPC(parent, id, x, z, rotY, color, tagText, badge, lines) {
    const npc = new THREE.Group();
    npc.position.set(x, 0.2, z); npc.rotation.y = rotY; npc.scale.setScalar(1.08);
    parent.add(npc);
    /* The id the click resolves to. pick() walks UP from the hit mesh to the
       first ancestor carrying `interact`, so this one is found before the
       booth's own — which is what makes the person clickable separately from
       the booth they stand at. */
    npc.userData.interact = 'chat:' + id;
    const jacket = new THREE.MeshStandardMaterial({ color: C(color), roughness: 0.55, metalness: 0.05 });
    const nb = new THREE.Group(); npc.add(nb);
    const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.31, 0.5, 6, 16), jacket); torso.position.y = 1.35; nb.add(torso);
    const zip = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.62, 0.02), npcCloth); zip.position.set(0, 1.36, 0.31); nb.add(zip);
    const collar = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.05, 8, 24), npcCloth); collar.rotation.x = Math.PI / 2; collar.position.y = 1.78; nb.add(collar);
    const badgeTex = tex(256, 160, (g, w, h) => {
      g.fillStyle = '#0b0a09'; rr(g, 6, 6, w - 12, h - 12, 22); g.fill();
      g.strokeStyle = '#fff'; g.lineWidth = 6; g.stroke();
      g.font = '800 ' + (badge.length > 3 ? 64 : 92) + 'px "Barlow Condensed"';
      g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff';
      g.fillText(badge, w / 2, h / 2 + 6);
    });
    const bd = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.125), new THREE.MeshBasicMaterial({ map: badgeTex }));
    bd.position.set(0.15, 1.5, 0.315); bd.rotation.y = 0.3; nb.add(bd);
    const nLimb = (r, len, lx, ly, mat, hand) => {
      const p = new THREE.Group(); p.position.set(lx, ly, 0); nb.add(p);
      const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 4, 12), mat);
      m.position.y = -(len / 2 + r * 0.6); p.add(m);
      if (hand) { const hd = new THREE.Mesh(new THREE.SphereGeometry(r * 1.1, 12, 8), npcSkin); hd.position.y = -(len + r * 1.5); p.add(hd); }
      return p;
    };
    nLimb(0.11, 0.55, -0.14, 0.92, npcCloth); nLimb(0.11, 0.55, 0.14, 0.92, npcCloth);
    const armL = nLimb(0.085, 0.45, -0.42, 1.62, jacket, true);
    const armR = nLimb(0.085, 0.45, 0.42, 1.62, jacket, true);
    armL.rotation.z = -0.12; armR.rotation.z = 0.12;
    const head = new THREE.Group(); head.position.y = 2.0; nb.add(head);
    head.add(new THREE.Mesh(new THREE.SphereGeometry(0.22, 24, 16), npcSkin));
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.235, 24, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), jacket);
    cap.position.y = 0.02; head.add(cap);
    const brim = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.025, 0.2), jacket); brim.position.set(0, 0.06, 0.22); head.add(brim);
    [-1, 1].forEach(sx => {
      const e = new THREE.Mesh(new THREE.SphereGeometry(0.026, 10, 8), npcCloth); e.position.set(0.075 * sx, -0.01, 0.2); head.add(e);
      const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.08, 0.07, 16), neon(color, 2.4));
      cup.rotation.z = Math.PI / 2; cup.position.set(0.24 * sx, -0.01, 0); head.add(cup);
    });
    const mic = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.018, 0.2), npcCloth);
    mic.position.set(-0.2, -0.09, 0.1); mic.rotation.y = -0.5; head.add(mic);
    const tip = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 8), neon(color, 3));
    tip.position.set(-0.15, -0.09, 0.19); head.add(tip);

    const tagTex = tex(1024, 160, (g, w, h) => {
      g.fillStyle = 'rgba(11,10,9,0.85)'; rr(g, 60, 10, w - 120, h - 20, 70); g.fill();
      g.font = '700 80px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillStyle = '#fff'; g.fillText(tagText, w / 2, h / 2 + 4);
    });
    const tag = new THREE.Sprite(new THREE.SpriteMaterial({ map: tagTex, transparent: true, depthWrite: false }));
    tag.raycast = () => {}; tag.position.y = 2.62; tag.scale.set(1.9, 0.3, 1); npc.add(tag);

    const bubble = new THREE.Sprite(new THREE.SpriteMaterial({ map: npcBubbleTex, transparent: true, depthWrite: false }));
    bubble.raycast = () => {}; bubble.position.y = 2.98; bubble.scale.set(0.5, 0.25, 1); bubble.visible = false; npc.add(bubble);

    let line = 0;
    /* ⚠ DARK, and that is not a taste. The handoff draws this card WHITE, and
       white is the one thing that cannot survive this scene: the renderer runs
       an UnrealBloom pass, a full-white surface blows straight through its
       threshold, and the glow eats the dark text sitting on it — the card
       arrives as a glowing smear with the words barely in it. Every other
       readable surface in this arena is a dark ground with light type for the
       same reason. One line, a dot in the agent's colour, and a chevron that
       says it can be pressed. */
    const drawSay = (g, w, h) => {
      const bh = h - 26;
      g.fillStyle = 'rgba(12,10,9,.96)'; rr(g, 4, 4, w - 8, bh, 30); g.fill();
      g.strokeStyle = 'rgba(255,255,255,.2)'; g.lineWidth = 3; g.stroke();
      // the tail is filled after the stroke so it covers the border it meets
      g.beginPath();
      g.moveTo(w / 2 - 20, bh); g.lineTo(w / 2, h - 4); g.lineTo(w / 2 + 20, bh);
      g.closePath(); g.fillStyle = 'rgba(12,10,9,.96)'; g.fill();
      g.fillStyle = color;
      g.beginPath(); g.arc(44, 4 + bh / 2, 11, 0, Math.PI * 2); g.fill();
      g.textAlign = 'left'; g.textBaseline = 'middle';
      let fs = 50;
      do { g.font = '700 ' + fs + 'px "Barlow Condensed"'; fs -= 2; }
      while (g.measureText(lines[line].toUpperCase()).width > w - 150 && fs > 26);
      g.fillStyle = '#f3efe9'; g.fillText(lines[line].toUpperCase(), 70, 4 + bh / 2 + 2);
      g.font = '700 46px "Barlow Condensed"'; g.textAlign = 'right'; g.fillStyle = color;
      g.fillText('\u203a', w - 36, 4 + bh / 2 + 1);
    };
    const sayTex = tex(640, 150, drawSay);
    const say = new THREE.Sprite(new THREE.SpriteMaterial({ map: sayTex, transparent: true, depthWrite: false }));
    say.raycast = () => {}; say.position.y = 3.2; say.scale.set(1.7, 0.4, 1); say.visible = false; npc.add(say);
    /* ⚠ A Sprite cannot be raycast here (the pointer raycaster carries no
       camera and would throw), and every sprite in this file is opted out of
       picking for that reason. The bubble still has to be CLICKABLE, so an
       invisible plane sits where it does and takes the hit. */
    const sayHit = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.4), new THREE.MeshBasicMaterial({ visible: false }));
    sayHit.position.y = 3.2; npc.add(sayHit);

    const nextLine = () => { line = (line + 1) % lines.length; redraw(sayTex, drawSay); };
    const n = { id, npc, nb, head, armL, armR, bubble, say, sayHit, nextLine,
      sayT: Math.random() * 4, talk: false, wasNear: false, ph: Math.random() * 6,
      gest: null, gT: 0, gNext: 1 + Math.random() * 3 };
    npcs.push(n);
    return n;
  }

  /* A person is a post you cannot walk through. The booth and kiosk
     colliders are stored in their own local space with a matrix; a standing
     figure is simpler as a world-space circle, the way a mystery box is. */
  function npcCollider(parent, x, z) {
    parent.updateMatrixWorld(true);
    const w = new THREE.Vector3(x, 0, z).applyMatrix4(parent.matrixWorld);
    colliders.push({
      mat: new THREE.Matrix4().makeTranslation(w.x, 0, w.z),
      inv: new THREE.Matrix4().makeTranslation(-w.x, 0, -w.z),
      boxes: [], circles: [{ cx: 0, cz: 0, r: 0.5 }],
    });
  }

  const R = 19;
  games.forEach((gm, i) => {
    /* ⚠ The first two games in the catalogue face the player on arrival.
       The avatar spawns looking toward 180°, so the two slots flanking it
       (150° and 210°) are the first thing anybody sees — and they held
       whatever happened to sit third and fourth in the list, which was
       Marvel Rivals and Teamfight Tactics. League and Valorant are the two
       the shop actually runs on, and the ad spend points at them, so the
       ring is offset two slots to put them there. Everything else hangs off
       this group, so the aisles, the NPCs and the dock follow it. */
    const a = Math.PI / 6 + ((i + 2) * Math.PI) / 3;
    const col = gm.color;
    const grp = new THREE.Group(); grp.position.set(Math.cos(a) * R, 0, Math.sin(a) * R); scene.add(grp); grp.lookAt(0, 0, 0);
    grp.userData.interact = gm.id;
    const box = (w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); grp.add(m); return m; };
    box(8, 0.2, 5.6, dark, 0, 0.1, 0);
    box(8, 0.05, 0.05, neon(col, 3), 0, 0.2, 2.8);
    box(8.4, 5.2, 0.4, dark, 0, 2.6, -2.6);
    const drawBooth = (g, w, h) => {
      const cl = climbs[gm.id];
      g.fillStyle = '#0c0a08'; g.fillRect(0, 0, w, h);
      const grd = g.createRadialGradient(w * 0.15, 0, 0, w * 0.15, 0, w * 0.95); grd.addColorStop(0, hexA(col, cl ? 0.4 : 0.26)); grd.addColorStop(1, 'rgba(0,0,0,0)');
      g.fillStyle = grd; g.fillRect(0, 0, w, h);
      g.fillStyle = 'rgba(255,255,255,0.025)'; for (let y = 0; y < h; y += 4) g.fillRect(0, y, w, 1);
      g.textBaseline = 'alphabetic';
      const goal = (cl ? cl.goal : gm.name).toUpperCase();
      const when = cl ? (/day/i.test(cl.eta) ? 'IN ' + cl.eta.toUpperCase() : cl.eta.toUpperCase()) : 'BOOSTS FROM $' + gm.from;
      g.textAlign = 'left'; g.font = '500 28px "JetBrains Mono"'; g.fillStyle = col; g.fillText(cl ? gm.name.toUpperCase() : `BOOTH 0${i + 1}`, 56, 72);
      g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,0.7)'; g.fillText(cl ? '● LIVE QUOTE' : '', w - 56, 72);
      g.textAlign = 'left'; g.font = '500 28px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.65)'; g.fillText(cl ? (cl.label || 'YOUR DESIRED RANK') : 'PRESS E OR CLICK TO START', 56, 128);
      let fs = 150; do { g.font = `800 ${fs}px "Barlow Condensed"`; fs -= 4; } while (g.measureText(goal).width > w - 112 && fs > 40);
      g.fillStyle = '#fff'; g.fillText(goal, 52, 262);
      g.font = '700 58px "Barlow Condensed"'; g.fillStyle = col; g.fillText(when, 56, 330);
      const bw = (w - 112 - 16) / 2, by = 372, bh = 120;
      [[56, brand.score, 'REVIEW SCORE', true], [56 + bw + 16, brand.clients, 'SATISFIED CLIENTS', false]].forEach(([x, val, lab, stars]) => {
        g.fillStyle = 'rgba(255,255,255,0.05)'; rr(g, x, by, bw, bh, 16); g.fill();
        g.strokeStyle = hexA(col, 0.35); g.lineWidth = 2; g.stroke();
        g.textAlign = 'left'; g.font = '500 23px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillText(lab, x + 26, by + 38);
        g.font = '800 58px "Barlow Condensed"'; g.fillStyle = '#fff'; g.fillText(val, x + 24, by + 98);
        if (stars) { const vw2 = g.measureText(val).width; g.font = '600 26px "Barlow"'; g.fillStyle = ACC; g.fillText('★★★★★', x + 24 + vw2 + 16, by + 90); }
      });
      g.strokeStyle = col; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
    };
    const screenTex = tex(1024, 528, drawBooth);
    const screen = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 3.7), new THREE.MeshBasicMaterial({ map: screenTex, color: C('#ffffff').multiplyScalar(0.82) }));
    screen.position.set(0, 3.0, -2.38); grp.add(screen);
    const fr = neon(col, 3);
    box(0.12, 5.4, 0.12, fr, -4.25, 2.7, -2.35); box(0.12, 5.4, 0.12, fr, 4.25, 2.7, -2.35); box(8.62, 0.12, 0.12, fr, 0, 5.4, -2.35);
    box(0.25, 3.2, 2.4, dark, -4.1, 1.6, -1.3); box(0.25, 3.2, 2.4, dark, 4.1, 1.6, -1.3);
    box(0.06, 3, 0.06, fr, -3.95, 1.6, -0.1); box(0.06, 3, 0.06, fr, 3.95, 1.6, -0.1);
    
    
    const pivot = new THREE.Group(); pivot.position.set(0, 6.35, -2.35); pivot.visible = false;
    const hex = new THREE.Mesh(new THREE.CylinderGeometry(0.78, 0.78, 0.16, 6), [neon(col, 2), darker, darker]); hex.rotation.x = Math.PI / 2; pivot.add(hex);
    const letterTex = tex(256, 256, (g, w, h) => { g.font = '800 190px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText(gm.letter, w / 2, h / 2 + 10); });
    const letterMat = new THREE.MeshBasicMaterial({ map: letterTex, color: C(col).multiplyScalar(2.2), transparent: true, depthWrite: false });
    const lf = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), letterMat); lf.position.z = 0.085; pivot.add(lf);
    const lb = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.1), letterMat); lb.position.z = -0.085; lb.rotation.y = Math.PI; pivot.add(lb);
    const light = new THREE.PointLight(C(col), 30, 14, 2); light.position.set(0, 4.6, 2.2); grp.add(light);
    /* ⚠ NO NAME SPRITE OVER THE BOOTH (the owner's call, 2026-12-11). A
       6.4-unit game name used to float above each one, directly over a
       screen that already opens on that same name — the booth said it twice,
       and on a phone the upper copy was cropped by the top of the view. */
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.85, 1.0, 48), new THREE.MeshBasicMaterial({ color: C(col).multiplyScalar(2), transparent: true, opacity: 0.35, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(0, 0.015, 3.6); grp.add(ring);
    const bb = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 3.2, 11, 32, 1, true), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.045, blending: ADD, depthWrite: false, side: THREE.DoubleSide }));
    bb.position.set(0, 6.5, 0.5); bb.visible = false;
    const lane = new THREE.Mesh(new THREE.PlaneGeometry(0.1, 8.5).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: C(col).multiplyScalar(1.5), transparent: true, opacity: 0.55 }));
    lane.position.set(Math.cos(a) * 10.8, 0.011, Math.sin(a) * 10.8); scene.add(lane); lane.lookAt(0, 0.011, 0);
    const beacon = new THREE.Mesh(new THREE.ConeGeometry(0.5, 0.9, 4), neon(col, 3)); beacon.rotation.x = Math.PI; beacon.position.set(0, 8.6, -2.35); grp.add(beacon);
    const pillar = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 7, 8, 1, true), new THREE.MeshBasicMaterial({ color: C(col).multiplyScalar(2), transparent: true, opacity: 0.4, blending: ADD, depthWrite: false }));
    pillar.position.set(0, 12.6, -2.35); grp.add(pillar);
    const chev = new THREE.Shape(); chev.moveTo(0, 0.38); chev.lineTo(0.42, -0.12); chev.lineTo(0.24, -0.12); chev.lineTo(0, 0.16); chev.lineTo(-0.24, -0.12); chev.lineTo(-0.42, -0.12); chev.closePath();
    const chevGeo = new THREE.ShapeGeometry(chev).rotateX(-Math.PI / 2);
    for (let k = 0; k < 4; k++) { const m = new THREE.Mesh(chevGeo, new THREE.MeshBasicMaterial({ color: C(col).multiplyScalar(2.2), transparent: true, opacity: 0, depthWrite: false })); scene.add(m); chevrons.push({ m, a, k }); }

    grp.updateMatrixWorld(true);
    booths.push({ id: gm.id, pivot, ring, light, i, beacon, screenTex, drawBooth });
    interacts.push({ id: gm.id, pos: new THREE.Vector3(0, 0, 3.6).applyMatrix4(grp.matrixWorld), face: new THREE.Vector3(0, 0, 0).applyMatrix4(grp.matrixWorld), color: col, letter: gm.letter, screen: new THREE.Vector3(0, 3.0, -2.38).applyMatrix4(grp.matrixWorld), normal: new THREE.Vector3(-Math.cos(a), 0, -Math.sin(a)) });
    colliders.push({
      mat: grp.matrixWorld.clone(), inv: grp.matrixWorld.clone().invert(),
      boxes: [{ cx: 0, cz: -2.6, hx: 4.2, hz: 0.2 }, { cx: -4.1, cz: -1.3, hx: 0.13, hz: 1.2 }, { cx: 4.1, cz: -1.3, hx: 0.13, hz: 1.2 }],
      circles: [], plat: { hx: 4, hz: 2.8, cz: 0, y: 0.2 },
    });
    /* The expert stands beside the booth screen, angled toward whoever
       walks up. The collider is what stops the player walking through a
       person, which reads worse in a shop than clipping a wall. */
    makeNPC(grp, gm.id, -3.0, 0.9, 0.45, col,
      ((gm.expert || "EXPERT") + " \u00b7 " + (gm.short || "") + " EXPERT").toUpperCase(),
      gm.short || "EB",
      ["Ask me about " + (gm.short || gm.name), "I'll plan your climb",
       "Quote in seconds", "Text me, I reply fast"]);
    npcCollider(grp, -3.0, 0.9);
    pickables.push(grp);
  });

  // cashier booth
  const kiosk = new THREE.Group(); kiosk.position.set(25, 0, 0); scene.add(kiosk); kiosk.lookAt(0, 0, 0); kiosk.userData.interact = 'checkout';
  {
    const box = (w, h, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); kiosk.add(m); return m; };
    box(8, 0.2, 5.6, dark, 0, 0.1, 0);
    box(8, 0.05, 0.05, neon(ACC, 3), 0, 0.2, 2.8);
    box(8.4, 5.2, 0.4, dark, 0, 2.6, -2.6);
    const fr = neon(ACC, 3);
    box(0.12, 5.4, 0.12, fr, -4.25, 2.7, -2.35); box(0.12, 5.4, 0.12, fr, 4.25, 2.7, -2.35); box(8.62, 0.12, 0.12, fr, 0, 5.4, -2.35);
    box(0.25, 3.2, 2.4, dark, -4.1, 1.6, -1.3); box(0.25, 3.2, 2.4, dark, 4.1, 1.6, -1.3);
    box(0.06, 3, 0.06, fr, -3.95, 1.6, -0.1); box(0.06, 3, 0.06, fr, 3.95, 1.6, -0.1);
    box(4.4, 1.0, 0.9, dark, 0, 0.7, 0.9);
    box(4.5, 0.06, 1.0, new THREE.MeshStandardMaterial({ color: 0x1f1a17, metalness: 0.9, roughness: 0.2 }), 0, 1.23, 0.9);
    box(4.4, 0.05, 0.05, neon(ACC, 3), 0, 1.0, 1.36);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.85, 1.0, 48), new THREE.MeshBasicMaterial({ color: C(ACC).multiplyScalar(2), transparent: true, opacity: 0.5, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(0, 0.215, 2.9); kiosk.add(ring);
    const l = new THREE.PointLight(C(ACC), 26, 14, 2); l.position.set(0, 4.6, 2.2); kiosk.add(l);
    const nameTex = tex(1024, 128, (g, w, h) => { g.font = '700 84px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText('CASHIER · CHECKOUT', w / 2, h / 2 + 4); });
    const nm = new THREE.Sprite(new THREE.SpriteMaterial({ map: nameTex, color: C(ACC).multiplyScalar(1.4), transparent: true, depthWrite: false }));
    nm.raycast = () => {}; nm.position.set(0, 6.3, -2.35); nm.scale.set(6.4, 0.8, 1); kiosk.add(nm);
    const chev = new THREE.Shape(); chev.moveTo(0, 0.38); chev.lineTo(0.42, -0.12); chev.lineTo(0.24, -0.12); chev.lineTo(0, 0.16); chev.lineTo(-0.24, -0.12); chev.lineTo(-0.42, -0.12); chev.closePath();
    const chevGeo = new THREE.ShapeGeometry(chev).rotateX(-Math.PI / 2);
    for (let k = 0; k < 4; k++) { const m = new THREE.Mesh(chevGeo, new THREE.MeshBasicMaterial({ color: C(ACC).multiplyScalar(2.2), transparent: true, opacity: 0, depthWrite: false })); scene.add(m); chevrons.push({ m, a: 0, k }); }
  }
  let cartN = 0, cartT = 0;
  let cash = { items: [], sub: '$0.00', disc: '', total: '$0.00', step: 'review', orderId: '' };
  const STEP = { review: 'STEP 1/3 · REVIEW', details: 'STEP 2/3 · DETAILS', payment: 'STEP 3/3 · PAYMENT', paid: 'COMPLETE' };
  const CTA = { review: 'REVIEW YOUR ORDER  →', details: 'ENTER YOUR DETAILS  →', payment: 'CONFIRM YOUR PAYMENT  →', paid: 'GG · ENJOY THE CLIMB' };
  const drawKiosk = (g, w, h) => {
    g.fillStyle = '#0c0a08'; g.fillRect(0, 0, w, h);
    const grd = g.createRadialGradient(w * 0.15, 0, 0, w * 0.15, 0, w * 0.95); grd.addColorStop(0, hexA(ACC, 0.3)); grd.addColorStop(1, 'rgba(0,0,0,0)');
    g.fillStyle = grd; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255,255,255,0.025)'; for (let y = 0; y < h; y += 4) g.fillRect(0, y, w, 1);
    g.textBaseline = 'alphabetic';
    g.font = '500 24px "JetBrains Mono"'; g.textAlign = 'left'; g.fillStyle = ACC; g.fillText(COPY.cashierHead, 56, 72);
    g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,0.7)'; g.fillText(STEP[cash.step] || '', w - 56, 72);
    g.textAlign = 'left';
    if (cash.step === 'paid') {
      g.font = '800 120px "Barlow Condensed"'; g.fillStyle = '#fff'; g.fillText('ORDER PLACED', 52, 210);
      g.font = '500 40px "JetBrains Mono"'; g.fillStyle = ACC; g.fillText(cash.orderId, 56, 280);
      g.font = '500 28px "Barlow"'; g.fillStyle = 'rgba(255,255,255,0.8)'; g.fillText(COPY.claimLine, 56, 350);
    } else if (!cash.items.length) {
      g.font = '800 104px "Barlow Condensed"'; g.fillStyle = '#fff'; g.fillText(COPY.emptyCart, 52, 210);
      g.font = '500 28px "Barlow"'; g.fillStyle = 'rgba(255,255,255,0.75)'; g.fillText(COPY.emptyHint, 56, 270);
    } else {
      cash.items.slice(0, 2).forEach((it, k) => {
        const y = 104 + k * 112;
        g.fillStyle = it.color; rr(g, 56, y, 8, 92, 3); g.fill();
        g.textAlign = 'left'; g.font = '500 20px "JetBrains Mono"'; g.fillStyle = it.color; g.fillText(it.short, 82, y + 22);
        g.font = '700 40px "Barlow Condensed"'; g.fillStyle = '#fff';
        let t = it.title.toUpperCase(); const full = t; while (g.measureText(t).width > w - 360 && t.length > 6) t = t.slice(0, -2);
        g.fillText(t === full ? t : t + '…', 82, y + 60);
        g.textAlign = 'right'; g.font = '700 40px "Barlow Condensed"'; g.fillText(it.price, w - 56, y + 60);
        g.textAlign = 'left'; g.font = '500 19px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.62)';
        let ad = 'ADD-ONS: ' + it.addons.toUpperCase(); while (g.measureText(ad).width > w - 480 && ad.length > 10) ad = ad.slice(0, -2);
        g.fillText(ad, 82, y + 90);
        g.textAlign = 'right'; g.fillStyle = ACC; g.fillText('DELIVERY ' + it.eta.toUpperCase(), w - 56, y + 90);
        g.textAlign = 'left';
      });
      if (cash.items.length > 2) { g.font = '500 20px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillText('+' + (cash.items.length - 2) + ' MORE IN CART', 82, 332); }
      g.fillStyle = 'rgba(255,255,255,0.14)'; g.fillRect(56, 340, w - 112, 2);
      g.font = '500 22px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.65)';
      g.fillText(cash.items.length + ' ITEM' + (cash.items.length > 1 ? 'S' : '') + ' · SUBTOTAL ' + cash.sub, 56, 380);
      if (cash.disc) { g.fillStyle = ACC; g.fillText((cash.discLabel || 'DISCOUNT') + ' · −' + cash.disc, 56, 414); }
      g.textAlign = 'right'; g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillText('TOTAL', w - 56, 372);
      g.font = '800 72px "Barlow Condensed"'; g.fillStyle = ACC; g.fillText(cash.total, w - 56, 432); g.textAlign = 'left';
    }
    g.fillStyle = hexA(ACC, 0.5); g.fillRect(56, h - 76, w - 112, 2);
    g.font = '700 34px "Barlow Condensed"'; g.fillStyle = ACC; g.fillText(CTA[cash.step] || '', 56, h - 28);
    g.textAlign = 'right'; g.font = '500 20px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillText('SSL · MONEY-BACK GUARANTEE', w - 56, h - 32);
    g.strokeStyle = ACC; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
  };
  const kTex = tex(1024, 528, drawKiosk);
  const sign = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 3.7), new THREE.MeshBasicMaterial({ map: kTex, color: C('#ffffff').multiplyScalar(0.82) }));
  sign.position.set(0, 3.0, -2.38); kiosk.add(sign);
  kiosk.updateMatrixWorld(true);
  interacts.push({ id: 'checkout', pos: new THREE.Vector3(0, 0, 2.9).applyMatrix4(kiosk.matrixWorld), face: new THREE.Vector3(0, 0, -2.4).applyMatrix4(kiosk.matrixWorld), color: ACC, letter: '$', screen: new THREE.Vector3(0, 3.0, -2.38).applyMatrix4(kiosk.matrixWorld), normal: new THREE.Vector3(-1, 0, 0) });
  colliders.push({ mat: kiosk.matrixWorld.clone(), inv: kiosk.matrixWorld.clone().invert(),
    boxes: [{ cx: 0, cz: -2.6, hx: 4.2, hz: 0.2 }, { cx: -4.1, cz: -1.3, hx: 0.13, hz: 1.2 }, { cx: 4.1, cz: -1.3, hx: 0.13, hz: 1.2 }, { cx: 0, cz: 0.9, hx: 2.25, hz: 0.5 }],
    circles: [], plat: { hx: 4, hz: 2.8, cz: 0, y: 0.2 } });
  makeNPC(kiosk, "checkout", 3.0, 0.9, -0.45, ACC,
    ((o.nova && o.nova.name) || "NOVA").toUpperCase() + " \u00b7 "
      + ((o.nova && o.nova.role) || "CASHIER").toUpperCase(), "EB",
    ["Questions? Text me", "I can apply your discount",
     "Ready to check out?", "Ask me about safety"]);
  npcCollider(kiosk, 3.0, 0.9);
  pickables.push(kiosk, jt);
  const ABBR = { checkout: 'PAY', reviews: '★', mystery: '?', mystery2: '?', mystery3: '?' };
  games.forEach(gm => { ABBR[gm.id] = gm.abbr || gm.id.toUpperCase(); });
  // mystery boxes
  const qTex = tex(256, 256, (g, w, hh) => {
    g.fillStyle = '#1a120c'; g.fillRect(0, 0, w, hh);
    g.strokeStyle = ACC; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, hh - 14);
    g.fillStyle = ACC; g.fillRect(w / 2 - 14, 0, 28, hh);
    g.font = '800 150px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText('?', w / 2, hh / 2 + 8);
  });
  const mbTagTex = tex(1024, 128, (g, w, hh) => { g.font = '700 80px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText(COPY.mysteryTag, w / 2, hh / 2 + 4); });
  const boxes = [];
  [['mystery', 180]].forEach(([id, deg], bi) => {
    const ang = deg * Math.PI / 180, R0 = 12, px = Math.cos(ang) * R0, pz = Math.sin(ang) * R0;
    const mb = new THREE.Group(); mb.position.set(px, 0, pz); scene.add(mb); mb.userData.interact = id;
    const ped = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 1.1, 0.7, 8), dark); ped.position.y = 0.35; mb.add(ped);
    const pr = new THREE.Mesh(new THREE.TorusGeometry(0.92, 0.04, 8, 48), neon(ACC, 3)); pr.rotation.x = Math.PI / 2; pr.position.y = 0.71; mb.add(pr);
    const mat = new THREE.MeshBasicMaterial({ map: qTex, color: C('#ffffff').multiplyScalar(1.1) });
    const cube = new THREE.Mesh(new THREE.BoxGeometry(1.3, 1.3, 1.3), mat); cube.position.y = 1.9; mb.add(cube);
    cube.add(new THREE.LineSegments(new THREE.EdgesGeometry(cube.geometry), new THREE.LineBasicMaterial({ color: C(ACC).multiplyScalar(2.5) })));
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 1.2, 9, 24, 1, true), new THREE.MeshBasicMaterial({ color: ACC, transparent: true, opacity: 0.08, blending: ADD, depthWrite: false, side: THREE.DoubleSide }));
    beam.position.y = 5; beam.raycast = () => {}; mb.add(beam);
    const ring = new THREE.Mesh(new THREE.RingGeometry(1.5, 1.65, 48), new THREE.MeshBasicMaterial({ color: C(ACC).multiplyScalar(2), transparent: true, opacity: 0.5, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.position.y = 0.015; mb.add(ring);
    const light = new THREE.PointLight(C(ACC), 18, 9, 2); light.position.y = 2.6; mb.add(light);
    const tag = new THREE.Sprite(new THREE.SpriteMaterial({ map: mbTagTex, color: C(ACC).multiplyScalar(1.3), transparent: true, depthWrite: false }));
    tag.raycast = () => {}; tag.position.y = 3.4; tag.scale.set(4.4, 0.55, 1); mb.add(tag);
    const ip = 2.1 / R0;
    interacts.push({ id, pos: new THREE.Vector3(px - px * ip, 0, pz - pz * ip), face: new THREE.Vector3(px, 0, pz), color: ACC, letter: '?' });
    colliders.push({ mat: new THREE.Matrix4().makeTranslation(px, 0, pz), inv: new THREE.Matrix4().makeTranslation(-px, 0, -pz), boxes: [], circles: [{ cx: 0, cz: 0, r: 1.1 }] });
    pickables.push(mb);
    boxes.push({ id, cube, mat, beam, ring, light, tag, claimed: false, i: bi });
  });

  // reviews wall
  const rv = new THREE.Group(); rv.position.set(-25, 0, 0); scene.add(rv); rv.lookAt(0, 0, 0); rv.userData.interact = 'reviews';
  {
    const box = (w, hh, d, mat, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, hh, d), mat); m.position.set(x, y, z); rv.add(m); return m; };
    box(10, 0.2, 5.6, dark, 0, 0.1, 0);
    box(10, 0.05, 0.05, neon(ACC, 3), 0, 0.2, 2.8);
    box(10.4, 6.2, 0.4, dark, 0, 3.1, -2.6);
    const fr = neon(ACC, 3);
    box(0.12, 6.4, 0.12, fr, -5.25, 3.2, -2.35); box(0.12, 6.4, 0.12, fr, 5.25, 3.2, -2.35); box(10.62, 0.12, 0.12, fr, 0, 6.4, -2.35);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.85, 1.0, 48), new THREE.MeshBasicMaterial({ color: C(ACC).multiplyScalar(2), transparent: true, opacity: 0.5, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(0, 0.215, 2.9); rv.add(ring);
    const l = new THREE.PointLight(C(ACC), 24, 14, 2); l.position.set(0, 5, 2.2); rv.add(l);
    const nameTex = tex(1024, 128, (g, w, hh) => { g.font = '700 84px "Barlow Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText(COPY.wallTitle, w / 2, hh / 2 + 4); });
    const nm = new THREE.Sprite(new THREE.SpriteMaterial({ map: nameTex, color: C(ACC).multiplyScalar(1.4), transparent: true, depthWrite: false }));
    nm.raycast = () => {}; nm.position.set(0, 7.3, -2.35); nm.scale.set(6.4, 0.8, 1); rv.add(nm);
  }
  let rvIdx = 0, rvT = 0;
  const drawRV = (g, w, hh) => {
    g.fillStyle = '#0c0a08'; g.fillRect(0, 0, w, hh);
    const grd = g.createRadialGradient(w * 0.15, 0, 0, w * 0.15, 0, w * 0.95); grd.addColorStop(0, hexA(ACC, 0.22)); grd.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = grd; g.fillRect(0, 0, w, hh);
    g.fillStyle = 'rgba(255,255,255,0.025)'; for (let y = 0; y < hh; y += 4) g.fillRect(0, y, w, 1);
    g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    const score = String(brand.score || '').split('/')[0].trim();
    g.font = '800 84px "Barlow Condensed"'; g.fillStyle = '#fff'; g.fillText(score, 56, 112);
    const sw = g.measureText(score).width; g.font = '600 40px "Barlow"'; g.fillStyle = ACC; g.fillText('★★★★★', 56 + sw + 18, 104);
    g.font = '500 24px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.65)'; g.fillText(COPY.wallMeta, 58, 150);
    g.textAlign = 'right'; g.fillText((rvIdx + 1) + ' / ' + jtReviews.length, w - 56, 104);
    g.textAlign = 'left'; g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(56, 180, w - 112, 2);
    const r = jtReviews[rvIdx];
    g.font = '700 56px "Barlow Condensed"'; g.fillStyle = '#fff';
    const words = ('“' + r.q + '”').split(' '); let line = '', y = 262;
    words.forEach(wd => { const t = line ? line + ' ' + wd : wd; if (g.measureText(t).width > w - 112) { g.fillText(line, 56, y); line = wd; y += 64; } else line = t; });
    g.fillText(line, 56, y);
    g.fillStyle = r.c; g.fillRect(56, hh - 110, 8, 40);
    g.font = '700 34px "Barlow Condensed"'; g.fillStyle = '#fff'; g.fillText((r.climb).toUpperCase(), 80, hh - 78);
    g.font = '500 22px "JetBrains Mono"'; g.fillStyle = 'rgba(255,255,255,0.6)'; g.fillText((r.g + ' · ' + r.reg + ' · VERIFIED ORDER · ' + r.d).toUpperCase(), 80, hh - 46);
    jtReviews.forEach((_, i) => { g.fillStyle = i === rvIdx ? ACC : 'rgba(255,255,255,0.25)'; g.beginPath(); g.arc(w - 56 - (jtReviews.length - 1 - i) * 26, hh - 60, 7, 0, Math.PI * 2); g.fill(); });
    g.strokeStyle = ACC; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, hh - 6);
  };
  const rvTex = tex(1280, 704, drawRV);
  const rvScreen = new THREE.Mesh(new THREE.PlaneGeometry(9.2, 5.06), new THREE.MeshBasicMaterial({ map: rvTex, color: C('#ffffff').multiplyScalar(0.85) }));
  rvScreen.position.set(0, 3.45, -2.38); rv.add(rvScreen);
  rv.updateMatrixWorld(true);
  interacts.push({ id: 'reviews', pos: new THREE.Vector3(0, 0, 2.9).applyMatrix4(rv.matrixWorld), face: new THREE.Vector3(0, 0, -2.4).applyMatrix4(rv.matrixWorld), color: ACC, letter: '★', screen: new THREE.Vector3(0, 3.45, -2.38).applyMatrix4(rv.matrixWorld), normal: new THREE.Vector3(1, 0, 0), wide: true });
  colliders.push({ mat: rv.matrixWorld.clone(), inv: rv.matrixWorld.clone().invert(), boxes: [{ cx: 0, cz: -2.6, hx: 5.2, hz: 0.2 }], circles: [], plat: { hx: 5, hz: 2.8, cz: 0, y: 0.2 } });
  pickables.push(rv);
  interacts.forEach(it => { const r = Math.hypot(it.pos.x, it.pos.z); if (r < 15) { it.approach = null; return; } it.approach = new THREE.Vector3(it.pos.x / r * 12.5, 0, it.pos.z / r * 12.5); });

  // target marker
  const marker = new THREE.Mesh(new THREE.RingGeometry(0.3, 0.4, 32), new THREE.MeshBasicMaterial({ color: C(ACC).multiplyScalar(2), transparent: true, opacity: 0.8, side: THREE.DoubleSide }));
  marker.rotation.x = -Math.PI / 2; marker.visible = false; scene.add(marker);

  // avatar
  const avatar = new THREE.Group(); scene.add(avatar);
  const body = new THREE.Group(); avatar.add(body);
  /* ⚠ THE PLAYER IS THE ONE FIGURE THAT CANNOT TAKE A COLOUR, AND THAT IS
     WHY IT WENT BLACK. Every booth bot wears its game's colour (`jacket`
     above); the player belongs to no booth, so the suit was set to a near-
     black 0x221d1a at metalness 0.35 — darker than the hemisphere light's
     own floor, and metal enough to mirror a room that is mostly void. It
     rendered as a silhouette with four glowing strips on it, which is what
     a player standing anywhere but inside a booth's pool of light saw.

     A mid graphite is the fix rather than a colour: it is still "not a
     booth", but the warm hemisphere and the booths' point lights have
     something to shade. Metalness drops to 0.12 for the reason the batch-3
     films learned the hard way — a high-metal surface with no environment
     map reflects nothing and renders flat. The ember stripe, visor, cups
     and soles are untouched; they were never the problem. */
  const suit = new THREE.MeshStandardMaterial({ color: 0x8d8792, roughness: 0.52, metalness: 0.12 });
  const gl = neon(GLOW, 2.6);
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.5, 6, 16), suit); torso.position.y = 1.35; body.add(torso);
  const stripe = new THREE.Mesh(new THREE.TorusGeometry(0.305, 0.025, 6, 32), gl); stripe.rotation.x = Math.PI / 2; stripe.position.y = 1.3; body.add(stripe);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.24, 24, 16), suit); head.position.y = 2.0; body.add(head);
  const visor = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.09, 0.12), gl); visor.position.set(0, 2.02, 0.19); body.add(visor);
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.03, 8, 24, Math.PI), suit); band.position.y = 2.0; body.add(band);
  [-1, 1].forEach(sx => { const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.07, 16), gl); cup.rotation.z = Math.PI / 2; cup.position.set(0.27 * sx, 2.0, 0); body.add(cup); });
  const pack = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.45, 0.16), suit); pack.position.set(0, 1.42, -0.32); body.add(pack);
  const packL = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.32, 0.02), gl); packL.position.set(0, 1.42, -0.41); body.add(packL);
  function limb(r, len, x, y, footGlow) {
    const p = new THREE.Group(); p.position.set(x, y, 0); body.add(p);
    const m = new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 4, 12), suit); m.position.y = -(len / 2 + r * 0.6); p.add(m);
    if (footGlow) { const f = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.05, 0.3), gl); f.position.set(0, -(len + r * 1.6), 0.05); p.add(f); }
    return p;
  }
  const legL = limb(0.11, 0.55, -0.14, 0.92, true), legR = limb(0.11, 0.55, 0.14, 0.92, true);
  const armL = limb(0.085, 0.45, -0.42, 1.62), armR = limb(0.085, 0.45, 0.42, 1.62);
  const blob = new THREE.Mesh(new THREE.CircleGeometry(0.55, 32), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.55, depthWrite: false }));
  blob.rotation.x = -Math.PI / 2; blob.position.y = 0.02; avatar.add(blob);

  /* ── what the avatar says ──────────────────────────────────────────────
     A Sprite parented to the avatar, so it follows the walk and faces the
     camera for free — a DOM bubble would have to project the avatar's world
     position every frame and would sit over the sheet rather than in the
     room. `depthTest:false` keeps it readable when the avatar is standing
     inside a booth's glow. */
  const sayTex = tex(1024, 320, () => {});
  const sayMat = new THREE.SpriteMaterial({ map: sayTex, transparent: true, opacity: 0, depthWrite: false, depthTest: false });
  const sayS = new THREE.Sprite(sayMat);
  sayS.raycast = () => {}; sayS.visible = false; sayS.renderOrder = 20;
  sayS.scale.set(3.4, 1.0625, 1); sayS.position.y = 2.86; avatar.add(sayS);
  let sayAt = -99, saySecs = 3.4;
  function drawSay(text) {
    redraw(sayTex, (g, w, h) => {
      g.font = '700 56px "Barlow", system-ui, sans-serif';
      /* Up to two lines, broken at whichever space leaves the halves most
         even. A greedy fill puts one orphan word on line two, which reads as
         a mistake rather than as a line break. */
      const maxW = w - 140;
      let lines = [text];
      if (g.measureText(text).width > maxW) {
        const p = text.split(' ');
        let best = null;
        for (let i = 1; i < p.length; i++) {
          const a = p.slice(0, i).join(' '), b = p.slice(i).join(' ');
          const sc = Math.max(g.measureText(a).width, g.measureText(b).width);
          if (!best || sc < best.sc) best = { a, b, sc };
        }
        if (best) lines = [best.a, best.b];
      }
      const lh = 64;
      const wide = Math.max.apply(null, lines.map(function (l) { return g.measureText(l).width; }));
      const bw = Math.min(w - 16, wide + 96);
      const bh = 46 + lines.length * lh;
      /* Bottom-anchored: the tail tip sits at a fixed place in the canvas and
         the bubble grows UPWARD, so a two-line line does not move the point
         of the tail off the avatar's head. */
      const tip = h - 6, by = tip - 52 - bh, bx = (w - bw) / 2;
      g.fillStyle = 'rgba(14,12,10,.94)';
      rr(g, bx, by, bw, bh, 36); g.fill();
      g.strokeStyle = 'rgba(255,255,255,.18)'; g.lineWidth = 3; g.stroke();
      // the tail is filled AFTER the stroke, so it covers the border where it
      // joins rather than drawing a line across its own mouth
      g.beginPath();
      g.moveTo(w / 2 - 30, by + bh - 4); g.lineTo(w / 2 - 4, tip);
      g.lineTo(w / 2 + 30, by + bh - 4); g.closePath();
      g.fillStyle = 'rgba(14,12,10,.94)'; g.fill();
      g.fillStyle = '#f3efe9'; g.textAlign = 'center'; g.textBaseline = 'middle';
      const y0 = by + bh / 2 - (lines.length - 1) * lh / 2 + 2;
      lines.forEach(function (l, i) { g.fillText(l, w / 2, y0 + i * lh); });
    });
  }

  // state
  const pos = new THREE.Vector3(14, 0, 0), vel = new THREE.Vector3();
  let facing = -Math.PI / 2, yaw = Math.PI / 2, pitch = 0.42, dist = 9;
/* How far back a focused booth is framed, and how far the look point slides
   from the screen's centre toward the avatar's head. Together they are what
   keeps the player and the thing they are buying in ONE view. Tuned by eye
   at 1440×900 and on a 390px phone: more than this and the booth copy stops
   being readable, less and the avatar's head is clipped by the bottom edge. */
  const FOCUS_OUT = 1.42, FOCUS_DROP = 0.46;
  let lastLook = -99;
  let jy = 0, vy = 0, baseY = 0, squash = 0, stepIdx = 0, forcedFocus = null, idleT = 0;
  let started = false, inputEnabled = false, keys = {}, joy = { x: 0, y: 0 };
  const NEAR_R = 3.0;   // the one proximity radius: prompts, and arrival
  let agentsLive = true;
  let target = null, pending = null, targetT = 0, near = null, walkPhase = 0, startT = 0;
  const camLook = new THREE.Vector3(0, 3, 0);
  avatar.position.copy(pos); avatar.rotation.y = facing;

  const tmp = new THREE.Vector3();
  function resolve(p) {
    const PR = 0.45;
    let r = Math.hypot(p.x, p.z);
    if (r > 29.5) { p.x *= 29.5 / r; p.z *= 29.5 / r; }
    r = Math.hypot(p.x, p.z);
    if (r < 5.3 + PR) { if (r < 1e-4) { p.x = 5.75; } else { const s = (5.3 + PR) / r; p.x *= s; p.z *= s; } }
    let fy = 0;
    for (const c of colliders) {
      tmp.set(p.x, 0, p.z).applyMatrix4(c.inv); let moved = false;
      for (const b of c.boxes) {
        const dx = tmp.x - b.cx, dz = tmp.z - b.cz, ox = b.hx + PR - Math.abs(dx), oz = b.hz + PR - Math.abs(dz);
        if (ox > 0 && oz > 0) { if (ox < oz) tmp.x += Math.sign(dx || 1) * ox; else tmp.z += Math.sign(dz || 1) * oz; moved = true; }
      }
      for (const ci of c.circles) {
        const dx = tmp.x - ci.cx, dz = tmp.z - ci.cz, d = Math.hypot(dx, dz), m = ci.r + PR;
        if (d < m) { if (d < 1e-4) tmp.z = ci.cz + m; else { tmp.x = ci.cx + (dx / d) * m; tmp.z = ci.cz + (dz / d) * m; } moved = true; }
      }
      if (c.plat && Math.abs(tmp.x) < c.plat.hx && Math.abs(tmp.z - c.plat.cz) < c.plat.hz) fy = c.plat.y;
      if (moved) { tmp.y = 0; tmp.applyMatrix4(c.mat); p.x = tmp.x; p.z = tmp.z; }
    }
    return fy;
  }

  let route = [];
  function via(a, b) {
    const abx = b.x - a.x, abz = b.z - a.z, L2 = abx * abx + abz * abz || 1;
    const t = Math.max(0, Math.min(1, -(a.x * abx + a.z * abz) / L2));
    if (Math.hypot(a.x + abx * t, a.z + abz * t) >= 7.5) return null;
    const aa = Math.atan2(a.z, a.x), d = Math.atan2(Math.sin(Math.atan2(b.z, b.x) - aa), Math.cos(Math.atan2(b.z, b.x) - aa)), m = aa + d / 2;
    return new THREE.Vector3(Math.cos(m) * 10.5, 0, Math.sin(m) * 10.5);
  }
  function plan(dest, approach) {
    const pts = [], from = pos.clone();
    const hop = approach && from.distanceTo(dest) > 5 ? approach : null;
    const w = via(from, hop || dest); if (w) pts.push(w);
    if (hop) pts.push(hop.clone());
    pts.push(dest.clone()); return pts;
  }
  function walkTo(p) {
    const v = new THREE.Vector3(p.x, 0, p.z); const r = Math.hypot(v.x, v.z); if (r > 29) v.multiplyScalar(29 / r);
    route = plan(v); target = route.shift(); pending = null; targetT = 0;
  }
  function goInteract(id) {
    const it = interacts.find(x => x.id === id); if (!it) { o.onInteract && o.onInteract(id); return; }
    if (near === id) { faceTo(it.face); o.onInteract && o.onInteract(id); return; }
    route = plan(it.pos, it.approach); target = route.shift(); pending = id; targetT = 0;
  }
  let faceGoal = null;
  let yawGoal = null;
  function faceTo(p) { faceGoal = Math.atan2(p.x - pos.x, p.z - pos.z); yawGoal = Math.atan2(pos.x - p.x, pos.z - p.z); }

  // input
  const isField = e => { const t = e.target; return t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable); };
  const onKeyDown = e => {
    if (!started || !inputEnabled || isField(e)) return;
    /* ⚠ `e.key` is not guaranteed. Chrome's AUTOFILL dispatches keydown and
       keyup with no key at all — it threw twice at the cashier every time a
       saved email was filled in, and /ops logged it as a script error on a
       buyer about to pay. A key-less event is simply not a movement key. */
    if (typeof e.key !== 'string') return;
    const k = e.key.toLowerCase();
    if (['arrowup', 'arrowdown', 'arrowleft', 'arrowright', ' '].includes(k)) e.preventDefault();
    if (k === ' ') { if (!e.repeat && jy <= 0.001) { vy = 6.4; jy = 0.001; o.onJump && o.onJump(); } return; }
    if ((k === 'e' || k === 'enter') && !e.repeat) { if (near) { const it = interacts.find(x => x.id === near); faceTo(it.face); o.onInteract && o.onInteract(near); } return; }
    keys[k] = true;
  };
  const onKeyUp = e => { if (typeof e.key === 'string') keys[e.key.toLowerCase()] = false; };
  const onBlur = () => { keys = {}; };
  window.addEventListener('keydown', onKeyDown); window.addEventListener('keyup', onKeyUp); window.addEventListener('blur', onBlur);

  // the phone test, in one place: the layout and the input model share it
  const phone = () => (dom.getBoundingClientRect().width || window.innerWidth) < 760;

  const joyEl = document.createElement('div');
  joyEl.style.cssText = 'position:absolute;width:110px;height:110px;margin:-55px 0 0 -55px;border-radius:50%;border:1.5px solid rgba(255,255,255,.25);background:rgba(10,10,16,.35);display:none;pointer-events:none';
  const knob = document.createElement('div');
  knob.style.cssText = `position:absolute;left:50%;top:50%;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:${ACC};opacity:.85`;
  joyEl.appendChild(knob); container.appendChild(joyEl);

  const raycaster = new THREE.Raycaster(), ndc = new THREE.Vector2();
  function pick(e) {
    const r = dom.getBoundingClientRect(); ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    raycaster.setFromCamera(ndc, camera); raycaster.camera = camera;
    const hits = raycaster.intersectObjects(pickables, true);
    for (const h of hits) { let ob = h.object; while (ob && !ob.userData.interact) ob = ob.parent; if (ob) return { id: ob.userData.interact }; }
    const fh = raycaster.intersectObject(floor)[0];
    return fh ? { point: fh.point } : null;
  }
  const ptrs = new Map(); let lastHover = 0;
  const onDown = e => {
    if (!started || !inputEnabled) return;
    dom.setPointerCapture && dom.setPointerCapture(e.pointerId);
    const r = dom.getBoundingClientRect();
    /* ⚠ ON A PHONE THERE IS NO JOYSTICK AND NO WALKING THE FLOOR: you tap a
       PLACE and the avatar goes there. The handoff's own call, and it is the
       right one for a shop — a thumbstick asks the visitor to learn to drive
       before they can look at a price, and half the screen stops being
       touchable the moment it exists. Drag is look, a tap on a booth, a
       person, a bubble or a box is "take me there". A tap on empty floor is
       deliberately nothing: there is nothing to do in the middle of the room,
       and a walk that ends nowhere is how somebody gets lost. */
    const mode = phone() ? 'look'
      : (e.pointerType === 'touch' || r.width < 760) && e.clientX - r.left < r.width * 0.45 ? 'joy' : 'look';
    ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, moved: 0, t: performance.now(), mode });
    if (mode === 'joy') { joyEl.style.left = e.clientX - r.left + 'px'; joyEl.style.top = e.clientY - r.top + 'px'; joyEl.style.display = 'block'; knob.style.transform = 'translate(0,0)'; }
  };
  const onMove = e => {
    const p = ptrs.get(e.pointerId);
    if (!p) {
      if (e.pointerType === 'mouse' && started && inputEnabled && performance.now() - lastHover > 90) { lastHover = performance.now(); const h = pick(e); dom.style.cursor = h && h.id ? 'pointer' : 'grab'; }
      return;
    }
    const dx = e.clientX - p.x, dy = e.clientY - p.y; p.x = e.clientX; p.y = e.clientY; p.moved += Math.abs(dx) + Math.abs(dy);
    /* ⚠ ON A PHONE THE CAMERA IS LOCKED (the owner's call, 2026-12-11). A
       finger drag used to orbit it, so one stray swipe left a visitor facing
       a wall with no idea where the booths went — and a phone has no walking
       controls to recover with, only the dock. The drag is still tracked
       (`moved` is what tells a tap from a swipe, so a swipe never fires a
       booth), it just turns nothing. The camera still swings to a booth on
       its own when a game is tapped: that is `yawGoal`, untouched here. */
    if (p.mode === 'look' && phone()) return;
    if (p.mode === 'look') { yawGoal = null; if (p.moved > 6) lastLook = elapsed; yaw -= dx * 0.006; pitch = Math.min(1.15, Math.max(0.05, pitch + dy * 0.004)); if (p.moved > 6) dom.style.cursor = 'grabbing'; }
    else {
      let jx = (e.clientX - p.sx) / 50, jy = (e.clientY - p.sy) / 50; const l = Math.hypot(jx, jy); if (l > 1) { jx /= l; jy /= l; }
      joy = { x: jx, y: jy }; knob.style.transform = `translate(${jx * 32}px,${jy * 32}px)`;
    }
  };
  const onUp = e => {
    const p = ptrs.get(e.pointerId); if (!p) return; ptrs.delete(e.pointerId);
    if (p.mode === 'joy') { joy = { x: 0, y: 0 }; joyEl.style.display = 'none'; return; }
    dom.style.cursor = 'grab';
    if (p.moved < 6 && performance.now() - p.t < 500 && started && inputEnabled) {
      const h = pick(e); if (!h) return;
      if (h.id) goInteract(h.id);
      else if (!phone()) walkTo(h.point);
    }
  };
  const onWheel = e => { if (!started || !inputEnabled) return; e.preventDefault(); dist = Math.min(13, Math.max(3.5, dist + e.deltaY * 0.01)); };
  dom.addEventListener('pointerdown', onDown); dom.addEventListener('pointermove', onMove);
  dom.addEventListener('pointerup', onUp); dom.addEventListener('pointercancel', onUp);
  dom.addEventListener('wheel', onWheel, { passive: false });
  dom.addEventListener('contextmenu', e => e.preventDefault());

  // minimap
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  let mctx = null;
  if (minimap) { const sz = minimap.clientWidth || 150; minimap.width = sz * dpr; minimap.height = sz * dpr; mctx = minimap.getContext('2d'); }
  /* the map is display:none at phone width, and painting a canvas nobody can
     see — text measured and filled per booth, every other frame — is pure
     main-thread cost on the device that has the least of it. resize() keeps
     this current. */
  let mapShown = !!minimap;
  const mapK = () => (minimap.width / 2 - 6 * dpr) / 30.5;
  function drawMap() {
    if (!mctx || !mapShown) return;
    const g = mctx, s = minimap.width, c = s / 2, k = mapK();
    g.clearRect(0, 0, s, s);
    g.fillStyle = 'rgba(14,12,10,0.88)'; g.beginPath(); g.arc(c, c, c - dpr, 0, Math.PI * 2); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.14)'; g.lineWidth = dpr; g.stroke();
    g.strokeStyle = hexA(ACC, 0.5); g.beginPath(); g.arc(c, c, 6.3 * k, 0, Math.PI * 2); g.stroke();
    g.fillStyle = 'rgba(255,255,255,0.07)'; g.beginPath(); g.arc(c, c, 5.1 * k, 0, Math.PI * 2); g.fill();
    g.textAlign = 'center'; g.textBaseline = 'middle';
    interacts.forEach(it => {
      const x = c + it.pos.x * k, y = c + it.pos.z * k, on = it.id === near;
      const lab = ABBR[it.id] || it.letter || '';
      const fs = Math.max(7, Math.round(minimap.clientWidth / 15)) * dpr;
      g.font = `700 ${fs}px "Barlow Condensed"`;
      const tw = g.measureText(lab).width, ph = fs * 1.35, pw = tw + fs * 0.8;
      g.fillStyle = it.color; rr(g, x - pw / 2, y - ph / 2, pw, ph, ph / 2); g.fill();
      if (on) { g.strokeStyle = '#fff'; g.lineWidth = 1.5 * dpr; g.stroke(); }
      g.fillStyle = '#0b0a09'; g.fillText(lab, x, y + 0.5 * dpr);
      
    });
    const px = c + pos.x * k, py = c + pos.z * k, fx = Math.sin(facing), fz = Math.cos(facing);
    g.fillStyle = '#fff'; g.beginPath();
    g.moveTo(px + fx * 8 * dpr, py + fz * 8 * dpr);
    g.lineTo(px - fx * 5 * dpr + fz * 5 * dpr, py - fz * 5 * dpr - fx * 5 * dpr);
    g.lineTo(px - fx * 5 * dpr - fz * 5 * dpr, py - fz * 5 * dpr + fx * 5 * dpr);
    g.closePath(); g.fill();
  }
  const onMapClick = e => {
    if (!started || !inputEnabled) return;
    const r = minimap.getBoundingClientRect(), s = minimap.width, c = s / 2, k = mapK();
    const sc = s / (r.width || 1), wx = ((e.clientX - r.left) * sc - c) / k, wz = ((e.clientY - r.top) * sc - c) / k;
    let best = null, bd = 3.5;
    interacts.forEach(it => { const d = Math.hypot(it.pos.x - wx, it.pos.z - wz); if (d < bd) { bd = d; best = it; } });
    if (best) goInteract(best.id); else walkTo({ x: wx, z: wz });
  };
  if (minimap) minimap.addEventListener('click', onMapClick);

  // post
  let composer = null, bloom = null;
  if (PP) {
    composer = new PP.EffectComposer(renderer);
    composer.addPass(new PP.RenderPass(scene, camera));
    bloom = new PP.UnrealBloomPass(new THREE.Vector2(512, 512), 0.55, 0.4, 0.9);
    composer.addPass(bloom);
    composer.addPass(new PP.OutputPass());
  }
  let viewOff = 0, viewOffGoal = 0, viewOffY = 0, viewOffYGoal = 0, vw = 1, vh = 1;
  /* How far above the avatar's chest the free-walk camera aims. Zero on any
     frame at or wider than 0.8 — see the note at the use site. 2.07 is
     measured, not chosen: it is what puts a 375×812 phone's apron off the
     bottom edge without dropping the avatar's feet behind the dock. */
  let lookLift = 0;
  const LOOK_LIFT_FROM = 1.25, LOOK_LIFT_RATE = 2.07;
  function resize() {
    const w = container.clientWidth || 1, h = container.clientHeight || 1; vw = w; vh = h;
    lookLift = Math.max(0, h / w - LOOK_LIFT_FROM) * LOOK_LIFT_RATE;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = w / h < 0.8 ? 72 : w / h < 1.2 ? 62 : 55; camera.updateProjectionMatrix();
    if (w < 760 && !started) dist = 10.5;
    if (composer) composer.setSize(w, h);
    if (minimap) mapShown = minimap.clientWidth > 0;
  }
  const ro = new ResizeObserver(resize); ro.observe(container); resize();

  // loop
  const clock = new THREE.Clock(); let raf = 0, frame = 0, elapsed = 0, jtT = 0;
  const angLerp = (a, b, t) => { const d = ((b - a + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI; return a + d * t; };
  const camGoal = new THREE.Vector3(), lookGoal = new THREE.Vector3(), camDir = new THREE.Vector3(), occl = new THREE.Raycaster();
  let camDist = 9;
  function update(dt) {
    elapsed += dt;
    holo.rotation.y += dt * 0.4; ico.rotation.x += dt * 0.2; core.rotation.y -= dt * 1.2; core.position.y = Math.sin(elapsed * 1.5) * 0.12;
    textRing.rotation.y -= dt * 0.25;
    booths.forEach(b => {
      const on = b.id === near;
      b.pivot.rotation.y += dt * (on ? 2.6 : 0.8);
      b.pivot.position.y = 6.35 + Math.abs(Math.sin(elapsed * 2.2 + b.i)) * (on ? 0.3 : 0.12);
      b.beacon.position.y = 8.6 + Math.abs(Math.sin(elapsed * 2.6 + b.i)) * 0.45;
      b.beacon.rotation.y += dt * 1.5;
      b.ring.material.opacity = on ? 0.65 + 0.35 * Math.sin(elapsed * 6) : 0.3;
      b.light.intensity += ((on ? 34 : 22) - b.light.intensity) * Math.min(1, dt * 4);
    });
    chevrons.forEach(c => {
      const u = ((elapsed * 0.28 + c.k / 4) % 1), r = 7 + u * 8.2;
      c.m.position.set(Math.cos(c.a) * r, 0.014, Math.sin(c.a) * r); c.m.lookAt(0, 0.014, 0);
      c.m.material.opacity = Math.sin(u * Math.PI) * 0.85;
    });
    for (let i = bursts.length - 1; i >= 0; i--) {
      const b = bursts[i]; b.t += dt; const arr = b.pts.geometry.attributes.position.array;
      for (let j = 0; j < b.v.length; j++) { const v = b.v[j]; v.y -= 9 * dt; arr[j * 3] += v.x * dt; arr[j * 3 + 1] = Math.max(0.05, arr[j * 3 + 1] + v.y * dt); arr[j * 3 + 2] += v.z * dt; }
      b.pts.geometry.attributes.position.needsUpdate = true; b.pts.material.opacity = Math.max(0, 1 - b.t / 1.6);
      if (b.t > 1.6) { scene.remove(b.pts); b.pts.geometry.dispose(); b.pts.material.dispose(); bursts.splice(i, 1); }
    }
    const pa = pGeo.attributes.position.array;
    for (let i = 1; i < pa.length; i += 3) { pa[i] += dt * 0.18; if (pa[i] > 13) pa[i] = 0; }
    pGeo.attributes.position.needsUpdate = true;
    jt.rotation.y += dt * 0.05;
    /* ── the agents, alive ────────────────────────────────────────────
       Head tracking, an idle breath, a wave when you arrive, and a sales
       gesture every few seconds while you are close and they are not
       mid-reply. The speech bubble is hidden while a panel is open
       (`inputEnabled` is the proxy for that) — a character pitching at you
       from behind an open chat is talking over itself. */
    npcs.forEach(n => {
      npcTmp.copy(pos); n.npc.worldToLocal(npcTmp);
      const dist = Math.hypot(npcTmp.x, npcTmp.z);
      const want = dist < 12 ? Math.max(-1, Math.min(1, Math.atan2(npcTmp.x, npcTmp.z))) : 0;
      n.head.rotation.y += (want - n.head.rotation.y) * Math.min(1, dt * 4);
      const mine = near === n.id || near === n.id.replace(/^chat:/, "");
      if (mine && !n.wasNear) { n.gest = "wave"; n.gT = 0; }
      n.wasNear = mine;
      const engaged = started && dist < 16 && !n.talk;
      n.gNext -= dt;
      if (!n.gest && engaged && n.gNext <= 0) {
        const opts = ["beckon", "thumbs", "hop", "wave", "beckon", "point"];
        n.gest = opts[Math.floor(Math.random() * opts.length)]; n.gT = 0;
      }
      let rx = 0, rz = 0.12, lx = 0, lz = -0.12, hop = 0;
      if (n.gest) {
        n.gT += dt;
        const t = n.gT;
        const dur = { wave: 1.8, beckon: 1.6, thumbs: 1.4, hop: 0.9, point: 1.6 }[n.gest];
        if (n.gest === "wave") rz = 2.5 + Math.sin(elapsed * 12) * 0.35;
        else if (n.gest === "beckon") { rx = -1.35 + Math.sin(t * 11) * 0.35; rz = 0.25; }
        else if (n.gest === "thumbs") { rx = -1.1; rz = 0.55; hop = Math.abs(Math.sin(t * 6)) * 0.03; }
        else if (n.gest === "hop") { hop = Math.abs(Math.sin(t / dur * Math.PI * 2)) * 0.22; rz = 1.2; lz = -1.2; }
        else if (n.gest === "point") { lx = -1.5; lz = -0.15; }
        if (t > dur) { n.gest = null; n.gNext = 2.5 + Math.random() * 3; }
      }
      if (n.talk) lx = Math.sin(elapsed * 3) * 0.25 - 0.2;
      const nk = Math.min(1, dt * 10);
      n.armR.rotation.x += (rx - n.armR.rotation.x) * nk;
      n.armR.rotation.z += (rz - n.armR.rotation.z) * nk;
      n.armL.rotation.x += (lx - n.armL.rotation.x) * nk;
      n.armL.rotation.z += (lz - n.armL.rotation.z) * nk;
      n.nb.position.y = Math.sin(elapsed * 1.8 + n.ph) * 0.012 + hop;
      n.head.position.y = n.talk ? 2.0 + Math.abs(Math.sin(elapsed * 9)) * 0.025 : 2.0;
      n.bubble.visible = n.talk;
      if (n.talk) n.bubble.material.opacity = 0.65 + 0.35 * Math.sin(elapsed * 6);
      /* The GESTURES carry to 16 units — that is the arena looking alive from
         across the floor. The BUBBLE is a message, and six of them on screen
         at once is noise rather than six invitations, so it waits until you
         are close enough that it is both legible and about the person in
         front of you. */
      // no pitch where there is nobody to pitch: see setAgentsLive
      n.say.visible = agentsLive && engaged && inputEnabled && dist < 11;
      n.sayHit.visible = n.say.visible;
      if (n.say.visible) {
        n.say.position.y = 3.2 + Math.sin(elapsed * 2.4 + n.ph) * 0.05;
        n.sayHit.position.y = n.say.position.y;
        n.sayT += dt;
        if (n.sayT > 4) { n.sayT = 0; n.nextLine(); }
      }
    });

    boxes.forEach(bx => {
      bx.cube.rotation.y += dt * (bx.claimed ? 0.3 : near === bx.id ? 2.4 : 1.1);
      bx.cube.position.y = bx.claimed ? 1.25 : 1.9 + Math.sin(elapsed * 2.2 + bx.i * 2) * 0.18;
      bx.ring.material.opacity = bx.claimed ? 0.15 : 0.35 + 0.3 * Math.sin(elapsed * 4 + bx.i);
      bx.beam.visible = !bx.claimed; bx.tag.visible = !bx.claimed;
    });
    rvT += dt; if (rvT > (near === 'reviews' ? 9 : 6)) { rvT = 0; rvIdx = (rvIdx + 1) % jtReviews.length; redraw(rvTex, drawRV); }
    jtT += dt; if (jtT > 7) { jtT = 0; feedOff = (feedOff + 1) % (jtReviews.length * 2); redraw(jtTex, drawJT); }

    if (started) {
      let ix = 0, iz = 0;
      if (inputEnabled) {
        if (keys.w || keys.arrowup) iz += 1; if (keys.s || keys.arrowdown) iz -= 1;
        if (keys.d || keys.arrowright) ix += 1; if (keys.a || keys.arrowleft) ix -= 1;
        ix += joy.x; iz -= joy.y;
      }
      const fx = -Math.sin(yaw), fz = -Math.cos(yaw), rx = Math.cos(yaw), rz = -Math.sin(yaw);
      let mx = 0, mz = 0, spd = keys.shift ? 8.5 : 5;
      if (Math.abs(ix) + Math.abs(iz) > 0.05) { if (pending) { pending = null; o.onWalkEnd && o.onWalkEnd(); } target = null; pending = null; route = []; faceGoal = null; mx = fx * iz + rx * ix; mz = fz * iz + rz * ix; }
      else if (target && inputEnabled) {
        const dx = target.x - pos.x, dz = target.z - pos.z, d = Math.hypot(dx, dz);
        targetT += dt;
        /* A waypoint that lands against a collider is never reached, and the
           leg used to burn the 9s budget and then cancel the WHOLE walk with
           the destination still in the route — which is the other half of why
           an auto-walk could end with nothing opening. Give up on a waypoint
           early and head for the real destination instead. */
        if (route.length && (d < 1.0 || targetT > 4)) { target = route.shift(); targetT = 0; }
        else if (d < 0.3 || targetT > 9) {
          /* A path whose last point sits against a collider never closes the
             final half-metre: the avatar parks at the counter and `pid` stayed
             null, so the walk cancelled in silence and whatever was waiting on
             the arrival — the cart, a booth panel — never opened. Arriving
             anywhere inside the proximity radius IS arriving; it is the same
             distance `near` uses, and goInteract() already treats `near` as
             arrived when the walk starts. */
          const pid = d < NEAR_R && !route.length ? pending : null; target = null; pending = null; route = [];
          if (pid) { const it = interacts.find(x => x.id === pid); faceTo(it.face); o.onInteract && o.onInteract(pid); }
          else o.onWalkEnd && o.onWalkEnd();
        } else { mx = dx / d; mz = dz / d; spd = 6.5; if (!route.length && d < 1.2) spd *= Math.max(0.35, d / 1.2); }
      }
      const l = Math.hypot(mx, mz); if (l > 1) { mx /= l; mz /= l; }
      const k = Math.min(1, dt * 10);
      vel.x += (mx * spd - vel.x) * k; vel.z += (mz * spd - vel.z) * k;
      pos.x += vel.x * dt; pos.z += vel.z * dt;
      const fy = resolve(pos);
      baseY += (fy - baseY) * Math.min(1, dt * 12);
      if (jy > 0) { vy -= 18 * dt; jy += vy * dt; if (jy <= 0) { jy = 0; squash = Math.min(0.25, -vy * 0.03); vy = 0; } }
      squash += (0 - squash) * Math.min(1, dt * 10);
      body.scale.set(1 + squash * 0.6, 1 - squash, 1 + squash * 0.6);
      avatar.position.x = pos.x; avatar.position.z = pos.z; avatar.position.y = baseY + jy;
      const sp = Math.hypot(vel.x, vel.z);
      if (sp > 0.4) { facing = angLerp(facing, Math.atan2(vel.x, vel.z), Math.min(1, dt * 12)); faceGoal = null; }
      else if (faceGoal !== null) facing = angLerp(facing, faceGoal, Math.min(1, dt * 8));
      avatar.rotation.y = facing;
      walkPhase += dt * sp * 1.9;
      const si = Math.floor(walkPhase / Math.PI); if (si !== stepIdx) { stepIdx = si; if (jy === 0 && sp > 1) o.onStep && o.onStep(); }
      const amt = jy > 0 ? 0.5 : Math.min(1, sp / 5);
      legL.rotation.x = Math.sin(walkPhase) * 0.75 * amt; legR.rotation.x = -legL.rotation.x;
      armL.rotation.x = -Math.sin(walkPhase) * 0.6 * amt; armR.rotation.x = -armL.rotation.x;
      body.position.y = Math.abs(Math.sin(walkPhase)) * 0.06 * amt + Math.sin(elapsed * 2) * 0.01;
      if (sayS.visible) {
        const a = elapsed - sayAt, inT = 0.22, outT = 0.45;
        const k = a < inT ? a / inT
          : a > saySecs - outT ? Math.max(0, (saySecs - a) / outT) : 1;
        sayMat.opacity = k;
        sayS.position.y = 2.68 + 0.1 * Math.min(1, a / inT) + Math.sin(elapsed * 1.7) * 0.025;
        /* ⚠ A sprite is sized in WORLD units, so it grows as the camera comes
           in — and the camera comes a long way in when a booth takes focus,
           where it filled a third of the frame and its tail fell off the
           bottom. Scaled against the camera's own distance so the bubble is
           the same size on screen wherever it is said. */
        const cd = camera.position.distanceTo(avatar.position) / 9;
        sayS.scale.set(3.4 * cd, 1.0625 * cd, 1);
        if (a > saySecs) sayS.visible = false;
      }
      marker.visible = !!target;
      if (target) { const fin = route.length ? route[route.length - 1] : target; marker.position.set(fin.x, 0.02, fin.z); marker.scale.setScalar(1 + Math.sin(elapsed * 6) * 0.15); }

      let nb = null, nd = NEAR_R;
      interacts.forEach(it => { const d = Math.hypot(it.pos.x - pos.x, it.pos.z - pos.z); if (d < nd) { nd = d; nb = it.id; } });
      if (nb !== near) { near = nb; o.onNear && o.onNear(near); }

      /* ⚠ THE LOOK POINT RISES ON A TALL SCREEN, AND IT IS THE ONLY THING
         THAT FIXES THE DEAD BAND. A third-person camera on a flat plane
         always spends roughly a third of its frame on the floor between
         itself and the character — which is fine in landscape, where that
         floor carries the lit rings, and is a void on a phone, where the
         camera sits outside the ring and the strip behind the avatar is the
         unlit outer apron. Nearly a THIRD of a 375×812 screen was black.
         Neither of the obvious dials moves it: lowering `pitch` drops the
         camera by the same amount it raises the horizon, and narrowing
         `fov` zooms the floor along with everything else — both leave the
         floor's share of the frame almost exactly where it was. Aiming
         ABOVE the avatar is what works: it pushes the apron off the bottom
         edge and pulls the booth screens and the ticker, which were being
         clipped by the header, down into view.

         Keyed on h/w rather than w/h because the problem grows with how
         much TALLER than wide the frame is, and the 1.25 threshold is the
         same 0.8 aspect `resize()` already switches `fov` at — one
         breakpoint, not two that can drift. Landscape is untouched by
         construction: the term is clamped at zero.

         The focused-booth branch below overwrites `lookGoal` outright, so
         this is the free-walk shot only — a booth frames itself. */
      lookGoal.set(pos.x, avatar.position.y + 1.5 + lookLift, pos.z);
      if (target && Math.abs(ix) + Math.abs(iz) < 0.05) { const dx = target.x - pos.x, dz = target.z - pos.z; if (Math.hypot(dx, dz) > 2) yawGoal = Math.atan2(-dx, -dz); }
      if (yawGoal !== null) { yaw = angLerp(yaw, yawGoal, Math.min(1, dt * 3)); if (Math.abs(angLerp(yaw, yawGoal, 1) - yaw) < 0.002) yawGoal = null; }
      camDir.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).normalize();
      let want = dist;
      occl.set(lookGoal, camDir); occl.far = dist + 0.5;
      const hit = occl.intersectObjects(pickables, true).find(h => h.object.type === 'Mesh' && !h.object.material.transparent);
      if (hit) want = Math.max(1.6, hit.distance - 0.5);
      camDist = want < camDist ? want : camDist + (want - camDist) * Math.min(1, dt * 3);
      camGoal.copy(lookGoal).addScaledVector(camDir, camDist);
      const cr = Math.hypot(camGoal.x, camGoal.z); if (cr > 30.5) { camGoal.x *= 30.5 / cr; camGoal.z *= 30.5 / cr; }
      idleT = sp < 0.6 && !target ? idleT + dt : 0;
      const userLooking = elapsed - lastLook < 2.5 || ptrs.size > 0;
      const fid = forcedFocus;
      if (!fid && near && !userLooking) {
        const nit = interacts.find(x => x.id === near);
        if (nit && nit.normal) yaw = angLerp(yaw, Math.atan2(nit.normal.x, nit.normal.z), Math.min(1, dt * 2.5));
      }
      const fit = fid ? interacts.find(x => x.id === fid) : null;
      if (fit && fit.screen) {
        const th = Math.tan(camera.fov * Math.PI / 360);
        const fitW = viewOffGoal > 0 ? Math.max(0.3, (vw / 2 - viewOffGoal) / (vw / 2) * 0.85) : 0.88;
        const D = Math.max((fit.wide ? 5.0 : 4.0) / (fitW * th * camera.aspect), 3.4 / ((viewOffYGoal > 0 ? Math.max(0.22, (vh - 2 * viewOffYGoal) / vh * 0.9) : 0.95) * th))
          * FOCUS_OUT;
        /* ⚠ THE PLAYER HAS TO BE IN THE SHOT. Framed on the screen alone the
           avatar sat outside it the moment a booth took focus — so the one
           thing that makes this a shop you walk around disappeared exactly
           when you started shopping, and the booth read as a web page with a
           3D wallpaper. Two changes hold both: the frame is the screen's own
           fit pulled back by FOCUS_OUT, and the look point drops from the
           screen's centre toward the avatar's head, since both ends have to
           sit inside the vertical span rather than the screen owning it.
           The camera drops with it, or the shot looks down at the floor. */
        const headY = avatar.position.y + 1.55;
        camGoal.set(fit.screen.x + fit.normal.x * D,
                    (fit.wide ? 5.6 : 5.2) * 0.88 + headY * 0.12,
                    fit.screen.z + fit.normal.z * D);
        lookGoal.copy(fit.screen);
        lookGoal.y = fit.screen.y * (1 - FOCUS_DROP) + headY * FOCUS_DROP;
        yaw = angLerp(yaw, Math.atan2(fit.normal.x, fit.normal.z), Math.min(1, dt * 3));
        pitch += (0.42 - pitch) * Math.min(1, dt * 3);
      }
      const ease = fit ? 3.5 : elapsed - startT < 2 ? 2.5 : 9;
      camera.position.lerp(camGoal, 1 - Math.exp(-dt * ease));
      camLook.lerp(lookGoal, 1 - Math.exp(-dt * ease));
    } else {
      /* The intro orbit. ⚠ PORTRAIT IS A DIFFERENT SHOT, not the same one
         squeezed. `fov` is VERTICAL, so a 375×812 phone at fov 72 sees about
         FORTY world units of height — against an arena roughly six units
         tall. The subject became a thin band near the bottom and the top
         two thirds of the homepage rendered as flat black: on the one screen
         most traffic lands on, the first impression was an empty page.
         Widening the fov cannot fix it; only coming closer can, so the
         portrait orbit sits inside the ring and looks across it, which
         fills the frame with booths instead of sky. The landscape numbers
         are untouched. */
      const t = elapsed * 0.07;
      const w = dom.clientWidth || window.innerWidth;
      const h = dom.clientHeight || window.innerHeight;
      const tall = w / h < 0.8;
      const R = tall ? 20.5 : 27.5;
      const y = tall ? 8.0 : 10.5;
      camera.position.set(Math.cos(t) * R, y, Math.sin(t) * R);
      camLook.set(0, tall ? 4.0 : 3.2, 0);
    }
    camera.lookAt(camLook);
    viewOff += (viewOffGoal - viewOff) * Math.min(1, dt * 6); viewOffY += (viewOffYGoal - viewOffY) * Math.min(1, dt * 6);
    if (viewOff > 0.5 || viewOffY > 0.5) camera.setViewOffset(vw, vh, viewOff, viewOffY, vw, vh); else if (camera.view && camera.view.enabled) camera.clearViewOffset();
  }
  /* ⚠ QUIET MODE — the arena keeps drawing behind an open sheet, and on a
     phone that is the lag in the form: a full bloom pass every frame on the
     GPU and the main thread, competing with every tap, select and re-render
     the buyer makes. While `quiet` is on the scene draws one frame in
     QUIET_EVERY, stepping the time it skipped in one go so nothing slows
     down — it only moves less smoothly behind a panel nobody is looking at.
     `dirty` forces the next frame through, so a changed booth screen shows
     at once rather than up to two frames late. */
  /* ⚠ ADAPTIVE RESOLUTION — fill rate is what the bloom pass costs, and it
     scales with the pixel ratio squared. Every PACE_N full-rate frames the
     average frame time is read; under PACE_FPS the ratio steps down by
     PACE_STEP, never below 1. It is a ONE-WAY ratchet on purpose: stepping
     back up re-creates the lag it just cured and the scene oscillates
     between two resolutions. A device that can hold the frame rate is never
     touched. Measured only while the scene is at full rate (not quiet, not
     hidden), after a warm-up that covers shader compiles, and a gap over
     PACE_GAP ms (a stall, a tab switch) is thrown away rather than counted. */
  const PACE_N = 90, PACE_FPS = 45, PACE_STEP = 0.25, PACE_GAP = 100, PACE_WARM = 2;
  let paceLast = 0, paceSum = 0, paceCount = 0, pr = PR_CAP;
  function pace() {
    const now = performance.now(), gap = now - paceLast; paceLast = now;
    if (elapsed < PACE_WARM || gap <= 0 || gap > PACE_GAP) return;
    paceSum += gap;
    if (++paceCount < PACE_N) return;
    const avg = paceSum / paceCount; paceSum = 0; paceCount = 0;
    if (avg > 1000 / PACE_FPS && pr > 1) {
      pr = Math.max(1, pr - PACE_STEP);
      renderer.setPixelRatio(pr);
      if (composer) composer.setPixelRatio(pr);
      resize();
    }
  }
  /* ⚠ A BOOTH SCREEN IS REPAINTED HERE, NEVER INSIDE setBoothClimb(). Every
     tap on the order sheet ends in setBoothClimb(), and repainting the
     1024×528 screen canvas and re-uploading it to the GPU right there ran
     INSIDE the tap handler — so the form's own redraw could not paint until
     the 3D screen behind it had been drawn too. That was the lag felt while
     filling the form in. Now the tap only marks the screen due, the sheet
     paints at once, and the screen follows on the next frame; three quick
     taps cost one repaint, not three. */
  const QUIET_EVERY = 3, SOFT_EVERY = 2;
  let quiet = false, dirty = false, skipped = 0, owed = 0, screensDue = new Set();
  function tick() {
    raf = requestAnimationFrame(tick);
    /* ⚠ 0.1, NOT 0.05. The clamp is what stops a stalled tab from teleporting
       the avatar — but at 0.05 every device under 20fps walked in slow motion,
       and the booth only opens on ARRIVAL: a phone drawing 10 frames a second
       waited twice as long for the order form. update() already takes 0.1
       (see `owed` below), so this asks nothing new of the collision step. */
    let dt = Math.min(clock.getDelta(), 0.1);
    if (document.hidden) return;
    const every = quiet ? QUIET_EVERY : soft ? SOFT_EVERY : 1;
    if (every > 1 && !dirty && ++skipped < every) { owed += dt; return; }
    dt = Math.min(dt + owed, 0.1); owed = 0; skipped = 0; dirty = false;
    if (screensDue.size) { screensDue.forEach(b => redraw(b.screenTex, b.drawBooth)); screensDue.clear(); }
    update(dt); frame++;
    if (!quiet) pace();
    if (composer) composer.render(); else renderer.render(scene, camera);
    if (frame % 2 === 0) drawMap();
  }
  /* ⚠ COMPILE THE SHADERS BEFORE THE FIRST FRAME, ASYNCHRONOUSLY. Left to the
     first render, every program is compiled and linked on the main thread in
     one go — measured at 1.5s of a single 1.8s long task on a throttled phone
     profile, the bulk of PageSpeed's Total Blocking Time, and a frozen page
     while it happens on a real low-end phone. compileAsync() uses
     KHR_parallel_shader_compile where the driver has it, so the page stays
     responsive while the GPU works; the first frame then finds every program
     ready. A failure here only means the first frame compiles them itself. */
  step(88);
  try { if (renderer.compileAsync) await renderer.compileAsync(scene, camera); } catch (e) {}
  step(100);
  tick();
  dom.style.cursor = 'grab';

  return {
    /* ⚠ Re-read whether the map is on screen HERE. `mapShown` is measured by
       resize(), which first runs while the HUD is still `hidden` behind the
       intro — so the map measured 0 wide, was marked not shown, and stayed
       an empty circle for the whole visit unless the window happened to be
       resized. The HUD is unhidden just before start() is called. */
    start() {
      if (started) return; started = true; startT = elapsed;
      if (minimap) mapShown = minimap.clientWidth > 0;
    },
    setInputEnabled(b) { inputEnabled = !!b; if (!b) { keys = {}; joy = { x: 0, y: 0 }; joyEl.style.display = 'none'; ptrs.clear(); } },
    setCart(n, t) { cartN = n; cartT = t; redraw(kTex, drawKiosk); },
    setBoothClimb(id, data) {
      /* skip the redraw when the screen would read the same — a 1024×528
         canvas re-uploaded to the GPU on every add-on toggle is a stall the
         phone feels, and most form changes do not touch the label, the goal
         or the ETA it shows */
      const next = data || null, key = JSON.stringify(next);
      if (climbKeys[id] === key) return;
      climbKeys[id] = key; climbs[id] = next;
      const b = booths.find(x => x.id === id);
      if (b) { screensDue.add(b); dirty = true; }
    },
    setQuiet(on) { quiet = !!on; if (!quiet) { skipped = 0; owed = 0; } },
    goTo(id) { goInteract(id); },
    // what the avatar is walking TO, and a way to call the walk off — the
    // page's own arrival deadline reads one and uses the other
    pending() { return pending; },
    stopWalk() { target = null; pending = null; route = []; },
    setMystery(ids) { const set = new Set(ids || []); boxes.forEach(bx => { bx.claimed = set.has(bx.id); bx.mat.color.copy(C('#ffffff').multiplyScalar(bx.claimed ? 0.35 : 1.1)); bx.light.intensity = bx.claimed ? 4 : 18; }); },
    nearestBox(ids) { const set = new Set(ids || []); let best = null, bd = 1e9; interacts.forEach(it => { if (!/^mystery/.test(it.id) || set.has(it.id)) return; const d = Math.hypot(it.pos.x - pos.x, it.pos.z - pos.z); if (d < bd) { bd = d; best = it.id; } }); return best; },
    say(text, secs) {
      if (!text) { sayS.visible = false; return; }
      drawSay(String(text));
      saySecs = secs || 3.4; sayAt = elapsed; sayS.visible = true; sayMat.opacity = 0;
    },
    /* `id` is the AGENT's id as arena.js knows it — "checkout" or
       "chat:<slug>" — and an NPC's own id is the bare one, so both spellings
       resolve. Only one of them talks at a time. */
    setAgentsLive(b) { agentsLive = !!b; },
    setNpcTalking(id, on) {
      const want = String(id || "").replace(/^chat:/, "");
      npcs.forEach(n => { n.talk = n.id === want && !!on; });
    },
    setFocus(id) { forcedFocus = id || null; },
    setViewShift(px, py) { viewOffGoal = px || 0; viewOffYGoal = py || 0; },
    jump() { if (started && inputEnabled && jy <= 0.001) { vy = 6.4; jy = 0.001; o.onJump && o.onJump(); } },
    setCashier(data) { cash = Object.assign({}, cash, data); redraw(kTex, drawKiosk); },
    burst(color) {
      const N = 90, arr = new Float32Array(N * 3), cols = new Float32Array(N * 3), v = [];
      const c1 = C(color || ACC).multiplyScalar(2), c2 = C(ACC).multiplyScalar(2), c3 = C('#ffffff').multiplyScalar(1.5);
      for (let j = 0; j < N; j++) {
        arr[j * 3] = pos.x; arr[j * 3 + 1] = baseY + 2.1; arr[j * 3 + 2] = pos.z;
        const a = Math.random() * Math.PI * 2, s = 1.5 + Math.random() * 3.5;
        v.push({ x: Math.cos(a) * s, y: 4 + Math.random() * 5, z: Math.sin(a) * s });
        const cc = [c1, c2, c3][j % 3]; cols[j * 3] = cc.r; cols[j * 3 + 1] = cc.g; cols[j * 3 + 2] = cc.b;
      }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(arr, 3)); geo.setAttribute('color', new THREE.BufferAttribute(cols, 3));
      const pts = new THREE.Points(geo, new THREE.PointsMaterial({ size: 0.16, vertexColors: true, transparent: true, depthWrite: false }));
      scene.add(pts); bursts.push({ pts, v, t: 0 });
      squash = 0.2; vy = 5; jy = 0.001;
    },
    dispose() {
      cancelAnimationFrame(raf); ro.disconnect();
      window.removeEventListener('keydown', onKeyDown); window.removeEventListener('keyup', onKeyUp); window.removeEventListener('blur', onBlur);
      if (minimap) minimap.removeEventListener('click', onMapClick);
      renderer.dispose(); try { renderer.forceContextLoss(); } catch (e) {}
      dom.remove(); joyEl.remove();
    },
  };
}
