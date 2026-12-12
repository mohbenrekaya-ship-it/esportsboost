# -*- coding: utf-8 -*-
"""The films: what is said, in what world it is shown, and which prices it quotes.

⚠ EACH FILM IS A DIFFERENT VISUAL FORMAT — a PLACE (a lock screen, a scoreboard,
the product's own screen, a calendar, a deck of cards, a placement tracker, a
party lobby, a win counter) — and the film MOVES between places. The first batch
was five variations of "big type centred on black" and was rejected on that.

⚠ THERE ARE FIVE BATCHES, THEY ARE IN DIFFERENT MEDIA, AND ONLY THE OPENING LINE
IS SHARED. That one line is the business's standing instruction across every
rebrief: keep the targeting question, change everything else.

  1-8    League        motion graphics        "Do you play League of Legends?"
  9-13   catalogue     motion graphics        the catalogue opening, below
  14-33  HUD           motion graphics        catalogue
  34-53  footage       licensed stock only    catalogue
  54-83  hybrid        footage + 3D           catalogue   (_batch5)

Films 1–8 open on League alone; everything from 9 on opens "Do you play League of
Legends, Valorant, or any other ranked game?", which the business reversed to on
2026-11-08 because they sell the shop rather than one ladder. Do not "harmonise"
the two — the opening is what tells them apart, and a League-only film is still
the right ad to run against a League keyword.

⚠ THE CATALOGUE BATCH IS ONE ARGUMENT IN FIVE REGISTERS, and the spine is the
business's own: the hook, then STUCK IN YOUR RANK, then TEAMMATES WHO WASTE YOUR
TIME AND ENERGY, then eSports Boost with TWO WAYS OUT — we duo queue beside you,
or we take the account to the rank you want while you sleep or watch a series —
and then THE SCREEN SHARE, which closes every one of the five. Every film states
that arc; what changes is the place it is staged in and which of the two ways
leads.

⚠ EVERY ONE OF THE FIVE ENDS ON THE SAME SPOKEN CTA — "Click the link below and
get your desired rank today." — the business's call (2026-11-08) on the grounds
that it out-clicks a brand sign-off. It is the LAST line, after the brand line,
so the film still says who it is before it says what to do; and the end card is
built to it rather than to the logo (the button lands on `Ls[8]`, not on the
close), because a CTA that is already on screen when the voice reaches it is not
a call to action, it is furniture.

⚠ NOT ONE OF THESE FIVE QUOTES A PRICE (the business's call, 2026-11-08), where
every film in the League batch does. So `prices` is empty on all five and the
guard that matters is `check_prices()`'s SECOND half: a take that says any
"<word> dollars" the script did not declare fails the build, because nothing
would be checking that figure against the engine.

⚠ THE CLOSE SELLS SOMETHING THAT IS NOT BUILT. `streams.py` does not exist:
nothing opens a Discord channel and nothing tells a booster to share a screen.
The `stream` add-on already rides into fulfilment as `metadata[addons]`, so this
is a manual ops promise today, and five ads make it the headline rather than a
row in a picker. See "Watch live" in CLAUDE.md — build the seam or the claim is
somebody opening a channel by hand on every order that mentions it.

⚠ AND IT IS WRITTEN AS A FACT ABOUT US, NEVER A COMPARISON. "Nobody else gives
you this" is a claim about every competitor at once, falsifiable by any one of
them, and it is the claim `D.STREAM_CLAIM_VERIFIED = False` exists to hold back.

⚠ NO TWO FILMS QUOTE THE SAME CLIMB OR THE SAME PRICE. Five films all ending on
"Silver to Gold, twenty-five dollars" is one ad shown five times, and it tells a
Platinum player the shop is not for him. The ladder runs Iron to Master and the
engine prices every rung of it.

⚠ NUMBERS ARE SPELLED OUT FOR THE VOICE and written as digits on screen. The
take is read as written, so "$36" would be read "dollar thirty-six".

`prices` is what the film SAYS, against what the site CHARGES: build_film.py
resolves each one through pricing.py and fails the build when they disagree. The
voice cannot be patched — a re-price means rewriting the line and re-recording.
"""

FILMS = {
    # ── 1. A phone at 2 a.m., notifications stacking up ────────────────────
    'notifications': dict(
        n=1, title='Notifications', mood='electro',
        prices=[],                       # no price spoken: this one sells the feeling
        lines=[
            "Do you play League of Legends?",
            "Then you know this screen.",
            "Minus eighteen LP. Minus twenty-two. Demoted.",
            "Four hundred games a season, and the same rank every time.",
            "This is the only notification worth waiting for.",
            "Gold four reached. Played by a verified booster, in about a day.",
            "Pick your rank at eSports Boost. Money back until a booster takes it.",
        ]),

    # ── 2. A versus scoreboard ─────────────────────────────────────────────
    'scoreboard': dict(
        n=2, title='You vs the grind', mood='electro',
        prices=[('thirty-six dollars', ('division', 'Gold IV', 'Platinum IV'))],
        lines=[
            "Do you play League of Legends?",
            "Here's the match nobody shows you.",
            "You, against the grind.",
            "Three hundred hours. Forty-nine percent win rate. Same division since March.",
            "The grind wins that one. Every season.",
            "So put a Master player on your side of the board.",
            "Gold to Platinum: thirty-six dollars, about a day.",
            "eSports Boost. Pick your rank, we climb it.",
        ]),

    # ── 3. The product's own screen ────────────────────────────────────────
    'order-screen': dict(
        n=3, title='How it actually works', mood='pop',
        prices=[('fifty-seven dollars', ('division', 'Platinum IV', 'Emerald IV'))],
        lines=[
            "Do you play League of Legends?",
            "Stuck, and wondering how this actually works?",
            "You pick where you are, and where you want to be.",
            "The price is there before you pay. Platinum to Emerald, fifty-seven dollars.",
            "A booster takes it, and you watch the whole climb from your phone.",
            "Live rank, every game, as it happens. Pause it whenever you like.",
            "Three taps at eSports Boost.",
        ]),

    # ── 4. One month of a calendar ─────────────────────────────────────────
    'one-month': dict(
        n=4, title='One month', mood='calm',
        prices=[('ninety-one dollars', ('division', 'Emerald IV', 'Diamond IV'))],
        lines=[
            "Do you play League of Legends?",
            "This is your last month.",
            "Twenty-eight nights. Four hundred games.",
            "And you finished exactly where you started.",
            "This is the same climb, done for you.",
            "Emerald to Diamond. One day. Ninety-one dollars.",
            "Your nights back, and the rank you were playing for.",
            "eSports Boost.",
        ]),

    # ── 5. Three cards: the fears, turned over ─────────────────────────────
    'myths': dict(
        n=5, title='True or false', mood='playful',
        prices=[('four dollars', ('division', 'FLOOR', None))],
        lines=[
            "Do you play League of Legends?",
            "Three things people believe about boosting. Two of them are wrong.",
            "One. Someone keeps your account. False.",
            "You can pause it whenever you like, and your name never shows.",
            "Two. It costs a fortune. False.",
            "One division starts at four dollars.",
            "Three. It's against the rules. True, and we won't tell you otherwise.",
            "That's why it's played on a VPN in your region, in your normal hours.",
            "eSports Boost. Money back until a booster takes it.",
        ]),

    # ── 6. Ten placement games ─────────────────────────────────────────────
    'placements': dict(
        n=6, title='Placements', mood='electro',
        prices=[('sixteen dollars', ('placements', 'Gold IV', 5))],
        lines=[
            "Do you play League of Legends?",
            "New season. Your placements decide where you sit for months.",
            "Lose four of them, and you spend until March climbing back.",
            "Win them, and the season opens above where you ended.",
            "Five placement games, played by a Master player.",
            "Sixteen dollars. Usually done in a day.",
            "eSports Boost. Start the season where you meant to.",
        ]),

    # ── 7. The party screen ────────────────────────────────────────────────
    'duo': dict(
        n=7, title='Duo', mood='pop',
        prices=[('fifty-six dollars', ('division', 'Gold IV', 'Platinum IV', 'Duo queue'))],
        lines=[
            "Do you play League of Legends?",
            "Your friends queue two divisions above you.",
            "And you're the one who gets dodged.",
            "Duo queue: the booster plays beside you, not instead of you.",
            "Same account, same games, your hands on the keyboard.",
            "Gold to Platinum, together: fifty-six dollars.",
            "eSports Boost. Climb with them, not behind them.",
        ]),

    # ══ THE CATALOGUE BATCH ═══════════════════════════════════════════════
    # Hook names the shop, not one ladder. Two ways out: duo, or while you sleep.

    # ── 9. A post-game scoreboard of four strangers ────────────────────────
    'teammates': dict(
        n=9, title='Four strangers', mood='electro',
        prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Then you already know the problem isn't you.",
            "Four strangers every match. One of them decides it in the first ten minutes.",
            "Three hundred hours, and the same rank you started the season on.",
            "At eSports Boost you stop queueing with strangers.",
            "A Master player duos with you. Your account, your hands, your games.",
            "And you watch every game of it live, from your phone.",
            "eSports Boost. Stop carrying people who never carry you.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 10. A bedside clock through the night ──────────────────────────────
    'asleep': dict(
        n=10, title='While you sleep', mood='calm',
        prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "And you're still sitting in the rank you were stuck in last season.",
            "Four games a night, three of them lost by somebody who went afk.",
            "At eSports Boost you can sleep through the climb instead.",
            "A verified booster plays your account on a VPN in your own region.",
            "And if you wake up at two in the morning, you can watch them play, live, on your phone.",
            "You wake up at the rank you were playing to reach.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 11. A streaming app, episodes against divisions ────────────────────
    'series': dict(
        n=11, title='Watch something else', mood='pop',
        prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Stuck at the same rank, losing your evenings to teammates you'll never see again.",
            "So here's the trade.",
            "You watch the season of something you actually wanted to watch.",
            "A verified booster climbs your account while you do.",
            "And on the other screen, whenever you want it: their game, live on your phone.",
            "Your evenings back, and the rank you were grinding for.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 12. An hours ledger ────────────────────────────────────────────────
    'hours': dict(
        n=12, title='What it cost you', mood='electro',
        prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Add up what this season actually cost you.",
            "Three hundred hours. Four hundred games. Zero divisions.",
            "Most of them decided by a stranger who stopped playing at minute four.",
            "At eSports Boost there are two ways out of that.",
            "We duo beside you, or we climb it while you sleep.",
            "And either way, you watch it happen live, from your phone.",
            "eSports Boost. Your evenings back, and the rank with them.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 13. Two lanes: duo or solo ─────────────────────────────────────────
    'two-ways': dict(
        n=13, title='Two ways out', mood='pop',
        prices=[],
        lines=[
            # ⚠ FOUR GAMES, IN THE OWNER'S OWN ORDER (2026-12-12), and the two
            # lines under it changed because the games forced them: "four
            # strangers" is a 5v5 shape and is false on Rocket League's 3v3 and
            # Marvel Rivals' 6v6, and "Master" is a rank League and Valorant
            # have and neither of the other two does. No logo is drawn for any
            # of them — the names are set in type, the owner's call.
            "Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?",
            "And you're stuck, because ranked is a team of strangers and a coin flip.",
            "eSports Boost gives you two ways out of it.",
            "Duo queue: a top player on your team every game, your hands on the keyboard.",
            "Or solo: you close the laptop, and the climb happens while you sleep.",
            "And the part that changes it: watch your booster play, live, from your phone.",
            "Same account, money back until a booster takes it.",
            "eSports Boost. Pick your rank, we climb it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 8. A win counter ───────────────────────────────────────────────────
    'five-wins': dict(
        n=8, title='Five wins', mood='electro',
        prices=[('three dollars', ('wins', 'Gold IV', 1))],
        lines=[
            "Do you play League of Legends?",
            "You don't need a new rank. You need to stop losing the same five games.",
            "Eighty LP. Promo series. Lose two, back to square one.",
            "Net wins: a booster plays until you're five wins up, and stops.",
            "Not a rank. Just the wins you keep dropping.",
            "Three dollars a win. Yours by tomorrow.",
            "eSports Boost.",
        ]),
    # ══ BATCH 3 — THE HUD BATCH (14-33) ══════════════════════════════════
    # Twenty films. The hook is the catalogue one, verbatim, and it is the ONLY
    # thing carried over from batch 2 — the business's instruction was that the
    # targeting line stays and everything after it changes.
    #
    # ⚠ WHAT MAKES THESE DIFFERENT IS THE MOTION, NOT THE PLACE. Batch 2 was
    # already a place per film and was still read as polite: a slide and a fade,
    # over and over, in an ad aimed at people who play twitch games four hours a
    # night. Batch 3 is composed out of assets/fx.css + assets/fx.js — screen
    # shake, chromatic split, killfeed slams, hit markers, damage numbers,
    # odometers, crate flares, speed lines. Read the header of fx.js before
    # editing any of these: every helper is seek-safe and deterministic, and
    # both properties are load-bearing rather than stylistic.
    #
    # ⚠ NO REAL GAME FOOTAGE, AND THAT IS A LEGAL LINE RATHER THAN A TOOLING
    # ONE. The brief for this batch said "use real footage from the games or
    # whatever you want". League and Valorant gameplay is Riot's and Valve's
    # copyrighted audiovisual work; in a PAID ad for a service that breaks their
    # terms it is infringement, it asserts a partnership that does not exist,
    # and Meta rejects publisher IP with no rights grant — which risks the ad
    # ACCOUNT, not just the asset. It is also the rule the whole build already
    # follows (no champion art, no tier emblems, a generic Discord mark). So the
    # game feel is DRAWN, in the kit, where it can be pushed harder than footage.
    #
    # ⚠ THE CATALOGUE RULES ALL STILL APPLY, because these are catalogue films:
    # no price is spoken (`prices` empty on all twenty, so check_prices()'s
    # second half is the guard that matters), every one ends on the spoken CTA
    # as its LAST line, and the close sells the screen share — which `streams.py`
    # does not implement. Twenty more ads making that the headline is twenty
    # times the manual ops promise; see "Watch live" in CLAUDE.md.
    #
    # ⚠ AND NO FILM MAY QUOTE THE REVIEW SCORE, THE REVIEW COUNT, THE CLIENT
    # COUNT OR THE ROSTER SIZE — all invented placeholders — or make a
    # comparative claim about the screen share, which is what
    # D.STREAM_CLAIM_VERIFIED = False exists to hold back. Every film below
    # states the share as a fact about us.

    # ── 14. A killfeed ────────────────────────────────────────────────────
    'killfeed': dict(
        n=14, title='The feed nobody posts', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Then this is the feed nobody posts.",
            "You, killed by a jungler who was never there. Twice.",
            "Four hundred of those a season, and you end on the rank you started on.",
            "So change who is in the lobby.",
            "A verified booster takes the climb, or duos beside you. Your call.",
            "And you watch the whole thing live, from your phone.",
            "eSports Boost. Money back until a booster takes it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 15. A loading screen ──────────────────────────────────────────────
    'loading': dict(
        n=15, title='Nine other people', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Then you know this screen better than your own front door.",
            "Nine other people, and one of them is already typing.",
            "Three hundred hours of loading screens. The same division every time.",
            "At eSports Boost the next one loads without you.",
            "A Master player on your account, on a VPN in your region, in your normal hours.",
            "Watch every game of it live from your phone, and pause it whenever you like.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 16. The end-of-season reveal ──────────────────────────────────────
    'reveal': dict(
        n=16, title='What comes out of the box', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Every season ends in a box like this one.",
            "You opened it last year. The same rank came out.",
            "Here is what is in it when somebody else plays the climb.",
            "The rank you were actually going for, in about a day.",
            "Verified booster, your account, your region, your hours.",
            "And you watch it happen, live, from your phone.",
            "eSports Boost. Pick your rank, we climb it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 17. One LP bar ────────────────────────────────────────────────────
    'lp-wall': dict(
        n=17, title='Eighty LP', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Then you know exactly what eighty LP feels like.",
            "Win two, lose two, win one, lose three. All season.",
            "The bar fills, and somebody you have never met empties it again.",
            "At eSports Boost it only goes one way.",
            "A Master player plays until it promotes, and then stops.",
            "Live on your phone the whole time. Pause it whenever you want.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 18. Two runs, as speedrun splits ──────────────────────────────────
    'splits': dict(
        n=18, title='Two runs', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Two runs at exactly the same rank.",
            "Yours: three hundred hours, four hundred games, zero divisions.",
            "Ours: about a day.",
            "Same account. A verified booster, on a VPN in your own region.",
            "Duo beside them, or close the laptop and sleep through it.",
            "Either way, you watch it live from your phone.",
            "eSports Boost. Your evenings back, and the rank with them.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 19. A minimap ─────────────────────────────────────────────────────
    'minimap': dict(
        n=19, title='Look where your team is', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Look at where your team is.",
            "Three of them in one lane. Nobody on the objective. Nobody answering.",
            "You can play that game perfectly and still lose it.",
            "At eSports Boost you stop depending on them.",
            "A Master player duos with you, or climbs it solo while you sleep.",
            "And the climb is live on your phone whenever you open it.",
            "eSports Boost. Stop carrying people who never carry you.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 20. A loadout of what the season bought ───────────────────────────
    'loadout': dict(
        n=20, title='Your build this season', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Here is your build for the season.",
            "Three hundred hours. Four hundred games. Zero divisions.",
            "That is what you bought with your year.",
            "This is the same rank, built a different way.",
            "One verified booster, about a day, and your name never shows.",
            "And you watch every game of it live, from your phone.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 21. A rank badge that refuses to move ─────────────────────────────
    'stuck': dict(
        n=21, title='The number that will not move', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "And this number has not moved since March.",
            "Not because you are bad. Because four strangers decide it every game.",
            "Three hundred hours against a coin flip.",
            "At eSports Boost the number moves.",
            "A Master player on your account, on a VPN in your region, in your normal hours.",
            "And you watch it move, live, from your phone.",
            "eSports Boost. Money back until a booster takes it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 22. A tilt meter ──────────────────────────────────────────────────
    'tilt': dict(
        n=22, title='Tilt', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Then you know this feeling.",
            "Minute four. Somebody flames the jungler and stops playing.",
            "You are not tilted because you lost. You are tilted because you never had a say.",
            "At eSports Boost you get the rank without the evenings.",
            "A verified booster climbs it, or duos beside you. Your account either way.",
            "And you watch it live from your phone instead of living it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 23. The dodge loop ────────────────────────────────────────────────
    'queue': dict(
        n=23, title='Searching, found, dodged', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Searching. Found. Dodged.",
            "Searching. Found. Dodged. Six minutes, and no game.",
            "And when one finally starts, it is over by minute four.",
            "At eSports Boost somebody else sits in that queue.",
            "A Master player on your account, in your region, in your normal hours.",
            "You get a notification when it is done, and you can watch every game live.",
            "eSports Boost. Pick your rank, we climb it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 24. A replay scrubber ─────────────────────────────────────────────
    'replay': dict(
        n=24, title='Scrub it back', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Scrub back through last night.",
            "Minute four, he walks away from the keyboard. Minute twenty, surrender vote.",
            "You can watch that back a hundred times. It ends the same way.",
            "So stop being in it.",
            "A verified booster plays the climb, and you watch it live from your phone.",
            "Or duo beside them. Same account, your hands on the keyboard.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 25. Two versions of one night, side by side ───────────────────────
    'split-night': dict(
        n=25, title='Two versions of tonight', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Here are two versions of tonight.",
            "On the left, you. Four games, three losses, bed at two.",
            "On the right, you asleep, and the rank going up anyway.",
            "A verified booster on your account, on a VPN in your own region.",
            "Wake up at two in the morning and you can watch them play, live.",
            "Wake up properly, and you are the rank you were grinding for.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 26. Achievement toasts ────────────────────────────────────────────
    'unlocked': dict(
        n=26, title='What you unlocked', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Let us run through what you unlocked this season.",
            "Four hundred games played. Three hundred hours. Zero divisions.",
            "Nothing at all for the hours. That is the whole problem.",
            "At eSports Boost the rank is the thing you buy, not the thing you hope for.",
            "Verified booster, your account, about a day.",
            "Watch the whole climb live from your phone, and pause it whenever you like.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 27. A skill tree with one locked node ─────────────────────────────
    'skill-tree': dict(
        n=27, title='The last node', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You have maxed everything.",
            "Mechanics. Macro. Reviewing your own games. Patch notes at two in the morning.",
            "And the one node that still will not unlock is the only one you wanted.",
            "At eSports Boost that one is unlocked for you.",
            "A Master player takes the climb, or duos beside you.",
            "Live on your phone, every game, while it happens.",
            "eSports Boost. Pick your rank, we climb it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 28. The chat flood ────────────────────────────────────────────────
    'chat': dict(
        n=28, title='Mute all', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Then you have read this chat.",
            "Minute two, blaming. Minute four, afk. Minute twenty, surrender.",
            "Four strangers a game, three hundred hours a season, the same rank.",
            "At eSports Boost you mute the whole thing.",
            "A verified booster climbs it while you sleep, or duos beside you.",
            "And you watch it live from your phone, without reading a word of that.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 29. A till receipt for the season ─────────────────────────────────
    'receipt': dict(
        n=29, title='The bill for last season', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Here is the bill for last season.",
            "Three hundred hours. Four hundred games. Twenty-eight nights.",
            "Total: nothing. The same rank you started on.",
            "At eSports Boost you pay once and the rank arrives.",
            "Money back until a booster takes it, and your name never shows.",
            "And you watch the climb live from your phone.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 30. You against the player who would do it for you ────────────────
    'versus': dict(
        n=30, title='Same lobby, different player', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You, against the player who would do it for you.",
            "Same champion. Same patch. Same lobby.",
            "The difference is years of games and a Master rank.",
            "At eSports Boost you can simply put them on your account.",
            "Or keep your hands on the keyboard and duo with them.",
            "And watch every game of it live, from your phone.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 31. One night on a clock face ─────────────────────────────────────
    'one-night': dict(
        n=31, title='One night', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Watch one night go past.",
            "Eleven. Midnight. One. Four games, three of them lost.",
            "Now watch the same night with somebody else playing it.",
            "A verified booster on your account, on a VPN in your region.",
            "Open your phone at any point, and the game is right there, live.",
            "Morning comes, and the rank moved.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 32. The screen share, as the whole film ───────────────────────────
    'handheld': dict(
        n=32, title='This is their screen', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Here is the part people do not believe.",
            "Your booster is playing your account right now.",
            "And this is their screen, on your phone, live.",
            "Every game. Every rank up. While you are on the bus.",
            "Pause it whenever you want. Your name never shows.",
            "Or duo beside them instead, if you would rather play.",
            "eSports Boost. Money back until a booster takes it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── 33. Three taps ────────────────────────────────────────────────────
    'three-taps': dict(
        n=33, title='Three taps', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "This takes three taps.",
            "One. Where you are now.",
            "Two. Where you want to be.",
            "Three. Pay, and a verified booster takes it.",
            "Then watch the climb live from your phone, and pause it whenever you like.",
            "Your account, your region, your normal hours, and your name hidden.",
            "eSports Boost. Pick your rank, we climb it.",
            "Click the link below and get your desired rank today.",
        ]),

    # ══ BATCH 4 — THE PRODUCT BATCH (34-) ═════════════════════════════════
    # ⚠ THESE ARE NOT ILLUSTRATED. The picture is the REAL SITE, running live in
    # the frame: the real configurator, the real ranks, the real price updating as
    # the controls move. Nothing is drawn and nothing is rendered in 3D — the
    # medium IS the product, which is the one thing the earlier batches never
    # showed. The copy is written to that: it narrates what is happening on screen
    # rather than describing a feeling, so every claim is visible as it is said.
    #
    # ⚠ The price on screen is quoted by pricing.py, not typed — so a re-price
    # moves the film automatically and `prices` stays empty here. The hook is the
    # catalogue one, kept verbatim as the targeting line; everything after it is new.

    'demo-order': dict(
        n=34, title='The whole thing', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "This is the whole thing. No deposit, no waiting, no account to make.",
            "You pick where you are.",
            "You pick where you want to be.",
            "And the price is on screen before you pay anything.",
            "A verified booster takes it, and you watch every game live from your phone.",
            "Money back until somebody claims it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ⚠ FOOTAGE-LED. The picture here is REAL VIDEO — licensed stock of actual
    # people, rooms, keyboards and phones (see fetch_footage.py). The copy is
    # written to be SHOT, not illustrated: every line names something a camera can
    # point at, because the whole point of this batch is that nothing is drawn.
    'late-night': dict(
        n=35, title='One in the morning', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "It is one in the morning and you are still in queue.",
            "Four games. Three losses. The same rank you woke up at.",
            "Somewhere else, a Master player is finishing your climb.",
            "Same account. Your region. Your own hours.",
            "And you can watch every game of it, live, from your phone.",
            "Wake up where you were trying to get to.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── Batch 4: the footage films ───────────────────────────────────────────
    # ⚠ WRITTEN TO BE SHOT, NOT ILLUSTRATED. Every line of these eighteen names
    # something a camera can already be pointed at — a queue, a tired face, a
    # phone in a dark room — because the picture is REAL VIDEO (see
    # harvest_footage.py) and there is no drawing stage to rescue an abstraction.
    # A line like "your rank climbs" has no shot; "four losses and a promo you
    # will not get back" has one.
    #
    # ⚠ NONE OF THEM QUOTES A PRICE, and that is deliberate rather than lazy.
    # `prices` is what ties a spoken figure to pricing.py, and the voice spells
    # numbers out, so a re-price means re-recording every take that names one.
    # Eighteen films that argue the OFFER instead of the figure survive a price
    # change for free — and the offer is what this batch was asked to sell.
    # The one fixed element across every batch is the opening targeting line.

    'the-queue': dict(
        n=36, title='Still in queue', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You have been in this queue longer than the last game took.",
            "Dodge. Re-queue. Dodge again.",
            "None of it moves the number you actually care about.",
            "Hand the climb to somebody who only plays this rank.",
            "Your account, your region, your normal hours.",
            "You watch it happen live. You do not sit in the queue for it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'four-strangers': dict(
        n=37, title='Four strangers', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Every game, you get four strangers and no say in it.",
            "One of them is going to lose it for you tonight.",
            "You cannot pick your team. You can pick who plays yours.",
            "A verified booster, ranked above the climb you are buying.",
            "Watch every game of it from your phone while it happens.",
            "Money back until one of them takes it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'the-hours': dict(
        n=38, title='What it costs in hours', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Count the hours you have already put into this rank.",
            "Not the games. The hours.",
            "Now ask what the next tier is going to cost you.",
            "Somebody does this every day, at that rank, and is good at it.",
            "Same account. Your region. Your own hours.",
            "You spend the evening somewhere else.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'watch-it': dict(
        n=39, title='Watch it happen', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Here is the part nobody else gives you.",
            "You watch your booster play, live, from your phone.",
            "Not a progress bar. Not an email at the end.",
            "Their screen, while the game is happening.",
            "Pause it whenever you want. Message them mid game.",
            "You paid for the climb. You should get to see it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'same-rank': dict(
        n=40, title='Same rank as last season', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You finished last season exactly where you started it.",
            "Same rank. Four hundred more games.",
            "The ladder does not care how much you played.",
            "So stop paying it in evenings.",
            "Pick where you are, pick where you want to be, and watch it get done.",
            "Your account, your region, your normal hours.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'no-deposit': dict(
        n=41, title='No deposit', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "No deposit. No account to make. No waiting to be quoted.",
            "You pick two ranks and the price is on screen.",
            "That is the price. It does not move after you pay.",
            "And it is refunded in full until a booster claims the order.",
            "Nobody takes your money and goes quiet.",
            "Watch every game of it live while it runs.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'your-account': dict(
        n=42, title='Your account', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "The question everybody asks first is whether it is safe.",
            "So here is exactly what happens.",
            "One booster. Your region, on a clean connection.",
            "Played in your normal hours, not in a twenty hour block.",
            "Nothing bought, nothing changed, no password touched on a duo order.",
            "And you are watching the whole thing from your phone.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'one-tilt': dict(
        n=43, title='One bad night', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "One bad night costs you a week of climbing.",
            "You know the run. Four losses, a dodge, and a promo you will not get back.",
            "Tilt is not a skill problem. It is a time problem.",
            "Somebody at the rank above yours does not tilt on your account.",
            "Hand it over for a night and watch it live.",
            "Come back to the rank instead of the run.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'before-reset': dict(
        n=44, title='Before the reset', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "The season ends whether you got there or not.",
            "Whatever you are sitting at now is what gets written down.",
            "And what gets written down is where you start the next one.",
            "There is still time to not finish here.",
            "Two ranks, a price on screen, and a booster on it tonight.",
            "Watch every game of it from your phone.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'the-price': dict(
        n=45, title='The price on screen', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Most of these sites make you ask what it costs.",
            "Ours puts it on the screen before you type an email.",
            "Pick your rank. Pick your target. Read the number.",
            "That number is what gets charged. It does not move.",
            "No deposit, no quote, no conversation.",
            "And it is refunded until a booster takes the order.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'master-player': dict(
        n=46, title='Who actually plays it', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You should know who is actually going to play it.",
            "Every booster on the roster is ranked above what they sell.",
            "They play one title. Not nine.",
            "You can see their win rate and their last orders before you pick one.",
            "Or let the board give you whoever is free right now.",
            "Either way, you watch them play it live.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'the-duo': dict(
        n=47, title='Or play alongside', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You do not have to hand the account over at all.",
            "Duo queue means they play alongside you.",
            "Your account never leaves your hands. You are in every game.",
            "You climb, and you watch how somebody better plays your role.",
            "Same price list, same roster, same guarantee.",
            "Pick solo or duo on the same screen.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'the-placements': dict(
        n=48, title='Placements', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Placements decide the next six months of your queue.",
            "Ten games, played badly, and you spend a season digging out.",
            "So do not play them tired at one in the morning.",
            "Buy the placements and have them played properly, on your account.",
            "Your region, your normal hours, watched live from your phone.",
            "Start the season where you should have started it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'just-the-wins': dict(
        n=49, title='Just the wins', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You do not always need a whole tier.",
            "Sometimes it is five wins and you are through.",
            "So buy five wins. Not a climb you did not ask for.",
            "Pick the number of games, read the price, and it is done tonight.",
            "Watch every one of them live while it happens.",
            "Then take the account back and keep going.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'the-commute': dict(
        n=50, title='On the way home', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "The boost does not need you at the desk.",
            "It runs while you are on the train.",
            "Open your phone and you are watching the game being played.",
            "Pause it from there. Message the booster from there.",
            "You get home to a rank instead of to a queue.",
            "Same account, your region, your normal hours.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'the-grind': dict(
        n=51, title='Two hundred games', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Two hundred games is what that tier usually costs.",
            "At forty minutes each, you already know what that is in evenings.",
            "You are not short of skill. You are short of time.",
            "So buy the time back from somebody who has it.",
            "A verified booster, your region, your normal hours.",
            "And every game of it on your phone, live.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'refund': dict(
        n=52, title='Until somebody takes it', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Here is the only promise that actually matters.",
            "Your money is refunded in full until a booster claims the order.",
            "Not store credit. Not after a conversation.",
            "If nobody takes it in twenty four hours, it comes back on its own.",
            "That is the whole risk of trying this.",
            "Two ranks, a price on screen, and a booster on it tonight.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'tonight': dict(
        n=53, title='Tonight', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You can be at the next rank before the weekend.",
            "Pick where you are. Pick where you want to be.",
            "The price is on screen and the booster starts tonight.",
            "Your account, your region, your normal hours.",
            "Watch every game of it live from wherever you are.",
            "And money back until somebody claims it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ── Batch 5: the hybrid films — footage for the man, 3D for the rank ─────
    # ⚠ THIRTY FILMS ON ONE SPINE, and the spine is the business's: IDENTIFY THE
    # TARGET, NAME THE ISSUE, ANSWER IT WITH THE SHOP, THEN ASK FOR THE CLICK.
    # Lines 1-2 are the issue, 3-5 the answer, 6 the payoff, 7 the brand, 8 the
    # CTA — the same four acts every time, so the only thing that varies between
    # the thirty is WHICH issue, and there are thirty of them because there are
    # thirty reasons a ranked player is stuck. No two films argue the same one.
    #
    # ⚠ THEY ARE SHOT IN TWO MEDIA AND THE SPLIT IS THE ARGUMENT, not a style.
    # The footage half shows the PERSON — a man at a screen, losing — because
    # that is what stock can buy and what a drawn frame never gets right. The 3D
    # half shows the RANK, because the one thing no camera on earth can point at
    # is a ladder being climbed. So the cutaway to 3D lands exactly on line 3,
    # where the film stops describing the problem and starts selling the answer.
    #
    # ⚠ EVERY FACE IS A MAN. See KEEPERS in harvest_footage.py: batch 4 shipped a
    # WOMAN as the hook of all twenty films, which tells the viewer the ad is not
    # addressed to him in the one second an ad gets to say otherwise.
    #
    # ⚠ NO FILM QUOTES A PRICE, for the reason batch 4 gives: the voice spells
    # figures out, so a priced film must be re-recorded on every re-price, and
    # what these thirty sell is the OFFER. `prices` is empty on all thirty and
    # check_prices()'s second half is the guard that matters.
    #
    # ⚠ ONE of the thirty sells the live screen share (`watch-every-game`), where
    # batch 4 put it in three. streams.py still does not exist — see "Watch live"
    # in CLAUDE.md — so each one of these is a promise ops keeps by hand, and the
    # count is deliberately the smallest that still covers the objection.

    'months-stuck': dict(
        n=54, title='The same rank', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You have been the same rank since the season opened.",
            "Hundreds of games. The number never moves.",
            "A Master player takes the account and moves it.",
            "Your region, your own hours, your own login.",
            "You do nothing except stop playing for a few days.",
            "Open the client on the rank you were trying to reach.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'four-randoms': dict(
        n=55, title='Four strangers', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Your rank is decided by four people you never met.",
            "One of them goes AFK and the hour is gone.",
            "We put one Master player in that seat instead.",
            "He plays your account, in your region, at your normal hours.",
            "No coaching, no theory. The games get won.",
            "The same four strangers, and you still climb.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'no-hours': dict(
        n=56, title='No hours', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Climbing takes a hundred hours you do not have.",
            "Work, then class, then one game before sleep.",
            "So somebody else plays the hundred hours.",
            "A verified Master player, on your account, in your region.",
            "You get the days back and keep the rank.",
            "Rank up without giving up your week.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'week-gone': dict(
        n=57, title='One bad week', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Five days of climbing. One night of losing.",
            "Back where you started, and tired of it.",
            "We do not have bad weeks. We have a win rate.",
            "Every booster on the board plays above sixty-two percent.",
            "Below that and they come off the roster.",
            "Your account, played by somebody who wins.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'want-it-more': dict(
        n=58, title='Tilt', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "The more you want the rank, the worse you play.",
            "You know it is tilt. It still happens every night.",
            "A booster does not tilt on your account.",
            "He plays your games cold, in your normal hours.",
            "Same login, same region, no transfer.",
            "You come back when the climbing is done.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'in-queue': dict(
        n=59, title='Still in queue', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Twelve minutes in queue. Thirty-five in the game.",
            "Four of those a night gets you almost nowhere.",
            "Hand the queue to a Master player.",
            "He sits in it. You do not.",
            "Watch the rank move while you do something else.",
            "The queue was never the fun part.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'ten-games': dict(
        n=60, title='Ten games', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Ten placement games decide your whole season.",
            "Lose six of them and you spend months paying for it.",
            "Let a Master player take the placements.",
            "On your account, your region, your own hours.",
            "You start the season where you should have started.",
            "Place where you belong, not where the ten games put you.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'duo-gone': dict(
        n=61, title='Your duo quit', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Your duo stopped playing in the middle of the climb.",
            "Solo queue is not the same and you know it.",
            "We duo beside you, or we take the account and climb it.",
            "Both ways are on the site, both priced before you pay.",
            "Pick the one that fits your week.",
            "Get a duo who actually turns up.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'smurf-lobby': dict(
        n=62, title='Smurfs', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Half the lobby is a smurf on a fresh account.",
            "Your rank says one thing, your games say another.",
            "Then let somebody of that level play yours.",
            "Every booster on our roster is Master or above.",
            "Your account, your region, your own hours.",
            "Stop being the easiest player in the game.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'season-clock': dict(
        n=63, title='The season ends', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "The season ends in a few weeks.",
            "At this rate the reward tier is out of reach.",
            "A Master player can do in days what you have left.",
            "Same account, same region, delivery date shown before you pay.",
            "You watch the rank move instead of the clock.",
            "End the season on the rank you wanted.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'promo-game': dict(
        n=64, title='The promo', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You get to the promotion game every time.",
            "And every time it is the one you lose.",
            "A booster does not play the promo differently.",
            "That is the whole reason he wins it.",
            "Your login, your region, nothing changed on the account.",
            "Get through the game you keep losing.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'mmr-wall': dict(
        n=65, title='The wall', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You win a game, you get fifteen. You lose one, you drop twenty.",
            "That is not a skill problem, that is a wall.",
            "Boosting is how the wall gets broken.",
            "A Master player plays until the rating moves back up.",
            "Your account, your hours, no transfer.",
            "Get through the rank the system parked you at.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'friends-above': dict(
        n=66, title='They moved up', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Your friends are two divisions above you now.",
            "They queue without you because you drag the lobby down.",
            "A few days of boosting puts you back in the group.",
            "Master or above, your region, your own hours.",
            "You keep the account you have always played.",
            "Get back in your friends' lobby.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'two-am': dict(
        n=67, title='Two in the morning', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "The only time you get to play is after midnight.",
            "Tired games are losing games. You already know.",
            "Somebody else plays while you sleep.",
            "A Master player, in your region, on your own account.",
            "You wake up and the rank has moved.",
            "Sleep through the grind.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'not-fun': dict(
        n=68, title='It stopped being fun', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You used to play this game for fun.",
            "Now it is a job you are losing at.",
            "Take the grind out and keep the game.",
            "We climb it, you come back for the part you enjoy.",
            "Your account, your region, your own hours.",
            "Play it because you want to again.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'wrong-server': dict(
        n=69, title='The wrong server', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You play on a server that is nowhere near you.",
            "Every fight is decided before your screen catches up.",
            "We play from your region, not ours.",
            "Pick the server at checkout and that is where it is played.",
            "Same account, same login, nothing moved.",
            "Climb on a connection that works.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'one-division': dict(
        n=70, title='One division', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You are one division off the rank you actually want.",
            "And you have been one division off for a month.",
            "That is a few days of work for a Master player.",
            "Priced per division before you pay a thing.",
            "Your account, your region, your own hours.",
            "Close the last division this week.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'fresh-account': dict(
        n=71, title='The fresh account', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You made a new account and never levelled it.",
            "It is sitting there, unranked, going nowhere.",
            "Buy one that is already ranked, or have yours placed.",
            "Both are on the site with the price on the card.",
            "An account arrives the moment the payment clears.",
            "Start where you want to start.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'count-the-hours': dict(
        n=72, title='Count the hours', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Work out how many hours that climb takes you.",
            "Then work out what those hours are worth.",
            "A Master player does it in a fraction of them.",
            "The price and the delivery date are both on the page.",
            "Nothing changes about your account.",
            "Buy the hours back.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'is-it-safe': dict(
        n=73, title='Is it safe', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "The first thing you want to know is whether it is safe.",
            "It is the right question to ask.",
            "We play from your region, in your normal hours.",
            "No purchases, no password changes, no settings touched.",
            "And we say plainly it is against the game's terms.",
            "Read the guarantee page before you order anything.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'watch-every-game': dict(
        n=74, title='Watch it happen', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You do not want to hand your account over and hope.",
            "You want to see what is being played on it.",
            "So your booster shares his screen while he plays.",
            "Every game, live, from your phone.",
            "Tick it at checkout. It costs nothing.",
            "Watch your own climb happen.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'your-login': dict(
        n=75, title='Your account', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You have played the same account for years.",
            "You are not transferring it to anybody.",
            "You do not have to. It never leaves your hands.",
            "We play it in your region, at your normal hours.",
            "Change the password the day it is finished.",
            "Keep the account. Move the rank.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'until-claimed': dict(
        n=76, title='Until it is claimed', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You have been burned by a site like this before.",
            "Paid, waited, and nothing happened.",
            "Your money is refundable until a booster claims the order.",
            "If nobody claims it in a day, it refunds itself.",
            "That is written on the guarantee page, not in an email.",
            "Order with the money still yours.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'days-not-months': dict(
        n=77, title='Days', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "What you are doing in months is a few days of work.",
            "That is the whole difference between you and a Master player.",
            "Pick the rank you want and read the delivery date.",
            "It is quoted before you pay, not after.",
            "Past that date, you get credited.",
            "Measure the climb in days.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'who-plays-it': dict(
        n=78, title='Who plays it', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You want to know who actually sits down at your account.",
            "Not a name on a website. A player.",
            "Every booster on our roster is Master or above.",
            "Their win rate, their game, their peak rank are all on the page.",
            "Open the roster and read them before you order.",
            "Know who is playing before he plays.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'pick-the-name': dict(
        n=79, title='Pick him yourself', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You do not want whoever happens to be free.",
            "You want the one with the best record.",
            "Open the roster and pick him by name.",
            "It costs nothing extra to choose.",
            "He plays your account, your region, your own hours.",
            "Choose the player who takes your order.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'pause-any-time': dict(
        n=80, title='Pause it', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Some nights you want to play your own account.",
            "An order running should not take that away.",
            "Pause it from the dashboard and play.",
            "Pausing is free and it resumes the same night.",
            "Your account, your region, your own hours.",
            "Stop it whenever you want to play.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'just-wins': dict(
        n=81, title='Just the wins', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "You do not need a whole climb.",
            "You need a few games to go your way.",
            "Buy net wins instead of divisions.",
            "One to five games, priced per game before you pay.",
            "Your account, your region, your own hours.",
            "Buy the games you keep losing.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'learn-it-after': dict(
        n=82, title='Learn it after', mood='calm', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Getting carried is not the same as getting better.",
            "You already know that, and it is a fair objection.",
            "So we sell both. The climb, and the coaching.",
            "The same Master players who take orders take sessions.",
            "Get to the rank, then learn how to hold it.",
            "Climb now, learn it after.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'name-the-rank': dict(
        n=83, title='Name it', mood='pop', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, or any other ranked game?",
            "Say the rank out loud. The one you actually want.",
            "Not the one you tell people you are happy with.",
            "Put it in the configurator and read the price.",
            "Master or above plays it, in your region, at your own hours.",
            "Refundable until a booster claims the order.",
            "Name the rank and go and get it.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ══ THE FRAMEWORK BATCH ═══════════════════════════════════════════════
    # 84-86. ONE ARGUMENT, THREE COPYWRITING STRUCTURES: AIDA, PAS, BAB.
    #
    # ⚠ THEIR OPENING LINE IS NOT THE OTHER BATCHES' AND MUST NOT BE
    # "HARMONISED" WITH THEM. Films 1-8 open on League alone and 9-83 on
    # "League of Legends, Valorant, or any other ranked game?"; these three open
    # "Do you play Valorant, League, Marvel, or any other ranked game listed
    # below?" — the business's call. It names three titles a player answers to
    # instantly and then hands the rest of the question to the screen: the grid
    # IS the list it refers to, so the hook and the picture are one sentence.
    # Changing this line means RE-RECORDING the take — the voice cannot be
    # patched, and the hook's cues hang on the words "valorant", "league",
    # "marvel" and "below".
    #
    # ⚠ THESE THREE ARE A TEST OF THE STRUCTURE, SO EVERYTHING ELSE IS HELD
    # CONSTANT ON PURPOSE — the same props, the same field, the same music, the
    # same hook and the same CTA. They are deliberately the one place where "no
    # two films look the same" does not apply: if the pictures moved with the
    # words, a winner would say nothing about which structure won, which is the
    # only question they are being run to answer. The cost is that they must run
    # in ONE ad set against each other, not as three campaigns.
    #
    # Written to batch 5's nine-line spine, so lines 7 and 8 are the brand and
    # the standing CTA and only lines 1-6 carry the framework:
    #
    #   AIDA  attention 1 · interest 2 · desire 3-5 · payoff 6 · action 8
    #   PAS   problem 1 · agitate 2-3 · solution 4-5 · payoff 6
    #   BAB   before 1-2 · after 3-4 · bridge 5 · payoff 6
    #
    # BAB is the one that inverts the house order: it states the AFTER before it
    # says how, where every other film in batches 5 and 6 earns the solution
    # first. That inversion IS the framework — do not "fix" it into PAS.

    'frame-aida': dict(
        n=84, title='AIDA', mood='pop', prices=[],
        lines=[
            "Do you play Valorant, League, Marvel, or any other ranked game listed below?",
            "Four hundred games this season, and the same rank you started on.",
            "That climb can be done by somebody who does it for a living.",
            "A Master player plays your account to the rank you pick.",
            "You don't play a single game.",
            "The price and the delivery date are on the page before you pay.",
            "Open the client on the rank you picked.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'frame-pas': dict(
        n=85, title='PAS', mood='pop', prices=[],
        lines=[
            "Do you play Valorant, League, Marvel, or any other ranked game listed below?",
            "You are stuck in the division you were in last season.",
            "Four games a night, and the rank comes straight back down.",
            "Another season of this ends exactly where this one did.",
            "Or a Master player takes it and closes the climb in days.",
            "You stop queueing and the rank keeps climbing.",
            "Stop paying for it in evenings.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    'frame-bab': dict(
        n=86, title='BAB', mood='pop', prices=[],
        lines=[
            "Do you play Valorant, League, Marvel, or any other ranked game listed below?",
            "Tonight: four games, two wins, and the same rank in the morning.",
            "Every week of this season has looked like that one.",
            "Now the client opens on the rank you were playing for.",
            "You didn't touch it. It moved anyway.",
            "The bridge is one order: pick the rank, read the price, a Master player plays it.",
            "A few days instead of another season.",
            "eSports Boost.",
            "Click the link below and get your desired rank today.",
        ]),

    # ══ THE SHORTS BATCH ══════════════════════════════════════════════════
    # 87. A SHORT, NOT A FILM. Everything in batches 1-6 is a 30-second
    # voice-over with one visual per sentence; this is eighteen seconds cut at
    # roughly one shot a second, with word-by-word captions, for a feed where a
    # viewer decides in the first second and watches with the sound off.
    #
    # ⚠ THE SPINE IS THE GAME'S OWN SCREENS, NOT OUR PRODUCT'S. Defeat, LP lost,
    # the queue, victory, rank up — a player reads any of them in a quarter of a
    # second, which is all a Short gets. No cards, no panels, no dashboard: the
    # batches that read as a slideshow all did, and the reason was never the
    # effects on them, it was that one picture sat on screen for 3.7 seconds.
    #
    # ⚠ AND NONE OF IT IS A PUBLISHER'S. The reference the owner supplied
    # (N1Boost, a competitor) runs real Valorant gameplay under its captions.
    # That is Riot's copyrighted audiovisual work in a paid ad for a service that
    # breaks Riot's terms, and Meta rejects publisher IP without a rights grant —
    # which risks the ad ACCOUNT, not just the asset. Every screen here is drawn.
    #
    # ⚠ THE LINES ARE SHORT ON PURPOSE. Captions carry two or three words at a
    # time; a long sentence either outruns its shot or has to be cut mid-phrase.

    'hardstuck': dict(
        n=87, title='Hardstuck', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, Marvel Rivals, or any other competitive game below?",
            "Four games a night. Same rank in the morning.",
            "Or a Master player takes it.",
            "Your account. Your region. Your hours.",
            "You wake up ranked up.",
            "eSports Boost. Link below.",
        ]),

    # 88. The same hook, a different argument: the rank is decided by four
    # people you never met. ⚠ The HOOK IS WORD-FOR-WORD FILM 87's, deliberately
    # — these two run against each other and the test is which pain lands, so
    # the identification beat must not be a second variable.
    'strangers': dict(
        n=88, title='Four strangers', mood='electro', prices=[],
        lines=[
            "Do you play League of Legends, Valorant, Marvel Rivals, or any other competitive game below?",
            "Then four strangers decide your rank every night.",
            "One of them goes afk and the hour is gone.",
            "Put a Master player in that seat instead.",
            "Your account, your region, your own hours.",
            "eSports Boost. Link below.",
        ]),

    # ══ TEN MORE, IN THREE CATEGORIES ═════════════════════════════════════
    # 89-98. Four AIDA, three PAS, three BAB. ⚠ WHAT MAKES THEM DIFFERENT IS
    # THE LEAD OBJECT — the screen each one opens its argument on. Ten films
    # that all open on a defeat screen are one film shown ten times.
    # ⚠ ALL TEN OPEN ON THE IDENTIFICATION HOOK (2026-12-08, the business's
    # call). Six opened cold on their object for one revision, as a test of
    # whether the object alone stops a thumb. That is the wrong test for this
    # buy: these run on META, where the audience is broad by construction and
    # the first second has to sort the feed itself. A cold open spends that
    # second on a picture that only means something to somebody already
    # qualified.

    'lock-screen': dict(
        n=89, title='Notifications', mood='electro', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'Minus eighteen. Minus twenty-two. Demoted.',
            'Four hundred of those this season.',
            'A Master player takes the account instead.',
            'The only notification worth waiting for.',
            'eSports Boost. Link below.',
        ]),

    'the-ladder': dict(
        n=90, title='The ladder', mood='pop', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'This is the ladder. You are here.',
            'You have been here since March.',
            'The players above you are not better. They are just further.',
            'A Master player moves you up it.',
            'You pick the rung. He plays until you are on it.',
            'eSports Boost. Link below.',
        ]),

    'the-client': dict(
        n=91, title='The client', mood='calm', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'This is the screen you open every night.',
            'And the number on it has not changed in months.',
            'Somebody who plays for a living can change it in days.',
            'Open the client on the rank you picked.',
            'eSports Boost. Link below.',
        ]),

    'six-weeks': dict(
        n=92, title='Six weeks', mood='electro', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'There are six weeks left in the season.',
            'At four games a night, that is nothing.',
            "At a Master player's win rate, it is enough.",
            'He plays. You watch the rank move.',
            'End the season on the rank you wanted.',
            'eSports Boost. Link below.',
        ]),

    'the-dodge': dict(
        n=93, title='The dodge', mood='electro', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'Someone dodges. Queue again.',
            'Someone goes afk. Queue again.',
            'Two hours, nothing to show for it.',
            'A Master player sits in that queue instead of you.',
            'eSports Boost. Link below.',
        ]),

    'promo-series': dict(
        n=94, title='The promo', mood='pop', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'You get to the promotion game every time.',
            'And every time it is the one you lose.',
            'Three series this month. Same rank.',
            'A Master player does not play the promo differently. That is why he wins it.',
            'Get through the game you keep losing.',
            'eSports Boost. Link below.',
        ]),

    'the-streak': dict(
        n=95, title='The streak', mood='electro', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'One loss. Two. Five.',
            'The more you want the rank, the worse you play.',
            'You know it is tilt. It happens anyway.',
            'A booster does not tilt on your account.',
            'He plays your games cold.',
            'eSports Boost. Link below.',
        ]),

    'after-midnight': dict(
        n=96, title='After midnight', mood='calm', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'It is two in the morning and you are still queueing.',
            'Now picture waking up two divisions higher.',
            'You did not play a single game.',
            'A Master player did, while you slept.',
            'eSports Boost. Link below.',
        ]),

    'friends-list': dict(
        n=97, title='The friends list', mood='pop', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'Every name on your list outranks you.',
            'They queue without you now.',
            'Now picture your name at the top of it.',
            "That is a few days of somebody else's time.",
            'Get back in their lobby.',
            'eSports Boost. Link below.',
        ]),

    'before-after': dict(
        n=98, title='Before and after', mood='calm', prices=[],
        lines=[
            'Do you play League of Legends, Valorant, Marvel Rivals, or any other ranked game below?',
            'This is your rank.',
            'This is the rank you have been playing for.',
            'The distance between them is a few days, not another season.',
            'One order closes it.',
            'A Master player plays until it is there.',
            'eSports Boost. Link below.',
        ]),

    # ── 99-101: the angle that SOLD, widened to the games that sold ──────────
    # ⚠ Script 2 of this batch ("four randoms" — the rank is decided by other
    # people) is the one that made sales, so all three of these are that angle,
    # one per framework. Two things are deliberately different from it:
    #  · THE HOOK NAMES FOUR GAMES, Marvel Rivals and Rocket League FIRST,
    #    because those two are the ones that converted and this runs on Meta,
    #    where the buyer has to hear his own game in the first second.
    #  · NOTHING SAYS "FOUR". Four teammates is true of a 5v5 and false of
    #    Rocket League's 3v3 and Marvel Rivals' 6v6 — the two games selling —
    #    so the copy says "random", "them", "that seat".
    # ⚠ And nothing here says "your account, your region, your own hours". That
    # line IS in the film that sold, and the owner afterwards ruled the wording
    # out; the reassurance beat is written another way instead.

    'coin-flip': dict(
        n=99, title='The coin flip', mood='electro', prices=[],
        lines=[
            'Do you play Marvel Rivals, Rocket League, Valorant, League of Legends, or any other ranked game below?',
            'Then your rank is a coin flip.',
            'You play well. Someone else decides the game.',
            'Heads, you climb. Tails, one of them stops playing.',
            'There are players who do not leave it to the flip.',
            'They queue until the rank is yours.',
            'Marvel Rivals, Rocket League, every game below.',
            'You pick the rank. They go and get it.',
            'eSports Boost. Link below.',
        ]),

    'someone-elses-game': dict(
        n=100, title="Someone else's game", mood='electro', prices=[],
        lines=[
            'Do you play Marvel Rivals, Rocket League, Valorant, League of Legends, or any other ranked game below?',
            'You do not lose your games. You lose theirs.',
            'One of them stops playing and the hour is gone.',
            'Now count a whole season of that.',
            'Three hundred hours, and the rank has not moved.',
            'A top player does not hand your games away.',
            'He queues cold until it is done.',
            'Rocket League, Marvel Rivals, any game below.',
            'eSports Boost. Link below.',
        ]),

    'that-seat': dict(
        n=101, title='That seat', mood='pop', prices=[],
        lines=[
            'Do you play Marvel Rivals, Rocket League, Valorant, League of Legends, or any other ranked game below?',
            'Right now that seat is whoever queue gives you.',
            'A stranger, half the time.',
            'And he decides your night.',
            'Now put a top player in it instead.',
            'Same games. The result stops being a flip.',
            'A few days, and the rank is the one you picked.',
            'Marvel Rivals, Rocket League, every game below.',
            'eSports Boost. Link below.',
        ]),

    # ══ BATCH 9 — FOUR ON THE TWO-WAYS SPINE (102-105) ═══════════════════
    # ⚠ THE SPINE IS THE THING THAT SOLD, NOT THE WORDS. `two-ways` (13) is
    # the film that made the sales, and its shape is: the four-game hook, ONE
    # line of problem, then TWO NAMED WAYS OUT, then the live screen share,
    # then the reassurance, then the CTA. Nine lines. Everything here keeps
    # that and varies only line 2 — the problem — and, where the problem
    # demands it, which two ways are offered against it.
    #
    # ⚠ LINE 1 IS BYTE-IDENTICAL IN ALL FIVE and an assertion at the foot of
    # this file holds it that way. It is the only variable a test between
    # these films must NOT have: if the hooks differ, a difference in
    # scroll-stop is unattributable to the problem being argued.
    #
    # ⚠ NO LOGOS ARE DRAWN FOR THE FOUR GAMES (the owner's call, 2026-12-12).
    # The names are set in type. Eighteen earlier films inline the publisher
    # marks; these do not, and neither does the re-cut `two-ways`.
    #
    # ⚠ 103 IS THE ONE STRUCTURAL VARIANT. Three of the four offer duo/solo,
    # which is the pair the winner sold. "No hours" cannot honestly answer
    # with duo — duo is the option that costs the viewer the evening he has
    # just said he has not got — so its second lane is net wins instead.

    'the-leaver': dict(
        n=102, title='The leaver', mood='electro',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            "And you're stuck, because one of them leaves at minute four and takes the game with him.",
            'eSports Boost gives you two ways out of it.',
            'Duo queue: a top player on your team every game, who does not leave.',
            "Or solo: you're not in the lobby at all, and the climb happens anyway.",
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    # ⚠ RENAMED OFF 'no-hours', WHICH WAS ALREADY FILM 56's KEY. Two entries
    # with the same key in one dict literal is not an error — Python keeps the
    # last, so 56 vanished from the table and make9 overwrote its composition on
    # disk. The duplicate-n guard at the foot of this file could not see it: by
    # the time it runs there is only one 'no-hours' left to count. The warning
    # on that guard says exactly this; take a name no project directory uses.
    'couple-of-hours': dict(
        n=103, title='A couple of hours', mood='pop',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            "And you're stuck, because you get a couple of hours a night and the queue eats them.",
            'eSports Boost gives you two ways out of it.',
            'Solo: you close the laptop, and the climb happens while you sleep.',
            'Or net wins: just the games you keep dropping, and nothing else.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    'the-wall': dict(
        n=104, title='The wall', mood='electro',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            "And you're stuck, because every time you get close, you slide straight back down.",
            'eSports Boost gives you two ways out of it.',
            "Duo queue: a top player on your team until you're through it, your hands on the keyboard.",
            'Or solo: you close the laptop, and you wake up past it.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    'before-the-season-ends': dict(
        n=105, title='Before the season ends', mood='pop',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            "And you're stuck, because at this rate the season ends before you get there.",
            'eSports Boost gives you two ways out of it.',
            'Solo: you close the laptop tonight, and the climb runs without you.',
            'Or duo: a top player on your team, starting tonight, your hands on the keyboard.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),

    # ══ BATCH 9B — THE FRAMEWORKS ON THE TWO-WAYS SPINE (106-109) ════════
    # ⚠ THE HOOK AND THE LAST FOUR LINES ARE FIXED; THE FRAMEWORK IS LINES
    # 2-5. The targeting line, the live screen share, the reassurance and the
    # CTA are the constants the whole set shares — what AIDA, PAS and BAB
    # actually change is how the middle gets you from "I play that" to "I want
    # that", so that is the only stretch that varies. Two AIDA (106, 107), one
    # PAS (108, 110), two BAB (109, 111) — two of each framework.
    #
    #   106 AIDA  attention: the hook. interest: your rank is a QUEUE problem,
    #             not a skill one. desire: fill the seat. action: the CTA.
    #   107 AIDA  the same arc off a fact instead of a reframe — the game is
    #             decided early and you sit through the rest of it anyway.
    #   108 PAS   problem: someone in every lobby who should not be there.
    #             agitate: he is on the other team, all season. solve: our side.
    #   109 BAB   before: the invites stopped. after: you are in that lobby.
    #             bridge: the two ways.
    #
    # ⚠ Lines 4 and 5 always NAME THE TWO LANES, because the composition draws
    # two cards there. A script whose middle does not name them ships a film
    # with two labelled objects on screen that the voice never accounts for.
    #
    # ⚠ AND LINE 4 OPENS ON THE BRIDGE — "eSports Boost gives you two ways out"
    # — WHICH IS NOT OPTIONAL. These six shipped once without it, on the
    # reasoning that six films reciting `two-ways`' own pivot line would stop
    # being six different arguments. What that actually produced was a cut from
    # the problem panel straight to two cards labelled DUO and SOLO that the
    # voice had never mentioned: the viewer is shown an answer to a question
    # nobody asked out loud. The owner called it (2026-12-12) and he is right.
    # It rides at the HEAD of line 4 rather than on a line of its own so the
    # films gain about two seconds rather than four, and so the pivot word
    # "two" sits in the same line as "Duo" — see make9.py's pivot note.

    'one-seat': dict(
        n=106, title='One seat', mood='electro',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            'Your rank is not a skill problem. It is a queue problem.',
            'You control one seat. The rest is whoever shows up.',
            'eSports Boost gives you two ways out. Duo queue: a top player in the seat beside yours, every game.',
            'Or solo: you close the laptop and the climb runs without you.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    'first-four-minutes': dict(
        n=107, title='The first four minutes', mood='pop',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            'Most of your losses are decided in the first four minutes.',
            'You play the other thirty anyway.',
            'eSports Boost gives you two ways out. Duo queue: a top player on your team from minute one.',
            'Or solo: you do not play them at all, and the rank still arrives.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    'the-smurf': dict(
        n=108, title='The smurf', mood='electro',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            'Every lobby has someone in it who should not be there.',
            'He is three ranks above you, and he is on the other team.',
            'eSports Boost gives you two ways out. Duo queue: put one on your side instead, every game.',
            'Or solo: he plays it for you and you are not in the lobby.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    'the-invite': dict(
        n=109, title='The invite', mood='pop',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            'Your friends moved up, and the invites stopped.',
            'Now picture being the one in that lobby.',
            'eSports Boost gives you two ways out. Duo queue: a top player on your team until you are in it.',
            'Or solo: you close the laptop and get there without playing.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    'one-more-game': dict(
        n=110, title='One more game', mood='electro',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            'You lose two, so you queue one more to fix it.',
            'Three hours later you are lower than when you started.',
            'eSports Boost gives you two ways out. Duo queue: a top player on your team, and the losses stop.',
            'Or solo: you stop queueing and the rank goes up anyway.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
    'your-week': dict(
        n=111, title='Your week', mood='pop',
        prices=[],
        lines=[
            'Do you play Valorant, League of Legends, Marvel Rivals, Rocket League, or any other ranked game?',
            'Right now a week of ranked ends exactly where it started.',
            'Picture one that ends somewhere above it.',
            'eSports Boost gives you two ways out. Duo queue: a top player on your team every night of it.',
            'Or solo: you get the week back and the rank moves anyway.',
            'And the part that changes it: watch your booster play, live, from your phone.',
            'Same account, money back until a booster takes it.',
            'eSports Boost. Pick your rank, we climb it.',
            'Click the link below and get your desired rank today.',
        ]),
}


_seen = {}
for _k, _v in FILMS.items():
    if _v['n'] in _seen:
        raise AssertionError(
            "two films claim number %d: %r and %r. ⚠ A duplicate KEY would be worse "
            "and silent — a dict literal keeps the last one — so a new film must take "
            "the next free number AND a name no project directory already uses."
            % (_v['n'], _seen[_v['n']], _k))
    _seen[_v['n']] = _k
del _seen, _k, _v

# ⚠ ONE HOOK ACROSS THE TWO-WAYS SET, asserted rather than trusted. These five
# are meant to be run against each other, so the hook is the one line that must
# not vary: a film that scroll-stops better on a different opening tells you
# nothing about the problem it goes on to argue.
_H4 = FILMS['two-ways']['lines'][0]
for _n in ('the-leaver', 'couple-of-hours', 'the-wall', 'before-the-season-ends',
           'one-seat', 'first-four-minutes', 'the-smurf', 'the-invite',
           'one-more-game', 'your-week'):
    if FILMS[_n]['lines'][0] != _H4:
        raise AssertionError("%s opens on a different hook from two-ways" % _n)
del _H4, _n
