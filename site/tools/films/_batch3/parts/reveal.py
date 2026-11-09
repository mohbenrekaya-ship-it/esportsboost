# -*- coding: utf-8 -*-
"""16 · "What comes out of the box" — the end-of-season reveal."""
import blocks as B

PLACE = """THE PLACE: the box a season ends in. The film moves: the crate lands -> it opens on
         the SAME rank you had last year -> the lid comes back on -> it opens again, properly, with
         a flare and a burst, on the rank you were going for -> the terms -> the screen share.
         One crate, reused: the lid returning is a tween, so a seek backwards puts it back."""
SUB = "PICK YOUR RANK"
NOTE = "About a day, on your own account"

STYLE = """
      #crate { left: 330px; top: 520px; width: 420px; height: 330px; z-index: 12; opacity: 0; }
      #crate .body { position: absolute; left: 0; right: 0; bottom: 0; height: 236px; }
      #crate .lid { position: absolute; left: -14px; right: -14px; top: 0; height: 86px; }
      #crate .seam { position: absolute; left: 50%; top: 86px; bottom: 0; width: 5px; margin-left: -2px;
                     background: linear-gradient(180deg, rgba(255,106,61,.5), rgba(255,74,31,.12)); }
      #crate .lock { position: absolute; left: 50%; top: 170px; width: 74px; height: 74px;
                     margin-left: -37px; border-radius: 16px; border: 4px solid rgba(255,106,61,.65);
                     background: rgba(255,74,31,.12); }
      #crateBurst { left: 540px; top: 650px; }
      #crateRing { left: 410px; top: 530px; width: 260px; height: 260px; }

      /* What comes out. Two plates in one slot: last year's, and the one you were
         going for. They REPLACE each other — a frame that catches both is a double
         exposure, which is the one thing this reveal cannot afford. */
      #out { left: 70px; top: 910px; width: 940px; height: 300px; z-index: 13; }
      .plate { position: absolute; inset: 0; opacity: 0; display: flex; flex-direction: column;
               align-items: center; justify-content: center; gap: 16px; }
      .plate .mark { width: 168px; height: 168px; border-radius: 38px; display: flex;
                     align-items: center; justify-content: center; font-size: 64px; font-weight: 700;
                     color: var(--tier); border: 5px solid var(--tier);
                     background: rgba(255,255,255,.04); }
      .plate .nm { font-size: 62px; font-weight: 700; color: var(--tier); }
      .plate .note { font-size: 32px; font-weight: 700; letter-spacing: .13em; text-transform: uppercase; }
      /* The rank colours are the SITE's table (D.tier_color), never a second one. */
      #outOld { --tier: #e0ac3e; }
      #outOld .note { color: var(--red); }
      #outNew { --tier: #5f93de; }
      #outNew .note { color: var(--green); }

      #terms { left: 70px; top: 1250px; width: 940px; z-index: 13;
               display: flex; flex-wrap: wrap; gap: 14px; justify-content: center; }
      #terms .fx-chip { opacity: 0; font-size: 30px; padding: 13px 26px; color: var(--muted); }
      #speed { z-index: 20; }
""" + B.PHONE_STYLE

BODY = """        <div class="fx-bloom" data-layout-ignore></div>
        <div id="speed" class="fx-speed" data-fx-speed="24" data-layout-ignore></div>

        <div id="crate" class="fx-crate abs">
          <div class="flare" data-layout-ignore></div>
          <div class="body"></div>
          <div class="seam"></div>
          <div class="lock"></div>
          <div class="lid"></div>
        </div>
        <div id="crateRing" class="fx-ring ember abs" data-layout-ignore></div>
        <div id="crateBurst" class="fx-burst abs" data-fx-burst="26" data-layout-ignore></div>

        <div id="out" class="abs">
          <div id="outOld" class="plate"><span class="mark">IV</span><span class="nm">Gold IV</span><span class="note">same as last year</span></div>
          <div id="outNew" class="plate"><span class="mark">IV</span><span class="nm">Diamond IV</span><span class="note">in about a day</span></div>
        </div>

        <div id="terms" class="abs">
          <div class="fx-chip" id="c1">Verified booster</div>
          <div class="fx-chip" id="c2">Your account</div>
          <div class="fx-chip" id="c3">Your region</div>
          <div class="fx-chip" id="c4">Your hours</div>
        </div>

""" + B.phone_body(who="vantaa &middot; Master", line="Game 6 &middot; 31 min &middot; +22 LP",
                   label="And you watch it, <i>live on your phone</i>")

SCORE = """        /* ── the crate lands ─────────────────────────────────────────────── */
        F.slam("#crate", W("box") - 0.16, { from: 2.4, d: 0.42 });
        F.shake("#stage", W("box") - 0.1, 20, 0.44, 2);

        /* ── last year: it opens on the rank you already had ──────────────── */
        F.crate("#crate", W("opened") - 0.1, { stage: "#stage" });
        tl.fromTo("#outOld", { opacity: 0, y: 70, scale: 0.8 },
          { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: "back.out(1.7)", immediateRender: false },
          W("same") - 0.16);
        /* It deflates rather than leaving: the disappointment IS the beat. */
        tl.to("#outOld", { opacity: 0.3, scale: 0.94, duration: 0.6, ease: "power2.inOut",
          immediateRender: false }, W("out", 9.4) + 0.1);

        /* ── the lid comes back on. A tween, so a seek backwards restores it. ── */
        tl.to("#crate .lid", { y: 0, rotate: 0, opacity: 1, duration: 0.42, ease: "power3.inOut",
          immediateRender: false }, W("somebody") - 0.2);
        tl.to("#outOld", { opacity: 0, y: 40, duration: 0.3, ease: "power2.in",
          immediateRender: false }, W("somebody") - 0.2);

        /* ── and opens properly ───────────────────────────────────────────── */
        F.flash("#flash", W("rank", 13.0) - 0.14, { peak: 0.9, d: 0.3 });
        F.crate("#crate", W("rank", 13.0) - 0.12, { stage: "#stage" });
        F.ring("#crateRing", W("rank", 13.0) - 0.06, { to: 3.6, d: 0.8 });
        F.burst("#crateBurst", W("rank", 13.0) - 0.04, { dist: 420, d: 1.1, grav: 120, seed: 5 });
        F.speed("#speed", W("rank", 13.0) - 0.06, { d: 0.6, peak: 0.6 });
        tl.fromTo("#outNew", { opacity: 0, y: 110, scale: 0.72 },
          { opacity: 1, y: 0, scale: 1, duration: 0.56, ease: "back.out(1.9)", immediateRender: false },
          W("rank", 13.0) + 0.04);
        F.punch("#outNew", W("day") - 0.1, { to: 1.07, d: 0.4 });

        /* ── the terms ────────────────────────────────────────────────────── */
        F.pop("#c1", W("verified") - 0.12, { from: 0.6, back: 2.4, d: 0.38 });
        F.pop("#c2", W("account") - 0.12, { from: 0.6, back: 2.4, d: 0.38 });
        F.pop("#c3", W("region") - 0.12, { from: 0.6, back: 2.4, d: 0.38 });
        F.pop("#c4", W("hours") - 0.12, { from: 0.6, back: 2.4, d: 0.38 });

        /* ── the screen share ─────────────────────────────────────────────── */
        tl.to(["#crate", "#out", "#terms"], { opacity: 0, y: -190, duration: 0.5,
          ease: "power2.inOut", immediateRender: false }, W("watch") - 0.34);
""" + B.phone_score('W("watch") - 0.12', 'W("live") - 0.1', 'W("watch") + 0.12')
