# -*- coding: utf-8 -*-
"""87 · "Hardstuck" — the Short, written by _batch8/make8.py.

THE SCENE: the screens a ranked player already knows — defeat, LP lost, the queue, victory, rank up — cut one a second under word-by-word captions. Nothing is a card and nothing is anybody's footage.

⚠ Do not hand-edit: re-run _batch8/make8.py. The caption groups and every
cut time are read off the recorded take, so a re-record moves the film."""

PLACE = """THE SCENE: the screens a ranked player already knows — defeat, LP lost, the queue, victory, rank up — cut one a second under word-by-word captions. Nothing is a card and nothing is anybody's footage."""
SUB = "PICK YOUR RANK"
NOTE = "esportsboost.com"
FONTS = ["700 92px Inter", "700 190px Inter"]

STYLE = """
      /* ── the frame ───────────────────────────────────────────────────────
         Every shot is FULL-FRAME. Nothing in this film is a card on a ground:
         a card has to be read, a screen is recognised. */
      #root { background: #05050a; }
      /* ⚠ padding-bottom, not centring: the caption band owns y 1130-1420, and a
         screen centred in the full frame puts its own rank name straight through
         the caption. The content centres in the space ABOVE the captions. */
      .scr { position: absolute; inset: 0; z-index: 10; opacity: 0;
             display: flex; flex-direction: column; align-items: center;
             justify-content: center; text-align: center; padding-bottom: 620px; }
      .wash { position: absolute; inset: 0; }
      .scr-red .wash   { background: radial-gradient(90% 60% at 50% 42%, rgba(224,47,39,.55), rgba(14,4,6,.96) 72%); }
      .scr-green .wash { background: radial-gradient(90% 60% at 50% 42%, rgba(30,180,110,.5), rgba(4,12,8,.96) 72%); }
      .scr-dark .wash  { background: radial-gradient(95% 65% at 50% 40%, rgba(255,106,61,.28), rgba(6,6,12,.97) 70%); }
      .scr-ember .wash { background: radial-gradient(95% 65% at 50% 42%, rgba(255,138,61,.65), rgba(20,6,2,.96) 72%); }
      .mid { position: relative; z-index: 2; }

      /* ⚠ THE LOGO WALL IS THE HOOK'S ANSWER, and the marks are the publishers'.
         Shown on the business's instruction (2026-12-08) — see the note in
         marketing/shorts-scripts-en.md. Nine files, copied out of the site's
         assets-in/_logos at build time; a tenth game would need a file. */
      /* ⚠ The wall is three rows tall where every other screen is one object,
         so it needs less bottom padding to sit between the top of the frame
         and the caption band instead of riding up against the status bar. */
      /* ⚠ Any screen taller than one object needs less bottom padding, or it
         rides up against the status bar instead of sitting between the top of
         the frame and the caption band. */
      #s-logos { padding-bottom: 400px; }
      #s-lobby, #s-afk, #s-seat { padding-bottom: 440px; }
      .lgrid { display: grid; grid-template-columns: repeat(3, 240px); gap: 26px;
               justify-content: center; }
      .lg { display: flex; align-items: center; justify-content: center; opacity: 0;
            height: 150px; padding: 22px; border-radius: 22px;
            background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.1); }
      .lg img { max-width: 100%; max-height: 100%; display: block; }

      /* ⚠ THE REASSURANCE BEAT IS GONE, WORDS AND ALL (2026-12-08). It was
         "your region, your own hours, your own login" over a settings panel —
         a page to be studied, in the register of a terms page, in an ad for
         players who do not read one. The line is now what the viewer gets
         rather than what we promise: the bar climbing while they do nothing.
         If a safety beat is ever wanted back it needs its own words, not this
         list. */
      /* ── the ten lead objects ────────────────────────────────────────────
         ⚠ ONE PER FILM, and that is the whole reason they exist: ten films that
         open on the same defeat screen are one film shown ten times. */
      .phone { width: 560px; border-radius: 48px; padding: 40px 26px 34px;
               background: linear-gradient(180deg, #14141e, #0b0b12); border: 6px solid #2b2b38; }
      .ptime { font-size: 104px; font-weight: 700; color: #f4f1ec; margin-bottom: 26px; }
      .note { display: flex; align-items: center; justify-content: space-between; gap: 18px;
              padding: 22px 24px; margin-bottom: 14px; border-radius: 18px;
              background: rgba(255,255,255,.07); }
      .note b { font-size: 30px; font-weight: 700; color: #a8a5b2; }
      .note span { font-size: 36px; font-weight: 700; color: #ff8e82; }
      .note.bad { background: rgba(224,87,79,.18); }
      .note.bad span { color: #ff5a4a; }

      .rungs { display: flex; flex-direction: column-reverse; gap: 14px; }
      .rung { width: 620px; height: 56px; border-radius: 14px; background: #1b1b27;
              border: 2px solid #2a2a3a; display: flex; align-items: center;
              justify-content: center; }
      .rung.here { background: linear-gradient(90deg, #ff6a3d, #ff4a1f); border-color: #ff8a3d; }
      .rung.here b { font-size: 34px; font-weight: 700; color: #0b0b12; }

      .win { width: 760px; border-radius: 26px; overflow: hidden; border: 2px solid #2d2d3d;
             background: linear-gradient(180deg, #16161f, #0e0e16); }
      .winbar { display: flex; gap: 10px; padding: 18px 22px; background: #1b1b27; }
      .winbar i { width: 18px; height: 18px; border-radius: 50%; background: #3a3a4c; display: block; }
      .winbody { padding: 44px 0 50px; }

      .weeks { display: flex; gap: 14px; justify-content: center; margin: 26px 0 8px; }
      .weeks i { width: 92px; height: 92px; border-radius: 16px; background: #1b1b27;
                 border: 2px solid #2a2a3a; display: block; }

      .pips { display: flex; gap: 22px; justify-content: center; margin: 26px 0 10px; }
      .pips i { width: 120px; height: 120px; border-radius: 22px; display: block; }
      .pips i.w { background: rgba(52,199,123,.22); border: 3px solid #34c77b; }
      .pips i.l { background: rgba(224,87,79,.2); border: 3px solid #e0574f; }

      .flist { display: flex; flex-direction: column; gap: 14px; width: 720px; }
      .fr { display: flex; align-items: center; justify-content: space-between; padding: 22px 26px;
            border-radius: 18px; background: linear-gradient(180deg, #1b1b27, #101019);
            border: 2px solid #2a2a3a; }
      .fr b { font-size: 36px; font-weight: 700; color: #f4f1ec; }
      .fr i { font-style: normal; font-size: 28px; font-weight: 600; color: #34c77b; }
      .fr.me { border-color: #ff6a3d; }
      .fr.me b { color: #ff8a3d; }

      #s-lock, #s-ladder, #s-client, #s-weeks, #s-select, #s-promo, #s-streak,
      #s-night, #s-friends, #s-beforeafter { padding-bottom: 440px; }

      /* The long cuts: the quote and the path. */
      .arow { display: flex; align-items: center; gap: 22px; margin-bottom: 20px; padding: 24px 30px;
              width: 820px; border-radius: 20px; background: linear-gradient(180deg, #1b1b27, #101019);
              border: 2px solid #2d2d3d; }
      .arow span { font-size: 30px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
                   color: #8b8b99; width: 200px; flex: none; text-align: left; }
      .arow b { font-size: 40px; font-weight: 700; }
      .arow i { margin-left: auto; width: 44px; height: 44px; border-radius: 50%; flex: none;
                font-style: normal; background: rgba(52,199,123,.18); color: #34c77b; font-size: 26px;
                display: flex; align-items: center; justify-content: center; }
      .qchips { display: flex; gap: 20px; justify-content: center; }
      .qchips span { padding: 20px 32px; border-radius: 999px; font-size: 38px; font-weight: 700;
                     background: rgba(255,255,255,.07); border: 2px solid rgba(255,255,255,.14); }
      .prow { display: flex; align-items: center; gap: 24px; justify-content: center; }
      .pnode { padding: 26px 32px; border-radius: 22px; font-size: 44px; font-weight: 700;
               background: linear-gradient(180deg, #1b1b27, #101019); border: 2px solid #2d2d3d; }
      .pnode.g { color: #e0ac3e; }
      .pnode.t { color: #4fb0aa; border-color: rgba(79,176,170,.6);
                 box-shadow: 0 0 0 5px rgba(79,176,170,.15); }
      .parrow { font-size: 52px; color: #ff6a3d; }
      #s-quote, #s-path, #s-season { padding-bottom: 440px; }

      /* The lobby: five seats, four of them nobody you chose. */
      .slab { font-size: 40px; font-weight: 700; letter-spacing: .2em; text-transform: uppercase;
              color: #9a9aa8; margin-bottom: 28px; }
      .slots { display: flex; gap: 14px; justify-content: center; }
      .slot { width: 160px; height: 200px; border-radius: 20px; display: flex; align-items: flex-end;
              justify-content: center; padding-bottom: 18px;
              background: linear-gradient(180deg, #1b1b27, #101019); border: 2px solid #2d2d3d; }
      .slot b { font-size: 28px; font-weight: 700; color: #8b8b99; }
      .slot.you { border-color: #ff6a3d; box-shadow: 0 0 0 5px rgba(255,106,61,.18); }
      .slot.you b { color: #ff8a3d; }
      .slot.dead { opacity: .3; border-color: #e0574f; }
      .slot.master { border-color: #a56fd0; box-shadow: 0 0 0 5px rgba(165,111,208,.22);
                     background: linear-gradient(180deg, #241a33, #141021); }
      .slot.master b { color: #c79bf0; }
      .afkw { margin-top: 38px; font-size: 150px; font-weight: 700; line-height: 1;
              text-transform: uppercase; color: #ff5a4a; text-shadow: 0 0 70px rgba(224,47,39,.75); }

      /* The word a player reads before anything else. */
      .verdict { font-size: 190px; font-weight: 700; letter-spacing: -.03em; line-height: 1;
                 text-transform: uppercase; }
      .verdict.l { color: #ff5a4a; text-shadow: 0 0 70px rgba(224,47,39,.75); }
      .verdict.w { color: #46e39a; text-shadow: 0 0 70px rgba(30,180,110,.7); }
      .lp { margin-top: 26px; font-size: 104px; font-weight: 700; letter-spacing: -.02em;
            font-variant-numeric: tabular-nums; }
      .lp.l { color: #ff8e82; }
      .lp.w { color: #7ff0b4; }

      /* The queue — the other screen every ranked player stares at. */
      .qlab { font-size: 44px; font-weight: 700; letter-spacing: .22em; text-transform: uppercase;
              color: #9a9aa8; }
      .qtime { margin-top: 18px; font-size: 180px; font-weight: 700; letter-spacing: -.03em;
               color: #f4f1ec; font-variant-numeric: tabular-nums; }
      .qdots { margin-top: 30px; display: flex; gap: 16px; justify-content: center; }
      .qdots i { width: 26px; height: 26px; border-radius: 50%; background: #2a2a3a; display: block; }

      /* The rank itself: one emblem, big, and a bar that will not fill. */
      .emb { display: block; width: 300px; height: 330px; margin: 0 auto; }
      .emb svg { width: 100%; height: 100%; display: block; }
      .emb.g { color: #e0ac3e; }
      .emb.p { color: #4fb0aa; }
      .emb.m { color: #a56fd0; }
      /* ⚠ WHITE, always. Gold on the amber wash measured 1.55:1 against a 3:1
         floor and Master's purple 1.58:1 — a tier colour is a tint for an emblem,
         not a reading colour over a lit ground. The emblem carries the tier. */
      .rname { margin-top: 24px; font-size: 92px; font-weight: 700; letter-spacing: -.02em;
               color: #fff; text-shadow: 0 4px 24px rgba(0,0,0,.8); }
      .lpbar { margin: 34px auto 0; width: 620px; height: 30px; border-radius: 999px;
               background: rgba(255,255,255,.1); overflow: hidden; }
      .lpbar i { display: block; height: 100%; width: 100%; transform-origin: left center;
                 background: linear-gradient(90deg, #ffb046, #ff4a1f); }
      .stamp { margin-top: 30px; display: inline-block; padding: 14px 30px; border: 5px solid #e0574f;
               border-radius: 14px; color: #ff6a5f; font-size: 48px; font-weight: 700;
               letter-spacing: .12em; text-transform: uppercase; transform: rotate(-7deg); }
      .big { font-size: 150px; font-weight: 700; letter-spacing: -.03em; text-transform: uppercase;
             color: #f4f1ec; }

      /* ── the captions ────────────────────────────────────────────────────
         ⚠ Inside the 720x1200 text-safe band (y 220-1420): the platform's own
         UI sits over everything outside it. White with a hard black stroke is
         the recipe that survives any ground, and the stressed word takes the
         brand's ember box. */
      #caps { position: absolute; left: 100px; right: 100px; top: 1130px; z-index: 30;
              text-align: center; }
      .cap { position: absolute; left: 0; right: 0; top: 0; opacity: 0;
             font-size: 92px; font-weight: 700; letter-spacing: -.02em; line-height: 1.06;
             color: #fff; text-transform: uppercase;
             -webkit-text-stroke: 9px #06060a; paint-order: stroke fill; }
      .cap i { font-style: normal; display: inline-block; padding: 2px 16px; border-radius: 12px;
               background: linear-gradient(90deg, #ff6a3d, #ff4a1f); color: #0b0b12;
               -webkit-text-stroke: 0; }

      /* ── the close ───────────────────────────────────────────────────────── */
      #endLogo { left: 0; right: 0; top: 760px; text-align: center; z-index: 50; opacity: 0; }
      #lockup { display: inline-flex; align-items: center; gap: 22px; }
      #shard { width: 46px; height: 102px; flex: none; background: linear-gradient(#ffb046, #ff3d0f);
               clip-path: polygon(0 0, 100% 18%, 62% 100%, 18% 62%); }
      #wordmark { font-size: 86px; font-weight: 700; letter-spacing: .02em; text-transform: uppercase;
                  color: #f2efec; }
      #wordmark b { color: #ff5a1f; }
      #endSub { display: inline-flex; margin-top: 16px; font-size: 32px; font-weight: 600;
                letter-spacing: .15em; color: rgba(244,241,236,.82); }
      #cta { left: 120px; top: 1000px; width: 840px; height: 150px; z-index: 50; opacity: 0; }
      .btn { position: relative; width: 100%; height: 100%; border-radius: 75px;
             background: linear-gradient(90deg, #ff6a3d, #ff4a1f); overflow: hidden; color: #06060a;
             font-size: 50px; font-weight: 700; display: flex; align-items: center;
             justify-content: center; box-shadow: 0 20px 60px rgba(255,74,31,.5); }
      #ctaShine { position: absolute; top: -30%; left: 0; width: 150px; height: 160%;
                  transform: translateX(-160px);
                  background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55), rgba(255,255,255,0)); }
      #endNote { left: 0; right: 0; top: 1192px; text-align: center; z-index: 50; opacity: 0;
                 font-size: 34px; font-weight: 600; color: rgba(244,241,236,.85); }
      /* ── the coin ────────────────────────────────────────────────────────
         The owner's own word for the angle. It is a drawn disc, not a prop
         photograph, and its colours are values already proven against these
         grounds by .pnode.g and .lp.l. */
      .coin { margin: 30px auto 0; width: 380px; height: 380px; border-radius: 999px;
              border: 8px solid rgba(224,172,62,.85); background: rgba(224,172,62,.10);
              display: flex; align-items: center; justify-content: center; }
      .coin b { font-size: 205px; font-weight: 700; color: #e0ac3e; line-height: 1; }
      .coin.bad { border-color: rgba(255,142,130,.9); background: rgba(255,142,130,.10); }
      .coin.bad b { color: #ff8e82; }
      /* ⚠ THE NEUTRAL SET IS SIZED FOR ITS OWN SHOT COUNT. .slot and .pnode were
         measured against a five-slot lobby and a row that shared the frame with
         other copy; at three slots and on their own they read as thumbnails of
         a screen rather than the screen. Scoped by id so the films already
         built against the originals are untouched. */
      #s-nlobby .slot, #s-nafk .slot, #s-nseat .slot { width: 232px; height: 292px; }
      #s-nlobby .slot b, #s-nafk .slot b, #s-nseat .slot b { font-size: 36px; }
      #s-npath .pnode { font-size: 58px; padding: 32px 40px; }
      #s-npath .parrow { font-size: 58px; }
      #chev { display: none; }
"""

OVERLAYS = """      <div class="fx-speed" id="speed" data-fx-speed="30" data-layout-ignore></div>
      <div id="flash" class="fx-flash"></div>
      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i><i data-layout-allow-overflow></i></div>"""

HOOK = ""
HOOK_SCORE = ""

BODY = """        <div class="scr scr-dark" id="s-logos"><div class="wash"></div><div class="mid">
          <div class="lgrid">
            <span class="lg" id="g-lol"><img src="assets/logos/league-of-legends.svg" alt=""></span>
            <span class="lg" id="g-val"><img src="assets/logos/valorant.svg" alt=""></span>
            <span class="lg" id="g-riv"><img src="assets/logos/marvel-rivals.svg" alt=""></span>
            <span class="lg" id="g-cs2"><img src="assets/logos/counter-strike-2.svg" alt=""></span>
            <span class="lg" id="g-dota"><img src="assets/logos/dota-2.svg" alt=""></span>
            <span class="lg" id="g-apex"><img src="assets/logos/apex-legends.svg" alt=""></span>
            <span class="lg" id="g-ow2"><img src="assets/logos/overwatch-2.svg" alt=""></span>
            <span class="lg" id="g-rl"><img src="assets/logos/rocket-league.svg" alt=""></span>
            <span class="lg" id="g-tft"><img src="assets/logos/teamfight-tactics.svg" alt=""></span>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-games"><div class="wash"></div><div class="mid">
          <div class="qlab">Games this season</div><div class="qtime">400</div>
          <div class="qlab" style="margin-top:22px">49% win rate</div>
        </div></div>

        <div class="scr scr-dark" id="s-lock"><div class="wash"></div><div class="mid">
          <div class="phone">
            <div class="ptime">02:14</div>
            <div class="note"><b>Ranked</b><span>&minus;18 LP</span></div>
            <div class="note"><b>Ranked</b><span>&minus;22 LP</span></div>
            <div class="note bad"><b>Ranked</b><span>Demoted</span></div>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-ladder"><div class="wash"></div><div class="mid">
          <div class="rungs">
            <span class="rung"></span><span class="rung"></span><span class="rung"></span>
            <span class="rung here"><b>You</b></span>
            <span class="rung"></span><span class="rung"></span>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-client"><div class="wash"></div><div class="mid">
          <div class="win">
            <div class="winbar"><i></i><i></i><i></i></div>
            <div class="winbody"><span class="emb g"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname">Gold IV</div></div>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-weeks"><div class="wash"></div><div class="mid">
          <div class="qlab">Left in the season</div>
          <div class="weeks"><i></i><i></i><i></i><i></i><i></i><i></i></div>
          <div class="tag" style="font-size:96px">Six weeks</div>
        </div></div>

        <div class="scr scr-red" id="s-select"><div class="wash"></div><div class="mid">
          <div class="slots">
            <span class="slot you"><b>You</b></span><span class="slot"><b>Locked</b></span>
            <span class="slot dead"><b>Dodged</b></span><span class="slot"><b>Locked</b></span>
            <span class="slot"><b>Locked</b></span>
          </div>
          <div class="afkw" style="font-size:118px">Queue again</div>
        </div></div>

        <div class="scr scr-dark" id="s-promo"><div class="wash"></div><div class="mid">
          <div class="qlab">Promotion series</div>
          <div class="pips"><i class="w"></i><i class="l"></i><i class="l"></i></div>
          <div class="tag" style="font-size:88px">Series lost</div>
        </div></div>

        <div class="scr scr-red" id="s-streak"><div class="wash"></div><div class="mid">
          <div class="verdict l" style="font-size:230px">5</div>
          <div class="qlab" style="margin-top:10px">Losses in a row</div>
          <div class="hist" style="width:760px;margin-top:28px">
            <span class="l">L</span><span class="l">L</span><span class="l">L</span>
            <span class="l">L</span><span class="l">L</span>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-night"><div class="wash"></div><div class="mid">
          <div class="clock"><span class="hh">02</span><span class="cc">:</span><span class="mm">14</span></div>
          <div class="qlab" style="margin-top:20px">Still queueing</div>
        </div></div>

        <div class="scr scr-dark" id="s-friends"><div class="wash"></div><div class="mid">
          <div class="flist">
            <span class="fr"><b>Diamond</b><i>online</i></span>
            <span class="fr"><b>Platinum</b><i>in game</i></span>
            <span class="fr"><b>Platinum</b><i>online</i></span>
            <span class="fr me"><b>You &middot; Gold</b><i>online</i></span>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-beforeafter"><div class="wash"></div><div class="mid">
          <div class="prow">
            <span class="pnode g">Gold IV</span>
            <span class="parrow">&rarr;</span>
            <span class="pnode t">Platinum IV</span>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-quote"><div class="wash"></div><div class="mid">
          <div class="qchips"><span>Price</span><span>Delivery date</span></div>
          <div class="big" style="font-size:96px;margin-top:34px">Before you pay</div>
        </div></div>

        <div class="scr scr-ember" id="s-path"><div class="wash"></div><div class="mid">
          <div class="prow">
            <span class="pnode g">Gold IV</span>
            <span class="parrow">&rarr;</span>
            <span class="pnode t">The rank you pick</span>
          </div>
        </div></div>

        <div class="scr scr-red" id="s-season"><div class="wash"></div><div class="mid">
          <div class="qlab">This season</div>
          <div class="lpbar" style="width:760px"><i id="lp4"></i></div>
          <div class="big" style="font-size:96px;margin-top:34px">Ends where it started</div>
        </div></div>

        <div class="scr scr-dark" id="s-lobby"><div class="wash"></div><div class="mid">
          <div class="slab">Your lobby</div>
          <div class="slots">
            <span class="slot you"><b>You</b></span>
            <span class="slot"><b>Stranger</b></span><span class="slot"><b>Stranger</b></span>
            <span class="slot"><b>Stranger</b></span><span class="slot"><b>Stranger</b></span>
          </div>
        </div></div>

        <div class="scr scr-red" id="s-afk"><div class="wash"></div><div class="mid">
          <div class="slots">
            <span class="slot you"><b>You</b></span>
            <span class="slot"><b>Stranger</b></span><span class="slot dead"><b>Stranger</b></span>
            <span class="slot"><b>Stranger</b></span><span class="slot"><b>Stranger</b></span>
          </div>
          <div class="afkw">AFK</div>
        </div></div>

        <div class="scr scr-ember" id="s-seat"><div class="wash"></div><div class="mid">
          <div class="slab">Your lobby</div>
          <div class="slots">
            <span class="slot you"><b>You</b></span>
            <span class="slot master"><b>Master</b></span><span class="slot"><b>Stranger</b></span>
            <span class="slot"><b>Stranger</b></span><span class="slot"><b>Stranger</b></span>
          </div>
        </div></div>

        <div class="scr scr-dark" id="s-open"><div class="wash"></div><div class="mid">
          <span class="emb g"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname g">Gold IV</div>
        </div></div>

        <div class="scr scr-red" id="s-defeat1"><div class="wash"></div><div class="mid">
          <div class="verdict l">Defeat</div><div class="lp l">&minus;18 LP</div>
        </div></div>

        <div class="scr scr-dark" id="s-queue"><div class="wash"></div><div class="mid">
          <div class="qlab">Finding match</div><div class="qtime">00:41</div>
          <div class="qdots"><i></i><i></i><i></i><i></i><i></i></div>
        </div></div>

        <div class="scr scr-red" id="s-defeat2"><div class="wash"></div><div class="mid">
          <div class="verdict l">Defeat</div><div class="lp l">&minus;20 LP</div>
        </div></div>

        <div class="scr scr-dark" id="s-stuck"><div class="wash"></div><div class="mid">
          <span class="emb g"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname g">Gold IV</div>
          <div class="lpbar"><i id="lp1"></i></div>
          <div class="stamp">Same rank</div>
        </div></div>

        <div class="scr scr-ember" id="s-turn"><div class="wash"></div><div class="mid">
          <span class="emb m"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname m">Master</div>
        </div></div>

        <div class="scr scr-green" id="s-win1"><div class="wash"></div><div class="mid">
          <div class="verdict w">Victory</div><div class="lp w">+24 LP</div>
        </div></div>
        <div class="scr scr-green" id="s-win2"><div class="wash"></div><div class="mid">
          <div class="verdict w">Victory</div><div class="lp w">+21 LP</div>
        </div></div>
        <div class="scr scr-green" id="s-win3"><div class="wash"></div><div class="mid">
          <div class="verdict w">Victory</div><div class="lp w">+26 LP</div>
        </div></div>

        <div class="scr scr-dark" id="s-fill"><div class="wash"></div><div class="mid">
          <span class="emb g"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname g">Gold IV</div>
          <div class="lpbar"><i id="lp2"></i></div>
        </div></div>
        <div class="scr scr-dark" id="s-fill2"><div class="wash"></div><div class="mid">
          <div class="big">100 LP</div>
          <div class="lpbar"><i id="lp3"></i></div>
        </div></div>

        <div class="scr scr-ember" id="s-rankup"><div class="wash"></div><div class="mid">
          <span class="emb p"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname p">Platinum IV</div>
          <div class="stamp" style="border-color:#ff6a3d;color:#ffb046">Rank up</div>
        </div></div>

        <!-- ⚠ THE NEUTRAL SET, for 99-101. Every screen above this line is
             League's: it says "LP" and it names "Gold IV", a rung that exists
             in League and in neither Rocket League nor Marvel Rivals, which are
             the two games actually selling. These say the same things without
             committing to one publisher's vocabulary: a bare signed number
             (true in all four), and Gold III / Platinum III, which ARE real
             rungs on all four ladders. -->
        <div class="scr scr-dark" id="s-coin"><div class="wash"></div><div class="mid">
          <div class="qlab">Who you get</div>
          <div class="coin" id="coinA"><b>?</b></div>
        </div></div>

        <div class="scr scr-red" id="s-coin2"><div class="wash"></div><div class="mid">
          <div class="coin bad" id="coinB"><b>&times;</b></div>
          <div class="verdict l" style="margin-top:26px">Tails</div>
        </div></div>

        <div class="scr scr-red" id="s-ndef1"><div class="wash"></div><div class="mid">
          <div class="verdict l">Defeat</div><div class="lp l">&minus;18</div>
        </div></div>

        <div class="scr scr-red" id="s-ndef2"><div class="wash"></div><div class="mid">
          <div class="verdict l">Defeat</div><div class="lp l">&minus;22</div>
        </div></div>

        <div class="scr scr-green" id="s-nwin1"><div class="wash"></div><div class="mid">
          <div class="verdict w">Victory</div><div class="lp w">+24</div>
        </div></div>

        <div class="scr scr-green" id="s-nwin2"><div class="wash"></div><div class="mid">
          <div class="verdict w">Victory</div><div class="lp w">+21</div>
        </div></div>

        <div class="scr scr-green" id="s-nwin3"><div class="wash"></div><div class="mid">
          <div class="verdict w">Victory</div><div class="lp w">+26</div>
        </div></div>

        <div class="scr scr-dark" id="s-nlobby"><div class="wash"></div><div class="mid">
          <div class="slab">Your team</div>
          <div class="slots">
            <span class="slot you"><b>You</b></span>
            <span class="slot"><b>Random</b></span><span class="slot"><b>Random</b></span>
          </div>
        </div></div>

        <div class="scr scr-red" id="s-nafk"><div class="wash"></div><div class="mid">
          <div class="slots">
            <span class="slot you"><b>You</b></span>
            <span class="slot dead"><b>Random</b></span><span class="slot"><b>Random</b></span>
          </div>
          <div class="afkw">AFK</div>
        </div></div>

        <div class="scr scr-ember" id="s-nseat"><div class="wash"></div><div class="mid">
          <div class="slab">Your team</div>
          <div class="slots">
            <span class="slot you"><b>You</b></span>
            <span class="slot master"><b>Booster</b></span><span class="slot"><b>Random</b></span>
          </div>
        </div></div>

        <div class="scr scr-ember" id="s-nturn"><div class="wash"></div><div class="mid">
          <span class="emb m"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname m">Verified</div>
        </div></div>

        <div class="scr scr-dark" id="s-nstuck"><div class="wash"></div><div class="mid">
          <span class="emb g"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname g">Gold III</div>
          <div class="lpbar"><i id="lp5"></i></div>
          <div class="stamp">Same rank</div>
        </div></div>

        <div class="scr scr-ember" id="s-nrank"><div class="wash"></div><div class="mid">
          <span class="emb p"><svg viewBox="0 0 100 110" aria-hidden="true"><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/><path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/><path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div class="rname p">Platinum III</div>
          <div class="stamp" style="border-color:#ff6a3d;color:#ffb046">Rank up</div>
        </div></div>

        <div class="scr scr-dark" id="s-npath"><div class="wash"></div><div class="mid">
          <div class="prow">
            <span class="pnode g">Gold III</span>
            <span class="parrow">&rarr;</span>
            <span class="pnode t">The rank you pick</span>
          </div>
        </div></div>

        <div class="scr scr-red" id="s-nhours"><div class="wash"></div><div class="mid">
          <div class="qlab">Hours this season</div><div class="qtime">300</div>
          <div class="qlab" style="margin-top:22px">Same rank</div>
        </div></div>

        <div class="fx-burst" id="burst" data-fx-burst="30" data-layout-ignore></div>

        <div id="caps" class="abs">
          <div class="cap" id="c0">MARVEL <i>RIVALS</i></div>
          <div class="cap" id="c1">ROCKET <i>LEAGUE</i></div>
          <div class="cap" id="c2"><i>VALORANT</i></div>
          <div class="cap" id="c3">LEAGUE OF <i>LEGENDS</i></div>
          <div class="cap" id="c4">RANKED GAME <i>BELOW</i></div>
          <div class="cap" id="c5">RIGHT <i>NOW</i></div>
          <div class="cap" id="c6">THAT <i>SEAT</i></div>
          <div class="cap" id="c7">IS WHOEVER <i>QUEUE</i></div>
          <div class="cap" id="c8"><i>GIVES</i> YOU</div>
          <div class="cap" id="c9">A <i>STRANGER</i></div>
          <div class="cap" id="c10">HALF THE <i>TIME</i></div>
          <div class="cap" id="c11">AND HE <i>DECIDES</i></div>
          <div class="cap" id="c12">YOUR <i>NIGHT</i></div>
          <div class="cap" id="c13">NOW PUT A TOP <i>PLAYER</i></div>
          <div class="cap" id="c14">IN IT <i>INSTEAD</i></div>
          <div class="cap" id="c15">SAME <i>GAMES</i></div>
          <div class="cap" id="c16">THE RESULT <i>STOPS</i></div>
          <div class="cap" id="c17">BEING A <i>FLIP</i></div>
          <div class="cap" id="c18">A FEW <i>DAYS</i></div>
          <div class="cap" id="c19">AND THE <i>RANK</i> IS</div>
          <div class="cap" id="c20">THE ONE YOU <i>PICKED</i></div>
          <div class="cap" id="c21">MARVEL <i>RIVALS</i></div>
          <div class="cap" id="c22">ROCKET <i>LEAGUE</i></div>
          <div class="cap" id="c23">EVERY GAME <i>BELOW</i></div>
          <div class="cap" id="c24">ESPORTS <i>BOOST</i></div>
          <div class="cap" id="c25">LINK <i>BELOW</i></div>
        </div>"""

SCORE = """        /* ⚠ FRAME 0 IS THE THUMBNAIL. Social players show it before anything
           plays, so the first screen and the first caption are already up at 0 —
           they settle, they do not arrive. */
        tl.set("#s-logos", { opacity: 1 }, 0);
        tl.fromTo("#s-logos .mid", { scale: 1.06 }, { scale: 1, duration: 0.9,
          ease: "power2.out", immediateRender: true }, 0);
        tl.fromTo("#c0", { opacity: 1, scale: 1.04 }, { opacity: 1, scale: 1,
          duration: 0.6, ease: "power2.out", immediateRender: true }, 0);



        /* ⚠ ONE SHOT A SECOND. Every line below is a CUT, not a transition:
           the outgoing screen is gone in two frames and the next is already at
           full opacity. A cross-fade at this cadence reads as mush. */
        tl.set("#c0", { opacity: 1 }, 0);
        tl.to("#c0", { opacity: 0, duration: 0.06, immediateRender: false }, 1.90);
        tl.fromTo("#c1", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 1.94);
        tl.to("#c1", { opacity: 0, duration: 0.06, immediateRender: false }, 2.78);
        tl.fromTo("#c2", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 2.82);
        tl.to("#c2", { opacity: 0, duration: 0.06, immediateRender: false }, 3.50);
        tl.fromTo("#c3", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 3.54);
        tl.to("#c3", { opacity: 0, duration: 0.06, immediateRender: false }, 5.10);
        tl.fromTo("#c4", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 5.14);
        tl.to("#c4", { opacity: 0, duration: 0.06, immediateRender: false }, 6.46);
        tl.set("#s-nlobby", { opacity: 1 }, 6.48);
        tl.set("#s-logos", { opacity: 0 }, 6.49);
        tl.fromTo("#s-nlobby .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.64, ease: "power3.out",
            immediateRender: false }, 6.50);
        tl.fromTo("#c5", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 6.50);
        tl.to("#c5", { opacity: 0, duration: 0.06, immediateRender: false }, 7.10);
        tl.fromTo("#c6", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 7.14);
        tl.to("#c6", { opacity: 0, duration: 0.06, immediateRender: false }, 7.66);
        tl.set("#s-queue", { opacity: 1 }, 7.68);
        tl.set("#s-nlobby", { opacity: 0 }, 7.69);
        tl.fromTo("#s-queue .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.90, ease: "power3.out",
            immediateRender: false }, 7.70);
        tl.fromTo("#c7", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 7.70);
        tl.to("#c7", { opacity: 0, duration: 0.06, immediateRender: false }, 8.70);
        tl.set("#s-nlobby", { opacity: 1 }, 8.72);
        tl.set("#s-queue", { opacity: 0 }, 8.73);
        tl.fromTo("#s-nlobby .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.80, ease: "power3.out",
            immediateRender: false }, 8.74);
        tl.fromTo("#c8", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 8.74);
        tl.to("#c8", { opacity: 0, duration: 0.06, immediateRender: false }, 9.50);
        tl.set("#s-nafk", { opacity: 1 }, 9.52);
        tl.set("#s-nlobby", { opacity: 0 }, 9.53);
        tl.fromTo("#s-nafk .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.80, ease: "power3.out",
            immediateRender: false }, 9.54);
        tl.fromTo("#c9", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 9.54);
        tl.to("#c9", { opacity: 0, duration: 0.06, immediateRender: false }, 10.30);
        tl.fromTo("#c10", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 10.34);
        tl.to("#c10", { opacity: 0, duration: 0.06, immediateRender: false }, 11.18);
        tl.set("#s-ndef1", { opacity: 1 }, 11.20);
        tl.set("#s-nafk", { opacity: 0 }, 11.21);
        tl.fromTo("#s-ndef1 .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.90, ease: "power3.out",
            immediateRender: false }, 11.22);
        tl.fromTo("#c11", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 11.22);
        tl.to("#c11", { opacity: 0, duration: 0.06, immediateRender: false }, 12.14);
        tl.set("#s-ndef2", { opacity: 1 }, 12.16);
        tl.set("#s-ndef1", { opacity: 0 }, 12.17);
        tl.fromTo("#s-ndef2 .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.88, ease: "power3.out",
            immediateRender: false }, 12.18);
        tl.fromTo("#c12", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 12.18);
        tl.to("#c12", { opacity: 0, duration: 0.06, immediateRender: false }, 13.02);
        tl.set("#s-nseat", { opacity: 1 }, 13.04);
        tl.set("#s-ndef2", { opacity: 0 }, 13.05);
        tl.fromTo("#s-nseat .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.90, ease: "power3.out",
            immediateRender: false }, 13.06);
        tl.fromTo("#c13", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 13.06);
        tl.to("#c13", { opacity: 0, duration: 0.06, immediateRender: false }, 14.14);
        tl.fromTo("#c14", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 14.18);
        tl.to("#c14", { opacity: 0, duration: 0.06, immediateRender: false }, 15.34);
        tl.set("#s-nwin1", { opacity: 1 }, 15.36);
        tl.set("#s-nseat", { opacity: 0 }, 15.37);
        tl.fromTo("#s-nwin1 .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.90, ease: "power3.out",
            immediateRender: false }, 15.38);
        tl.fromTo("#c15", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 15.38);
        tl.to("#c15", { opacity: 0, duration: 0.06, immediateRender: false }, 16.30);
        tl.set("#s-nwin2", { opacity: 1 }, 16.32);
        tl.set("#s-nwin1", { opacity: 0 }, 16.33);
        tl.fromTo("#s-nwin2 .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.90, ease: "power3.out",
            immediateRender: false }, 16.34);
        tl.fromTo("#c16", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 16.34);
        tl.to("#c16", { opacity: 0, duration: 0.06, immediateRender: false }, 17.50);
        tl.set("#s-nwin3", { opacity: 1 }, 17.52);
        tl.set("#s-nwin2", { opacity: 0 }, 17.53);
        tl.fromTo("#s-nwin3 .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.90, ease: "power3.out",
            immediateRender: false }, 17.54);
        tl.fromTo("#c17", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 17.54);
        tl.to("#c17", { opacity: 0, duration: 0.06, immediateRender: false }, 18.46);
        tl.set("#s-npath", { opacity: 1 }, 18.48);
        tl.set("#s-nwin3", { opacity: 0 }, 18.49);
        tl.fromTo("#s-npath .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.84, ease: "power3.out",
            immediateRender: false }, 18.50);
        tl.fromTo("#c18", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 18.50);
        tl.to("#c18", { opacity: 0, duration: 0.06, immediateRender: false }, 19.30);
        tl.set("#s-nrank", { opacity: 1 }, 19.32);
        tl.set("#s-npath", { opacity: 0 }, 19.33);
        tl.fromTo("#s-nrank .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.72, ease: "power3.out",
            immediateRender: false }, 19.34);
        tl.fromTo("#c19", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 19.34);
        tl.to("#c19", { opacity: 0, duration: 0.06, immediateRender: false }, 20.02);
        tl.fromTo("#c20", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 20.06);
        tl.to("#c20", { opacity: 0, duration: 0.06, immediateRender: false }, 21.50);
        tl.set("#s-logos", { opacity: 1 }, 21.52);
        tl.set("#s-nrank", { opacity: 0 }, 21.53);
        tl.fromTo("#s-logos .mid", { scale: 1.14, y: 14 },
          { scale: 1, y: 0, duration: 0.90, ease: "power3.out",
            immediateRender: false }, 21.54);
        tl.fromTo("#c21", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 21.54);
        tl.to("#c21", { opacity: 0, duration: 0.06, immediateRender: false }, 22.54);
        tl.fromTo("#c22", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 22.58);
        tl.to("#c22", { opacity: 0, duration: 0.06, immediateRender: false }, 23.46);
        tl.fromTo("#c23", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 23.50);
        tl.to("#c23", { opacity: 0, duration: 0.06, immediateRender: false }, 24.62);
        tl.fromTo("#c24", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 24.66);
        tl.to("#c24", { opacity: 0, duration: 0.06, immediateRender: false }, 25.82);
        tl.fromTo("#c25", { opacity: 0, y: 34, scale: 1.2 },
          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",
            immediateRender: false }, 25.86);
        tl.to("#c25", { opacity: 0, duration: 0.06, immediateRender: false }, 28.68);
        F.shake("#stage", 11.26, 16, 0.26, 5);
        F.shake("#stage", 12.22, 16, 0.26, 11);
        F.shake("#stage", 9.58, 18, 0.26, 15);
        F.shake("#stage", 15.42, 10, 0.26, 31);
        F.shake("#stage", 16.38, 10, 0.26, 33);
        F.shake("#stage", 17.58, 10, 0.26, 37);
        F.flash("#flash", 13.10, { peak: 0.4, d: 0.2 });
        F.shake("#stage", 13.10, 20, 0.32, 17);
        F.speed("#speed", 13.10, { d: 0.5, peak: 0.8 });
        F.bars("#bars", 13.02, { hold: 0.14 });
        F.flash("#flash", 19.38, { peak: 0.62, d: 0.2 });
        F.shake("#stage", 19.38, 22, 0.32, 17);
        F.speed("#speed", 19.38, { d: 0.5, peak: 0.8 });
        F.bars("#bars", 19.30, { hold: 0.14 });
        F.burst("#burst", 19.42, { dist: 420, d: 0.9 });
        tl.set("#g-riv", { opacity: 1, scale: 1 }, 0);
        F.slam("#g-rl", 1.98, { from: 2.2, d: 0.26 });
        F.shake("#stage", 1.98, 8, 0.16, 52);
        F.slam("#g-val", 2.86, { from: 2.2, d: 0.26 });
        F.shake("#stage", 2.86, 8, 0.16, 53);
        F.slam("#g-lol", 3.58, { from: 2.2, d: 0.26 });
        F.shake("#stage", 3.58, 8, 0.16, 54);
        F.slam("#g-cs2", 4.56, { from: 1.8, d: 0.22 });
        F.slam("#g-dota", 4.66, { from: 1.8, d: 0.22 });
        F.slam("#g-apex", 4.76, { from: 1.8, d: 0.22 });
        F.slam("#g-ow2", 4.86, { from: 1.8, d: 0.22 });
        F.slam("#g-tft", 4.96, { from: 1.8, d: 0.22 });"""

CLOSE_SCORE = """        tl.to(".scr", { opacity: 0, duration: 0.08, immediateRender: false }, 24.62);
        tl.fromTo("#endLogo", { opacity: 0, scale: 0.86 },
          { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)", immediateRender: false }, 24.70);
        F.rise("#endSub", 24.86, 0.3);
        F.shake("#stage", 24.70, 12, 0.22, 41);
        tl.fromTo("#cta", { opacity: 0, y: 40, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2.4)", immediateRender: false }, 25.90);
        F.shine("#ctaShine", 26.20, { from: -160, to: 980, d: 0.7 });
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.25,
          immediateRender: false }, 26.10);
        tl.to("#caps", { opacity: 0, duration: 0.12, immediateRender: false }, 26.08);"""
