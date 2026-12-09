/* The shop floor — four corners, one game each, a hero behind every counter.
 *
 * Prototype. Imports nothing from the live site; the live site imports nothing
 * from here. assets/shop.json is dumped by gen_data.py straight out of
 * pricing.quote(), so every price on a counter is the price the engine charges.
 *
 * ⚠ The heroes are OURS. League champions, Valorant agents, Marvel heroes and
 * CS operators are publisher IP, and this is a paid shop for a service that
 * breaks those publishers' terms — the same line the films hold. Each vendor is
 * built from primitives to the GENRE of its corner and tinted with that game's
 * own `hue` out of data.py.
 */
import * as THREE from "three";

const BG = 0x06060a, KEY = 0xff8a3d, RIM = 0x5f93de, EMBER = 0xffa040, ACC = 0xff6a3d;
const $ = (s) => document.querySelector(s);
const $$ = (s) => Array.from(document.querySelectorAll(s));
const html = document.documentElement;

let D = null;                       // the four games
let bay = 0;                        // which corner we are at
let view = "floor";                 // "floor" | "bay"
let mode = "Solo";                  // shared across games, like the real site
let region = "";                    // and so is the server
let shown = 0;                      // what the odometer is on
const orders = [];                  // one climb per game: ranks never carry across
const picked = new Set();           // what has been taken off the counter

const STEP = 0.32, GAP = 0.18;
const KINDS = ["mage", "operative", "caped", "operator"];

/* ── one ladder's geometry ─────────────────────────────────────────── */
function layoutOf(game) {
  const rungY = [], tierMid = [], tierOf = [];
  let y = 0;
  game.tiers.forEach((t) => {
    const ys = [];
    t.rungs.forEach((i) => { rungY[i] = y; tierOf[i] = t; ys.push(y); y += STEP; });
    tierMid.push(ys.reduce((a, b) => a + b, 0) / ys.length);
    y += GAP;
  });
  const h = y - GAP - STEP, mid = h / 2;
  return { rungY: rungY.map((v) => v - mid), tierMid: tierMid.map((v) => v - mid),
           tierOf, H: Math.max(h, 1) };
}

const G = () => D.games[bay];
const O = () => orders[bay];
const raw = () => (G().grid[mode][O().from] || [])[O().to] || null;

/* ⚠ The cost of an option is READ, never re-derived. An add-on is a
 * percentage of the UNROUNDED boost, so computing it from the rounded figure
 * on screen is a dollar out — which on the live site is the client_total
 * guard refusing a valid order. `ac` is the engine's own delta per option.
 * The sale is taken on the boost ALONE, never on the options. */
const applies = (a) => !a.mode || a.mode === mode;
const costOf = (r, id) => (r.ac && r.ac[id]) || 0;
function q() {
  const r = raw();
  if (!r) return null;
  let add = 0;
  const lines = [];
  D.addons.forEach((a) => {
    if (a.incl || !picked.has(a.id) || !applies(a)) return;
    const c = costOf(r, a.id);
    add += c;
    lines.push({ id: a.id, name: a.name, cost: c });
  });
  return { b: r.b, addons: add, lines, s: r.b + add, d: r.d,
           t: r.b + add - r.d, days: r.days, eta: r.eta };
}
const money = (n) => "$" + Math.round(n).toLocaleString("en-US");

/* ── the readout ───────────────────────────────────────────────────── */
function paint() {
  const g = G(), o = O(), L = g.layout, r = q(), steps = o.to - o.from;
  $("[data-game-name]").textContent = g.name;
  $("[data-from-rank]").textContent = g.ladder[o.from];
  $("[data-to-rank]").textContent = g.ladder[o.to];
  html.style.setProperty("--tier-from", L.tierOf[o.from].color);
  html.style.setProperty("--tier-to", L.tierOf[o.to].color);
  $("[data-steps]").textContent = steps;
  $("[data-steps-word]").textContent = steps === 1 ? "rank" : (g.flat ? "ranks" : "divisions");
  if (r) {
    $("[data-was]").textContent = money(r.s);
    $("[data-was]").hidden = r.d <= 0;
    const sv = $("[data-save]");
    sv.hidden = r.d <= 0; sv.textContent = "Save " + money(r.d);
    $("[data-eta]").textContent = r.eta;
    const rec = $("[data-receipt]");
    if (rec) {
      rec.innerHTML =
        '<li><span>Boost</span><b>' + money(r.b) + "</b></li>" +
        r.lines.map((l) => '<li><span>' + l.name + "</span><b>" +
          (l.cost ? "+" + money(l.cost) : "free") + "</b></li>").join("") +
        (r.d > 0 ? '<li class="rec-off"><span>Sale</span><b>−' + money(r.d) + "</b></li>" : "");
    }
  }
  $$("[data-mode]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === mode)));
  fillPickers();
  const rs = $('[data-sel="region"]');
  if (rs && rs.dataset.for !== g.slug) {
    rs.innerHTML = g.regions.map((r) => '<option>' + r + "</option>").join("");
    rs.dataset.for = g.slug;
    if (g.regions.indexOf(region) < 0) region = g.regions[0];
    rs.value = region;
  }
  const a = $('[data-sel="from"]'), b = $('[data-sel="to"]'), gs = $('[data-sel="game"]');
  if (gs) gs.value = String(bay);
  if (a) { fillRanks(); a.value = String(o.from); b.value = String(o.to); }
}
function odometer() {
  const r = q(); if (!r) return;
  const d = r.t - shown;
  shown += Math.abs(d) < 0.6 ? d : d * 0.18;
  $("[data-price]").textContent = money(shown);
}

/* clamp the end that was touched, never the other one */
function setEnd(end, idx) {
  const o = O(), n = G().ladder.length - 1;
  idx = Math.max(0, Math.min(n, idx));
  if (end === "to") o.to = Math.max(o.from + 1, idx);
  else o.from = Math.min(o.to - 1, idx);
  paint();
}

/* ── the rank pickers ──────────────────────────────────────────────
 * Tier + division, one pair an end. Deliberately NATIVE selects: they are
 * the control every phone, every screen reader and every trackpad already
 * knows. Dragging a 3D object to pick a rank is a gesture nobody discovers,
 * which is what the first version of this shipped.
 */
function tierIndexOf(g, rung) {
  for (let i = 0; i < g.tiers.length; i++) if (g.tiers[i].rungs.indexOf(rung) >= 0) return i;
  return 0;
}
function fillPickers() {
  const g = G(), o = O();
  ["from", "to"].forEach((end) => {
    const ts = $('[data-sel="' + end + 'Tier"]'), ds = $('[data-sel="' + end + 'Div"]');
    if (ts.dataset.for !== g.slug) {
      ts.innerHTML = g.tiers.map((t, i) => '<option value="' + i + '">' + t.name + "</option>").join("");
      ts.dataset.for = g.slug;
    }
    const ti = tierIndexOf(g, o[end]), tier = g.tiers[ti];
    ts.value = String(ti);
    const key = g.slug + ":" + ti;
    if (ds.dataset.for !== key) {
      ds.innerHTML = tier.rungs.map((r, i) =>
        '<option value="' + r + '">' + tier.labels[i] + "</option>").join("");
      ds.dataset.for = key;
    }
    ds.value = String(o[end]);
    ds.disabled = tier.rungs.length < 2;
  });
}
function wirePickers() {
  ["from", "to"].forEach((end) => {
    $('[data-sel="' + end + 'Tier"]').addEventListener("change", (e) => {
      const g = G(), tier = g.tiers[+e.target.value];
      // keep the division where it was in the new tier, as the live site does
      const was = O()[end], oldT = g.tiers[tierIndexOf(g, was)];
      const pos = Math.min(oldT.rungs.indexOf(was), tier.rungs.length - 1);
      setEnd(end, tier.rungs[Math.max(0, pos)]);
    });
    $('[data-sel="' + end + 'Div"]').addEventListener("change", (e) => setEnd(end, +e.target.value));
  });
  $('[data-sel="region"]').addEventListener("change", (e) => { region = e.target.value; });
}

/* ── the flat fallback, which is also the no-WebGL shop ─────────────── */
function fillRanks() {
  const g = G(), o = O();
  ["from", "to"].forEach((end) => {
    const sel = $('[data-sel="' + end + '"]');
    if (sel.dataset.for !== g.slug) {
      sel.innerHTML = g.ladder.map((r, i) => '<option value="' + i + '">' + r + "</option>").join("");
      sel.dataset.for = g.slug;
    }
    sel.value = String(o[end]);
  });
}
function fillSelects() {
  const gs = $('[data-sel="game"]');
  gs.innerHTML = D.games.map((g, i) => '<option value="' + i + '">' + g.name + "</option>").join("");
  gs.addEventListener("change", () => { bay = +gs.value; paint(); });
  ["from", "to"].forEach((end) => {
    $('[data-sel="' + end + '"]').addEventListener("change", (e) => setEnd(end, +e.target.value));
  });
  fillRanks();
}

/* ── the directory: one card per corner ────────────────────────────── */
function fillDirectory(go) {
  $("[data-dir]").innerHTML = D.games.map((g, i) =>
    '<button type="button" class="dir-card" data-go="' + i + '" style="--h:' + g.hue + '">' +
    "<b>" + g.name + "</b><span>" + g.roster.free + " free now</span>" +
    "<i>from " + money(g.floor) + "</i></button>").join("");
  $$("[data-go]").forEach((b) => b.addEventListener("click", () => go(+b.dataset.go)));
}

/* ════════════════════════════ the shop ════════════════════════════ */
function mount() {
  const canvas = $("#stage");
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ canvas, antialias: true }); }
  catch (e) { return false; }
  if (!renderer.getContext()) return false;
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.setClearColor(BG, 1);

  const scene = new THREE.Scene();
  scene.fog = new THREE.FogExp2(BG, 0.016);
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 200);

  /* the room ------------------------------------------------------- */
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(90, 32, 24),
    new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false,
      vertexShader: "varying float h;void main(){h=normalize(position).y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}",
      fragmentShader: "varying float h;void main(){vec3 a=vec3(0.039,0.031,0.063),b=vec3(0.086,0.062,0.047);gl_FragColor=vec4(mix(b,a,smoothstep(-0.35,0.75,h)),1.0);}",
    })));
  const floor = new THREE.Mesh(new THREE.CircleGeometry(80, 72),
    new THREE.MeshStandardMaterial({ color: 0x100e13, roughness: 0.42, metalness: 0.5 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -0.02;
  scene.add(floor);
  scene.add(new THREE.AmbientLight(0xffffff, 0.2));
  scene.add(new THREE.HemisphereLight(0x3a2a22, 0x05050a, 0.55));
  const key = new THREE.DirectionalLight(KEY, 1.15); key.position.set(6, 12, 14); scene.add(key);
  const rim = new THREE.DirectionalLight(RIM, 1.0); rim.position.set(-9, 7, -12); scene.add(rim);

  /* a hero, built to the genre of its corner — never a publisher's ----
   *
   * What makes a pile of primitives read as a person, in order of how much
   * each one buys: a shoulder line, a gap between head and body, two eyes,
   * hands at the ends of the arms, and weight that shifts. The props and the
   * silhouette are what make it read as a MAGE rather than a person.
   */
  const GEO = {
    boot: new THREE.BoxGeometry(0.2, 0.14, 0.3),
    shin: new THREE.CapsuleGeometry(0.1, 0.42, 4, 8),
    thigh: new THREE.CapsuleGeometry(0.12, 0.4, 4, 8),
    torso: new THREE.CapsuleGeometry(0.26, 0.5, 6, 14),
    upper: new THREE.CapsuleGeometry(0.085, 0.34, 4, 8),
    fore: new THREE.CapsuleGeometry(0.075, 0.32, 4, 8),
    hand: new THREE.SphereGeometry(0.085, 10, 8),
    neck: new THREE.CylinderGeometry(0.07, 0.085, 0.1, 8),
    head: new THREE.SphereGeometry(0.19, 18, 14),
    eye: new THREE.SphereGeometry(0.028, 8, 6),
    pauldron: new THREE.SphereGeometry(0.155, 12, 10),
    belt: new THREE.BoxGeometry(0.46, 0.09, 0.3),
  };

  function makeHero(kind, hue) {
    const tint = new THREE.Color().setHSL(hue / 360, 0.62, 0.56);
    const dark = new THREE.MeshStandardMaterial({ color: 0x101018, roughness: 0.62, metalness: 0.15 });
    const plate = new THREE.MeshStandardMaterial({ color: 0x1b1b26, roughness: 0.34, metalness: 0.62 });
    const accent = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.3, metalness: 0.45,
      emissive: tint, emissiveIntensity: 0.55 });
    const glow = new THREE.MeshBasicMaterial({ color: new THREE.Color().setHSL(hue / 360, 0.9, 0.78) });

    const g = new THREE.Group();
    const body = new THREE.Group();          // everything that breathes and leans
    g.add(body);

    // legs, with boots — a figure with no feet floats
    const legs = [];
    [-0.15, 0.15].forEach((x, i) => {
      const leg = new THREE.Group();
      leg.position.set(x, 0.92, 0);
      const th = new THREE.Mesh(GEO.thigh, dark); th.position.y = -0.22; leg.add(th);
      const sh = new THREE.Mesh(GEO.shin, plate); sh.position.y = -0.66; leg.add(sh);
      const bt = new THREE.Mesh(GEO.boot, plate); bt.position.set(0, -0.94, 0.05); leg.add(bt);
      body.add(leg); legs.push(leg);
    });

    const hips = new THREE.Mesh(GEO.belt, plate); hips.position.y = 0.96; body.add(hips);
    const torso = new THREE.Mesh(GEO.torso, dark); torso.position.y = 1.4; body.add(torso);
    const chest = new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.34, 0.26), plate);
    chest.position.set(0, 1.48, 0.1); body.add(chest);
    const crest = new THREE.Mesh(new THREE.OctahedronGeometry(0.075), accent);
    crest.position.set(0, 1.5, 0.23); body.add(crest);

    // arms on real shoulder pivots, so they can actually be raised
    const arms = [];
    [-1, 1].forEach((sgn) => {
      const arm = new THREE.Group();
      arm.position.set(sgn * 0.34, 1.62, 0);
      const up = new THREE.Mesh(GEO.upper, dark); up.position.y = -0.2; arm.add(up);
      const fore = new THREE.Group(); fore.position.y = -0.42; arm.add(fore);
      const fm = new THREE.Mesh(GEO.fore, dark); fm.position.y = -0.18; fore.add(fm);
      const hand = new THREE.Mesh(GEO.hand, plate); hand.position.y = -0.38; fore.add(hand);
      const pad = new THREE.Mesh(GEO.pauldron, plate);
      pad.scale.set(1, 0.72, 1); pad.position.set(sgn * 0.04, 0.02, 0); arm.add(pad);
      body.add(arm);
      arms.push({ arm, fore, hand, pad, sgn });
    });

    const neck = new THREE.Mesh(GEO.neck, dark); neck.position.y = 1.72; body.add(neck);
    const head = new THREE.Group(); head.position.y = 1.93; body.add(head);
    const skull = new THREE.Mesh(GEO.head, dark); head.add(skull);
    const eyes = [-0.075, 0.075].map((x) => {
      const e2 = new THREE.Mesh(GEO.eye, glow);
      e2.position.set(x, 0.02, 0.172); head.add(e2); return e2;
    });

    let prop = null, cape = null;
    if (kind === "mage") {
      const hood = new THREE.Mesh(new THREE.ConeGeometry(0.29, 0.5, 14, 1, true), dark);
      hood.position.y = 0.08; head.add(hood);
      const robe = new THREE.Mesh(new THREE.ConeGeometry(0.56, 1.5, 18, 1, true), dark);
      robe.position.y = 0.78; body.add(robe);
      const trim = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.014, 6, 24), accent);
      trim.rotation.x = -Math.PI / 2; trim.position.y = 1.18; body.add(trim);
      // the staff is held, so it hangs off the hand rather than off the floor
      prop = new THREE.Group();
      const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 2.1, 8), plate);
      shaft.position.y = 0.55; prop.add(shaft);
      const orb = new THREE.Mesh(new THREE.IcosahedronGeometry(0.13, 0), accent);
      orb.position.y = 1.62; prop.add(orb);
      const cage = new THREE.Mesh(new THREE.TorusGeometry(0.19, 0.016, 6, 20), plate);
      cage.position.y = 1.62; prop.add(cage);
      prop.position.set(0, -0.3, 0.02);
      arms[1].fore.add(prop);
      g.userData.orb = orb;
    } else if (kind === "operative") {
      const helm = new THREE.Mesh(new THREE.SphereGeometry(0.205, 16, 12, 0, 6.3, 0, 1.75), plate);
      helm.position.y = 0.02; head.add(helm);
      const visor = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.075, 0.05), accent);
      visor.position.set(0, 0.015, 0.165); head.add(visor);
      eyes.forEach((e2) => (e2.visible = false));
      const rig = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.4, 0.3), plate);
      rig.position.set(0, 1.38, 0.08); body.add(rig);
      [-0.13, 0.13].forEach((x) => {
        const pouch = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.14, 0.1), dark);
        pouch.position.set(x, 1.0, 0.18); body.add(pouch);
      });
      cape = new THREE.Mesh(new THREE.ConeGeometry(0.38, 0.8, 12, 1, true), dark);
      cape.position.set(0, 1.42, -0.17); cape.scale.z = 0.4; body.add(cape);
      g.userData.orb = visor;
    } else if (kind === "caped") {
      cape = new THREE.Mesh(new THREE.ConeGeometry(0.72, 1.8, 16, 1, true), accent);
      cape.material = new THREE.MeshStandardMaterial({ color: tint, roughness: 0.65,
        metalness: 0.1, side: THREE.DoubleSide });
      cape.position.set(0, 1.18, -0.24); cape.scale.z = 0.26; body.add(cape);
      arms.forEach((a2) => { a2.pad.scale.set(1.35, 0.8, 1.2); a2.pad.material = accent; });
      const emblem = new THREE.Mesh(new THREE.OctahedronGeometry(0.14, 0), accent);
      emblem.position.set(0, 1.5, 0.24); body.add(emblem);
      crest.visible = false;
      const band = new THREE.Mesh(new THREE.TorusGeometry(0.195, 0.022, 6, 20), accent);
      band.rotation.x = 0.1; band.position.y = 0.04; head.add(band);
      g.userData.orb = emblem;
    } else {
      const helm = new THREE.Mesh(new THREE.SphereGeometry(0.215, 16, 12), plate);
      helm.scale.y = 0.86; helm.position.y = 0.03; head.add(helm);
      const cam = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.07, 0.09), accent);
      cam.position.set(0.16, 0.08, 0.1); head.add(cam);
      const mic = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.025, 6, 16), dark);
      mic.rotation.y = Math.PI / 2; mic.position.y = 0.01; head.add(mic);
      const vest = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.44, 0.32), plate);
      vest.position.set(0, 1.4, 0.06); body.add(vest);
      const strap = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.5, 0.04), accent);
      strap.position.set(-0.13, 1.42, 0.23); strap.rotation.z = 0.18; body.add(strap);
      eyes.forEach((e2) => (e2.visible = false));
      g.userData.orb = cam;
    }

    g.userData = Object.assign(g.userData || {}, {
      body, head, torso, chest, arms, legs, cape, eyes, accent, glow,
      greet: -99, kind,
    });
    return g;
  }

  /* one bay per game, on an arc so the whole shop is read at a glance - */
  // the arc has to fit one camera frame: four bays at 0.86 rad apart put the
  // outer two at 74° off axis, which is behind the viewer's shoulder
  const R = 16, SPREAD = 0.42;
  const rungGeo = new THREE.BoxGeometry(1.5, 0.085, 0.12);
  const bays = D.games.map((game, i) => {
    const th = (i - (D.games.length - 1) / 2) * SPREAD;
    const pos = new THREE.Vector3(Math.sin(th) * R, 0, -Math.cos(th) * R);
    const grp = new THREE.Group();
    grp.position.copy(pos);
    grp.lookAt(0, 0, 0);
    scene.add(grp);

    const hue = game.hue;
    const tint = new THREE.Color().setHSL(hue / 360, 0.65, 0.55);

    // the counter
    const desk = new THREE.Mesh(new THREE.BoxGeometry(6.6, 1.15, 1.7),
      new THREE.MeshStandardMaterial({ color: 0x12121a, roughness: 0.55, metalness: 0.3 }));
    desk.position.set(0, 0.575, 1.6); grp.add(desk);
    const edge = new THREE.Mesh(new THREE.BoxGeometry(6.74, 0.07, 1.84),
      new THREE.MeshStandardMaterial({ color: tint, emissive: tint, emissiveIntensity: 0.3 }));
    edge.position.set(0, 1.18, 1.6); grp.add(edge);
    const back = new THREE.Mesh(new THREE.BoxGeometry(7.6, 7.4, 0.3),
      new THREE.MeshStandardMaterial({ color: 0x0a0a11, roughness: 0.8 }));
    back.position.set(0, 3.7, -2.6); grp.add(back);
    const strip = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.06, 0.08),
      new THREE.MeshBasicMaterial({ color: tint }));
    strip.position.set(0, 7.15, -2.4); grp.add(strip);
    // each counter is a STALL: side walls, so the counter you walked up to is
    // the only one you are looking at
    const wallMat = new THREE.MeshStandardMaterial({ color: 0x0b0b12, roughness: 0.78 });
    [-3.75, 3.75].forEach((x) => {
      const w2 = new THREE.Mesh(new THREE.BoxGeometry(0.22, 7.4, 5.6), wallMat);
      w2.position.set(x, 3.7, 0); grp.add(w2);
      const lip = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.05, 5.6),
        new THREE.MeshBasicMaterial({ color: tint, transparent: true, opacity: 0.5 }));
      lip.position.set(x, 7.42, 0); grp.add(lip);
    });

    // the hero who works this corner
    const face = new THREE.PointLight(0xffd0a8, 16, 9, 2);
    face.position.set(-2.1, 2.9, 3.0); grp.add(face);
    const backlight = new THREE.PointLight(tint, 20, 8, 2);
    backlight.position.set(-3.4, 2.2, -1.6); grp.add(backlight);

    const hero = makeHero(KINDS[i % KINDS.length], hue);
    hero.position.set(-1.75, 0, -0.3); hero.scale.setScalar(1.28);
    hero.rotation.y = 0.26;
    grp.add(hero);
    const plinth = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.08, 0.16, 28),
      new THREE.MeshStandardMaterial({ color: 0x101016, roughness: 0.5, metalness: 0.35 }));
    plinth.position.set(-1.75, 0.08, -0.3); grp.add(plinth);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(1.0, 0.025, 8, 40),
      new THREE.MeshBasicMaterial({ color: tint, transparent: true, opacity: 0.55 }));
    ring.rotation.x = -Math.PI / 2; ring.position.set(-1.75, 0.17, -0.3); grp.add(ring);

    // What the vendor has on the counter: two rank crystals — where you are,
    // where you want to be — and a run of pips between them for the distance.
    // Deliberately NOT a ladder: a shop shows you goods, it does not chart them.
    const L = layoutOf(game);
    game.layout = L;
    const show = new THREE.Group();
    show.position.set(0.95, 2.6, 0.3);
    grp.add(show);

    function crystal(end, x) {
      const g2 = new THREE.Group();
      g2.position.set(x, 0, 0);
      const body = new THREE.Mesh(new THREE.OctahedronGeometry(0.52, 0),
        new THREE.MeshStandardMaterial({ color: 0x9aa0ae, roughness: 0.22, metalness: 0.45,
          emissive: 0x404654, emissiveIntensity: 0.9, flatShading: true }));
      g2.add(body);
      const halo = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.02, 8, 40),
        new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.3 }));
      halo.rotation.x = -Math.PI / 2; halo.position.y = -0.62; g2.add(halo);
      const base = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.52, 0.12, 20),
        new THREE.MeshStandardMaterial({ color: 0x14141c, roughness: 0.5, metalness: 0.4 }));
      base.position.y = -0.72; g2.add(base);
      const hit2 = new THREE.Mesh(new THREE.BoxGeometry(1.5, 2.0, 1.5),
        new THREE.MeshBasicMaterial({ visible: false }));
      hit2.userData.end = end; g2.add(hit2);
      show.add(g2);
      return { g: g2, body, halo, base, hit: hit2 };
    }
    const crys = { from: crystal("from", -0.95), to: crystal("to", 0.95) };

    // the distance between them, one pip per rung — a run of beads on the
    // counter, read left to right, never a vertical chart
    const beads = game.ladder.map((_, k) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(0.052, 8, 6),
        new THREE.MeshBasicMaterial({ color: 0x3a3a46, transparent: true, opacity: 0.5 }));
      const f2 = game.ladder.length < 2 ? 0 : k / (game.ladder.length - 1);
      m.position.set(-0.8 + f2 * 1.6, -0.62, 0);
      m.userData = { rung: k, lit: 0 };
      show.add(m);
      return m;
    });
    const arrow = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.24, 10),
      new THREE.MeshBasicMaterial({ color: tint }));
    arrow.rotation.z = -Math.PI / 2; arrow.position.set(0, -0.62, 0); show.add(arrow);

    // ── what is laid out ON the counter: the options, as objects you pick
    // up. A store does not put its extras in a list with checkboxes.
    const tray = new THREE.Group();
    tray.position.set(0.5, 1.22, 2.0);
    grp.add(tray);
    const items = D.addons.filter((a) => !a.incl).map((a, k) => {
      const it = new THREE.Group();
      it.position.set((k - 1.5) * 0.76, 0, 0);
      const pad = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.33, 0.045, 20),
        new THREE.MeshStandardMaterial({ color: 0x191922, roughness: 0.5, metalness: 0.4 }));
      it.add(pad);
      const lift = new THREE.Group(); lift.position.y = 0.22; it.add(lift);
      const mat = new THREE.MeshStandardMaterial({ color: 0x8d8d9c, roughness: 0.3,
        metalness: 0.55, emissive: tint, emissiveIntensity: 0 });
      let mesh;
      if (a.id === "stream") {                       // a lens: watch it happen
        mesh = new THREE.Group();
        const ring2 = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.04, 8, 20), mat);
        const lens = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 10), mat);
        lens.position.z = 0.02; mesh.add(ring2); mesh.add(lens);
      } else if (a.id === "priority") {              // chevrons: to the front
        mesh = new THREE.Group();
        [0, 1, 2].forEach((i2) => {
          const c = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.1, 4), mat);
          c.position.y = -0.09 + i2 * 0.1; mesh.add(c);
        });
      } else if (a.id === "soloq") {                 // a padlock: nobody else
        mesh = new THREE.Group();
        const bodyM = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.17, 0.1), mat);
        const sh = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.025, 6, 14, Math.PI), mat);
        sh.position.y = 0.1; mesh.add(bodyM); mesh.add(sh);
      } else {                                       // a dial: your hours
        mesh = new THREE.Group();
        const face2 = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.04, 18), mat);
        face2.rotation.x = Math.PI / 2;
        const hand = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.1, 0.02), mat);
        hand.position.set(0, 0.05, 0.03); mesh.add(face2); mesh.add(hand);
      }
      lift.add(mesh);
      const hit2 = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.8, 0.72),
        new THREE.MeshBasicMaterial({ visible: false }));
      hit2.position.y = 0.2; hit2.userData.addon = a.id; it.add(hit2);
      tray.add(it);
      return { a, g: it, lift, mesh, mat, pad, hit: hit2 };
    });

    // ── signage: the proof a shop puts on its wall, not in a sidebar
    const plaques = [
      { y: 5.9, x: -2.3, kind: "rating" },
      { y: 5.9, x: 0.3, kind: "clients" },
      { y: 4.3, x: 0.1, kind: "promise" },
    ].map((pl) => {
      const board = new THREE.Mesh(new THREE.BoxGeometry(pl.kind === "promise" ? 3.4 : 2.1, 0.92, 0.1),
        new THREE.MeshStandardMaterial({ color: 0x14141d, roughness: 0.6, metalness: 0.3 }));
      board.position.set(pl.x + (pl.kind === "promise" ? 0.9 : 1.05), pl.y - 0.46, -2.4);
      grp.add(board);
      return { kind: pl.kind, anchor: board };
    });

    // the hit box the floor view clicks on
    const hit = new THREE.Mesh(new THREE.BoxGeometry(7.8, 8.4, 5),
      new THREE.MeshBasicMaterial({ visible: false }));
    hit.position.set(0, 3.2, 0); hit.userData.bay = i; grp.add(hit);

    orders.push({ from: Math.min(4, game.ladder.length - 2),
                  to: Math.min(15, game.ladder.length - 1) });
    return { i, game, grp, pos, hero, show, crys, beads, arrow, ring, edge, hit, L, tint,
             face, backlight, items, tray, plaques };
  });

  /* signs over each counter, and the tier names on the open ladder ---- */
  const mkLabel = (cls) => {
    const el = document.createElement("div");
    el.className = cls;
    document.body.appendChild(el);
    return el;
  };
  const signs = bays.map((b) => {
    const el = mkLabel("sign");
    el.innerHTML = '<b>' + b.game.name + "</b><span>from " + money(b.game.floor) + "</span>";
    el.style.setProperty("--h", b.game.hue);
    el.addEventListener("click", () => go(b.i));
    return el;
  });
  const rankLabs = [mkLabel("ranklab"), mkLabel("ranklab")];
  const itemRow = document.createElement("div");
  itemRow.className = "itemrow";
  document.body.appendChild(itemRow);
  const itemLabs = D.addons.filter((a) => !a.incl).map((a) => {
    const el = document.createElement("button");
    el.type = "button";
    el.className = "itemlab";
    el.addEventListener("click", () => {
      if (picked.has(a.id)) picked.delete(a.id); else picked.add(a.id);
      paint();
    });
    itemRow.appendChild(el);
    return el;
  });
  const st = D.stats;
  const plaqueLabs = [
    { kind: "rating", html: '<b>' + st.rating + "</b><span>" + st.reviews + " reviews</span>" },
    { kind: "clients", html: '<b>' + st.clients + "</b><span>customers served</span>" },
    { kind: "promise", html: '<b>' + (D.guarantees[0] || {}).title +
        "</b><span>money-back guarantee</span>" },
  ].map((pl) => { const el = mkLabel("plaque plaque-" + pl.kind); el.innerHTML = pl.html; return el; });

  /* ── the camera rig: a walk up to a counter, not a cut ───────────── */
  // the walk between counters is timed in SECONDS, not in frames: a per-frame
  // lerp walks at half speed on a 30fps phone and crawls on a throttled tab
  const TRAVEL = 0.95;
  const camPos = new THREE.Vector3(0, 7.5, 30);
  const camAim = new THREE.Vector3(0, 2.4, -6);
  const wantPos = camPos.clone(), wantAim = camAim.clone();
  const fromPos = camPos.clone(), fromAim = camAim.clone();
  let travel = 1;
  let travelFrom = -99;
  const startTravel = () => {
    fromPos.copy(camPos); fromAim.copy(camAim);
    travel = 0; travelFrom = clock.getElapsedTime();
  };

  function framing() {
    const w = innerWidth, h = innerHeight;
    const hb = hudBox || { top: h, bottom: h, left: 0, right: 0, width: 0 };
    const stacked = hb.width > w * 0.7 || !hb.width;
    const top = 66, bot = (stacked ? hb.top : h) - 14;
    const left = stacked ? 0 : hb.right + 10;
    return { w, h, stacked, top, bot, left,
             bandH: Math.max(140, bot - top), bandW: Math.max(200, w - left) };
  }

  function place() {
    const f = framing();
    const dist = f.stacked ? 10.5 : 8.3;
    if (view === "floor") {
      const d = f.stacked ? 34 : 27;
      wantAim.set(0, 3.1, -7);
      wantPos.set(0, f.stacked ? 6.4 : 5.2, wantAim.z + d);
      const u = (2 * d * Math.tan((40 * Math.PI / 180) / 2)) / f.h;
      const dy = (f.h / 2 - (f.top + f.bandH * 0.45)) * u;
      wantPos.y -= dy; wantAim.y -= dy;
      return;
    }
    const b = bays[bay];
    // n points OUT of the room, from the centre to the bay. The customer
    // stands on the room side of the counter, so the camera goes the other way.
    const n = b.pos.clone().normalize();
    wantAim.copy(b.pos).addScaledVector(n, -1.0);
    wantAim.y = 1.75;
    wantPos.copy(wantAim).addScaledVector(n, -dist);
    wantPos.y = 1.62;   // level with the counter, not looking down at it
    // shift the whole view so the counter sits in the space the readout leaves
    const u = (2 * dist * Math.tan((40 * Math.PI / 180) / 2)) / f.h;
    const cxWant = f.left + f.bandW * 0.56, cyWant = f.top + f.bandH * 0.5;
    // screen-right is cross(viewDir, up). The other order gives screen-LEFT,
    // which shoves the counter behind the readout instead of beside it.
    const right = new THREE.Vector3().crossVectors(
      wantAim.clone().sub(wantPos).normalize(), new THREE.Vector3(0, 1, 0)).normalize();
    const dx = (cxWant - f.w / 2) * u, dy = (f.h / 2 - cyWant) * u;
    wantPos.addScaledVector(right, -dx); wantAim.addScaledVector(right, -dx);
    wantPos.y -= dy; wantAim.y -= dy;
    // the counter display sizes to the space the readout leaves it
    const fit = Math.min(0.72, Math.max(0.45, (f.bandH * 0.001)));
    b.show.scale.setScalar(fit);
  }

  function go(i) {
    bay = i; view = "bay"; startTravel();
    html.dataset.view = "bay";
    $("[data-back]").hidden = false;
    $("[data-hint]").textContent = "Pick your ranks · tap the hero for another booster";
    shown = (q() || { t: 0 }).t; paint(); place(); nextBooster(0);
    bays[bay].hero.userData.greet = clock.getElapsedTime() + TRAVEL * 0.55;
  }
  function toFloor() {
    view = "floor"; startTravel();
    html.dataset.view = "floor";
    $("[data-back]").hidden = true;
    $("[data-hint]").textContent = "Tap a counter to walk up";
    place();
  }
  fillDirectory(go);
  $("[data-back]").addEventListener("click", toFloor);

  /* ── input ──────────────────────────────────────────────────────── */
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  const hitP = new THREE.Vector3();
  let drag = null, hover = -1, itemHover = "", par = { x: 0, y: 0 };
  const labelEl = $("#rankLabel");
  const toNdc = (e) => {
    ndc.x = (e.clientX / innerWidth) * 2 - 1;
    ndc.y = -(e.clientY / innerHeight) * 2 + 1;
  };
  // a crystal is SPUN: drag it and the ranks roll past, like a dial on the
  // counter. 15px of travel is one rank, which is fast enough for a 31-rung
  // ladder and slow enough to land on the one you meant.

  canvas.addEventListener("pointerdown", (e) => {
    toNdc(e); ray.setFromCamera(ndc, camera);
    if (view === "floor") {
      const h = ray.intersectObjects(bays.map((b) => b.hit));
      if (h.length) go(h[0].object.userData.bay);
      return;
    }
    const b = bays[bay];
    if (ray.intersectObjects([b.hero], true).length) { nextBooster(); return; }
    const pick = ray.intersectObjects(b.items.map((it) => it.hit));
    if (pick.length) {
      const id = pick[0].object.userData.addon;
      if (picked.has(id)) picked.delete(id); else picked.add(id);
      paint();
      return;
    }
    const h = ray.intersectObjects([b.crys.from.hit, b.crys.to.hit]);
    if (!h.length) return;
    // the crystal is the readout, not the control — tapping it takes you to
    // the dropdown that actually changes it
    const sel = $('[data-sel="' + h[0].object.userData.end + 'Tier"]');
    if (sel) { sel.focus(); sel.scrollIntoView({ block: "nearest" }); }
  });
  canvas.addEventListener("pointermove", (e) => {
    toNdc(e); par.x = ndc.x; par.y = ndc.y;

    ray.setFromCamera(ndc, camera);
    if (view === "floor") {
      const h = ray.intersectObjects(bays.map((b) => b.hit));
      hover = h.length ? h[0].object.userData.bay : -1;
      canvas.style.cursor = h.length ? "pointer" : "default";
      labelEl.hidden = true;
      return;
    }
    const b = bays[bay];
    const onItem = ray.intersectObjects(b.items.map((it) => it.hit));
    itemHover = onItem.length ? onItem[0].object.userData.addon : "";
    const onCry = ray.intersectObjects([b.crys.from.hit, b.crys.to.hit]);
    hover = onCry.length ? onCry[0].object.userData.end : -1;
    canvas.style.cursor = (onItem.length || onCry.length
      || ray.intersectObjects([b.hero], true).length) ? "pointer" : "default";
    labelEl.hidden = true;
  });
  const up = () => { drag = null; canvas.style.cursor = "default"; };
  canvas.addEventListener("pointerup", up);
  canvas.addEventListener("pointercancel", up);
  canvas.addEventListener("pointerleave", () => { labelEl.hidden = true; hover = -1; });
  canvas.addEventListener("wheel", (e) => {
    if (view !== "bay") return;
    e.preventDefault(); setEnd("to", O().to + (e.deltaY > 0 ? -1 : 1));
  }, { passive: false });
  addEventListener("keydown", (e) => {
    const t = (e.target.tagName || "").toLowerCase();
    if (t === "select" || t === "input") return;
    if (e.key === "Escape" && view === "bay") { toFloor(); return; }
    if (view !== "bay") return;
    const end = e.shiftKey ? "from" : "to";
    if (e.key === "ArrowUp") setEnd(end, O()[end] + 1);
    else if (e.key === "ArrowDown") setEnd(end, O()[end] - 1);
    else return;
    e.preventDefault();
  });

  /* who is on shift at this counter --------------------------------- */
  const card = document.createElement("div");
  card.className = "booster";
  card.innerHTML = '<i class="bdot"></i><b data-b-handle></b><span data-b-peak></span>' +
    '<span class="bwr" data-b-wr></span><em>tap for another</em>';
  document.body.appendChild(card);
  const picks = [];
  function nextBooster(step) {
    const list = G().boosters;
    card.style.visibility = list.length ? "visible" : "hidden";
    if (!list.length) return;
    picks[bay] = (((picks[bay] || 0) + (step === undefined ? 1 : step)) % list.length + list.length) % list.length;
    const b = list[picks[bay]];
    card.querySelector("[data-b-handle]").textContent = b.handle;
    card.querySelector("[data-b-peak]").textContent = b.tier || b.peak;
    card.querySelector("[data-b-wr]").textContent = b.wr + " win · " + b.orders + " orders";
    const c = new THREE.Color().setHSL(b.hue / 360, 0.62, 0.6);
    card.style.setProperty("--who", "#" + c.getHexString());
    const ud2 = bays[bay].hero.userData;
    ud2.accent.color.copy(c); ud2.accent.emissive.copy(c);
    ud2.glow.color.copy(c.clone().offsetHSL(0, 0, 0.2));
    swapAt = clock.getElapsedTime();
  }
  let swapAt = -9;

  /* ── layout, measured rather than written down ───────────────────── */
  let hudBox = null;
  const measureHud = () => {
    const h = document.querySelector('.hud[data-when="bay"]');
    const d = document.querySelector('.dir[data-when="floor"]');
    const el = view === "bay" ? h : d;
    hudBox = el && el.offsetWidth ? el.getBoundingClientRect() : null;
  };
  function size() {
    renderer.setSize(innerWidth, innerHeight, false);
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    measureHud();
    const was = travel;
    place();
    if (was >= 1) { camPos.copy(wantPos); camAim.copy(wantAim); }
  }
  addEventListener("resize", () => { size(); labelEl.hidden = true; });
  size();

  const clock = new THREE.Clock();
  const v = new THREE.Vector3();
  const project = (p) => { v.copy(p).project(camera); return v; };
  // Place a label at a projected point. A point behind the camera or well
  // outside the frustum is HIDDEN, never clamped: clamping parks it in the
  // corner, on top of the readout, which is what the first version did.
  function placeLabel(el, vec, alpha, clearHud) {
    if (vec.z >= 1 || Math.abs(vec.x) > 1.25 || Math.abs(vec.y) > 1.25) {
      el.style.opacity = "0"; return false;
    }
    const x = (vec.x + 1) / 2 * innerWidth, y = (-vec.y + 1) / 2 * innerHeight;
    const half = el.offsetWidth / 2 + 8;
    el.style.left = Math.max(half, Math.min(innerWidth - half, x)) + "px";
    el.style.top = Math.max(70, Math.min(innerHeight - 24, y)) + "px";
    const hb = hudBox;
    const clash = clearHud && hb && x > hb.left - 30 && x < hb.right + 30
                             && y > hb.top - 24 && y < hb.bottom + 24;
    el.style.opacity = clash ? "0" : String(alpha);
    return !clash;
  }

  function frame() {
    const t = clock.getElapsedTime();
    travel = Math.min(1, (t - travelFrom) / TRAVEL);
    const e = 1 - Math.pow(1 - travel, 3);
    camPos.lerpVectors(fromPos, wantPos, e);
    camAim.lerpVectors(fromAim, wantAim, e);
    camera.position.copy(camPos);
    camera.position.x += par.x * (view === "bay" ? 0.5 : 1.2);
    camera.position.y += par.y * 0.3;
    camera.lookAt(camAim);

    bays.forEach((b, bi) => {
      const here = bi === bay && view === "bay";
      const o = orders[bi];
      const lo = Math.min(o.from, o.to), hi = Math.max(o.from, o.to);
      const cf = b.L.tierOf[o.from].color, ct = b.L.tierOf[o.to].color;
      [["from", cf], ["to", ct]].forEach(([end, hex], k) => {
        const c = b.crys[end], col = new THREE.Color(hex);
        c.body.material.color.lerp(col, 0.12);
        c.body.material.emissive.lerp(col, 0.12);
        c.body.material.emissiveIntensity = (end === "to" ? 1.25 : 0.7)
          + (here && hover === end ? 0.5 : 0);
        c.body.rotation.y = t * (end === "to" ? 0.6 : 0.35) + k;
        c.body.rotation.x = Math.sin(t * 0.7 + k) * 0.12;
        const lift = (here && hover === end ? 0.14 : 0) + Math.sin(t * 1.1 + k * 2) * 0.04;
        c.body.position.y += (lift - c.body.position.y) * 0.12;
        c.halo.material.color.copy(col);
        c.halo.material.opacity = 0.25 + (here && hover === end ? 0.35 : 0.1);
        c.halo.rotation.z = t * (end === "to" ? 0.5 : -0.4);
      });

      // the beads between them: the distance, read left to right
      b.beads.forEach((m, i) => {
        const inSpan = i >= lo && i <= hi;
        m.userData.lit += ((inSpan ? 1 : 0) - m.userData.lit) * 0.16;
        const l = m.userData.lit;
        m.material.color.lerp(new THREE.Color(inSpan ? b.L.tierOf[i].color : 0x3a3a46), 0.12);
        m.material.opacity = 0.32 + l * 0.6;
        m.scale.setScalar(0.8 + l * (0.7 + 0.25 * Math.sin(t * 3 - i * 0.35)));
      });
      const span01 = b.game.ladder.length < 2 ? 0 : hi / (b.game.ladder.length - 1);
      b.arrow.position.x = -0.8 + span01 * 1.6 + 0.1;

      // the vendor. Three things do the work: weight that shifts, a head
      // that follows the pointer, and a greeting when you walk up to them.
      const hero = b.hero, ud = hero.userData;
      const span = (o.to - o.from) / (b.game.ladder.length - 1);
      const sway = Math.sin(t * 0.7 + bi);
      ud.body.position.y = Math.sin(t * 1.1 + bi) * 0.018;
      ud.body.rotation.z = sway * 0.022;
      ud.body.position.x = sway * 0.03;
      ud.torso.scale.set(1, 1 + Math.sin(t * 1.6 + bi) * 0.016, 1);
      ud.legs[0].rotation.x = sway * 0.03;
      ud.legs[1].rotation.x = -sway * 0.03;
      if (ud.cape) ud.cape.rotation.x = 0.04 + Math.sin(t * 0.8 + bi) * 0.03;
      if (ud.orb) { ud.orb.rotation.y = t * 1.1; ud.orb.rotation.x = t * 0.5; }

      // face the customer when they are at this counter, relax when not
      const faceYou = here ? 0 : 0.3;
      hero.rotation.y += (faceYou - hero.rotation.y) * 0.05;

      // the head follows the pointer, clamped so it never looks possessed
      const yaw = here ? par.x * 0.42 : 0, pitch = here ? -par.y * 0.22 : 0;
      ud.head.rotation.y += (yaw - ud.head.rotation.y) * 0.08;
      ud.head.rotation.x += (pitch + span * 0.1 - ud.head.rotation.x) * 0.08;

      // the greeting: a raised hand over the first second at the counter
      const gt = t - ud.greet;
      const wave = gt < 1.4 ? Math.sin(Math.min(1, gt / 1.4) * Math.PI) : 0;
      const lead = ud.arms[1], off = ud.arms[0];
      lead.arm.rotation.x = -wave * 1.9 + Math.sin(t * 0.8 + bi) * 0.04;
      lead.arm.rotation.z = -0.07 - wave * 0.5;
      lead.fore.rotation.z = wave * Math.sin(gt * 12) * 0.25;
      off.arm.rotation.x = Math.sin(t * 0.8 + bi + 1) * 0.04;
      off.arm.rotation.z = 0.07;

      const sw = here ? Math.max(0, 1 - (t - swapAt) / 0.5) : 0;
      hero.scale.setScalar(1.28 * (1 - sw * 0.04));
      ud.accent.emissiveIntensity = 0.45 + span * 0.8 + sw * 2;
      ud.eyes.forEach((e2) => (e2.visible = e2.visible && true));
      b.ring.material.opacity = 0.32 + (here ? 0.3 : 0.08) + span * 0.2;
      const near = view === "floor";
      b.face.intensity = here ? 22 : (near ? 7 : 0);
      b.backlight.intensity = here ? 24 : (near ? 9 : 0);
      b.edge.material.emissiveIntensity = here ? 0.4 : (bi === hover && view === "floor" ? 1.4 : 0.7);
    });

    // the signs, only while the whole floor is in view
    signs.forEach((el, i) => {
      if (view !== "floor") { el.style.opacity = "0"; el.style.pointerEvents = "none"; return; }
      const p = project(bays[i].grp.localToWorld(new THREE.Vector3(0, 8.2, -2.4)));
      el.style.left = ((p.x + 1) / 2 * innerWidth) + "px";
      el.style.top = ((-p.y + 1) / 2 * innerHeight) + "px";
      const sx = (p.x + 1) / 2 * innerWidth, sy = (-p.y + 1) / 2 * innerHeight;
      const hb = hudBox;
      const clash = hb && sx > hb.left - 70 && sx < hb.right + 70
                       && sy > hb.top - 26 && sy < hb.bottom + 26;
      const on = p.z < 1 && !clash;
      el.style.opacity = on ? String(e) : "0";
      el.style.pointerEvents = on ? "auto" : "none";
      el.classList.toggle("is-hover", hover === i);
    });

    // the items on the counter: picked ones lift and light
    if (view === "bay") {
      const b = bays[bay];
      b.items.forEach((it, k) => {
        const on = picked.has(it.a.id), live = applies(it.a);
        itemLabs[k].hidden = false;
        it.g.visible = live;
        const el = itemLabs[k];
        el.hidden = !live;
        if (!live) return;
        const want = on ? 0.36 : (itemHover === it.a.id ? 0.26 : 0.18);
        it.lift.position.y += (want - it.lift.position.y) * 0.16;
        it.lift.rotation.y += ((on ? t * 0.9 : 0) - it.lift.rotation.y) * 0.1;
        it.mat.emissiveIntensity += ((on ? 1.5 : (itemHover === it.a.id ? 0.5 : 0))
          - it.mat.emissiveIntensity) * 0.14;
        it.mat.color.lerp(new THREE.Color(on ? 0xffffff : 0x8d8d9c), 0.1);
        const r2 = q();
        const line = r2 && r2.lines.find((l) => l.id === it.a.id);
        const r0 = raw();
        const cost = it.a.pct ? "+" + money(line ? line.cost : costOf(r0 || {}, it.a.id))
                              : "FREE";
        el.innerHTML = "<b>" + it.a.name + "</b><span>" + cost + "</span>";
        el.classList.toggle("is-on", on);
        el.setAttribute("aria-pressed", String(on));

      });
      // the whole row, anchored to the counter it belongs to
      placeLabel(itemRow, project(b.tray.getWorldPosition(new THREE.Vector3())
        .add(new THREE.Vector3(0, -0.5, 0.2))), e, true);

      b.plaques.forEach((pl, k) => {
        const el = plaqueLabs[k];
        placeLabel(el, project(pl.anchor.getWorldPosition(new THREE.Vector3())), e * 0.95, true);
      });
    } else {
      itemRow.style.opacity = "0";
      plaqueLabs.forEach((el) => (el.style.opacity = "0"));
    }

    // the rank each crystal is showing, named under it
    if (view === "bay") {
      const b = bays[bay], g = G(), o = O();
      [["from", rankLabs[0]], ["to", rankLabs[1]]].forEach(([end, el]) => {
        const c = b.crys[end];
        const p = project(c.g.getWorldPosition(new THREE.Vector3()).add(
          new THREE.Vector3(0, -0.95 * b.show.scale.x, 0)));
        el.textContent = g.ladder[o[end]];
        el.style.color = b.L.tierOf[o[end]].color;
        placeLabel(el, p, e, true);
      });
    } else rankLabs.forEach((el) => { el.style.opacity = "0"; });

    // the hero's name plate
    if (view === "bay") {
      const b = bays[bay];
      placeLabel(card, project(b.grp.localToWorld(new THREE.Vector3(-2.45, 3.1, -0.3))), e, true);
    } else card.style.opacity = "0";

    odometer();
    renderer.render(scene, camera);
    requestAnimationFrame(frame);
  }

  // a debug handle for the prototype only — nothing on the live site reads it
  window.__shop = { camera, bays, place, framing, go, toFloor,
                    state: () => ({ view, bay, camPos: camPos.toArray(),
                                    camAim: camAim.toArray(),
                                    wantPos: wantPos.toArray(), wantAim: wantAim.toArray() }) };

  nextBooster(0);
  toFloor();
  requestAnimationFrame(frame);
  return true;
}

/* ── the hand-off ──────────────────────────────────────────────────── */
function handOff() {
  const r = q(); if (!r) return;
  const g = G(), o = O();
  try {
    const rec = { game: g.name, service: "division", from: g.ladder[o.from],
                  to: g.ladder[o.to], mode, addons: [] };
    localStorage.setItem("esb.order.g." + g.slug, JSON.stringify(rec));
    localStorage.setItem("esb.order.last.v1", g.slug);
    localStorage.setItem("esb.order.v1", JSON.stringify(rec));
  } catch (e) { /* private mode */ }
  const hint = $("[data-hint]");
  hint.hidden = false;
  hint.textContent = "→ checkout · " + g.short + " · " + g.ladder[o.from] + " → "
    + g.ladder[o.to] + " · " + mode + " · " + money(r.t) + "  (prototype)";
}

/* ── boot ──────────────────────────────────────────────────────────── */
fetch("assets/shop.json").then((r) => r.json()).then((d) => {
  D = d;
  D.games.forEach((g) => { g.layout = layoutOf(g); });
  if (!orders.length) D.games.forEach((g) => orders.push({
    from: Math.min(4, g.ladder.length - 2), to: Math.min(15, g.ladder.length - 1) }));
  $("[data-free]").textContent = D.roster.free;
  fillSelects();
  wirePickers();
  paint();
  shown = (q() || { t: 0 }).t;
  $$("[data-mode]").forEach((b) => b.addEventListener("click", () => { mode = b.dataset.mode; paint(); }));
  $("[data-cta]").addEventListener("click", handOff);
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduced && mount()) {
    html.classList.remove("no-webgl");
    $("[data-flat]").hidden = true;
  } else {
    fillDirectory((i) => { bay = i; paint(); });
  }
}).catch((e) => { console.error("shop.json failed", e); });
