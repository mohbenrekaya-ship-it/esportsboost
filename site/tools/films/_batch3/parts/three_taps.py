# -*- coding: utf-8 -*-
"""33 · "Three taps" — the order itself."""
import themes as TH

PLACE = """THE PLACE: the order, on a phone, done in three taps. The film moves: the form -> tap one
         picks where you are -> tap two picks where you want to be -> tap three pays -> the same
         screen becomes the live climb -> the terms. Each tap is a ring out of the point touched,
         and each selection is a state that REPLACES the one before it."""
SUB = "PICK YOUR RANK"
NOTE = "Pick your rank, we climb it"

STYLE = TH.neon("#00e5ff", "#39ff88", ground="hex") + """
      #phone { left: 240px; top: 436px; width: 600px; z-index: 12; opacity: 0; }
      #handset { position: relative; border-radius: 62px; background: #0b0b12; border: 7px solid #2b2b38;
                 padding: 24px 18px; box-shadow: 0 32px 76px rgba(0,0,0,.64); }
      #notch { width: 150px; height: 12px; border-radius: 999px; background: #22222e; margin: 0 auto 18px; }
      #screen { border-radius: 38px; border: 2px solid #23232f; padding: 24px 20px 26px;
                background: linear-gradient(180deg, #141420, #0d0d15); min-height: 660px; }
      #appHd { font-size: 29px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
               color: var(--dim); }

      .step { margin-top: 22px; opacity: 0; }
      .step .lab { font-size: 28px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
                   color: var(--dim); margin-bottom: 12px; }
      .opts { display: flex; gap: 12px; }
      .opt { flex: 1; text-align: center; border-radius: 20px; border: 3px solid var(--hair);
             background: #14141e; padding: 20px 6px; font-size: 32px; font-weight: 700;
             color: var(--muted); }
      .opt.pickA { border-color: rgba(224,172,62,.85); background: rgba(44,34,12,.95); color: #e0ac3e; }
      .opt.pickB { border-color: rgba(95,147,222,.85); background: rgba(14,26,46,.95); color: #5f93de; }

      #payBtn { margin-top: 26px; opacity: 0; border-radius: 999px; background: var(--grad-h);
                color: #06060a; font-size: 40px; font-weight: 700; text-align: center;
                padding: 22px 0; box-shadow: 0 14px 34px rgba(255,74,31,.4); }
      #paid { margin-top: 26px; opacity: 0; text-align: center; border-radius: 24px;
              border: 3px solid rgba(52,199,123,.6); background: rgba(10,34,24,.95); padding: 22px 16px; }
      #paid b { display: block; font-size: 38px; font-weight: 700; color: #c8f6dd; }
      #paid span { display: block; margin-top: 8px; font-size: 29px; font-weight: 600;
                   color: rgba(200,246,221,.78); }

      /* The same screen, after: the live climb. */
      #liveView { margin-top: 22px; opacity: 0; }
      #liveView .fx-chip { margin-bottom: 16px; }
      #liveView .vw { height: 290px; border-radius: 22px; border: 2px solid #23232f; position: relative;
                      overflow: hidden;
                      background: radial-gradient(260px 170px at 40% 32%, rgba(165,111,208,.26), transparent 72%),
                                  linear-gradient(180deg, #16161f, #101018); }
      #liveView .vw .lpbar { position: absolute; left: 16px; right: 110px; bottom: 18px; }
      #liveView .vw .mini { position: absolute; right: 14px; bottom: 14px; width: 80px; height: 80px;
                            border-radius: 12px; border: 2px solid rgba(255,255,255,.14);
                            background: rgba(255,255,255,.05); }
      #liveView .nm { margin-top: 16px; font-size: 32px; font-weight: 700; color: var(--master); }

      /* The taps. Each is a ring out of the point that was touched. */
      .tap { position: absolute; width: 120px; height: 120px; z-index: 14; }
      #tap1 { left: 330px; top: 640px; } #tap2 { left: 630px; top: 838px; }
      #tap3 { left: 480px; top: 1030px; }
      #dots { left: 70px; top: 1300px; width: 940px; z-index: 13;
              display: flex; gap: 16px; justify-content: center; }
      #dots i { width: 22px; height: 22px; border-radius: 50%; display: block;
                background: rgba(255,255,255,.16); }
      #terms { left: 70px; top: 1364px; width: 940px; text-align: center; z-index: 13; opacity: 0;
               font-size: 32px; font-weight: 600; color: var(--muted); }
      #terms i { font-style: normal; color: var(--ember); padding: 0 .35em; }
      #speed { z-index: 20; }
""" + TH.NEON_CLOSE + TH.hook("bars")["css"]

HOOK = TH.hook("bars")["markup"]
HOOK_SCORE = TH.hook("bars")["score"]
OVERLAYS = TH.NEON_OVERLAYS + '''
      <div id="speed" class="fx-speed" data-fx-speed="26" data-layout-ignore></div>'''

BODY = """        <div id="speed" class="fx-speed" data-fx-speed="22" data-layout-ignore></div>

        <div id="phone" class="abs">
          <div id="handset">
            <div id="notch"></div>
            <div id="screen">
              <div id="appHd">Your order</div>

              <div class="step" id="st1">
                <div class="lab">Where you are now</div>
                <div class="opts">
                  <div class="opt" id="o1a">Silver</div><div class="opt" id="o1b">Gold</div><div class="opt" id="o1c">Platinum</div>
                </div>
              </div>

              <div class="step" id="st2">
                <div class="lab">Where you want to be</div>
                <div class="opts">
                  <div class="opt" id="o2a">Platinum</div><div class="opt" id="o2b">Emerald</div><div class="opt" id="o2c">Diamond</div>
                </div>
              </div>

              <div id="payBtn">Pay once</div>
              <div id="paid"><b>A verified booster took it</b><span>your account &middot; your region</span></div>

              <div id="liveView">
                <div class="fx-chip live" id="liveChip"><i id="liveDot"></i>LIVE</div>
                <div class="vw">
                  <span class="mini"></span>
                  <div class="fx-bar lpbar"><div class="fill green" id="vFill"></div><div class="gloss"></div></div>
                </div>
                <div class="nm">vantaa &middot; Master &middot; game 3</div>
              </div>
            </div>
          </div>
        </div>

        <div id="tap1" class="tap fx-ring ember" data-layout-ignore></div>
        <div id="tap2" class="tap fx-ring ember" data-layout-ignore></div>
        <div id="tap3" class="tap fx-ring ember" data-layout-ignore></div>

        <div id="dots" class="abs"><i id="d1"></i><i id="d2"></i><i id="d3"></i></div>
        <div id="terms" class="abs">Your account<i>&middot;</i>your region<i>&middot;</i>your normal hours<i>&middot;</i>name hidden</div>
"""

SCORE = """        /* ── this takes three taps ──────────────────────────────────────── */
        F.up("#phone", W("takes") - 0.16, { d: 0.6, y: 86, scale: 0.93 });
        F.pop("#dots i", W("three") - 0.1, { from: 0.3, back: 2.6, stagger: 0.1, d: 0.3 });

        /* ── one. where you are now ─────────────────────────────────────── */
        F.up("#st1", W("one") - 0.16, { d: 0.42, y: 26 });
        F.ring("#tap1", W("now") - 0.14, { to: 2.8, d: 0.6 });
        tl.to("#o1b", { borderColor: "rgba(224,172,62,.85)", backgroundColor: "rgba(44,34,12,.95)",
          color: "#e0ac3e", duration: 0.3, ease: "power2.out", immediateRender: false },
          W("now") - 0.08);
        F.punch("#o1b", W("now") - 0.06, { to: 1.08, d: 0.36 });
        tl.to("#d1", { backgroundColor: "#ff6a3d", duration: 0.3, immediateRender: false }, W("now") - 0.04);

        /* ── two. where you want to be ──────────────────────────────────── */
        F.up("#st2", W("two") - 0.16, { d: 0.42, y: 26 });
        F.ring("#tap2", W("be") - 0.14, { to: 2.8, d: 0.6 });
        tl.to("#o2c", { borderColor: "rgba(95,147,222,.85)", backgroundColor: "rgba(14,26,46,.95)",
          color: "#5f93de", duration: 0.3, ease: "power2.out", immediateRender: false },
          W("be") - 0.08);
        F.punch("#o2c", W("be") - 0.06, { to: 1.08, d: 0.36 });
        tl.to("#d2", { backgroundColor: "#ff6a3d", duration: 0.3, immediateRender: false }, W("be") - 0.04);

        /* ── three. pay ─────────────────────────────────────────────────── */
        tl.fromTo("#payBtn", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4,
          ease: "power3.out", immediateRender: false }, W("three", 9.8) - 0.16);
        F.ring("#tap3", W("pay") - 0.14, { to: 3.2, d: 0.66 });
        F.shake("#stage", W("pay") - 0.1, 14, 0.38, 3);
        tl.to("#d3", { backgroundColor: "#ff6a3d", duration: 0.3, immediateRender: false }, W("pay") - 0.04);
        /* The button REPLACES itself with the receipt. */
        tl.to("#payBtn", { opacity: 0, scale: 0.9, duration: 0.2, ease: "power2.in",
          immediateRender: false }, W("pay") + 0.08);
        tl.fromTo("#paid", { opacity: 0, scale: 0.88 }, { opacity: 1, scale: 1, duration: 0.42,
          ease: "back.out(1.9)", immediateRender: false }, W("verified") - 0.14);

        /* ── then watch the climb, live ─────────────────────────────────── */
        F.flash("#flash", W("watch") - 0.14, { peak: 0.55, d: 0.26 });
        tl.to(["#st1", "#st2", "#paid"], { opacity: 0, duration: 0.24, ease: "power2.in",
          immediateRender: false }, W("watch") - 0.3);
        tl.to("#liveView", { opacity: 1, duration: 0.4, ease: "power2.out", immediateRender: false },
          W("watch") - 0.02);
        F.pop("#liveChip", W("live") - 0.12, { from: 0.55, back: 2.6 });
        F.pulse("#liveDot", W("live") + 0.1, { reps: 5, d: 0.42 });
        F.fill("#vFill", W("climb") - 0.1, 0.78, { d: 2.2, ease: "power1.inOut" });

        /* ── the terms ──────────────────────────────────────────────────── */
        F.up("#terms", W("account") - 0.16, { d: 0.44, y: 24 });
        F.punch("#terms", W("hidden") - 0.08, { to: 1.03, d: 0.36 });
"""
