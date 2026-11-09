#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Write one batch-4 film's index.html. The picture is REAL FOOTAGE, nothing else.

    <venv> build_film.py <name> --new      # the take -> assets/timing.js
    <venv> _batch4/make4.py <name>         # this: the shot list -> index.html
    cd <name> && npx hyperframes check     # 0 errors AND 0 warnings
    <venv> build_film.py <name> --render

⚠ WHAT MAKES THIS BATCH DIFFERENT FROM THE THREE BEFORE IT IS THE MEDIUM, and the
medium is the only thing that was ever being asked for. Batch 3 was 3D; batches 1
and 2 were motion graphics. Here nothing is drawn: every frame is licensed stock
of a real person, a real room or real hardware, and the only authored pixels are
the type and the grade. The brand's own ember and its typeface are UNCHANGED —
that is not a style axis and never was.

⚠ THE CUTS ARE COMPUTED FROM THE VOICE, SO THE CLIP WINDOWS MUST BE TOO. A
<video>'s data-start/data-duration is static HTML; the opacity cut that actually
shows it is computed at runtime from the take. Hand-type the first and the second
moves under it, and the failure is a BLACK FRAME under a caption that every check
passes — three seconds of the first film in this batch were exactly that. So both
come out of `windows()` below, off one list of cut times, and a clip too short for
the slot it was given FAILS THE BUILD instead of holding its last frame.
"""
import io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILMS_DIR = os.path.dirname(HERE)
FOOTAGE = os.path.join(FILMS_DIR, "_footage")
FFPROBE = os.path.join(FILMS_DIR, "bin", "ffprobe")

# ── Where each clip is cropped ────────────────────────────────────────────────
# ⚠ A 16:9 source in a 9:16 frame is cropped HORIZONTALLY: it scales by height, so
# a 1920-wide frame keeps only its middle ~607px and object-position's Y does
# nothing at all. Anything whose subject is off to one side needs an anchor here or
# the frame lands between it — the hook's eye-behind-glasses crops to the bridge of
# the nose on the default. One anchor per CLIP, not per film, so a clip looks the
# same wherever it is used.
CROP = {
    "eyes": "31%", "tired": "42%", "her-screen": "62%", "thinking": "58%",
    "thinking2": "58%", "mouse-rgb": "42%", "mouse-warm": "45%", "old-tv": "52%",
    "train": "58%", "rain-bokeh": "45%",
}

# ── The shot lists ────────────────────────────────────────────────────────────
# ⚠ A KEY HERE MUST NOT BE A FILM THAT ALREADY EXISTS. `build_film.py --new` is a
# no-op on a directory that is already there, so a reused name runs the OLD film's
# sfx.py against the NEW take and this generator then overwrites its index.html.
# `teammates`, `placements` and `five-wins` are films 9, 6 and 8 from batches 1-2;
# batch 4's are four-strangers, the-placements and just-the-wins for that reason.
# Eight shots a film: one for the hook, one per spoken line, one for the close.
# ⚠ The CLOSE (s8) gets the longest slot of the eight — roughly Ls[8] back to
# Ls[7], about 7.5s — so it needs a clip of at least ~8s. `street` is 6.8s and
# failed the build in seven films before this was understood; `desk` (5.2s) and
# `mouse-warm` (5.2s) only ever fit a mid slot. The guard in build() is what
# catches it, and it fails rather than holding a last frame.
# Chosen so no two films open on the same picture — the complaint that killed the
# first batch was that twenty films looked like one, and with a shared shell the
# shot list is the ONLY thing carrying a film's identity.
SHOTS = {
 'late-night':   ["eyes","tired","mouse-rgb","kb-rgb","racks","phone-glow","bed-phone","tokyo"],
 'demo-order':   ["desk","kb-blue","mouse-warm","kb-rgb","phone-hands","phone-glow","lan","tokyo"],
 'the-queue':    ["desk","lan","kb-blue","mouse-rgb","face","racks","phone-glow","city-above"],
 'four-strangers':["lan","face2","tired","her-screen","kb-rgb","phone-hands","coder","tokyo"],
 'the-hours':    ["clock-late","thinking","kb-dark","asleep","clock-moon","racks","phone-glow","night-lake"],
 'watch-it':     ["phone-glow","eyes","phone-hands","kb-rgb","bed-phone2","mouse-rgb","train","tokyo"],
 'same-rank':    ["her-screen","kb-type","thinking2","mouse-warm","face","desk","phone-glow","corridor"],
 'no-deposit':   ["desk","phone-hands","kb-blue","mouse-warm","phone-glow","racks","lan","tokyo"],
 'your-account': ["racks","corridor","kb-type","fan","face","kb-dark","phone-glow","city-above"],
 'one-tilt':     ["tired","mouse-rgb","kb-dark","face2","thinking","rain-glass","phone-glow","rain-bokeh"],
 'before-reset': ["city-above","clock-moon","desk","kb-rgb","lan","phone-hands","street","tokyo"],
 'the-price':    ["phone-hands","desk","kb-blue","phone-glow","mouse-warm","coder","racks","corridor"],
 'master-player':["kb-rgb","lan","coder","mouse-rgb","kb-blue","face","phone-glow","tokyo"],
 'the-duo':      ["lan","mouse-rgb","kb-blue","face2","kb-rgb","phone-hands","desk","city-above"],
 'the-placements':["kb-type","face","clock-late","mouse-warm","racks","phone-glow","bed-lying","night-lake"],
 'just-the-wins': ["mouse-warm","kb-dark","old-tv","mouse-rgb","phone-glow","kb-blue","desk","tokyo"],
 'the-commute':  ["train","phone-glow","tokyo","phone-hands","rain-bokeh","bed-phone2","street","night-lake"],
 'the-grind':    ["kb-dark","fan","clock-late","tired","racks","mouse-rgb","phone-glow","city-above"],
 'refund':       ["thinking2","phone-hands","desk","phone-glow","clock-late","racks","kb-blue","corridor"],
 'tonight':      ["night-lake","desk","kb-rgb","phone-glow","racks","bed-phone","street","tokyo"],
}

# A caption that reads better split than the sentence does. Everything else is
# derived from the spoken line, because a card that paraphrases the voice-over is
# a card the viewer has to reconcile with what they are hearing.
# ⚠ THE CARD IS NOT ALWAYS THE WHOLE SPOKEN LINE. A caption has to be readable in
# the gap before the next line starts, and the renderer's own floor is 0.5s plus
# 0.3s a word. A line delivered fast gives its card less time than its own words
# need — which `check` reports as `line_unread`, and which a viewer experiences as
# a card that leaves mid-sentence. Two ways out, in this order:
#   SHORT   a terser card for a long line. The voice still says the whole thing.
#   merge   two short lines share one card, which is what a pair like
#           "you pick where you are / where you want to be" wanted anyway.
# fit() applies both and FAILS THE BUILD if a card still does not fit, naming the
# word budget — so this is settled when the film is written, not at check time.
SHORT = {
    # before-reset
    "The season ends whether you got there or not.": ("The season ends.", "whether you got there"),
    "Whatever you are sitting at now is what gets written down.": ("Where you sit now", "is what gets written"),
    "And what gets written down is where you start the next one.": ("That is where you start", "the next season"),
    "There is still time to not finish here.": ("There is still time.", ""),
    "Watch every game of it from your phone.": ("Watch it from your phone.", ""),
    # demo-order
    "And the price is on screen before you pay anything.": ("The price is on screen", "before you pay"),
    "Money back until somebody claims it.": ("Money back until claimed.", ""),
    # four-strangers
    "One of them is going to lose it for you tonight.": ("One of them loses it.", "tonight"),
    "Every game, you get four strangers and no say in it.": ("Four strangers every game.", "and no say in it"),
    "Watch every game of it from your phone while it happens.": ("Watch it live.", "from your phone"),
    "Money back until one of them takes it.": ("Money back until claimed.", ""),
    # just-the-wins
    "You do not always need a whole tier.": ("Not always a whole tier.", ""),
    "Sometimes it is five wins and you are through.": ("Sometimes it is five wins.", ""),
    "Watch every one of them live while it happens.": ("Watch every one of them.", "live"),
    "Then take the account back and keep going.": ("Then take it back.", ""),
    # late-night
    "Wake up where you were trying to get to.": ("Wake up there.", ""),
    # master-player
    "You should know who is actually going to play it.": ("Who actually plays it.", ""),
    "Every booster on the roster is ranked above what they sell.": ("Ranked above what they sell.", ""),
    "You can see their win rate and their last orders before you pick one.": ("See their win rate", "and their last orders"),
    "Or let the board give you whoever is free right now.": ("Or take whoever is free.", ""),
    "Either way, you watch them play it live.": ("You watch them play.", "live"),
    # no-deposit
    "You pick two ranks and the price is on screen.": ("Pick two ranks.", "the price is on screen"),
    "And it is refunded in full until a booster claims the order.": ("Refunded in full", "until a booster claims it"),
    "Nobody takes your money and goes quiet.": ("Nobody goes quiet.", ""),
    "Watch every game of it live while it runs.": ("Watch every game of it.", "live"),
    # one-tilt
    "One bad night costs you a week of climbing.": ("One bad night.", "costs a week"),
    "Somebody at the rank above yours does not tilt on your account.": ("Somebody above your rank", "does not tilt"),
    "Hand it over for a night and watch it live.": ("Hand it over tonight.", ""),
    "Come back to the rank instead of the run.": ("Come back to the rank.", ""),
    # refund
    "Your money is refunded in full until a booster claims the order.": ("Refunded in full", "until a booster claims it"),
    "If nobody takes it in twenty four hours, it comes back on its own.": ("Nobody takes it in a day?", "it comes back"),
    "That is the whole risk of trying this.": ("That is the whole risk.", ""),
    # same-rank
    "You finished last season exactly where you started it.": ("You finished where you started.", ""),
    "The ladder does not care how much you played.": ("The ladder does not care.", ""),
    "So stop paying it in evenings.": ("Stop paying in evenings.", ""),
    # the-commute
    "The boost does not need you at the desk.": ("No desk needed.", ""),
    "It runs while you are on the train.": ("It runs anyway.", ""),
    "Open your phone and you are watching the game being played.": ("Open your phone.", "and watch the game"),
    "You get home to a rank instead of to a queue.": ("Get home to a rank.", ""),
    # the-duo
    "You do not have to hand the account over at all.": ("You keep the account.", ""),
    "Duo queue means they play alongside you.": ("They play alongside you.", ""),
    "You climb, and you watch how somebody better plays your role.": ("You climb, and you watch", "how it is done"),
    "Pick solo or duo on the same screen.": ("Solo or duo.", "same screen"),
    # the-grind
    "Two hundred games is what that tier usually costs.": ("Two hundred games a tier.", ""),
    "At forty minutes each, you already know what that is in evenings.": ("Forty minutes each.", "you know what that is"),
    "So buy the time back from somebody who has it.": ("So buy the time back.", ""),
    "And every game of it on your phone, live.": ("Every game on your phone.", "live"),
    # the-hours
    "Count the hours you have already put into this rank.": ("Count the hours.", "not the games"),
    "Now ask what the next tier is going to cost you.": ("Now ask what the next costs.", ""),
    "You spend the evening somewhere else.": ("Spend the evening elsewhere.", ""),
    # the-placements
    "Placements decide the next six months of your queue.": ("Placements decide six months.", ""),
    "So do not play them tired at one in the morning.": ("Do not play them tired.", ""),
    "Buy the placements and have them played properly, on your account.": ("Buy the placements.", "played properly, on your account"),
    "Start the season where you should have started it.": ("Start where you should.", ""),
    # the-price
    "Most of these sites make you ask what it costs.": ("Most sites make you ask.", ""),
    "Ours puts it on the screen before you type an email.": ("Ours puts it on screen.", "before any email"),
    "And it is refunded until a booster takes the order.": ("Refunded until somebody takes it.", ""),
    # the-queue
    "You have been in this queue longer than the last game took.": ("Longer in queue", "than the game took"),
    "None of it moves the number you actually care about.": ("None of it moves the rank.", ""),
    "Hand the climb to somebody who only plays this rank.": ("Hand it to somebody better.", ""),
    # tonight
    "You can be at the next rank before the weekend.": ("Next rank by the weekend.", ""),
    "The price is on screen and the booster starts tonight.": ("Price on screen.", "booster starts tonight"),
    "Watch every game of it live from wherever you are.": ("Watch every game of it.", "live"),
    "And money back until somebody claims it.": ("Money back until claimed.", ""),
    # watch-it
    "Here is the part nobody else gives you.": ("Nobody else gives you this.", ""),
    # your-account
    "Played in your normal hours, not in a twenty hour block.": ("Played in your normal hours.", ""),
    "And you are watching the whole thing from your phone.": ("And you are watching it.", ""),
}
MERGE = {
    "You pick where you are.": ("You pick where you are.", "and where you want to be"),
}

SPLIT = {
    "It is one in the morning and you are still in queue.": ("One in the morning.", "and you are still in queue"),
    "Four games. Three losses. The same rank you woke up at.": ("Four games. Three losses.", "the same rank you woke up at"),
    "Same account. Your region. Your own hours.": ("Same account. Your region.", "your own hours"),
    "And you can watch every game of it, live, from your phone.": ("Watch every game of it, live.", "from your phone"),
    "Wake up where you were trying to get to.": ("Wake up where you were", "trying to get to"),
}


def dur(clip):
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0",
                          "-show_entries", "stream=duration", "-of", "csv=p=0",
                          os.path.join(FOOTAGE, clip + ".mp4")],
                         capture_output=True, text=True).stdout.strip()
    return float(out.split(",")[0])


def floor(main, sub):
    """The renderer's reading floor for what is on screen: 0.5s + 0.3s a word."""
    return 0.5 + 0.3 * len((main + " " + sub).split())


def card(line):
    """(main, sub) for one spoken line. Sub is the tail clause, set smaller."""
    if line in SPLIT:
        return SPLIT[line]
    body = line.rstrip(".")
    for sep in (", and ", ". ", " — "):
        if sep in body:
            a, b = body.split(sep, 1)
            if 12 <= len(a) <= 46 and len(b) <= 42:
                return (a.rstrip(".") + ".", b[0].lower() + b[1:])
    return (line, "")


def fit(lines, Ls, tEnd):
    """The caption cards: text, in and out, with every one readable in its slot.

    A card is up just before its line and gone just before the next, so two are
    never on screen together. Where that slot is under the reading floor the card
    is shortened (SHORT) or absorbs the next line (MERGE); a card that still does
    not fit fails the build rather than shipping a sentence nobody can finish."""
    out, bad, n = [], [], 1
    while n <= 6:
        line = lines[n]
        main, sub = card(line)
        tin = Ls[n] - 0.1
        tout = (Ls[n + 1] if n < 6 else tEnd) - 0.3
        if floor(main, sub) > tout - tin:
            if line in MERGE and n < 6:            # one card over two lines
                main, sub = MERGE[line]
                tout = (Ls[n + 2] if n + 1 < 6 else tEnd) - 0.3
                n += 1
            elif line in SHORT:                    # say it in fewer words
                main, sub = SHORT[line]
        if floor(main, sub) > tout - tin:
            sub = ""                               # last resort: drop the clause
        if floor(main, sub) > tout - tin:
            # Collect every one rather than stopping at the first: a film is edited
            # once, not six times, and the budgets are only comparable side by side.
            bad.append('  %r\n    %.2fs on screen, needs %.2fs — SHORT entry of at '
                       'most %d words, or MERGE with the next line.'
                       % (line, tout - tin, floor(main, sub),
                          int((tout - tin - 0.5) / 0.3)))
        out.append((main, sub, round(tin, 3), round(tout, 3)))
        n += 1
    if bad:
        sys.exit('cards that cannot be read in their slot:\n' + '\n'.join(bad))
    return out


def windows(Ls, total):
    """When each of the eight shots is CUT TO, and the <video> window covering it.

    Returns [(cut_at, start, duration)]. The window opens 0.5s early so the clip
    is decoded and warm at the cut, and closes 0.3s after the next cut."""
    cuts = [0.0] + [Ls[i] - 0.12 for i in range(1, 7)] + [Ls[7] - 0.30]
    edges = cuts + [total]
    out = []
    for i, c in enumerate(cuts):
        start = max(0.0, c - 0.5)
        out.append((round(c, 3), round(start, 3), round(edges[i + 1] + 0.3 - start, 3)))
    out[-1] = (out[-1][0], out[-1][1], round(total - out[-1][1], 3))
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
    clips = SHOTS[name]
    assert len(clips) == 8, (name, len(clips))

    win = windows(Ls, total)
    vid, css, bad = [], [], []
    for i, (c, (cut, start, d)) in enumerate(zip(clips, win), 1):
        have = dur(c)
        if have < d + 0.15:
            bad.append("  s%d %-12s needs %.2fs, clip is %.2fs" % (i, c, d, have))
        vid.append('      <video id="s%d" class="shot clip" src="assets/fx/%s.mp4"%s muted '
                   'data-start="%s" data-duration="%s"></video>'
                   % (i, c, " " * max(0, 12 - len(c)), start, d))
        if c in CROP:
            css.append("      #s%d { object-position: %s 50%%; }" % (i, CROP[c]))
    if bad:
        # Holding a last frame for a second reads as a stall, and the viewer cannot
        # tell it from a broken render. Fail instead.
        sys.exit("%s: a clip is shorter than the slot it was given —\n%s" % (name, "\n".join(bad)))

    caps, times = [], []
    for i, (main, sub, tin, tout) in enumerate(fit(F["lines"], Ls, Ls[7]), 1):
        caps.append('      <div id="c%d" class="cap abs%s">%s%s</div>'
                    % (i, " long" if len(main) > 42 else "",
                       main, "<small>%s</small>" % sub if sub else ""))
        times.append('["#c%d", %s, %s]' % (i, tin, tout))

    shell = io.open(os.path.join(HERE, "shell.html"), encoding="utf-8").read()
    html = (shell.replace("<!--SHOTS-->", "\n".join(vid))
                 .replace("<!--CROPS-->", "\n".join(css))
                 .replace("<!--CAPS-->", "\n".join(caps))
                 # ⚠ The cut times are emitted as a LITERAL, not recomputed in JS from
                 # the same rule. Two copies of one derivation is precisely what put a
                 # black frame in the first film of this batch; the window in the HTML
                 # and the opacity cut in the timeline now come from one call.
                 .replace("<!--CAPTIMES-->", ", ".join(times))
                 .replace("<!--CUTS-->", ", ".join("%.3f" % c for c, _s, _d in win))
                 .replace("__TOTAL__", str(total))
                 .replace("__TITLE__", F["title"]))
    io.open(os.path.join(proj, "index.html"), "w", encoding="utf-8").write(html)
    # Each film carries its own copy of only the clips it uses — a project that
    # pulled from a shared folder would break the moment one was re-cut.
    import shutil
    fx = os.path.join(proj, "assets", "fx")
    os.makedirs(fx, exist_ok=True)
    for f in os.listdir(fx):
        if f.endswith(".mp4") and f[:-4] not in clips:
            os.remove(os.path.join(fx, f))
    for c in set(clips):
        if not os.path.exists(os.path.join(fx, c + ".mp4")):
            shutil.copy(os.path.join(FOOTAGE, c + ".mp4"), os.path.join(fx, c + ".mp4"))
    print("%-14s %d shots, %.2fs" % (name, len(clips), total))


if __name__ == "__main__":
    for n in (sys.argv[1:] or sorted(SHOTS)):
        build(n)
