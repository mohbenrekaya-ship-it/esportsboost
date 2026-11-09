# -*- coding: utf-8 -*-
"""19 · "Look where your team is" — the minimap."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: a minimap. The film moves: the map draws -> three of your team pile into one
         lane while the objective sits unanswered -> question pings flood it -> you play it perfectly
         and lose anyway -> a cut -> the two ways out -> the screen share.
         The map is drawn geometry, never a publisher's: see the no-footage note in fx.css."""
SUB = "PICK YOUR RANK"
NOTE = "Stop carrying people who never carry you"

STYLE = TH.neon("#39ff88", "#00c2ff", ground="grid") + """
      #map { left: 240px; top: 452px; width: 600px; height: 600px; z-index: 11; opacity: 0;
             border-radius: 28px; border: 3px solid var(--hair); overflow: hidden;
             background: linear-gradient(145deg, #0f1118, #0a0b10); }
      #grid { position: absolute; inset: 0;
              background-image: repeating-linear-gradient(0deg, rgba(255,255,255,.045) 0 1px, transparent 1px 60px),
                                repeating-linear-gradient(90deg, rgba(255,255,255,.045) 0 1px, transparent 1px 60px); }
      /* Three lanes and a river, as plain rotated bands — our own geometry. */
      .lane { position: absolute; background: rgba(255,255,255,.055); border-radius: 999px; }
      #laneT { left: 36px; top: 70px; width: 56px; height: 460px; }
      #laneB { left: 508px; top: 70px; width: 56px; height: 460px; }
      #laneM { left: 90px; top: 268px; width: 420px; height: 56px;
               transform: rotate(-45deg); transform-origin: 50% 50%; }
      #river { position: absolute; left: -40px; top: 262px; width: 680px; height: 70px;
               transform: rotate(45deg); background: rgba(95,147,222,.1); }

      .dot { position: absolute; width: 40px; height: 40px; border-radius: 50%; opacity: 0;
             border: 3px solid rgba(255,255,255,.3); }
      .dot.ally { background: rgba(95,147,222,.85); border-color: rgba(160,195,255,.8); }
      .dot.you  { background: rgba(255,106,61,.95); border-color: #ffd0b8;
                  box-shadow: 0 0 26px rgba(255,74,31,.8); }
      #a1 { left: 92px; top: 404px; } #a2 { left: 136px; top: 436px; } #a3 { left: 80px; top: 464px; }
      #you { left: 300px; top: 272px; }
      #obj { position: absolute; left: 448px; top: 176px; width: 72px; height: 72px; opacity: 0;
             border-radius: 16px; border: 4px dashed rgba(224,87,79,.75);
             background: rgba(224,87,79,.1); }
      #objRing { left: 420px; top: 148px; width: 128px; height: 128px; }

      /* Question pings. Every one ships in the DOM; none is written in by script. */
      .ping { position: absolute; font-size: 44px; font-weight: 700; color: #ffd9d3; opacity: 0;
              background: rgba(60,20,16,.92); border: 2px solid rgba(224,87,79,.6);
              border-radius: 14px; padding: 2px 18px; }
      #q1 { left: 120px; top: 330px; } #q2 { left: 330px; top: 420px; }
      #q3 { left: 196px; top: 500px; } #q4 { left: 400px; top: 150px; }
      #q5 { left: 68px; top: 96px; }   /* clear of the DEFEAT stamp's box */  #q6 { left: 430px; top: 346px; }

      #stamp { left: 150px; top: 640px; width: 300px; z-index: 14; opacity: 0;
               font-size: 76px; font-weight: 700; letter-spacing: .16em; text-align: center;
               color: #ffd9d3; background: rgba(60,20,16,.94);
               border: 4px solid rgba(224,87,79,.75); border-radius: 20px; padding: 12px 0;
               transform: rotate(-7deg); }
      #perfect { left: 70px; top: 1104px; width: 940px; text-align: center; z-index: 12; opacity: 0;
                 font-size: 40px; font-weight: 600; color: var(--muted); }
      #perfect b { color: var(--ink); }
      #ways { top: 560px; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("stack")["css"] + B.WAYS_STYLE + B.PHONE_STYLE

HOOK = TH.hook("stack")["markup"]
HOOK_SCORE = TH.hook("stack")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="map" class="abs">
          <div id="grid" data-layout-ignore></div>
          <div id="river" data-layout-ignore></div>
          <div id="laneT" class="lane"></div><div id="laneB" class="lane"></div><div id="laneM" class="lane"></div>
          <div id="obj"></div>
          <div id="a1" class="dot ally"></div><div id="a2" class="dot ally"></div><div id="a3" class="dot ally"></div>
          <div id="you" class="dot you"></div>
          <div id="q1" class="ping">?</div><div id="q2" class="ping">?</div><div id="q3" class="ping">?</div>
          <div id="q4" class="ping">?</div><div id="q5" class="ping">?</div><div id="q6" class="ping">?</div>
        </div>
        <div id="objRing" class="fx-ring abs" data-layout-ignore></div>
        <div id="stamp" class="abs">DEFEAT</div>
        <div id="perfect" class="abs">You played it <b>perfectly</b>.</div>

""" + B.ways_body(duo="a Master on your team", solo="while you sleep") + "\n\n" + \
    B.phone_body(line="Game 5 &middot; 29 min &middot; +23 LP",
                 label="The climb, <i>live on your phone</i>")

SCORE = """        /* ── the map ─────────────────────────────────────────────────────── */
        F.up("#map", Ls[1] - 0.12, { d: 0.55, y: 44, scale: 0.94 });

        /* ── three of them in one lane, nobody on the objective ──────────── */
        F.pop(["#a1", "#a2", "#a3"], W("three") - 0.1, { from: 0.3, back: 2.6, stagger: 0.14, d: 0.36 });
        F.pop("#you", W("lane") - 0.08, { from: 0.3, back: 2.6, d: 0.36 });
        tl.fromTo("#obj", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4,
          ease: "back.out(2)", immediateRender: false }, W("objective") - 0.16);
        F.ring("#objRing", W("objective") + 0.02, { to: 2.6, d: 0.8 });
        F.pulse("#obj", W("objective") + 0.2, { reps: 3, d: 0.4, hi: 1, lo: 0.4 });

        /* ── nobody answering: the pings flood ───────────────────────────── */
        F.pop(["#q1", "#q2", "#q3", "#q4", "#q5", "#q6"], W("answering") - 0.2,
          { from: 0.4, back: 3, stagger: 0.075, d: 0.26 });
        F.shake("#stage", W("answering") - 0.16, 16, 0.5, 3);
        tl.to(".ping", { opacity: 0, duration: 0.3, ease: "power2.in", stagger: 0.03,
          immediateRender: false }, W("play") - 0.3);

        /* ── you play it perfectly, and lose it ──────────────────────────── */
        F.up("#perfect", W("perfectly") - 0.16, { d: 0.44, y: 26 });
        /* Your dot works the map while they sit in one lane — a path, not a pulse. */
        tl.to("#you", { x: 118, y: -84, duration: 0.7, ease: "power1.inOut", immediateRender: false },
          W("play") - 0.1);
        tl.to("#you", { x: 24, y: 112, duration: 0.7, ease: "power1.inOut", immediateRender: false },
          W("perfectly") + 0.3);
        F.flash("#flash", W("lose") - 0.12, { peak: 0.45, d: 0.28 });
        tl.fromTo("#stamp", { opacity: 0, scale: 1.7, rotate: -7 },
          { opacity: 1, scale: 1, rotate: -7, duration: 0.4, ease: "back.out(2)",
            immediateRender: false }, W("lose") - 0.1);
        F.shake("#stage", W("lose") - 0.1, 26, 0.56, 7);

        /* ── the cut ─────────────────────────────────────────────────────── */
        F.flash("#flash", W("stop") - 0.14, { peak: 0.92, d: 0.28 });
        F.bars("#bars", W("stop") - 0.18, { hold: 0.24 });
        F.speed("#speed", W("stop") - 0.08, { d: 0.6, peak: 0.7 });
        tl.to(["#map", "#stamp", "#perfect"], { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, W("stop") - 0.1);
        F.punch("#stage", W("stop") - 0.08, { to: 1.1, d: 0.5 });

        /* ── the two ways out ────────────────────────────────────────────── */
        F.pop("#wDuo", W("duos") - 0.14, { from: 0.72, back: 2.4, d: 0.46 });
        F.pop("#wSolo", W("solo") - 0.12, { from: 0.72, back: 2.4, d: 0.46 });
        F.punch("#wSolo", W("sleep") - 0.08, { to: 1.05, d: 0.4 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to("#ways", { opacity: 0, y: -180, duration: 0.46, ease: "power2.in",
          immediateRender: false }, W("climb", 21.0) - 0.34);
""" + B.phone_score('W("climb", 21.0) - 0.08', 'W("live", 21.5) - 0.1', 'W("climb", 21.0) + 0.2')
