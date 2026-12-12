#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Batch 8: the Short. One shot a second, word-by-word captions, game screens.

    python3 _batch8/make8.py hardstuck
    python3 _batch3/build_pages.py hardstuck

⚠ WHY THIS BATCH EXISTS. Batches 5, 6 and 7 all read as a slideshow and were
rejected one after another. The cause was never the effects: it was the CADENCE.
Those films hold ONE picture per spoken sentence — 9 shots in 33 seconds, 3.7
seconds a shot — and no amount of shake, hit marker or damage number rescues a
shot that is already four times too long. The short-form spec is a cut every
0.5-1s, so a 15-second take is about fifteen shots. This batch is built to that
number first and decorated second.

⚠ THE SHOTS ARE THE GAME'S OWN SCREENS. Defeat, LP lost, the queue, victory,
rank up: a player reads any of them in a quarter of a second, which is all a
Short gets. Cards, panels and chips — the vocabulary of every batch before this
— are a product UI, and a product UI has to be studied rather than recognised.

⚠ AND EVERY SCREEN IS DRAWN. The reference the owner supplied (a competitor's
Short) runs real Valorant gameplay under its captions. That is a publisher's
copyrighted audiovisual work in a paid ad for a service that breaks that
publisher's terms, and Meta rejects publisher IP without a rights grant — which
risks the ad ACCOUNT, not just the asset. Nothing here is anybody's footage.

⚠ THE CAPTIONS ARE THE FILM. Two or three words at a time, huge, in the safe
band, the stressed word in a filled box — the device that makes a Short read as
a Short with the sound off, which is how most of this audience watches. They are
built from the RECORDED take's word times, never from a guess: `SHOTS` below
names the first word of each group and make8.py reads the rest off timing.js.
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
PARTS = os.path.join(FILMS_DIR, "_batch3", "parts")

# ── the shot list ────────────────────────────────────────────────────────────
# (first word of the caption group, how many words, the screen it plays over)
# ⚠ The word index is resolved against the take, so a re-record moves the whole
# film with the voice and nothing here is a hardcoded second.
# ⚠ THE HOOK IS IDENTICAL IN EVERY FILM OF THIS BATCH, word for word and shot
# for shot. They run against each other, so the identification beat must not
# be a second variable in the test.
# Films 84-86 name the games in a different order, so their marks land in that
# order. Everything else about the hook is shared.
HOOK_VLM = [
    ("valorant", 1, "logos"),
    ("league",   1, "logos"),
    ("marvel",   1, "logos"),
    ("listed",   2, "logos"),
]

# The ten of 89-98 say "ranked game below", not "competitive game below".
HOOK_RANKED = [
    ("league",   1, "logos"),
    ("valorant", 1, "logos"),
    ("marvel",   2, "logos"),
    ("ranked",   2, "logos"),
]

HOOK_SHOTS = [
    ("league",      1, "logos"),
    ("valorant",    1, "logos"),
    ("marvel",      2, "logos"),
    ("competitive", 2, "logos"),
]

# ⚠ 99-101 NAME FOUR GAMES, AND THE ORDER IS THE SALES RECORD. Marvel Rivals and
# Rocket League are the two that have actually converted, so they are spoken
# first — on Meta the audience is broad by construction and the buyer who is
# already there has to hear HIS game in the first second, not the fourth. It is
# also the longest hook in the batch at five beats (~6s), which is deliberate:
# the owner's instruction was to hold the games on screen for several seconds,
# and the hook IS the logo wall.
HOOK_WIDE = [
    ("marvel",   2, "logos"),   # MARVEL RIVALS
    ("rocket",   2, "logos"),   # ROCKET LEAGUE
    ("valorant", 1, "logos"),   # VALORANT
    ("league",   3, "logos"),   # LEAGUE OF LEGENDS  (scanned AFTER "Rocket League")
    ("ranked",   3, "logos"),   # RANKED GAME BELOW
]

SHOTS = {
    "hardstuck": HOOK_SHOTS + [
        ("four",    2, "defeat1"),
        ("a",       2, "queue"),
        ("same",    2, "defeat2"),
        ("in",      3, "stuck"),
        ("or",      3, "turn"),
        ("player",  3, "win1"),
        ("your",    2, "win2"),
        ("your",    2, "win3"),
        ("your",    2, "fill"),
        ("you",     3, "fill2"),
        ("ranked",  2, "rankup"),
        ("esports", 2, "brand"),
        ("link",    2, "cta"),
    ],
    "strangers": HOOK_SHOTS + [
        ("four",    2, "lobby"),
        ("decide",  3, "lobby"),
        ("every",   2, "lobby"),
        ("goes",    2, "afk"),
        ("hour",    3, "defeat1"),
        ("put",     3, "turn"),
        ("in",      4, "seat"),
        ("your",    2, "win1"),
        ("your",    2, "win2"),
        ("your",    3, "win3"),
        ("esports", 2, "brand"),
        ("link",    2, "cta"),
    ],
    # ── 89-98: ten lead objects, four AIDA, three PAS, three BAB ──────────
    "lock-screen": HOOK_RANKED + [
        ("minus",   2, "lock"),    ("minus",   2, "lock"),
        ("demoted", 1, "defeat1"), ("four",    2, "games"),
        ("this",    2, "games"),   ("a",       3, "turn"),
        ("takes",   3, "win1"),    ("the",     3, "rankup"),
        ("worth",   3, "rankup"),  ("esports", 2, "brand"), ("link", 2, "cta"),
    ],
    "the-ladder": HOOK_RANKED + [
        ("this",    3, "ladder"),  ("ladder",  1, "ladder"),
        ("you",     3, "ladder"),  ("since",   2, "stuck"),
        ("players", 2, "ladder"),  ("not",     2, "ladder"),
        ("just",    2, "ladder"),  ("a",       3, "turn"),
        ("moves",   3, "win1"),    ("you",     3, "path"),
        ("plays",   3, "rankup"),  ("esports", 2, "brand"), ("link", 2, "cta"),
    ],
    "the-client": HOOK_RANKED + [
        ("this",    3, "client"),  ("every",   2, "client"),
        ("number",  2, "stuck"),   ("not",     2, "stuck"),
        ("in",      2, "stuck"),   ("somebody", 2, "turn"),
        ("plays",   3, "turn"),    ("change",  3, "win1"),
        ("open",    3, "rankup"),  ("picked",  1, "rankup"),
        ("esports", 2, "brand"),   ("link",    2, "cta"),
    ],
    "six-weeks": HOOK_RANKED + [
        ("there",   3, "weeks"),   ("weeks",   2, "weeks"),
        ("at",      3, "queue"),   ("that",    2, "defeat1"),
        ("at",      3, "turn"),    ("it",      2, "turn"),
        ("he",      2, "win1"),    ("watch",   3, "fill"),
        ("end",     3, "rankup"),  ("rank",    2, "rankup"),
        ("esports", 2, "brand"),   ("link",    2, "cta"),
    ],
    "the-dodge": HOOK_RANKED + [
        ("someone", 2, "select"),  ("queue",   2, "queue"),
        ("someone", 2, "afk"),     ("queue",   2, "queue"),
        ("two",     2, "defeat1"), ("nothing", 3, "defeat1"),
        ("a",       3, "turn"),    ("sits",    3, "win1"),
        ("esports", 2, "brand"),   ("link",    2, "cta"),
    ],
    "promo-series": HOOK_RANKED + [
        ("you",     3, "promo"),   ("promotion", 2, "promo"),
        ("and",     3, "defeat1"), ("one",     2, "defeat1"),
        ("three",   2, "promo"),   ("same",    2, "stuck"),
        ("a",       3, "turn"),    ("does",    3, "turn"),
        ("that",    3, "win1"),    ("get",     3, "rankup"),
        ("esports", 2, "brand"),   ("link",    2, "cta"),
    ],
    "the-streak": HOOK_RANKED + [
        ("one",     2, "streak"),  ("two",     1, "streak"),
        ("five",    1, "streak"),  ("the",     3, "defeat1"),
        ("the",     3, "defeat2"), ("you",     3, "stuck"),
        ("it",      2, "stuck"),   ("a",       3, "turn"),
        ("he",      3, "win1"),    ("esports", 2, "brand"), ("link", 2, "cta"),
    ],
    "after-midnight": HOOK_RANKED + [
        ("it",      3, "night"),   ("morning", 3, "night"),
        ("still",   2, "queue"),   ("now",     2, "rankup"),
        ("waking",  3, "rankup"),  ("you",     3, "fill"),
        ("single",  2, "fill2"),   ("a",       3, "turn"),
        ("while",   3, "win1"),    ("esports", 2, "brand"), ("link", 2, "cta"),
    ],
    "friends-list": HOOK_RANKED + [
        ("every",   3, "friends"), ("outranks", 2, "friends"),
        ("they",    3, "friends"), ("now",     2, "stuck"),
        ("picture", 3, "rankup"),  ("top",     3, "rankup"),
        ("a",       3, "turn"),    ("somebody", 2, "win1"),
        ("get",     3, "win2"),    ("esports", 2, "brand"), ("link", 2, "cta"),
    ],
    "before-after": HOOK_RANKED + [
        ("this",    3, "stuck"),   ("this",    3, "beforeafter"),
        ("rank",    3, "beforeafter"), ("distance", 3, "beforeafter"),
        ("a",       3, "win1"),    ("not",     2, "defeat1"),
        ("one",     3, "path"),    ("a",       3, "turn"),
        ("plays",   3, "rankup"),  ("esports", 2, "brand"), ("link", 2, "cta"),
    ],
    # ── the 30-40s cuts. Same language, same hook, three structures. The
    # scripts are the ones already fixed in scripts.py (84-86); only the
    # production changes.
    "frame-aida": HOOK_VLM + [
        ("four",      3, "games"),   ("same",      2, "defeat1"),
        ("started",   2, "stuck"),   ("that",      2, "queue"),
        ("somebody",  2, "turn"),    ("for",       3, "turn"),
        ("master",    2, "win1"),    ("your",      2, "win2"),
        ("rank",      3, "path"),    ("you",       3, "fill"),
        ("single",    2, "fill2"),   ("price",     1, "quote"),
        ("delivery",  2, "quote"),   ("before",    3, "quote"),
        ("open",      3, "rankup"),  ("picked",    1, "rankup"),
        ("esports",   2, "brand"),   ("click",     3, "cta"),
        ("desired",   3, "cta"),
    ],
    "frame-pas": HOOK_VLM + [
        ("you",       3, "stuck"),   ("division",  2, "stuck"),
        ("last",      2, "defeat1"), ("four",      3, "queue"),
        ("the",       3, "defeat2"), ("straight",  3, "fill"),
        ("another",   2, "season"),  ("ends",      3, "season"),
        ("one",       2, "season"),  ("or",        3, "turn"),
        ("takes",     2, "win1"),    ("closes",    3, "win2"),
        ("in",        2, "win3"),    ("you",       3, "fill"),
        ("keeps",     2, "fill2"),
        ("stop",      3, "rankup"),  ("in",        2, "rankup"),
        ("esports",   2, "brand"),   ("click",     3, "cta"),
        ("desired",   3, "cta"),
    ],
    "frame-bab": HOOK_VLM + [
        ("tonight",   3, "defeat1"), ("two",       2, "defeat1"),
        ("same",      3, "stuck"),   ("every",     3, "stuck"),
        ("looked",    3, "stuck"),
        # ⚠ The after, at line 3 — the inversion that IS this framework.
        ("now",       3, "rankup"),  ("opens",     3, "rankup"),
        ("rank",      3, "rankup"),  ("you",       3, "fill"),
        ("moved",     2, "fill2"),
        ("the",       3, "path"),    ("pick",      2, "path"),
        ("read",      3, "quote"),   ("master",    3, "turn"),
        ("a",         3, "win1"),    ("instead",   3, "rankup"),
        ("esports",   2, "brand"),   ("click",     3, "cta"),
        ("desired",   3, "cta"),
    ],
    # ── 99-101: the angle that sold, across the games that sold ──────────────
    # ⚠ Script 2 of the batch ("four randoms") is the one that made sales, so
    # all three of these are that angle — the rank is decided by other people —
    # one per framework. What changed is the SCOPE: nothing here says "four",
    # because four teammates is true of a 5v5 and false of Rocket League's 3v3
    # and Marvel Rivals' 6v6, and those two are the games converting. The
    # screens are the neutral ones below for the same reason: no "LP", and every
    # rank named is a real rung on all four ladders.
    "coin-flip": HOOK_WIDE + [
        ("then",    3, "coin"),    ("is",      4, "coin"),
        ("you",     3, "nwin1"),   ("someone", 3, "coin2"),  ("the",   2, "coin2"),
        ("heads",   3, "nwin2"),   ("tails",   3, "nafk"),   ("them",  3, "nafk"),
        ("there",   3, "nturn"),   ("who",     4, "nturn"),  ("it",    4, "coin"),
        ("they",    2, "nwin3"),   ("until",   5, "nrank"),
        ("marvel",  2, "logos"),   ("rocket",  2, "logos"),  ("every", 3, "logos"),
        ("you",     4, "npath"),
        ("they",    4, "nrank"),   ("it",      1, "nrank"),
        ("esports", 2, "brand"),   ("link",    2, "cta"),
    ],
    "someone-elses-game": HOOK_WIDE + [
        ("you",     4, "nlobby"),  ("your",    2, "nlobby"), ("you",   3, "nafk"),
        ("one",     5, "nafk"),
        ("and",     4, "ndef1"),   ("gone",    1, "ndef2"),
        ("now",     3, "nhours"),  ("whole",   4, "nhours"),
        ("three",   3, "nhours"),  ("and",     3, "nstuck"), ("has",   3, "nstuck"),
        ("a",       3, "nturn"),   ("does",    3, "nturn"),  ("your",  3, "nwin1"),
        ("he",      3, "nwin2"),   ("until",   4, "nrank"),
        ("rocket",  2, "logos"),   ("marvel",  2, "logos"),  ("any",   3, "logos"),
        ("esports", 2, "brand"),   ("link",    2, "cta"),
    ],
    "that-seat": HOOK_WIDE + [
        ("right",   2, "nlobby"),  ("that",    2, "nlobby"),
        ("is",      3, "queue"),   ("gives",   2, "nlobby"),
        ("a",       2, "nafk"),    ("half",    3, "nafk"),
        ("and",     3, "ndef1"),   ("your",    2, "ndef2"),
        # ⚠ The after, at line 4 — the inversion that IS this framework. Three
        # beats on one screen is above the batch's cadence on purpose: it is the
        # picture the whole film exists to land.
        ("now",     5, "nseat"),   ("in",      3, "nseat"),
        ("same",    2, "nwin1"),   ("the",     3, "nwin2"),  ("being", 3, "nwin3"),
        ("a",       3, "npath"),   ("and",     4, "nrank"),  ("the",   4, "nrank"),
        ("marvel",  2, "logos"),   ("rocket",  2, "logos"),  ("every", 3, "logos"),
        ("esports", 2, "brand"),   ("link",    2, "cta"),
    ],
}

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


def emb(cls):
    return ('<span class="emb %s"><svg viewBox="0 0 100 110" aria-hidden="true">'
            '<path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="currentColor" opacity=".16"/>'
            '<path d="M50 4 L94 27 V67 L50 106 L6 67 V27 Z" fill="none" stroke="currentColor" '
            'stroke-width="5" stroke-linejoin="round"/>'
            '<path d="M29 56 L50 36 L71 56 M29 76 L50 56 L71 76" fill="none" stroke="currentColor" '
            'stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
            '</svg></span>' % cls)


LOGOS = [('lol', 'league-of-legends'), ('val', 'valorant'), ('riv', 'marvel-rivals'), ('cs2', 'counter-strike-2'), ('dota', 'dota-2'), ('apex', 'apex-legends'), ('ow2', 'overwatch-2'), ('rl', 'rocket-league'), ('tft', 'teamfight-tactics')]

SCREENS = """        <div class="scr scr-dark" id="s-logos"><div class="wash"></div><div class="mid">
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
          <div class="qlab" style="margin-top:22px">49%% win rate</div>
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
            <div class="winbody">%(embG4)s<div class="rname">Gold IV</div></div>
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
          %(embG)s<div class="rname g">Gold IV</div>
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
          %(embG2)s<div class="rname g">Gold IV</div>
          <div class="lpbar"><i id="lp1"></i></div>
          <div class="stamp">Same rank</div>
        </div></div>

        <div class="scr scr-ember" id="s-turn"><div class="wash"></div><div class="mid">
          %(embM)s<div class="rname m">Master</div>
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
          %(embG3)s<div class="rname g">Gold IV</div>
          <div class="lpbar"><i id="lp2"></i></div>
        </div></div>
        <div class="scr scr-dark" id="s-fill2"><div class="wash"></div><div class="mid">
          <div class="big">100 LP</div>
          <div class="lpbar"><i id="lp3"></i></div>
        </div></div>

        <div class="scr scr-ember" id="s-rankup"><div class="wash"></div><div class="mid">
          %(embP)s<div class="rname p">Platinum IV</div>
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
          %(embM)s<div class="rname m">Verified</div>
        </div></div>

        <div class="scr scr-dark" id="s-nstuck"><div class="wash"></div><div class="mid">
          %(embG3)s<div class="rname g">Gold III</div>
          <div class="lpbar"><i id="lp5"></i></div>
          <div class="stamp">Same rank</div>
        </div></div>

        <div class="scr scr-ember" id="s-nrank"><div class="wash"></div><div class="mid">
          %(embP)s<div class="rname p">Platinum III</div>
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

        <div class="fx-burst" id="burst" data-fx-burst="30" data-layout-ignore></div>"""


def body(groups):
    caps = "\n".join(
        '          <div class="cap" id="c%d">%s</div>' % (i, g["html"])
        for i, g in enumerate(groups))
    return (SCREENS % dict(embG=emb("g"), embG2=emb("g"), embG3=emb("g"), embG4=emb("g"),
                           embM=emb("m"), embP=emb("p"))
            + '\n\n        <div id="caps" class="abs">\n' + caps + "\n        </div>")


def score(groups, total):
    """One shot per caption group, each cut hard on the word that starts it."""
    # ⚠ Six of these films open cold on their own object rather than on the
    # logo wall, so frame 0 is the FIRST group's screen, whatever it is.
    opener = groups[0]["screen"]
    out = ["""        /* ⚠ FRAME 0 IS THE THUMBNAIL. Social players show it before anything
           plays, so the first screen and the first caption are already up at 0 —
           they settle, they do not arrive. */
        tl.set("#s-__OPEN__", { opacity: 1 }, 0);
        tl.fromTo("#s-__OPEN__ .mid", { scale: 1.06 }, { scale: 1, duration: 0.9,
          ease: "power2.out", immediateRender: true }, 0);
        tl.fromTo("#c0", { opacity: 1, scale: 1.04 }, { opacity: 1, scale: 1,
          duration: 0.6, ease: "power2.out", immediateRender: true }, 0);
""".replace("__OPEN__", opener), """

        /* ⚠ ONE SHOT A SECOND. Every line below is a CUT, not a transition:
           the outgoing screen is gone in two frames and the next is already at
           full opacity. A cross-fade at this cadence reads as mush. */"""]
    scr = {}
    for i, g in enumerate(groups):
        t, nxt = g["t"], (groups[i + 1]["t"] if i + 1 < len(groups) else total - 0.4)
        s, prev = g["screen"], (groups[i - 1]["screen"] if i else None)
        if i == 0:
            out.append('        tl.set("#c0", { opacity: 1 }, 0);')
        if i and s != prev and s not in ("brand", "cta"):
            out.append('        tl.set("#s-%s", { opacity: 1 }, %.2f);' % (s, max(0, t - 0.06)))
            if prev and prev not in ("brand", "cta"):
                out.append('        tl.set("#s-%s", { opacity: 0 }, %.2f);' % (prev, max(0, t - 0.05)))
            out.append('        tl.fromTo("#s-%s .mid", { scale: 1.14, y: 14 },\n'
                       '          { scale: 1, y: 0, duration: %.2f, ease: "power3.out",\n'
                       '            immediateRender: false }, %.2f);' % (s, min(0.9, nxt - t), t - 0.04))
            scr[s] = t
        # the caption
        if i:
            out.append('        tl.fromTo("#c%d", { opacity: 0, y: 34, scale: 1.2 },\n'
                       '          { opacity: 1, y: 0, scale: 1, duration: 0.16, ease: "power4.out",\n'
                       '            immediateRender: false }, %.2f);' % (i, t - 0.04))
        out.append('        tl.to("#c%d", { opacity: 0, duration: 0.06, immediateRender: false }, %.2f);'
                   % (i, nxt - 0.08))
    # ⚠ Each beat is GUARDED: no film in this batch uses every screen, and an
    # unguarded scr["stuck"] takes the generator down on the next script.
    def at(k, dt=0.0):
        return scr[k] + dt
    if "stuck" in scr:
        out += ['        F.fill("#lp1", %.2f, 0.84, { d: 0.3 });' % at("stuck", 0.05),
                '        F.fill("#lp1", %.2f, 0.16, { from: 0.84, d: 0.14, ease: "power3.in" });'
                % at("stuck", 0.42)]
    if "fill" in scr:
        out.append('        F.fill("#lp2", %.2f, 0.72, { d: 0.5 });' % at("fill", 0.05))
    if "fill2" in scr:
        out.append('        F.fill("#lp3", %.2f, 1, { d: 0.45 });' % at("fill2", 0.05))
    if "nstuck" in scr:
        out += ['        F.fill("#lp5", %.2f, 0.84, { d: 0.3 });' % at("nstuck", 0.05),
                '        F.fill("#lp5", %.2f, 0.16, { from: 0.84, d: 0.14, ease: "power3.in" });'
                % at("nstuck", 0.42)]
    # ⚠ The coin SPINS and lands; it is never cut to mid-spin. The disc is a
    # circle, so a rotationY squash reads as a flip with no perspective to set.
    if "coin" in scr:
        out.append('        tl.fromTo("#coinA", { rotationY: 0 },\n'
                   '          { rotationY: 1440, duration: 1.1, ease: "power1.out",\n'
                   '            immediateRender: false }, %.2f);' % at("coin"))
    if "coin2" in scr:
        out.append('        F.slam("#coinB", %.2f, { from: 2.4, d: 0.28 });' % at("coin2"))
    for k, seed, amp in (("defeat1", 3, 16), ("defeat2", 9, 16), ("afk", 13, 18),
                         ("win1", 21, 10), ("win2", 23, 10), ("win3", 27, 10),
                         ("ndef1", 5, 16), ("ndef2", 11, 16), ("nafk", 15, 18),
                         ("coin2", 19, 18),
                         ("nwin1", 31, 10), ("nwin2", 33, 10), ("nwin3", 37, 10)):
        if k in scr:
            out.append('        F.shake("#stage", %.2f, %d, 0.26, %d);' % (at(k), amp, seed))
    for k in ("turn", "seat", "rankup", "nturn", "nseat", "nrank"):
        if k in scr:
            out += ['        F.flash("#flash", %.2f, { peak: %s, d: 0.2 });'
                    % (at(k), "0.62" if k in ("rankup", "nrank") else "0.4"),
                    '        F.shake("#stage", %.2f, %d, 0.32, 17);'
                    % (at(k), 22 if k in ("rankup", "nrank") else 20),
                    '        F.speed("#speed", %.2f, { d: 0.5, peak: 0.8 });' % at(k),
                    '        F.bars("#bars", %.2f, { hold: 0.14 });' % at(k, -0.08)]
    for k in ("rankup", "nrank"):
        if k in scr:
            out.append('        F.burst("#burst", %.2f, { dist: 420, d: 0.9 });' % at(k, 0.04))
    # ⚠ WHICH MARK POPS ON WHICH BEAT IS READ OFF THE CAPTION, never off LOGOS'
    # order. The hooks name the games in different orders — 84-86 lead on
    # Valorant, 89-98 on League, 99-101 on Marvel Rivals — and a fixed
    # LOGOS[:3] popped league-then-valorant over a voice saying the opposite.
    # ROCKET is tested before LEAGUE, or "Rocket League" claims League's mark.
    NAMED = (("MARVEL", "riv"), ("ROCKET", "rl"), ("VALORANT", "val"),
             ("LEAGUE", "lol"), ("COUNTER", "cs2"), ("DOTA", "dota"),
             ("APEX", "apex"), ("OVERWATCH", "ow2"), ("TEAMFIGHT", "tft"))
    # ⚠ Only the LEADING run of logo beats is the hook. 99-101 return to the
    # wall late to name the games again, and counting those would park the
    # remaining marks' entrance 25 seconds into the film.
    hook = []
    for g in groups:
        if g["screen"] != "logos":
            break
        hook.append(g)
    if len(hook) < 4:
        return "\n".join(out)
    lit = []
    for g in hook:
        plain = g["html"].replace("<i>", "").replace("</i>", "")
        gid = next((i for w, i in NAMED if w in plain and i not in lit), None)
        if gid is None:
            continue
        lit.append(gid)
        if len(lit) == 1:
            # ⚠ FRAME 0 IS THE THUMBNAIL, and #c0 is already forced visible at 0
            # for that reason — it NAMES a game, so that game's mark belongs on
            # screen beside it rather than popping most of a second later over
            # an empty wall. It is a set, not a slam moved to 0: .lg rests at
            # opacity 0 and F.slam fades IN from 0, so a slam at t=0 renders an
            # empty first frame just the same.
            out.append('        tl.set("#g-%s", { opacity: 1, scale: 1 }, 0);' % gid)
            continue
        out.append('        F.slam("#g-%s", %.2f, { from: 2.2, d: 0.26 });' % (gid, g["t"]))
        out.append('        F.shake("#stage", %.2f, 8, 0.16, %d);' % (g["t"], 50 + len(lit)))
    last = hook[-1]["t"]
    for k, gid in enumerate([g for g, _f in LOGOS if g not in lit]):
        out.append('        F.slam("#g-%s", %.2f, { from: 1.8, d: 0.22 });'
                   % (gid, last - 0.62 + k * 0.1))
    return "\n".join(out)


def close_score(groups, total):
    b = next(g["t"] for g in groups if g["screen"] == "brand")
    c = next(g["t"] for g in groups if g["screen"] == "cta")
    return """        tl.to(".scr", { opacity: 0, duration: 0.08, immediateRender: false }, %.2f);
        tl.fromTo("#endLogo", { opacity: 0, scale: 0.86 },
          { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)", immediateRender: false }, %.2f);
        F.rise("#endSub", %.2f, 0.3);
        F.shake("#stage", %.2f, 12, 0.22, 41);
        tl.fromTo("#cta", { opacity: 0, y: 40, scale: 0.9 },
          { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2.4)", immediateRender: false }, %.2f);
        F.shine("#ctaShine", %.2f, { from: -160, to: 980, d: 0.7 });
        tl.fromTo("#endNote", { opacity: 0 }, { opacity: 1, duration: 0.25,
          immediateRender: false }, %.2f);
        tl.to("#caps", { opacity: 0, duration: 0.12, immediateRender: false }, %.2f);""" \
        % (b - 0.08, b, b + 0.16, b, c, c + 0.3, c + 0.2, c + 0.18)


STOPWORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "for",
             "from", "has", "have", "in", "is", "it", "of", "on", "or", "the", "this",
             "to", "up", "was", "were", "who", "with", "you", "your", "my", "me",
             "that", "then", "there", "they", "them", "its", "but", "so", "if"}


def groups_for(name):
    """Resolve SHOTS against the recorded take."""
    t = io.open(os.path.join(FILMS_DIR, name, "assets", "timing.js"), encoding="utf-8").read()
    vo = json.loads(t[t.index("{"):t.rindex(";")])
    words = vo["words"]
    norm = lambda w: "".join(ch for ch in w.lower() if ch.isalnum() or ch == "'")  # noqa: E731
    out, i = [], 0
    for first, n, screen in SHOTS[name]:
        while i < len(words) and norm(words[i]["w"]) != first:
            i += 1
        if i >= len(words):
            sys.exit('%s: the take never says "%s" — SHOTS is out of step with the script.'
                     % (name, first))
        chunk = words[i:i + n]
        # ⚠ THE BOX GOES ON THE WORD THAT CARRIES THE LINE, not simply the last
        # one. Taking the last word boxed "EVERY WEEK *OF*" and "THE BRIDGE
        # *IS*" — the highlight is the one thing a muted viewer reads, so
        # spending it on a preposition wastes the beat. A trailing stopword
        # hands the box to the longest real word in the group.
        words_up = [w["w"].rstrip(".,?!:").upper() for w in chunk]
        hit = len(words_up) - 1
        if words_up[hit].lower() in STOPWORDS and len(words_up) > 1:
            hit = max(range(len(words_up)),
                      key=lambda k: (words_up[k].lower() not in STOPWORDS, len(words_up[k])))
        html = " ".join(('<i>%s</i>' % w) if k == hit else w
                        for k, w in enumerate(words_up))
        out.append(dict(t=chunk[0]["s"], html=html, screen=screen))
        i += n
    return out, vo["total"]


def write(name):
    q = '"' * 3
    groups, total = groups_for(name)
    place = ("THE SCENE: the screens a ranked player already knows — defeat, LP lost, the queue, "
             "victory, rank up — cut one a second under word-by-word captions. Nothing is a card "
             "and nothing is anybody's footage.")
    out = [
        "# -*- coding: utf-8 -*-",
        '%s87 · "Hardstuck" — the Short, written by _batch8/make8.py.' % q,
        "", place, "",
        "⚠ Do not hand-edit: re-run _batch8/make8.py. The caption groups and every",
        "cut time are read off the recorded take, so a re-record moves the film.%s" % q,
        "",
        "PLACE = %s%s%s" % (q, place, q),
        'SUB = "PICK YOUR RANK"',
        'NOTE = "esportsboost.com"',
        'FONTS = ["700 92px Inter", "700 190px Inter"]',
        "",
        "STYLE = %s%s%s" % (q, STYLE, q),
        "",
        'OVERLAYS = %s      <div class="fx-speed" id="speed" data-fx-speed="30" data-layout-ignore></div>\n'
        '      <div id="flash" class="fx-flash"></div>\n'
        '      <div id="bars" class="fx-bars"><i data-layout-allow-overflow></i>'
        '<i data-layout-allow-overflow></i></div>%s' % (q, q),
        "",
        'HOOK = ""',
        'HOOK_SCORE = ""',
        "",
        "BODY = %s%s%s" % (q, body(groups), q),
        "",
        "SCORE = %s%s%s" % (q, score(groups, total), q),
        "",
        "CLOSE_SCORE = %s%s%s" % (q, close_score(groups, total), q),
        "",
    ]
    # ⚠ The marks are copied out of the site's own assets-in/_logos, not vendored
    # here: one copy on disk, and a logo replaced there reaches the films too.
    import shutil
    src = os.path.join(os.path.dirname(os.path.dirname(FILMS_DIR)), "assets-in", "_logos")
    dst = os.path.join(FILMS_DIR, name, "assets", "logos")
    os.makedirs(dst, exist_ok=True)
    for _k, f in LOGOS:
        shutil.copy(os.path.join(src, f + ".svg"), os.path.join(dst, f + ".svg"))

    p = os.path.join(PARTS, name.replace("-", "_") + ".py")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("wrote %s  ·  %d shots over %.1fs (%.2fs a shot)"
          % (p, len(groups), total, total / len(groups)))
    return p


if __name__ == "__main__":
    for nm in (sys.argv[1:] or ["hardstuck"]):
        write(nm)
