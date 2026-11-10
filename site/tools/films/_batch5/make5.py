#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble batch 5's index.html files: footage for the man, 3D for the rank.

    python3 _batch5/make5.py              # every batch-5 film
    python3 _batch5/make5.py no-hours …   # just these

⚠ RUN build_film.py FIRST. Every time below is read off `assets/timing.js`, which
is the ONE recorded take; nothing here guesses when a word is said.

⚠ THE TWO MEDIA ARE NOT A STYLE, THEY ARE THE ARGUMENT. Shots 1-4 are licensed
footage of a man at a screen, losing. The middle act is 3D. Shots 5-6 are footage
again. The cutaway lands on line 3 — the exact word where every one of these
scripts stops describing the problem and starts selling the shop — and it is in
3D because the thing being sold is a RANK MOVING, which is the one subject no
camera can point at. Put the 3D anywhere else and it is decoration; take it out
and the solution half is a stock clip of a keyboard pretending to be a product.

⚠ EVERY FACE IS A MAN — see KEEPERS in harvest_footage.py. Batch 4 opened all
twenty films on a woman's eyes, which tells a male viewer the ad is not for him
in the one second an ad has to say otherwise.

⚠ A CLIP SHORTER THAN ITS SLOT FAILS THE BUILD, and a CAPTION THAT CANNOT BE READ
IN ITS SLOT FAILS THE BUILD. Both are silent in a render: the first holds a last
frame, which is indistinguishable from a stall, and the second ships a sentence
nobody finishes. They are the two guards batch 4 was written around and they are
kept here unchanged.
"""
import io, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
FOOTAGE = os.path.join(FILMS_DIR, "_footage")
FFPROBE = os.path.join(FILMS_DIR, "bin", "ffprobe")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(FILMS_DIR, "_batch3"))
import scenes3d                                                   # noqa: E402
import stage3d                                                    # noqa: E402

# ⚠ A 16:9 SOURCE IN A 9:16 FRAME IS CROPPED HORIZONTALLY. It scales by height, so
# a 1920-wide frame keeps only its middle ~607px and object-position's Y does
# nothing at all. These anchor the clips whose subject sits off to one side; one
# entry per CLIP rather than per film, so a clip looks the same wherever it is cut.
CROP = {
    "gamer-blue": "46%", "gamer-side": "58%", "gamer-glasses": "44%",
    "headset-man": "47%", "purple-man": "40%", "defeat": "52%", "defeat2": "52%",
    "exhausted": "52%", "rage": "50%", "rage2": "50%", "cold-stare": "50%",
    "phone-man": "44%", "typing": "46%", "monitors": "56%", "rig": "50%",
    "neon-rain": "46%", "night-drive": "50%", "tokyo": "52%", "lan": "48%",
}

# ── the shot lists ───────────────────────────────────────────────────────────
# Six footage slots around one 3D act:
#   s1 s2  the hook — the man, twice, so the first four seconds are not one static
#          frame. Rotated across eight pairings: thirty films opening on the same
#          face is one ad shown thirty times.
#   s3 s4  the issue, chosen AGAINST THE LINE — a film about a lose streak gets a
#          man with his head in his hands, a film about the season ending gets a
#          clock. This is the half batch 4 got wrong: its shots were atmosphere
#          picked for mood, not pictures of the sentence being spoken.
#   s5     the payoff, after the 3D — hardware working, or a player who is winning.
#   s6     the bed the close sits on. It has to still be moving under the lockup.
# ⚠ `clock-late` is in the library and is in NO shot list. It measures luma 19 —
# a small digital display in an otherwise black room — so it is not a dark shot
# but an empty one, and `no-hours` had a caption sitting over a frame with
# nothing in it. Darkness is fine; nothing is not.
HOOKS = [("gamer-blue", "gamer-glasses"), ("headset-man", "gamer-side"),
         ("coder", "face"), ("purple-man", "hud-face"),
         ("gamer-glasses", "gamer-blue"), ("face", "tired"),
         ("hud-face", "headset-man"), ("gamer-side", "purple-man")]

# film -> (issue A, issue B, payoff, close bed, 3D scene)
PLAN = {
    "months-stuck":    ("defeat",     "cold-stare", "rig",         "tokyo",       "ladder"),
    "four-randoms":    ("rage",       "exhausted",  "lan",         "neon-rain",   "roster"),
    "no-hours":        ("clock-moon", "exhausted",  "typing",      "night-drive", "run"),
    "week-gone":       ("defeat2",    "rage2",      "mouse-rgb",   "rain-bokeh",  "meter"),
    "want-it-more":    ("rage2",      "cold-stare", "kb-rgb",      "corridor",    "wall"),
    "in-queue":        ("exhausted",  "clock-moon", "monitors",    "night-drive", "run"),
    "ten-games":       ("defeat",     "tired",      "typing",      "tokyo",       "meter"),
    "duo-gone":        ("desk",       "cold-stare", "lan",         "neon-rain",   "roster"),
    "smurf-lobby":     ("rage",       "defeat",     "rig",         "corridor",    "wall"),
    "season-clock":    ("clock-moon", "defeat2",    "typing",      "city-above",  "run"),
    "promo-game":      ("rage2",      "defeat",     "mouse-rgb",   "rain-bokeh",  "wall"),
    "mmr-wall":        ("cold-stare", "exhausted",  "kb-dark",     "corridor",    "wall"),
    "friends-above":   ("defeat2",    "phone-man",  "lan",         "tokyo",       "ladder"),
    "two-am":          ("clock-moon", "tired",      "kb-rgb",      "night-drive", "ladder"),
    "not-fun":         ("exhausted",  "desk",       "mouse-warm",  "rain-grey",   "shard"),
    "wrong-server":    ("rain-glass", "cold-stare", "racks",       "city-above",  "run"),
    "one-division":    ("defeat",     "rage2",      "kb-blue",     "tokyo",       "meter"),
    "fresh-account":   ("desk",       "phone-glow", "monitors",    "corridor",    "shard"),
    "count-the-hours": ("clock-moon", "exhausted",  "typing",      "night-drive", "meter"),
    "is-it-safe":      ("cold-stare", "kb-dark",    "racks",       "rain-glass",  "shard"),
    "watch-every-game":("phone-man",  "phone-glow", "monitors",    "neon-rain",   "roster"),
    "your-login":      ("kb-dark",    "cold-stare", "fan",         "corridor",    "shard"),
    "until-claimed":   ("defeat2",    "phone-man",  "typing",      "rain-bokeh",  "shard"),
    "days-not-months": ("cold-stare", "rage2",      "rig",         "night-drive", "run"),
    "who-plays-it":    ("cold-stare", "defeat",     "lan",         "city-above",  "roster"),
    "pick-the-name":   ("phone-glow", "exhausted",  "monitors",    "tokyo",       "roster"),
    "pause-any-time":  ("desk",       "tired",      "mouse-rgb",   "rain-grey",   "ladder"),
    "just-wins":       ("rage2",      "defeat2",    "kb-rgb",      "rain-bokeh",  "meter"),
    "learn-it-after":  ("exhausted",  "cold-stare", "typing",      "corridor",    "ladder"),
    "name-the-rank":   ("defeat",     "phone-man",  "headset-man", "tokyo",       "ladder"),
}
ORDER = list(PLAN)


def shots(name):
    h = HOOKS[ORDER.index(name) % len(HOOKS)]
    a, b, pay, bed, _scene = PLAN[name]
    return [h[0], h[1], a, b, pay, bed]


# ── captions ─────────────────────────────────────────────────────────────────
# Shorter wordings for lines whose slot is under the reading floor. A caption is
# a HEADLINE, not a transcript: the voice carries the sentence and the card
# carries the one phrase worth reading off a muted autoplay.
SHORT = {
 "You have been the same rank since the season opened.": ("Same rank all season.", ""),
 "A Master player takes the account and moves it.": ("A Master player moves it.", ""),
 "Your region, your own hours, your own login.": ("Your region. Your hours.", ""),
 "You do nothing except stop playing for a few days.": ("You do nothing.", ""),
 "Your rank is decided by four people you never met.": ("Four strangers decide your rank.", ""),
 "One of them goes AFK and the hour is gone.": ("One goes AFK. Hour gone.", ""),
 "We put one Master player in that seat instead.": ("One Master in that seat.", ""),
 "He plays your account, in your region, at your normal hours.": ("Your account. Your hours.", ""),
 "No coaching, no theory. The games get won.": ("The games get won.", ""),
 "Climbing takes a hundred hours you do not have.": ("A hundred hours you do not have.", ""),
 "Work, then class, then one game before sleep.": ("One game before sleep.", ""),
 "So somebody else plays the hundred hours.": ("Somebody else plays them.", ""),
 "A verified Master player, on your account, in your region.": ("Master. Your region.", ""),
 "You get the days back and keep the rank.": ("Keep the rank. Get days back.", ""),
 "Five days of climbing. One night of losing.": ("Five days up. One night down.", ""),
 "Back where you started, and tired of it.": ("Back where you started.", ""),
 "We do not have bad weeks. We have a win rate.": ("We do not have bad weeks.", ""),
 "Every booster on the board plays above sixty-two percent.": ("Every booster is above 62%.", ""),
 "Below that and they come off the roster.": ("Below that, off the roster.", ""),
 "The more you want the rank, the worse you play.": ("Wanting it makes you worse.", ""),
 "You know it is tilt. It still happens every night.": ("You know it is tilt.", ""),
 "A booster does not tilt on your account.": ("He does not tilt.", ""),
 "He plays your games cold, in your normal hours.": ("He plays them cold.", ""),
 "Same login, same region, no transfer.": ("Same login. No transfer.", ""),
 "Twelve minutes in queue. Thirty-five in the game.": ("12 in queue. 35 in game.", ""),
 "Four of those a night gets you almost nowhere.": ("Four a night. Nowhere.", ""),
 "He sits in it. You do not.": ("He sits in it.", ""),
 "Watch the rank move while you do something else.": ("Watch it move.", ""),
 "Ten placement games decide your whole season.": ("Ten games decide the season.", ""),
 "Lose six of them and you spend months paying for it.": ("Lose six. Pay for months.", ""),
 "Let a Master player take the placements.": ("A Master places it.", ""),
 "On your account, your region, your own hours.": ("Your account. Your hours.", ""),
 "You start the season where you should have started.": ("Start where you should.", ""),
 "Your duo stopped playing in the middle of the climb.": ("Your duo stopped playing.", ""),
 "Solo queue is not the same and you know it.": ("Solo queue is not the same.", ""),
 "We duo beside you, or we take the account and climb it.": ("We duo, or we climb it.", ""),
 "Both ways are on the site, both priced before you pay.": ("Both priced before you pay.", ""),
 "Pick the one that fits your week.": ("Pick what fits.", ""),
 "Half the lobby is a smurf on a fresh account.": ("Half the lobby is a smurf.", ""),
 "Your rank says one thing, your games say another.": ("Your games say otherwise.", ""),
 "Then let somebody of that level play yours.": ("Play at that level.", ""),
 "Every booster on our roster is Master or above.": ("Every booster is Master+.", ""),
 "Your account, your region, your own hours.": ("Your account. Your hours.", ""),
 "At this rate the reward tier is out of reach.": ("The reward tier is gone.", ""),
 "A Master player can do in days what you have left.": ("Days, not weeks.", ""),
 "Same account, same region, delivery date shown before you pay.": ("Delivery date before you pay.", ""),
 "You watch the rank move instead of the clock.": ("Watch the rank, not the clock.", ""),
 "You get to the promotion game every time.": ("You reach the promo every time.", ""),
 "And every time it is the one you lose.": ("And every time you lose it.", ""),
 "A booster does not play the promo differently.": ("He plays it the same.", ""),
 "That is the whole reason he wins it.": ("That is why.", ""),
 "Your login, your region, nothing changed on the account.": ("Nothing changes on the account.", ""),
 "You win a game, you get fifteen. You lose one, you drop twenty.": ("Win 15. Lose 20.", ""),
 "That is not a skill problem, that is a wall.": ("That is a wall.", ""),
 "Boosting is how the wall gets broken.": ("The wall gets broken.", ""),
 "A Master player plays until the rating moves back up.": ("He plays until it moves.", ""),
 "Your account, your hours, no transfer.": ("Your account. No transfer.", ""),
 "Your friends are two divisions above you now.": ("Your friends moved up.", ""),
 "They queue without you because you drag the lobby down.": ("They queue without you.", ""),
 "A few days of boosting puts you back in the group.": ("A few days puts you back.", ""),
 "Master or above, your region, your own hours.": ("Master+. Your region.", ""),
 "You keep the account you have always played.": ("Keep your account.", ""),
 "The only time you get to play is after midnight.": ("You only play after midnight.", ""),
 "Tired games are losing games. You already know.": ("Tired games are losing games.", ""),
 "A Master player, in your region, on your own account.": ("Master. Your account.", ""),
 "You wake up and the rank has moved.": ("Wake up. It moved.", ""),
 "Now it is a job you are losing at.": ("Now it is a job.", ""),
 "Take the grind out and keep the game.": ("Take the grind out.", ""),
 "We climb it, you come back for the part you enjoy.": ("We climb. You play.", ""),
 "You play on a server that is nowhere near you.": ("Your server is nowhere near you.", ""),
 "Every fight is decided before your screen catches up.": ("Decided before you see it.", ""),
 "Pick the server at checkout and that is where it is played.": ("Pick the server at checkout.", ""),
 "Same account, same login, nothing moved.": ("Same account. Nothing moved.", ""),
 "You are one division off the rank you actually want.": ("One division off.", ""),
 "And you have been one division off for a month.": ("For a month.", ""),
 "That is a few days of work for a Master player.": ("Days of work for a Master.", ""),
 "Priced per division before you pay a thing.": ("Priced per division.", ""),
 "You made a new account and never levelled it.": ("You never levelled it.", ""),
 "It is sitting there, unranked, going nowhere.": ("Unranked. Going nowhere.", ""),
 "Buy one that is already ranked, or have yours placed.": ("Buy one ranked, or place yours.", ""),
 "Both are on the site with the price on the card.": ("Price on the card.", ""),
 "An account arrives the moment the payment clears.": ("It arrives when you pay.", ""),
 "Work out how many hours that climb takes you.": ("Count the hours it takes.", ""),
 "Then work out what those hours are worth.": ("Then what they are worth.", ""),
 "A Master player does it in a fraction of them.": ("He does it in days.", ""),
 "The price and the delivery date are both on the page.": ("Price and date on the page.", ""),
 "Nothing changes about your account.": ("Nothing changes.", ""),
 "The first thing you want to know is whether it is safe.": ("Is it safe?", ""),
 "It is the right question to ask.": ("A fair question.", ""),
 "We play from your region, in your normal hours.": ("Your region. Your hours.", ""),
 "No purchases, no password changes, no settings touched.": ("Nothing touched.", ""),
 "And we say plainly it is against the game's terms.": ("It is against the terms. We say so.", ""),
 "You do not want to hand your account over and hope.": ("You do not want to just hope.", ""),
 "You want to see what is being played on it.": ("You want to see it.", ""),
 "So your booster shares his screen while he plays.": ("He shares his screen.", ""),
 "Every game, live, from your phone.": ("Every game. Live.", ""),
 "Tick it at checkout. It costs nothing.": ("Tick it. It is free.", ""),
 "You have played the same account for years.": ("Years on one account.", ""),
 "You are not transferring it to anybody.": ("Not handing it over.", ""),
 "You do not have to. It never leaves your hands.": ("It never leaves your hands.", ""),
 "We play it in your region, at your normal hours.": ("Your region. Your hours.", ""),
 "Change the password the day it is finished.": ("Change the password after.", ""),
 "You have been burned by a site like this before.": ("You have been burned before.", ""),
 "Paid, waited, and nothing happened.": ("Paid. Nothing happened.", ""),
 "Your money is refundable until a booster claims the order.": ("Refundable until it is claimed.", ""),
 "If nobody claims it in a day, it refunds itself.": ("Unclaimed in a day? Refunded.", ""),
 "That is written on the guarantee page, not in an email.": ("It is on the guarantee page.", ""),
 "What you are doing in months is a few days of work.": ("Your months are his days.", ""),
 "That is the whole difference between you and a Master player.": ("That is the difference.", ""),
 "Pick the rank you want and read the delivery date.": ("Read the delivery date.", ""),
 "It is quoted before you pay, not after.": ("Quoted before you pay.", ""),
 "Past that date, you get credited.": ("Past it, you get credited.", ""),
 "You want to know who actually sits down at your account.": ("Who actually plays it?", ""),
 "Not a name on a website. A player.": ("Not a name. A player.", ""),
 "Their win rate, their game, their peak rank are all on the page.": ("Win rate and peak, on the page.", ""),
 "Open the roster and read them before you order.": ("Read the roster first.", ""),
 "You do not want whoever happens to be free.": ("Not whoever is free.", ""),
 "You want the one with the best record.": ("The best record.", ""),
 "Open the roster and pick him by name.": ("Pick him by name.", ""),
 "It costs nothing extra to choose.": ("Choosing is free.", ""),
 "He plays your account, your region, your own hours.": ("Your account. Your hours.", ""),
 "Some nights you want to play your own account.": ("Some nights you want it.", ""),
 "An order running should not take that away.": ("An order should not stop you.", ""),
 "Pause it from the dashboard and play.": ("Pause it and play.", ""),
 "Pausing is free and it resumes the same night.": ("Free. Resumes the same night.", ""),
 "You do not need a whole climb.": ("Not a whole climb.", ""),
 "You need a few games to go your way.": ("Just a few games.", ""),
 "Buy net wins instead of divisions.": ("Buy wins, not divisions.", ""),
 "One to five games, priced per game before you pay.": ("One to five, priced per game.", ""),
 "Getting carried is not the same as getting better.": ("Carried is not better.", ""),
 "You already know that, and it is a fair objection.": ("It is a fair objection.", ""),
 "So we sell both. The climb, and the coaching.": ("We sell both.", ""),
 "The same Master players who take orders take sessions.": ("The same players coach.", ""),
 "Get to the rank, then learn how to hold it.": ("Reach it, then hold it.", ""),
 "Say the rank out loud. The one you actually want.": ("Say the rank out loud.", ""),
 "Not the one you tell people you are happy with.": ("Not the one you settle.", ""),
 "Put it in the configurator and read the price.": ("Read the price.", ""),
 "Master or above plays it, in your region, at your own hours.": ("Master+ plays it.", ""),
 "Refundable until a booster claims the order.": ("Refundable until claimed.", ""),
}


# The payoff line (index 6) and a handful of others. Its slot is the shortest in
# the film — it sits between the last solution line and the brand — so it is the
# one card that has to be a phrase rather than a sentence.
SHORT.update({
 "Hundreds of games. The number never moves.": ("The number never moves.", ""),
 "Open the client on the rank you were trying to reach.": ("The rank you wanted.", ""),
 "The same four strangers, and you still climb.": ("Same strangers. You still climb.", ""),
 "Rank up without giving up your week.": ("Keep your week.", ""),
 "Your account, played by somebody who wins.": ("Played by somebody who wins.", ""),
 "You come back when the climbing is done.": ("Come back after.", ""),
 "Hand the queue to a Master player.": ("He takes it.", ""),
 "The queue was never the fun part.": ("No more queue.", ""),
 "Place where you belong, not where the ten games put you.": ("Place where you belong.", ""),
 "Get a duo who actually turns up.": ("A duo who shows.", ""),
 "Stop being the easiest player in the game.": ("Stop being the easiest win.", ""),
 "The season ends in a few weeks.": ("The season is ending.", ""),
 "End the season on the rank you wanted.": ("End it higher.", ""),
 "Get through the game you keep losing.": ("Win that game.", ""),
 "Get through the rank the system parked you at.": ("Get past the wall.", ""),
 "Get back in your friends' lobby.": ("Their lobby again.", ""),
 "Somebody else plays while you sleep.": ("He plays. You sleep.", ""),
 "Sleep through the grind.": ("Sleep through the grind.", ""),
 "You used to play this game for fun.": ("It was fun once.", ""),
 "Play it because you want to again.": ("Want to again.", ""),
 "We play from your region, not ours.": ("We play from your region.", ""),
 "Climb on a connection that works.": ("Climb on your server.", ""),
 "Close the last division this week.": ("Close it this week.", ""),
 "Start where you want to start.": ("Start ranked.", ""),
 "Buy the hours back.": ("Buy the hours back.", ""),
 "Read the guarantee page before you order anything.": ("Read the guarantee first.", ""),
 "Watch your own climb happen.": ("Watch your climb.", ""),
 "Keep the account. Move the rank.": ("Keep it. Move it.", ""),
 "Order with the money still yours.": ("The money stays yours.", ""),
 "Measure the climb in days.": ("In days.", ""),
 "Know who is playing before he plays.": ("Know him before he plays.", ""),
 "Choose the player who takes your order.": ("Choose who takes it.", ""),
 "Stop it whenever you want to play.": ("Stop it whenever.", ""),
 "Buy the games you keep losing.": ("Buy those games.", ""),
 "Climb now, learn it after.": ("Climb now. Learn after.", ""),
 "Name the rank and go and get it.": ("Go and get it.", ""),
})


def dur(clip):
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0",
                          "-show_entries", "stream=duration", "-of", "csv=p=0",
                          os.path.join(FOOTAGE, clip + ".mp4")],
                         capture_output=True, text=True).stdout.strip()
    return float(out.split(",")[0])


def floor(main, sub):
    """The renderer's reading floor for what is on screen: 0.5s + 0.3s a word."""
    return 0.5 + 0.3 * len((main + " " + sub).split())


def schedule(Ls, total):
    """The cut points, and the <video> window covering each footage slot.

    Seven cuts. Index 4 is THE 3D ACT and has no video behind it; the other six
    are footage. The window opens 0.5s early so the clip is decoded and warm at
    the cut, and closes 0.3s after the next one."""
    cuts = [0.0,
            Ls[0] + (Ls[1] - Ls[0]) * 0.58,   # a second look at the man, mid-hook
            Ls[1] - 0.12,                     # issue, first line
            Ls[2] - 0.12,                     # issue, second line
            Ls[3] - 0.12,                     # ⚠ 3D IN — the turn to the answer
            Ls[6] - 0.12,                     # ⚠ 3D OUT — back to a person
            Ls[7] - 0.30]                     # the bed the close sits on
    edges = cuts + [total]
    wins = []
    for i, c in enumerate(cuts):
        if i == 4:
            wins.append(None)
            continue
        start = max(0.0, c - 0.5)
        wins.append((round(c, 3), round(start, 3), round(edges[i + 1] + 0.3 - start, 3)))
    c, s, _d = wins[-1]
    wins[-1] = (c, s, round(total - s, 3))
    return cuts, wins


def fit(lines, Ls, tEnd, flashes=()):
    """The caption cards: text, in and out, with every one readable in its slot.

    ⚠ A CARD MAY NOT RISE INSIDE A FLASH. The two media changes each carry one,
    and lines 3 and 6 land on exactly those instants — so the card was fading up
    through a white lift, which is unreadable, and which the contrast pass never
    catches because it samples frames rather than transitions."""
    out, bad = [], []
    for n in range(1, 7):
        line = lines[n]
        main, sub = SHORT.get(line, (line, ""))
        tin = Ls[n] - 0.1
        for f in flashes:
            if f - 0.05 <= tin < f + 0.26:
                tin = f + 0.26
        tout = (Ls[n + 1] if n < 6 else tEnd) - 0.3
        # ⚠ A SLOT UNDER 1.5s GETS NO CARD AT ALL, and only the payoff line (6)
        # may take that exit. Its slot is the shortest in the film — it sits
        # between the last solution line and the brand lockup — and on the
        # fastest takes it is 1.2s, under the reading floor for even a
        # three-word phrase. The honest answer there is nothing on screen: the
        # voice still says the line, the lockup arrives a beat later, and a
        # two-word stub nobody can finish is worse than clean footage. Every
        # other line must fit or the build fails, so this cannot become a quiet
        # escape hatch for a caption that is merely too long.
        if n == 6 and tout - tin < 1.5:
            out.append(None)
            continue
        if floor(main, sub) > tout - tin:
            bad.append('  %r\n    %.2fs on screen, needs %.2fs — a SHORT entry of at '
                       'most %d words.' % (line, tout - tin, floor(main, sub),
                                           int((tout - tin - 0.5) / 0.3)))
        out.append((main, sub, round(tin, 3), round(tout, 3)))
    if bad:
        sys.exit('cards that cannot be read in their slot:\n' + '\n'.join(bad))
    return out


def build(name):
    sys.path.insert(0, FILMS_DIR)
    from scripts import FILMS
    F = FILMS[name]
    proj = os.path.join(FILMS_DIR, name)
    tj = os.path.join(proj, "assets", "timing.js")
    if not os.path.exists(tj):
        sys.exit("no %s — run build_film.py %s --new first (it records the take)." % (tj, name))
    t = io.open(tj, encoding="utf-8").read()
    vo = json.loads(t[t.index("{"):t.rindex(";")])
    Ls = [l["start"] for l in vo["lines"]]
    total = vo["total"]
    clips = shots(name)

    cuts, wins = schedule(Ls, total)
    # ⚠ THE VIDEOS ARE NUMBERED CONTIGUOUSLY, s1..s6, and their cut list leaves the
    # 3D act out entirely. The first version numbered them by SLOT, so the ids ran
    # s1 s2 s3 s4 _ s6 s7 and the cut loop reached for a "#s5" that does not exist —
    # which left s4 lit underneath the whole second half, decoding, and relied on
    # paint order to hide it. The act's own in and out are T3IN/T3OUT; nothing else
    # in the timeline needs to know the slot it occupied.
    vcuts = [c for i, c in enumerate(cuts) if wins[i] is not None]
    vwins = [w for w in wins if w is not None]
    vid, css, bad = [], [], []
    for n, (c, (_cut, start, d)) in enumerate(zip(clips, vwins), 1):
        have = dur(c)
        if have < d + 0.15:
            bad.append("  s%d %-13s needs %.2fs, clip is %.2fs" % (n, c, d, have))
        vid.append('      <video id="s%d" class="shot clip" src="assets/fx/%s.mp4"%s muted '
                   'data-start="%s" data-duration="%s"></video>'
                   % (n, c, " " * max(0, 13 - len(c)), start, d))
        if c in CROP:
            css.append("      #s%d { object-position: %s 50%%; }" % (n, CROP[c]))
    if bad:
        sys.exit("%s: a clip is shorter than the slot it was given —\n%s"
                 % (name, "\n".join(bad)))

    caps, times = [], []
    for i, card in enumerate(fit(F["lines"], Ls, Ls[7], (cuts[4], cuts[5])), 1):
        if card is None:
            continue
        main, sub, tin, tout = card
        caps.append('      <div id="c%d" class="cap abs%s">%s%s</div>'
                    % (i, " long" if len(main) > 42 else "",
                       main, "<small>%s</small>" % sub if sub else ""))
        times.append('["#c%d", %s, %s]' % (i, tin, tout))

    # ── the 3D act ───────────────────────────────────────────────────────────
    t0, t1 = cuts[4], cuts[5]
    kind = PLAN[name][4]
    objects, update, camera = scenes3d.build(kind, t0, t1 - t0)
    mod = stage3d.module(objects, update, camera, fog="0.016", embers=320)
    io.open(os.path.join(proj, "assets", "scene3d.js"), "w", encoding="utf-8").write(mod)

    shell = io.open(os.path.join(HERE, "shell.html"), encoding="utf-8").read()
    html = (shell.replace("<!--SHOTS-->", "\n".join(vid))
                 .replace("<!--CROPS-->", "\n".join(css))
                 .replace("<!--CAPS-->", "\n".join(caps))
                 .replace("<!--CAPTIMES-->", ", ".join(times))
                 # ⚠ Emitted as a LITERAL, never recomputed in JS from the same rule:
                 # the <video> windows in the markup were sized around exactly these
                 # numbers, and two copies of one derivation is what put three
                 # seconds of black frame under a caption in batch 4.
                 .replace("<!--CUTS-->", ", ".join("%.3f" % c for c in vcuts))
                 .replace("__T3DIN__", "%.3f" % t0)
                 .replace("__T3DOUT__", "%.3f" % t1)
                 .replace("__TOTAL__", str(total))
                 .replace("__SCENE__", kind)
                 .replace("__TITLE__", F["title"]))
    io.open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(html)

    import shutil
    fx = os.path.join(proj, "assets", "fx")
    os.makedirs(fx, exist_ok=True)
    for f in os.listdir(fx):
        if f.endswith(".mp4") and f[:-4] not in clips:
            os.remove(os.path.join(fx, f))
    for c in set(clips):
        if not os.path.exists(os.path.join(fx, c + ".mp4")):
            shutil.copy(os.path.join(FOOTAGE, c + ".mp4"), os.path.join(fx, c + ".mp4"))
    print("%-18s %d shots + %-6s 3D %.1fs  of %.2fs"
          % (name, len(clips), kind, t1 - t0, total))


if __name__ == "__main__":
    for nm in (sys.argv[1:] or ORDER):
        build(nm)
