# -*- coding: utf-8 -*-
"""27 · "The last node" — the skill tree."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a skill tree. Four nodes along the bottom unlock one by one and their
         branches draw up into a fifth, which stays locked — that fifth is the rank. The film moves:
         everything maxed -> the one node that will not open -> a cut, and it opens -> the two ways
         out -> the screen share. The branches draw by stroke-dashoffset, which is a tween, so a
         seek lands mid-draw rather than on nothing."""
SUB = "PICK YOUR RANK"
NOTE = "Pick your rank, we climb it"

STYLE = TH.neon("#7cffb2", "#ffd166", ground="tunnel") + """
      #tree { left: 70px; top: 456px; width: 940px; height: 700px; z-index: 11; }
      #wires { position: absolute; inset: 0; }
      #wires path { fill: none; stroke: #2b2b3a; stroke-width: 6; stroke-linecap: round; }
      #wires path.lit { stroke: url(#wg); }

      .node { position: absolute; border-radius: 50%; display: flex; flex-direction: column;
              align-items: center; justify-content: center; opacity: 0;
              border: 4px solid var(--hair); background: var(--panel); }
      .node .ic { font-size: 38px; font-weight: 700; color: var(--dim); }
      /* The label sits UNDER its circle and is wider than it on purpose — hence the
         overflow marker in the markup; the node has no overflow:hidden to clip it. */
      .node .nm { position: absolute; top: 108%; left: 50%; width: 230px; margin-left: -115px;
                  text-align: center; font-size: 29px; font-weight: 600; color: var(--muted); }
      .leaf { width: 128px; height: 128px; top: 430px; }
      #n1 { left: 54px; } #n2 { left: 300px; } #n3 { left: 546px; } #n4 { left: 792px; }
      .leaf.on { border-color: rgba(52,199,123,.75); background: rgba(10,34,24,.9); }
      .leaf.on .ic { color: #c8f6dd; }

      /* The one that will not open. Twice the size, because it is the only one that matters. */
      #top { left: 350px; top: 20px; width: 240px; height: 240px; }
      /* position + z-index, or the mosh layer paints the panel ground over the mark. */
      #top .ic { position: relative; z-index: 1; font-size: 70px; }
      #topName { position: absolute; left: 190px; top: 276px; width: 560px; text-align: center;
                 font-size: 42px; line-height: 1.1; font-weight: 700; color: var(--dim);
                 white-space: nowrap; opacity: 0; }
      #topState { position: absolute; left: 190px; top: 342px; height: 44px; width: 560px; text-align: center;
                  font-size: 31px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }
      #stLocked { color: var(--red); opacity: 0; } #stOpen { color: var(--green); opacity: 0; }
      #topRing { left: 380px; top: 420px; width: 280px; height: 280px; }
      #topBurst { left: 540px; top: 576px; }
      #mosh1 { position: absolute; inset: 0; border-radius: 50%; overflow: hidden; background: var(--panel); }

      #ways { top: 980px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("stack")["css"] + B.WAYS_STYLE + B.PHONE_STYLE

HOOK = TH.hook("stack")["markup"]
HOOK_SCORE = TH.hook("stack")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="tree" class="abs">
          <svg id="wires" viewBox="0 0 940 700" data-layout-ignore>
            <defs><linearGradient id="wg" x1="0" y1="1" x2="0" y2="0">
              <stop offset="0" stop-color="#34c77b" /><stop offset="1" stop-color="#ff6a3d" />
            </linearGradient></defs>
            <path id="w1" d="M118 430 C118 330 470 320 470 240" />
            <path id="w2" d="M364 430 C364 350 470 330 470 240" />
            <path id="w3" d="M610 430 C610 350 470 330 470 240" />
            <path id="w4" d="M856 430 C856 330 470 320 470 240" />
          </svg>

          <div id="n1" class="node leaf"><span class="ic">&#10003;</span><span class="nm" data-layout-allow-overflow>Mechanics</span></div>
          <div id="n2" class="node leaf"><span class="ic">&#10003;</span><span class="nm" data-layout-allow-overflow>Macro</span></div>
          <div id="n3" class="node leaf"><span class="ic">&#10003;</span><span class="nm" data-layout-allow-overflow>Reviewing games</span></div>
          <div id="n4" class="node leaf"><span class="ic">&#10003;</span><span class="nm" data-layout-allow-overflow>Patch notes</span></div>

          <div id="top" class="node">
            <div id="mosh1" class="fx-mosh" data-fx-mosh="8" data-layout-ignore></div>
            <span class="ic" id="topIc">&#9733;</span>
          </div>
          <div id="topName">The rank you wanted</div>
          <div id="topState"><span id="stLocked">Locked</span><span id="stOpen">Unlocked &middot; about a day</span></div>
        </div>
        <div id="topRing" class="fx-ring ember abs" data-layout-ignore></div>
        <div id="topBurst" class="fx-burst abs" data-fx-burst="28" data-layout-ignore></div>

""" + B.ways_body(duo="beside you, your hands", solo="while you sleep") + "\n\n" + \
    B.phone_body(line="Game 4 &middot; 26 min &middot; +23 LP",
                 label="Every game, <i>live on your phone</i>")

SCORE = """        /* The branches are drawn by stroke-dashoffset — a tween, so a seek lands
           mid-draw rather than on an empty frame, which a CSS animation would not. */
        const WIRE = 640;
        gsap.set("#wires path", { strokeDasharray: WIRE, strokeDashoffset: WIRE });
        gsap.set("#topState span", { position: "absolute", left: 0, right: 0 });

        /* ── maxed everything ────────────────────────────────────────────── */
        F.pop("#top", W("maxed") - 0.16, { from: 0.6, back: 2, d: 0.44 });
        F.up("#topName", W("everything") - 0.12, { d: 0.42, y: 22 });

        /* ── four nodes, one line each ───────────────────────────────────── */
        const leaf = (n, w, t) => {
          F.pop(n, t, { from: 0.4, back: 2.4, d: 0.36 });
          tl.to(n, { borderColor: "rgba(52,199,123,.75)", backgroundColor: "rgba(10,34,24,.9)",
            duration: 0.3, immediateRender: false }, t + 0.1);
          tl.to(n + " .ic", { color: "#c8f6dd", duration: 0.3, immediateRender: false }, t + 0.1);
          tl.to(w, { strokeDashoffset: 0, stroke: "#34c77b", duration: 0.6, ease: "power2.out",
            immediateRender: false }, t + 0.14);
        };
        leaf("#n1", "#w1", W("mechanics") - 0.14);
        leaf("#n2", "#w2", W("macro") - 0.14);
        leaf("#n3", "#w3", W("reviewing") - 0.14);
        leaf("#n4", "#w4", W("patch") - 0.14);

        /* ── and the one that will not open ──────────────────────────────── */
        F.up("#stLocked", W("node") - 0.14, { d: 0.4, y: 20 });
        F.shake("#top", W("unlock") - 0.1, 16, 0.5, 3);
        F.mosh("#mosh1", W("unlock") - 0.06, { d: 0.46, amp: 72, seed: 31 });
        F.punch("#top", W("wanted") - 0.08, { to: 1.06, d: 0.4 });

        /* ── the cut: that one is unlocked for you ───────────────────────── */
        F.flash("#flash", W("one", 17.5) - 0.14, { peak: 0.9, d: 0.26 });
        F.bars("#bars", W("one", 17.5) - 0.18, { hold: 0.22 });
        F.speed("#speed", W("one", 17.5) - 0.08, { d: 0.6, peak: 0.7 });
        tl.to("#stLocked", { opacity: 0, duration: 0.14, ease: "none", immediateRender: false },
          W("one", 17.5) - 0.2);
        F.punch("#stage", W("one", 17.5) - 0.08, { to: 1.08, d: 0.5 });

        tl.to("#top", { borderColor: "rgba(255,106,61,.85)", backgroundColor: "rgba(36,18,12,.95)",
          duration: 0.4, immediateRender: false }, W("unlocked") - 0.12);
        tl.to("#topIc", { color: "#ff8a3d", duration: 0.4, immediateRender: false }, W("unlocked") - 0.12);
        tl.to("#wires path", { stroke: "url(#wg)", duration: 0.4, immediateRender: false },
          W("unlocked") - 0.1);
        F.ring("#topRing", W("unlocked") - 0.06, { to: 3, d: 0.8 });
        F.burst("#topBurst", W("unlocked") - 0.02, { dist: 360, d: 1.0, grav: 100, seed: 6 });
        F.shake("#stage", W("unlocked") - 0.06, 20, 0.48, 9);
        tl.fromTo("#stOpen", { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.36,
          ease: "power3.out", immediateRender: false }, W("unlocked") + 0.06);

        /* ── the two ways out ────────────────────────────────────────────── */
        tl.to(["#n1", "#n2", "#n3", "#n4", "#wires"], { opacity: 0, duration: 0.4,
          ease: "power2.in", immediateRender: false }, W("master") - 0.4);
        tl.to(["#top", "#topName", "#topState"], { y: -250, duration: 0.6, ease: "power2.inOut",
          immediateRender: false }, W("master") - 0.3);
        F.pop("#ways .way", W("takes") - 0.1, { from: 0.72, back: 2.4, stagger: 0.18, d: 0.46 });
        F.punch("#wDuo", W("duos") - 0.08, { to: 1.05, d: 0.38 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to(["#tree", "#ways"], { opacity: 0, y: -190, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("live") - 0.4);
""" + B.phone_score('W("live") - 0.14', 'W("live") + 0.1', 'W("every", 23.9) + 0.06')
