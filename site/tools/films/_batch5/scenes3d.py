#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 3D half of batch 5: six scenes, and every one of them is THE RANK.

⚠ THE SPLIT BETWEEN THE TWO MEDIA IS THE ARGUMENT, NOT A STYLE CHOICE. Footage
shows the PERSON — a man at a screen, losing — because that is what a camera is
for and what a drawn frame never gets right. 3D shows the RANK, because the one
thing no camera on earth can point at is a ladder being climbed. So the cutaway
lands on line 3 of every script, the exact word where the film stops describing
the problem and starts selling the answer, and it goes back to footage for the
payoff. A 3D beat dropped anywhere else is decoration.

⚠ AND IT IS THE BRAND'S OWN LIGHT. The scenes below set GEOMETRY and a CAMERA and
nothing else: the key is the site's `--ember-lit`, the rim is `--diamond`, the
ground is `--bg`, all of it inherited from `_batch3/stage3d.py`. The batch that
gave each film its own neon palette was rejected for exactly that — the colours
are not ours to change, only the scene is.

Each scene is a function of (t0, dur) — when the act starts and how long it runs —
and returns (OBJECTS, UPDATE, CAMERA) for `stage3d.module()`. `u` is scene-local
time, `t` the film's. Everything below is a pure function of it: no accumulation
between calls, no Math.random, no Date.now, or a seek lands on a different frame
than a play-through and the render tears.

Which scene a film gets is decided by WHAT IT SELLS, in make5.py's SCENE table —
a film about net wins gets the meter, a film about picking your booster gets the
roster ring. Six scenes over thirty films means each is seen five times, which is
the point at which a viewer starts recognising the brand rather than the asset.
"""

# ── ladder ───────────────────────────────────────────────────────────────────
# Twelve rungs, lit from the bottom up by a travelling light. THE climb, said
# plainly. The default, and the one most films get.
LADDER = ("""
const RUNGS = 12, rungs = [], rglow = [];
for (let i = 0; i < RUNGS; i++) {
  const w = 5.6 - i * 0.17;
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.34, 1.5), mat(0x241c22, { roughness: .55 }));
  m.position.set(0, -6.4 + i * 1.42, 0);
  scene.add(m); rungs.push(m);
  const g = glow(ACC, 9); g.position.copy(m.position); rglow.push(g);
}
const spine = new THREE.Mesh(new THREE.BoxGeometry(0.22, RUNGS * 1.42, 0.22), mat(0x191320));
spine.position.y = -6.4 + (RUNGS - 1) * 0.71; scene.add(spine);
const crown = new THREE.Mesh(new THREE.OctahedronGeometry(1.5, 0), mat(ICE, { roughness: .2, emissive: 0x16243a }));
crown.position.y = -6.4 + RUNGS * 1.42 + 0.6; scene.add(crown);
const cglow = glow(ICE, 20); cglow.position.copy(crown.position);
""", """
  const climb = ease(seg(u, 0.25, D * 0.68)) * RUNGS;
  for (let i = 0; i < RUNGS; i++) {
    const lit = cl(climb - i);
    rungs[i].material.color.setHex(lit > 0.02 ? ACC : 0x241c22);
    rungs[i].material.emissive.setHex(lit > 0.02 ? 0x51200a : 0x000000);
    rungs[i].material.emissiveIntensity = lit * 1.5;
    rungs[i].scale.setScalar(1 + lit * 0.09);
    rglow[i].material.opacity = lit * 0.5 * (0.7 + 0.3 * Math.sin(u * 5 + i));
    rglow[i].lookAt(camera.position);
  }
  const done = cl((climb - RUNGS + 1.2) / 1.2);
  crown.rotation.y = u * 0.8; crown.rotation.x = Math.sin(u * 0.6) * 0.2;
  crown.scale.setScalar(0.3 + done * 0.9 + Math.sin(u * 4) * 0.03 * done);
  crown.material.emissiveIntensity = done * 2.2;
  cglow.material.opacity = done * 0.72; cglow.lookAt(camera.position);
""", """
  /* ⚠ THE CAMERA PULLS BACK AS IT RISES, and both halves are load-bearing.
     fov is VERTICAL, so at 0.5625 aspect the HORIZONTAL field is about half of
     it: at z=15 the frame is ~6.5 units wide, which is narrower than the rungs
     themselves — the first cut of this scene rendered as orange bars running off
     both edges, with no ladder readable at all and the crown never in shot. It
     ends at z=27, where the frame is ~11 wide and ~20 tall and the whole lit
     column plus its crown is inside it. Starting tight and widening is also the
     shot the scene is for: it opens on the rung you are stuck at and finishes on
     the distance covered. */
  const rise = ease(seg(t - T0, 0.15, D * 0.72));
  camera.position.set(Math.sin(t * 0.22) * 2.2, lerp(-7.6, 2.4, rise), lerp(17.0, 27.0, rise));
  camera.lookAt(0, lerp(-6.8, 2.4, rise), 0);""")

# ── shard ────────────────────────────────────────────────────────────────────
# The site's own mark, assembled out of the dark and then lit. For the films that
# close on the brand rather than on a mechanic.
SHARD = ("""
const PIECES = 26, bits = [];
for (let i = 0; i < PIECES; i++) {
  const s = 0.5 + hash(i, 7) * 0.9;
  const m = new THREE.Mesh(new THREE.TetrahedronGeometry(s, 0), mat(i % 3 ? EMB : ICE, { roughness: .35 }));
  m.userData = { a: hash(i, 1) * 6.283, r: 9 + hash(i, 2) * 9, y: (hash(i, 3) - 0.5) * 14,
                 sp: 0.4 + hash(i, 4) * 0.8, tx: (hash(i, 5) - 0.5) * 2.2,
                 ty: (hash(i, 6) - 0.5) * 3.4, tz: (hash(i, 8) - 0.5) * 2.2 };
  scene.add(m); bits.push(m);
}
const core = new THREE.Mesh(new THREE.OctahedronGeometry(2.6, 0), mat(ACC, { roughness: .22, emissive: 0x3a1206 }));
scene.add(core);
const cg = glow(EMB, 30);
""", """
  const a = ease(seg(u, 0.1, D * 0.6));
  for (let i = 0; i < PIECES; i++) {
    const b = bits[i], d = b.userData;
    const ang = d.a + u * d.sp * (1 - a * 0.85);
    b.position.set(lerp(Math.cos(ang) * d.r, d.tx, a), lerp(d.y, d.ty, a), lerp(Math.sin(ang) * d.r, d.tz, a));
    b.rotation.set(u * d.sp, ang, u * 0.3);
    b.scale.setScalar(lerp(1, 0.28, a));
    b.material.emissive.setHex(0x2a1205); b.material.emissiveIntensity = a * 1.6;
  }
  core.rotation.set(Math.sin(u * 0.4) * 0.25, u * 0.7, 0);
  core.scale.setScalar(a * (1 + Math.sin(u * 3.4) * 0.04));
  core.material.emissiveIntensity = a * 2.6;
  cg.material.opacity = a * 0.78; cg.lookAt(camera.position);
""", """
  /* ⚠ ITS OWN CAMERA, KEYED TO THE ACT. stage3d's default is keyed to ABSOLUTE
     time — `seg(t, 0, 11)` — which was written for a film that opens on its 3D.
     Here the act starts around t=11, so the default push has already finished
     before the scene is on screen and the shot arrives inert. */
  const d = ease(seg(t - T0, 0, D));
  camera.position.set(Math.sin(t * 0.18) * 2.6, lerp(2.6, 0.6, d), lerp(23.0, 16.5, d));
  camera.lookAt(0, 0.2, 0);""")

# ── run ──────────────────────────────────────────────────────────────────────
# Gates coming at the camera, faster and faster. For the films whose answer is
# SPEED — days instead of months, a queue somebody else sits in.
RUN = ("""
/* ⚠ SPACED 4.2, NOT 7.5. At the wider spacing the opening frame held a single
   small ring on an empty plane — the tunnel only existed once the run was
   already at speed, which is the half of the shot the cut lands on. */
const GATES = 30, GAP = 4.2, gates = [];
for (let i = 0; i < GATES; i++) {
  const g = new THREE.Mesh(new THREE.TorusGeometry(4.4, 0.15, 8, 36),
                           mat(i % 3 ? 0x5a4048 : ACC, { roughness: .4, emissive: 0x2a1206 }));
  g.position.z = -i * GAP; scene.add(g); gates.push(g);
}
const spark = glow(EMB, 26);
""", """
  const span = GATES * GAP;
  const trav = u * 9 + ease(seg(u, 0, D)) * u * 5.2;   /* accelerating, still pure in t */
  for (let i = 0; i < GATES; i++) {
    const g = gates[i];
    let z = -i * GAP + trav;
    z = ((z + 18) % span + span) % span - span + 18;
    g.position.z = z;
    const near = cl(1 - Math.abs(z + 6) / 44);
    g.material.emissive.setHex(0x4a1b08);
    g.material.emissiveIntensity = 0.5 + near * 2.0;
    g.rotation.z = u * 0.5 + i * 0.4;
    g.scale.setScalar(1 + near * 0.12);
  }
  spark.position.set(0, 0, -16); spark.material.opacity = 0.3 + 0.25 * Math.sin(u * 3);
  spark.lookAt(camera.position);
""", """
  camera.position.set(Math.sin(t * 0.6) * 0.7, Math.cos(t * 0.5) * 0.5, 20);
  camera.lookAt(0, 0, -10);""")

# ── roster ───────────────────────────────────────────────────────────────────
# A ring of players, one of whom lights and comes forward. For the films about
# WHO plays it, and about choosing him by name.
ROSTER = ("""
/* ⚠ RADIUS 4, NOT 7.4. fov is VERTICAL: at 0.5625 aspect the frame is only
   ~0.43 x the camera distance WIDE, so a ring of radius 7.4 needs the camera 35
   units out to fit across — at which point the seats are specks. The first cut
   of this scene framed it from ring height as well, which made the circle
   edge-on: fourteen players read as a row of dark lumps on a wire. */
const SEATS = 14, R = 3.0, seats = [], sglow = [];
for (let i = 0; i < SEATS; i++) {
  const a = (i / SEATS) * 6.283;
  const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.55, 0),
                           mat(0x4a3b4e, { roughness: .45, emissive: 0x1b1016 }));
  m.position.set(Math.cos(a) * R, 0, Math.sin(a) * R);
  m.userData = { a: a };
  scene.add(m); seats.push(m);
  const g = glow(ACC, 5); sglow.push(g);
}
const chosen = 3;
const ring = new THREE.Mesh(new THREE.TorusGeometry(R, 0.045, 6, 80),
                            mat(0x6a4a3a, { emissive: 0x2a1206 }));
ring.rotation.x = Math.PI / 2; scene.add(ring);
""", """
  const spin = u * 0.38, pick = ease(seg(u, D * 0.42, D * 0.42));
  for (let i = 0; i < SEATS; i++) {
    const m = seats[i], a = m.userData.a + spin;
    const isIt = i === chosen;
    const r = R - (isIt ? pick * 1.6 : 0);
    m.position.set(Math.cos(a) * r, isIt ? pick * 2.2 : 0, Math.sin(a) * r);
    m.rotation.set(u * 0.5, a, 0);
    m.scale.setScalar(isIt ? 1 + pick * 1.5 : 1 - pick * 0.2);
    m.material.color.setHex(isIt && pick > 0.04 ? ACC : 0x4a3b4e);
    m.material.emissive.setHex(isIt ? 0x4a1b08 : 0x1b1016);
    m.material.emissiveIntensity = isIt ? 0.4 + pick * 2.2 : 0.9;
    sglow[i].position.copy(m.position);
    sglow[i].material.opacity = isIt ? pick * 0.7 : 0.14;
    sglow[i].lookAt(camera.position);
  }
  ring.rotation.z = spin;
""", """
  /* High and looking down, so the circle reads AS a circle, then dropping
     toward the one that was picked. */
  /* ⚠ THE RING MUST FIT AT THE CLOSEST POINT OF THE MOVE, not at the widest.
     Sized off the start, this came in to 14.7 units by the time the pick lands —
     a 6.3-unit-wide frame around an 8-unit ring — and the circle ran off both
     edges as an arc. The push is also held back to the last 60%, so the shot
     reads as a ring of players first and a choice second. */
  const d = ease(seg(t - T0, D * 0.38, D * 0.58));
  camera.position.set(Math.sin(t * 0.25) * 1.5, lerp(16.0, 9.5, d), lerp(15.5, 12.0, d));
  camera.lookAt(0, lerp(0, 1.4, d), 0);""")

# ── wall ─────────────────────────────────────────────────────────────────────
# A wall of blocks with a shard going through it. For the films whose issue is a
# WALL — the rating that will not move, the promo game, the division you cannot
# close.
WALL = ("""
const CX = 7, CY = 9, blocks = [];
for (let y = 0; y < CY; y++) for (let x = 0; x < CX; x++) {
  /* ⚠ LIT ENOUGH TO BE A WALL. At 0x241d26 the blocks were all but black and
     the shot opened on an empty grid with a spark in it: the thing that breaks
     has to be visible for the breaking to mean anything. */
  const m = new THREE.Mesh(new THREE.BoxGeometry(1.5, 1.5, 1.5),
                           mat(0x4a3c44, { roughness: .62, emissive: 0x1a1016 }));
  /* ⚠ SPACED 1.86 AROUND A 1.5 BLOCK. At 1.62 the gaps were 0.12 and the
     seven-by-nine grid rendered as one flat slab with hairlines on it — there
     was no wall on screen for the shard to break. */
  const bx = (x - (CX - 1) / 2) * 1.86, by = (y - (CY - 1) / 2) * 1.86;
  /* A little depth per block, so the key light separates them. */
  m.position.set(bx, by, (hash(y * CX + x, 9) - 0.5) * 0.5);
  /* ⚠ THE REST POSITION IS STORED, NEVER READ BACK OFF THE MESH. renderAt is a
     pure function of t and is called on a SEEK, so a block that moves relative to
     where it already is drifts a different distance depending on which frames the
     renderer happened to ask for — the same film renders twice and differs. */
  const i = y * CX + x;
  m.userData = { bx: bx, by: by, d: Math.hypot(bx, by),
                 vx: (hash(i, 1) - 0.5) * 13, vy: (hash(i, 2) - 0.5) * 13,
                 vz: 2 + hash(i, 3) * 13, rr: (hash(i, 4) - 0.5) * 7 };
  scene.add(m); blocks.push(m);
}
const pike = new THREE.Mesh(new THREE.OctahedronGeometry(1.5, 0), mat(ACC, { roughness: .2, emissive: 0x4a1b08 }));
scene.add(pike);
const pg = glow(EMB, 22);
""", """
  const hit = D * 0.44, fly = cl((u - hit) / (D * 0.48));
  pike.position.set(0, 0, lerp(-30, 6.0, ease(seg(u, 0, hit))));
  pike.rotation.set(u * 2.2, u * 1.6, 0);
  pike.material.emissiveIntensity = 1.4 + Math.sin(u * 9) * 0.4;
  pike.scale.setScalar(1 + fly * 0.25);
  pg.position.copy(pike.position); pg.material.opacity = 0.55; pg.lookAt(camera.position);
  for (const b of blocks) {
    const d = b.userData;
    /* The break travels outward from the centre, so the hole opens where the
       shard went through rather than the whole wall leaving at once. */
    const k = ease(cl(fly * 2.2 - d.d * 0.1));
    b.position.set(d.bx + d.vx * k, d.by + d.vy * k, d.vz * k);
    b.rotation.set(d.rr * k * 2.2, d.vx * k * 0.3, d.vy * k * 0.3);
    b.scale.setScalar(Math.max(0.02, 1 - k * 0.7));
    b.material.emissive.setHex(0x3a1206);
    b.material.emissiveIntensity = 0.55 + cl(1 - d.d * 0.13) * (1 - fly) * 1.1;
  }
""", """
  const d = ease(seg(t - T0, 0, D));
  camera.position.set(Math.sin(t * 0.25) * 2.4, 1.0, lerp(23.0, 19.5, d));
  camera.lookAt(0, 0, 0);""")

# ── meter ────────────────────────────────────────────────────────────────────
# A column filling and going over the top. For the films that sell a COUNT —
# net wins, placements, the last division.
METER = ("""
const SEGS = 18, cells = [];
for (let i = 0; i < SEGS; i++) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(3.4, 0.62, 1.1), mat(0x221b26, { roughness: .55 }));
  m.position.y = -6.4 + i * 0.78; scene.add(m); cells.push(m);
}
const shell = new THREE.Mesh(new THREE.BoxGeometry(4.0, SEGS * 0.78 + 0.5, 1.5),
  new THREE.MeshStandardMaterial({ color: 0x15111b, roughness: .8, metalness: .05,
    wireframe: true, transparent: true, opacity: .4 }));
shell.position.y = -6.4 + (SEGS - 1) * 0.39; scene.add(shell);
const cap = new THREE.Mesh(new THREE.OctahedronGeometry(1.25, 0), mat(ICE, { roughness: .2, emissive: 0x16243a }));
cap.position.y = -6.4 + SEGS * 0.78 + 0.9; scene.add(cap);
const mg = glow(EMB, 24);
""", """
  const fill = ease(seg(u, 0.2, D * 0.66)) * SEGS;
  for (let i = 0; i < SEGS; i++) {
    const lit = cl(fill - i);
    cells[i].material.color.setHex(lit > 0.02 ? ACC : 0x221b26);
    cells[i].material.emissive.setHex(0x4a1b08);
    cells[i].material.emissiveIntensity = lit * 1.7;
    cells[i].scale.set(1 + lit * 0.06, 1, 1 + lit * 0.2);
  }
  const over = cl((fill - SEGS + 1) / 1.2);
  mg.position.y = -6.4 + Math.min(fill, SEGS) * 0.78;
  mg.material.opacity = 0.45 + 0.2 * Math.sin(u * 6); mg.lookAt(camera.position);
  cap.rotation.y = u * 1.1; cap.scale.setScalar(0.25 + over * 1.0);
  cap.material.emissiveIntensity = over * 2.4;
""", """
  const d = ease(seg(t - T0, 0, D));
  camera.position.set(Math.sin(t * 0.2) * 2.6, -2.6 + d * 5.0, 16.5 - d * 1.6);
  camera.lookAt(0, -2.0 + d * 5.4, 0);""")

SCENES = {"ladder": LADDER, "shard": SHARD, "run": RUN,
          "roster": ROSTER, "wall": WALL, "meter": METER}


def build(kind, t0, dur):
    """(objects, update, camera) for `stage3d.module()`, with the act's clock baked in."""
    objects, update, camera = SCENES[kind]
    pre = "const T0 = %.3f, D = %.3f;\n" % (t0, dur)
    # `u` is scene-local and CLAMPED: the act is a window inside a longer film, and
    # a scene that keeps evolving while hidden arrives at its next cut mid-gesture.
    #
    # ⚠ NOTHING HERE IS %-FORMATTED, and a scene must never be written as if it
    # were. stage3d.module() substitutes these three strings as VALUES into its
    # own template, and Python's % operator does not rescan what it substitutes —
    # so a JS modulo is a plain `%` and a doubled `%%` would reach the browser
    # verbatim as a syntax error. An earlier version of this function tried to
    # un-double them and crashed on the first scene that used a real modulo.
    upd = "  const u = Math.max(0, Math.min(D, t - T0));\n" + update
    return pre + objects, upd, camera
