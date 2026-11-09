/* ═══════════════════════════════════════════════════════════════════════════
   fx.js — the motion half of the game-feel kit. Paired with fx.css; both are
   SHARED CODE and are re-copied into every project by build_film.py's
   sync_assets() on each build, so one edit reaches all twenty films.

   HOW A FILM USES IT

     FX.build(document);                 // once, SYNCHRONOUSLY, before the timeline:
                                         // expands [data-fx-*] markers into real DOM
     const F = FX.bind(tl);              // then every helper is F.<name>(selector, t, …)
     F.slam("#hook", 0.1);
     F.shake("#stage", W("demoted"), 26);
     F.burst("#pop", W("gold"), { dist: 320 });

   THREE RULES, ALL FORCED BY THE RENDERER

   1 · SEEK-SAFE. The renderer seeks frame by frame, so a value written by a
       callback is a value the rendered frame does not have. Nothing here uses
       gsap's .call(), onUpdate or textContent. Counters are .fx-odo — a column
       of digits translated inside a window — so a seek lands on the right
       number by geometry.
   2 · DETERMINISTIC. No Math.random() and no Date.now(): every scatter angle,
       particle vector and jitter step comes out of rnd(i, seed), a sine hash of
       the element's own index. Two renders of the same film are the same film.
   3 · CSS OWNS THE RESTING STATE, THE TWEEN OWNS THE MOVE. Every helper passes
       immediateRender:false, so a fromTo scheduled at t=12 does NOT reach back
       and paint its "from" state onto frame 0 — which is the social thumbnail.
       An element that must be invisible until its moment carries opacity:0 in
       the stylesheet. Pass {ir:true} for the rare tween that starts the film.
   ═══════════════════════════════════════════════════════════════════════════ */
window.FX = (function () {
  "use strict";

  /* A sine hash. Deterministic, cheap, and good enough to scatter 24 particles
     without them reading as a pattern — which Math.random() would do no better
     and would make the render non-reproducible. */
  function rnd(i, seed) {
    const x = Math.sin((i + 1) * 127.1 + (seed || 0) * 311.7) * 43758.5453;
    return x - Math.floor(x);
  }
  const lerp = (a, b, t) => a + (b - a) * t;

  /* ── DOM expansion ──────────────────────────────────────────────────────
     The markers below let a film write one tag and get the dozen children a
     burst or an odometer needs. It runs synchronously at parse-end, so the
     layout checker and the first rendered frame both see the finished DOM —
     a glitch assembled later is a glitch the frame does not have. */
  function build(doc) {
    doc = doc || document;

    /* <div class="fx-burst" data-fx-burst="24"> -> 24 <i> */
    doc.querySelectorAll("[data-fx-burst]").forEach((el) => {
      const n = parseInt(el.getAttribute("data-fx-burst"), 10) || 18;
      for (let i = 0; i < n; i++) el.appendChild(doc.createElement("i"));
    });

    /* <div class="fx-speed" data-fx-speed="26"> -> 26 streaks on a fan */
    doc.querySelectorAll("[data-fx-speed]").forEach((el) => {
      const n = parseInt(el.getAttribute("data-fx-speed"), 10) || 24;
      for (let i = 0; i < n; i++) {
        const s = doc.createElement("i");
        const a = (360 / n) * i + rnd(i, 3) * 6;
        s.style.transform = "rotate(" + a + "deg) translateY(" + (120 + rnd(i, 5) * 160) + "px)";
        el.appendChild(s);
      }
    });

    /* <span class="fx-rgb" data-fx-rgb>TEXT</span> -> the text plus two
       channel ghosts, both aria-hidden. The copies are DOM, not script. */
    doc.querySelectorAll("[data-fx-rgb]").forEach((el) => {
      const txt = el.textContent;
      el.textContent = "";
      const base = doc.createElement("span");
      base.className = "b"; base.textContent = txt;
      el.appendChild(base);
      ["g1", "g2"].forEach((c) => {
        const g = doc.createElement("span");
        g.className = c; g.textContent = txt;
        /* Both markers, and both are needed: aria-hidden keeps the duplicate out
           of the accessibility tree, data-layout-ignore keeps the checker from
           timing a 4-frame channel ghost as a line of copy somebody has to read. */
        g.setAttribute("aria-hidden", "true");
        g.setAttribute("data-layout-ignore", "");
        el.appendChild(g);
      });
    });

    /* <span class="fx-odo" data-fx-odo="300" data-fx-wraps="2"> -> one column
       per character; digits get a 0-9 stack repeated (wraps+1) times so the
       column can SPIN before it settles. Non-digits stay put. */
    doc.querySelectorAll("[data-fx-odo]").forEach((el) => {
      const txt = el.getAttribute("data-fx-odo");
      const wraps = parseInt(el.getAttribute("data-fx-wraps") || "1", 10);
      el.textContent = "";
      for (const ch of txt) {
        const col = doc.createElement("span");
        col.className = "col";
        if (/[0-9]/.test(ch)) {
          const stack = doc.createElement("span");
          stack.className = "stack";
          /* The cells mid-roll are texture: each is on screen for 2-3 frames, which
             tripped one "line_unread" per digit. The figure at REST is what a viewer
             reads, and that is the column's final position, not these. */
          stack.setAttribute("data-layout-ignore", "");
          for (let r = 0; r <= wraps; r++)
            for (let d = 0; d <= 9; d++) {
              const s = doc.createElement("span");
              s.textContent = String(d);
              stack.appendChild(s);
            }
          col.appendChild(stack);
          col.setAttribute("data-d", ch);
          col.setAttribute("data-n", String(10 * (wraps + 1)));
        } else {
          const s = doc.createElement("span");
          s.textContent = ch;
          col.appendChild(s);
          col.style.width = ch === "," || ch === "." ? ".3em" : "auto";
          col.classList.add("lit");
        }
        el.appendChild(col);
      }
    });

    /* <div class="fx-mosh" data-fx-mosh="7"> -> 7 horizontal slices */
    doc.querySelectorAll("[data-fx-mosh]").forEach((el) => {
      const n = parseInt(el.getAttribute("data-fx-mosh"), 10) || 6;
      for (let i = 0; i < n; i++) {
        const b = doc.createElement("i");
        b.style.top = (100 / n) * i + "%";
        b.style.height = 100 / n + "%";
        el.appendChild(b);
      }
    });

    /* <div class="fx-hit" data-fx-hit> -> the four legs */
    doc.querySelectorAll("[data-fx-hit]").forEach((el) => {
      for (let i = 0; i < 4; i++) el.appendChild(doc.createElement("i"));
    });
    return doc;
  }

  /* ── the helpers ────────────────────────────────────────────────────────
     Each one ADDS tweens to `tl` at absolute take time `t` and returns tl, so
     a film reads as a score rather than as a pile of gsap calls. */
  function bind(tl) {
    const IR = { immediateRender: false };
    const at = (o, t) => tl.fromTo(o.sel, o.from, Object.assign({}, o.to, IR), t);

    const F = {
      tl: tl,

      /* ---- arrivals ---------------------------------------------------- */

      /* The masked rise: the kit's quietest entrance, for a line of copy. */
      rise(sel, t, d) {
        return tl.fromTo(sel, { yPercent: 165 },
          Object.assign({ yPercent: 0, duration: d || 0.42, ease: "power3.out" }, IR), t);
      },
      /* Lift + fade, for a panel. */
      up(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: 0, y: o.y == null ? 48 : o.y, scale: o.scale || 1 },
          Object.assign({ opacity: 1, y: 0, scale: 1, duration: o.d || 0.5, ease: o.ease || "power3.out",
            stagger: o.stagger || 0 }, IR), t);
      },
      /* Slide in from a side. dir: -1 left, 1 right. */
      side(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: 0, x: (o.dir || -1) * (o.dist || 90) },
          Object.assign({ opacity: 1, x: 0, duration: o.d || 0.45, ease: o.ease || "power3.out",
            stagger: o.stagger || 0 }, IR), t);
      },
      /* A dim row lighting up — it was always there, it just mattered now. */
      lit(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: o.from == null ? 0.16 : o.from, x: -18 },
          Object.assign({ opacity: 1, x: 0, duration: o.d || 0.45, ease: "power3.out",
            stagger: o.stagger || 0 }, IR), t);
      },
      /* SLAM: huge to actual size. The kit's hardest arrival — use it on the
         word the line is about, not on every line, or nothing lands. */
      slam(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: 0, scale: o.from || 2.6, rotate: o.rot || 0 },
          Object.assign({ opacity: 1, scale: 1, rotate: 0, duration: o.d || 0.4,
            ease: o.ease || "power4.out", stagger: o.stagger || 0 }, IR), t);
      },
      /* POP: small to actual size, with overshoot. */
      pop(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: 0, scale: o.from || 0.5 },
          Object.assign({ opacity: 1, scale: 1, duration: o.d || 0.45,
            ease: "back.out(" + (o.back || 2.2) + ")", stagger: o.stagger || 0 }, IR), t);
      },
      /* A killfeed entry: in from the right edge, hard, and it stays. */
      kill(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: 0, x: o.dist || 520, skewX: -12 },
          Object.assign({ opacity: 1, x: 0, skewX: 0, duration: o.d || 0.3,
            ease: "power4.out", stagger: o.stagger == null ? 0.14 : o.stagger }, IR), t);
      },
      /* A 3D card flip onto the frame. */
      flip(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: 0, rotateY: o.from || -82, z: -220 },
          Object.assign({ opacity: 1, rotateY: 0, z: 0, duration: o.d || 0.55,
            ease: "power3.out", stagger: o.stagger || 0 }, IR), t);
      },

      /* ---- exits ------------------------------------------------------- */
      out(sel, t, o) {
        o = o || {};
        return tl.to(sel, Object.assign({ opacity: 0, y: o.y == null ? -56 : o.y,
          duration: o.d || 0.4, ease: "power2.in", stagger: o.stagger || 0 }, IR), t);
      },
      /* Leave the frame on a sideways skid. */
      skid(sel, t, o) {
        o = o || {};
        return tl.to(sel, Object.assign({ opacity: 0, x: (o.dir || -1) * 620, skewX: (o.dir || -1) * 10,
          duration: o.d || 0.36, ease: "power3.in", stagger: o.stagger || 0 }, IR), t);
      },
      dim(sel, t, o) {
        o = o || {};
        return tl.to(sel, Object.assign({ opacity: o.to == null ? 0.26 : o.to,
          duration: o.d || 0.4, ease: "power2.inOut" }, IR), t);
      },

      /* ---- impact ------------------------------------------------------ */

      /* Camera shake. A fixed number of jitter steps on a seeded walk, so it is
         violent but identical on every render. Shake the STAGE, never #root —
         the close and the sticky furniture should not move with it. */
      shake(sel, t, amp, d, seed) {
        amp = amp || 16; d = d || 0.46;
        const steps = Math.max(4, Math.round(d / 0.045));
        for (let i = 0; i < steps; i++) {
          const k = 1 - i / steps;                       // decays to nothing
          tl.to(sel, Object.assign({
            x: (rnd(i, seed || 1) * 2 - 1) * amp * k,
            y: (rnd(i, (seed || 1) + 9) * 2 - 1) * amp * k * 0.72,
            rotate: (rnd(i, (seed || 1) + 17) * 2 - 1) * amp * k * 0.035,
            duration: d / steps, ease: "none" }, IR), t + (d / steps) * i);
        }
        return tl.to(sel, Object.assign({ x: 0, y: 0, rotate: 0, duration: 0.09, ease: "power2.out" }, IR), t + d);
      },
      /* Zoom punch — the frame lurches toward the thing that just happened. */
      punch(sel, t, o) {
        o = o || {};
        tl.to(sel, Object.assign({ scale: o.to || 1.07, duration: (o.d || 0.3) * 0.34, ease: "power3.out" }, IR), t);
        return tl.to(sel, Object.assign({ scale: 1, duration: (o.d || 0.3) * 0.66, ease: "power2.inOut" }, IR),
          t + (o.d || 0.3) * 0.34);
      },
      /* Two frames of white (or ember). The hardest cut the kit has. */
      flash(sel, t, o) {
        o = o || {};
        tl.to(sel, Object.assign({ opacity: o.peak == null ? 0.85 : o.peak, duration: 0.05, ease: "none" }, IR), t);
        return tl.to(sel, Object.assign({ opacity: 0, duration: o.d || 0.22, ease: "power2.in" }, IR), t + 0.05);
      },
      /* Letterbox bars slam shut, hold, and open. */
      bars(sel, t, o) {
        o = o || {};
        const hold = o.hold == null ? 0.22 : o.hold;
        tl.to(sel + " i", Object.assign({ yPercent: 0, duration: 0.14, ease: "power4.out" }, IR), t);
        tl.to(sel + " i:first-child", Object.assign({ yPercent: -100, duration: 0.3, ease: "power3.inOut" }, IR), t + 0.14 + hold);
        return tl.to(sel + " i:last-child", Object.assign({ yPercent: 100, duration: 0.3, ease: "power3.inOut" }, IR), t + 0.14 + hold);
      },
      /* Speed lines: the fan scales out of the centre and spins a little. */
      speed(sel, t, o) {
        o = o || {};
        tl.fromTo(sel, { opacity: 0, scale: 0.5, rotate: 0 },
          Object.assign({ opacity: o.peak || 0.8, scale: 1.5, rotate: o.spin || 9,
            duration: (o.d || 0.5) * 0.4, ease: "power2.out" }, IR), t);
        return tl.to(sel, Object.assign({ opacity: 0, scale: 2.4, duration: (o.d || 0.5) * 0.6, ease: "power2.in" }, IR),
          t + (o.d || 0.5) * 0.4);
      },
      /* The four-corner hit marker: legs fly apart as it fades. */
      hit(sel, t, o) {
        o = o || {};
        tl.fromTo(sel, { opacity: 0, scale: 0.45 },
          Object.assign({ opacity: 1, scale: 1, duration: 0.1, ease: "power3.out" }, IR), t);
        tl.to(sel, Object.assign({ opacity: 0, scale: 1.5, duration: o.d || 0.34, ease: "power2.in" }, IR), t + 0.1);
        return tl.fromTo(sel + " i", { x: 0, y: 0 },
          Object.assign({ x: (i) => (i % 2 ? 1 : -1) * 26, y: (i) => (i < 2 ? -1 : 1) * 26,
            duration: (o.d || 0.34) + 0.1, ease: "power2.out" }, IR), t);
      },
      /* A damage number: up, and gone. */
      dmg(sel, t, o) {
        o = o || {};
        tl.fromTo(sel, { opacity: 0, y: 0, scale: 0.6 },
          Object.assign({ opacity: 1, y: -(o.rise || 46), scale: 1, duration: 0.2, ease: "power4.out",
            stagger: o.stagger || 0 }, IR), t);
        return tl.to(sel, Object.assign({ opacity: 0, y: -(o.rise || 46) - 110, duration: o.d || 0.66,
          ease: "power2.in", stagger: o.stagger || 0 }, IR), t + 0.2);
      },
      /* An expanding ring: "it happened here". */
      ring(sel, t, o) {
        o = o || {};
        tl.fromTo(sel, { opacity: 0.95, scale: o.from == null ? 0.2 : o.from },
          Object.assign({ opacity: 0, scale: o.to || 3.4, duration: o.d || 0.72,
            ease: "power2.out", stagger: o.stagger || 0 }, IR), t);
        return tl;
      },
      /* Particles out of one point, on seeded vectors, with gravity. */
      burst(sel, t, o) {
        o = o || {};
        const dist = o.dist || 240, d = o.d || 0.8;
        tl.fromTo(sel + " i", { opacity: 1, x: 0, y: 0, scale: 1, rotate: 0 },
          Object.assign({
            x: (i) => Math.cos(rnd(i, o.seed || 7) * Math.PI * 2) * lerp(dist * 0.45, dist, rnd(i, 11)),
            y: (i) => Math.sin(rnd(i, o.seed || 7) * Math.PI * 2) * lerp(dist * 0.45, dist, rnd(i, 13)) + (o.grav || 70),
            rotate: (i) => (rnd(i, 19) * 2 - 1) * 320,
            scale: 0.2, opacity: 0, duration: d, ease: "power2.out" }, IR), t);
        return tl;
      },
      /* Chromatic split: the two channel ghosts separate and snap back. */
      rgb(sel, t, o) {
        o = o || {};
        const amp = o.amp || 16, d = o.d || 0.36, n = o.n || 3;
        for (let i = 0; i < n; i++) {
          const k = 1 - i / n, s = t + (d / n) * i;
          tl.to(sel + " .g1", Object.assign({ opacity: 0.85 * k, x: -amp * k, y: 2 * k, duration: d / n / 2, ease: "none" }, IR), s);
          tl.to(sel + " .g2", Object.assign({ opacity: 0.85 * k, x: amp * k, y: -2 * k, duration: d / n / 2, ease: "none" }, IR), s);
          tl.to([sel + " .g1", sel + " .g2"], Object.assign({ opacity: 0, x: 0, y: 0, duration: d / n / 2, ease: "none" }, IR),
            s + d / n / 2);
        }
        return tl;
      },
      /* Datamosh: horizontal slices jump sideways for a few frames. */
      mosh(sel, t, o) {
        o = o || {};
        const d = o.d || 0.3, amp = o.amp || 70;
        tl.fromTo(sel + " i", { opacity: 0.9, x: 0 },
          Object.assign({ x: (i) => (rnd(i, o.seed || 23) * 2 - 1) * amp, duration: d * 0.35, ease: "none" }, IR), t);
        tl.to(sel + " i", Object.assign({ x: 0, opacity: 0, duration: d * 0.65, ease: "power2.in" }, IR), t + d * 0.35);
        return tl;
      },

      /* ---- HUD --------------------------------------------------------- */

      /* A bar fill. `to` is 0..1 (and may exceed 1 for an overflow). */
      fill(sel, t, to, o) {
        o = o || {};
        return tl.fromTo(sel, { scaleX: o.from == null ? 0 : o.from },
          Object.assign({ scaleX: to, duration: o.d || 0.9, ease: o.ease || "power2.inOut" }, IR), t);
      },
      /* The same, vertically — a gauge filling from its bottom edge. Separate from
         fill() rather than an axis flag, because every caller of fill() is a bar and
         reads better for saying so. */
      fill2(sel, t, to, from, d) {
        return tl.fromTo(sel, { scaleY: from == null ? 0 : from },
          Object.assign({ scaleY: to, duration: d || 0.36, ease: "power3.out" }, IR), t);
      },
      /* The odometer rolls to the number written in data-fx-odo. Geometry, not
         a callback — a seek anywhere in the roll lands on a real reading. */
      odo(sel, t, o) {
        o = o || {};
        const cols = document.querySelectorAll(sel + " .col[data-d]");
        cols.forEach((col, i) => {
          const d = parseInt(col.getAttribute("data-d"), 10);
          const n = parseInt(col.getAttribute("data-n"), 10);   // total digit cells
          const per = 100 / n;                                  // one digit, as % of the stack
          const wraps = n / 10 - 1;
          tl.fromTo(col.querySelector(".stack"), { yPercent: 0 },
            Object.assign({ yPercent: -per * (10 * wraps + d), duration: o.d || 0.9,
              ease: o.ease || "power3.out" }, IR), t + (o.stagger == null ? 0.06 : o.stagger) * i);
        });
        return tl;
      },
      /* A line of type arriving glyph by glyph, by clip-path. */
      type(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { clipPath: "inset(0 100% 0 0)" },
          Object.assign({ clipPath: "inset(0 0% 0 0)", duration: o.d || 0.5, ease: o.ease || "steps(18)" }, IR), t);
      },
      /* A strike-through drawing itself across a line. */
      strike(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { scaleX: 0 },
          Object.assign({ scaleX: 1, duration: o.d || 0.34, ease: "power2.out", stagger: o.stagger || 0 }, IR), t);
      },
      /* The sheen that crosses a filled button. */
      shine(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { x: o.from == null ? -220 : o.from },
          Object.assign({ x: o.to || 1000, duration: o.d || 0.8, ease: "power2.inOut" }, IR), t);
      },
      /* A clip-path wipe. dir: "l" "r" "u" "d". */
      wipe(sel, t, o) {
        o = o || {};
        const from = { l: "inset(0 100% 0 0)", r: "inset(0 0 0 100%)",
                       u: "inset(100% 0 0 0)", d: "inset(0 0 100% 0)" }[o.dir || "l"];
        return tl.fromTo(sel, { clipPath: from },
          Object.assign({ clipPath: "inset(0 0 0 0)", duration: o.d || 0.55, ease: o.ease || "power3.inOut" }, IR), t);
      },
      /* A pulse that repeats a whole number of times — the live dot, a warning
         light. `reps` is counted so the tween ENDS on the resting state. */
      pulse(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { opacity: o.hi == null ? 1 : o.hi },
          Object.assign({ opacity: o.lo == null ? 0.25 : o.lo, duration: o.d || 0.5,
            ease: "sine.inOut", yoyo: true, repeat: (o.reps || 3) * 2 - 1 }, IR), t);
      },
      /* A slow drift on a background layer — the frame is never fully still. */
      drift(sel, t, o) {
        o = o || {};
        return tl.fromTo(sel, { scale: o.from || 1, x: 0, y: 0 },
          Object.assign({ scale: o.to || 1.08, x: o.x || 0, y: o.y || -30,
            duration: o.d || 6, ease: "none" }, IR), t);
      },
      /* A crate opening: lid flies, flare blows out, contents land. */
      crate(root, t, o) {
        o = o || {};
        F.shake(o.stage || "#stage", 22, 0.5, 4);
        tl.to(root + " .lid", Object.assign({ y: -300, rotate: -22, opacity: 0,
          duration: 0.5, ease: "power3.out" }, IR), t);
        tl.fromTo(root + " .flare", { opacity: 0, scale: 0.2 },
          Object.assign({ opacity: 1, scale: 1.25, duration: 0.3, ease: "power3.out" }, IR), t + 0.08);
        tl.to(root + " .flare", Object.assign({ opacity: 0, scale: 1.7, duration: 0.7, ease: "power2.in" }, IR), t + 0.38);
        return tl;
      },
    };
    return F;
  }

  return { build: build, bind: bind, rnd: rnd };
})();
