# -*- coding: utf-8 -*-
"""26 · "What you unlocked" — achievement toasts."""
import blocks as B
import themes as TH

PLACE = """THE PLACE: achievement toasts, the shape every game uses to tell you something was
         worth doing. The film moves: three of them slam in for the season's numbers -> a fourth is
         LOCKED, which is the whole problem -> a cut -> the locked one unlocks, properly -> the
         terms -> the screen share."""
SUB = "PICK YOUR RANK"
NOTE = "Pause it whenever you like"

STYLE = TH.neon("#ffd166", "#ff6ad5", ground="rings") + """
      /* visibility, not opacity — see the note in versus.py. */
      #toasts { left: 70px; top: 456px; width: 940px; z-index: 11; visibility: hidden; }
      .tst { position: relative; overflow: hidden; opacity: 0; display: flex; align-items: center;
             gap: 22px; border-radius: 26px; border: 3px solid var(--hair); background: var(--panel);
             padding: 24px 28px; margin-bottom: 18px; }
      /* Wide enough for a three-digit figure: "400" at 34px measured past a 78px box
         once the neon skin's tracking landed on it. */
      .tst .ic { width: 104px; height: 82px; border-radius: 6px; flex: none;
                 background: rgba(255,255,255,.07); border: 2px solid rgba(255,255,255,.12);
                 display: flex; align-items: center; justify-content: center;
                 font-size: 32px; font-weight: 700; letter-spacing: 0; color: var(--dim); }
      .tst .tx { flex: 1; min-width: 0; }
      .tst .tt { font-size: 40px; font-weight: 700; color: var(--ink); }
      .tst .sb { margin-top: 6px; font-size: 29px; font-weight: 600; color: var(--dim); }
      .tst .shine { position: absolute; top: -40%; left: 0; width: 160px; height: 180%;
                    background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.3), rgba(255,255,255,0)); }
      /* The locked one. Dashed, grey, with a strike through what it is worth. */
      #tLock { border-style: dashed; border-color: rgba(255,255,255,.14); background: transparent; }
      #tLock .tt { color: var(--dim); }
      #tLock .ic { background: transparent; border-style: dashed; }
      #tLock .sb { color: var(--red); }
      /* And the same toast, unlocked, in one slot with it. */
      #tOpen { position: absolute; inset: 0; opacity: 0; margin-bottom: 0;
               border-color: rgba(52,199,123,.6); background: rgba(10,34,24,.95); }
      #tOpen .tt { color: #c8f6dd; } #tOpen .sb { color: rgba(200,246,221,.78); }
      #tOpen .ic { background: rgba(52,199,123,.24); border-color: rgba(52,199,123,.55); color: #c8f6dd; }
      #lockSlot { position: relative; height: 134px; margin-bottom: 18px; }
      #lockSlot .tst { position: absolute; inset: 0; margin-bottom: 0; }
      #openRing { left: 120px; top: 880px; width: 200px; height: 200px; }
      #openBurst { left: 540px; top: 960px; }

      /* ONE line, not three chips. The chip row lived where the handset lives, and a
         three-chip stagger across line 5 left "About a day" 0.4s against a 1.4s floor. */
      #terms { left: 70px; top: 1156px; width: 940px; text-align: center; z-index: 12; opacity: 0;
               font-size: 34px; font-weight: 600; color: var(--muted); }
      #terms i { font-style: normal; color: var(--ember); padding: 0 .4em; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("ring")["css"] + B.PHONE_STYLE

HOOK = TH.hook("ring")["markup"]
HOOK_SCORE = TH.hook("ring")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="toasts" class="abs">
          <div class="tst" id="t1"><span class="ic">400</span><span class="tx"><span class="tt">Games played</span><span class="sb">this season</span></span><span class="shine" data-layout-allow-overflow></span></div>
          <div class="tst" id="t2"><span class="ic">300</span><span class="tx"><span class="tt">Hours spent</span><span class="sb">this season</span></span><span class="shine" data-layout-allow-overflow></span></div>
          <div class="tst" id="t3"><span class="ic">0</span><span class="tx"><span class="tt">Divisions climbed</span><span class="sb">this season</span></span><span class="shine" data-layout-allow-overflow></span></div>
          <div id="lockSlot">
            <div class="tst" id="tLock"><span class="ic">&#8212;</span><span class="tx"><span class="tt">The rank you wanted</span><span class="sb">still locked</span></span></div>
            <div class="tst" id="tOpen"><span class="ic">&#10003;</span><span class="tx"><span class="tt">The rank you wanted</span><span class="sb">unlocked &middot; about a day</span></span><span class="shine" data-layout-allow-overflow></span></div>
          </div>
        </div>
        <div id="openRing" class="fx-ring green abs" data-layout-ignore></div>
        <div id="openBurst" class="fx-burst green abs" data-fx-burst="26" data-layout-ignore></div>

        <div id="terms" class="abs">Verified booster<i>&middot;</i>Your account<i>&middot;</i>About a day</div>

""" + B.phone_body(line="Game 8 &middot; 30 min &middot; +24 LP",
                   label="The whole climb, <i>live on your phone</i>")

SCORE = """        tl.to("#toasts", { visibility: "visible", duration: 0.01,
          immediateRender: false }, Ls[1] - 0.3);
        /* ── what you unlocked ───────────────────────────────────────────── */
        F.kill("#t1", W("four") - 0.14, { stagger: 0, dist: 620 });
        F.shine("#t1 .shine", W("four") + 0.1, { d: 0.7, to: 1100 });
        F.kill("#t2", W("three") - 0.14, { stagger: 0, dist: 620 });
        F.shine("#t2 .shine", W("three") + 0.1, { d: 0.7, to: 1100 });
        F.kill("#t3", W("zero") - 0.14, { stagger: 0, dist: 620 });
        F.shake("#stage", W("divisions") - 0.1, 16, 0.42, 2);

        /* ── and the one that is still locked ────────────────────────────── */
        F.up("#tLock", W("nothing") - 0.16, { d: 0.46, y: 36 });
        F.punch("#tLock", W("problem") - 0.08, { to: 1.04, d: 0.4 });

        /* ── the cut: the rank is the thing you buy ──────────────────────── */
        tl.to(["#t1", "#t2", "#t3", "#tLock"], { opacity: 0, duration: 0.14, ease: "none",
          immediateRender: false }, W("rank") - 0.24);
        tl.to("#tLock", { opacity: 1, duration: 0.16, ease: "none", immediateRender: false },
          W("rank") + 0.1);
        F.flash("#flash", W("rank") - 0.14, { peak: 0.94, d: 0.26 });
        F.bars("#bars", W("rank") - 0.18, { hold: 0.24 });
        F.speed("#speed", W("rank") - 0.08, { d: 0.6, peak: 0.7 });
        /* The locked toast takes their place rather than sitting under a hole. */
        tl.to("#lockSlot", { y: -474, duration: 0.46, ease: "power3.inOut",
          immediateRender: false }, W("rank") + 0.02);
        F.punch("#stage", W("rank") - 0.08, { to: 1.08, d: 0.5 });
        /* The locked toast REPLACES itself: it leaves before the unlocked one lands. */
        tl.to("#tLock", { opacity: 0, duration: 0.18, ease: "power2.in", immediateRender: false },
          W("buy") - 0.3);
        tl.fromTo("#tOpen", { opacity: 0, scale: 0.86 }, { opacity: 1, scale: 1, duration: 0.42,
          ease: "back.out(1.9)", immediateRender: false }, W("buy") - 0.08);
        F.ring("#openRing", W("buy") - 0.02, { to: 2.8, d: 0.7 });
        F.burst("#openBurst", W("buy") + 0.02, { dist: 340, d: 1.0, grav: 90, seed: 4 });
        F.shine("#tOpen .shine", W("buy") + 0.26, { d: 0.8, to: 1100 });
        F.shake("#stage", W("buy") - 0.04, 18, 0.44, 6);

        /* ── the terms ───────────────────────────────────────────────────── */
        F.up("#terms", W("verified") - 0.14, { d: 0.44, y: 26 });
        F.punch("#terms", W("day") - 0.08, { to: 1.04, d: 0.38 });

        /* ── the screen share ────────────────────────────────────────────── */
        tl.to("#toasts", { opacity: 0, y: -200, duration: 0.5, ease: "power2.inOut",
          immediateRender: false }, W("watch") - 0.36);
        tl.to("#terms", { opacity: 0, duration: 0.36, ease: "power2.in",
          immediateRender: false }, W("watch") - 0.5);
""" + B.phone_score('W("watch") - 0.12', 'W("live") - 0.1', 'W("watch") + 0.12')
