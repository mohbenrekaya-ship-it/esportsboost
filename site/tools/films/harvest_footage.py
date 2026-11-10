#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Harvest candidate stock clips for the ad films, and SCREEN THEM BEFORE KEEPING ANY.

    <venv-with-Pillow> python3 harvest_footage.py            # fetch, screen, write the sheet
    <venv-with-Pillow> python3 harvest_footage.py --keep a,b  # promote survivors into _footage/

⚠ THIS EXISTS BECAUSE fetch_footage.py TRUSTED THE QUERY. One clip per keyword,
named after the keyword, is a file called `screen-glow.mp4` holding a green-screen
CLOCK, a `keyboard-rgb.mp4` holding a PIANO and a `neon.mp4` holding an AI galaxy —
all three shipped into a film before anybody looked. A stock search engine returns
what the words match, not what you meant, so the name on disk is a LABEL, never
evidence. Nothing here is usable until a frame of it has been seen.

So: pull MANY candidates per query, reject the obviously wrong ones by measurement,
and put the survivors on one contact sheet for a human (or an agent with eyes) to
pick from. The screens below are deliberately crude — they throw out the three
failures that recur, and nothing else:

  green screen   a chroma key is a huge, saturated, uniform green area. It is the
                 single most common wrong result for any "screen"/"display" query,
                 because the library is full of keying plates.
  daylight       every film in this campaign is set at night. A bright frame is
                 not a grade away from the brief, it is a different film.
  flat           a near-uniform frame is a logo card, a colour plate or a fade,
                 and carries no subject at all.

It CANNOT screen for subject — a church tower passes every test above. That is
what the sheet is for.

Licence: Pixabay Content License (commercial use, no attribution required), which
is the whole reason this route exists where publisher gameplay does not. Provenance
for every kept clip is written to _footage/credits.json.
"""
import json, os, sys, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "_footage")
CAND = os.path.join(HERE, "_footage", "_candidates")
# films -> tools -> site -> repo root, which is where .env lives (and is gitignored).
ENV = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), ".env")
# ⚠ Pixabay answers the default Python user-agent with 403. It is not rate limiting
# and not the key: send a real one.
UA = "esportsboost-ads/1.0 (+https://www.esportsboost.com)"

# Queries aimed at the ONE place every film in this campaign is set: a dark room,
# at night, with a screen in it. Generic single words ("clock", "neon") are what
# produced the church tower and the galaxy, so every query here is a scene.
# ⚠ PASS 1's QUERIES ARE KEPT BELOW AND ARE NOT WHAT RUNS. They asked for "a dark
# room with a screen in it" and got one: rain on glass, alarm clocks, bedrooms, and
# — because a stock library answers "person" with a woman far more often than not —
# eight clips of WOMEN out of eleven showing a face. The audience for these ads is
# men, so half the library was unusable the moment anyone looked at it as a set
# rather than clip by clip, and the campaign had almost no GAMING in it at all.
#
# A screen cannot test for either fault: gender and "is this a gamer" are both
# subject, and subject is what the contact sheet is for. What the queries CAN do is
# stop asking for the wrong thing. Every query below names a man, or names hardware,
# or names an act that is unmistakably play.
QUERIES_PASS1 = [
    "gaming setup rgb dark", "gamer playing computer night", "esports player",
    "rgb keyboard typing dark", "gaming mouse rgb dark", "gaming headset dark",
    "computer monitor dark room", "pc gaming room neon", "gaming chair desk setup",
    "person using phone in bed at night", "phone screen dark room",
    "city night window rain", "neon light room night", "man looking at screen night",
    "hands typing keyboard night", "dark room screen glow", "server rack lights dark",
    "arcade neon dark", "game controller hands", "late night desk lamp laptop",
    "teenager computer night", "screen reflection glasses", "led strip light dark",
    "alarm clock night bedroom", "person sleeping bed night",
]

QUERIES = [
    # The man at the machine — the hook of every film, and the thing pass 1 lacked.
    "man playing video games", "young man gaming computer", "man gaming headset",
    "boy playing computer game", "man playing video game night",
    "guy gaming pc setup", "man wearing headphones computer",
    "male gamer screen", "man esports gaming",
    # Losing. The problem half: the face and the body language of a bad night.
    "frustrated man computer", "angry gamer", "man stressed computer night",
    "man head in hands desk", "tired man working late night",
    "man rubbing eyes computer", "man disappointed screen",
    # Play, with no face in it — hands and hardware carry the act.
    "hands game controller dark", "playing video game controller close up",
    "gaming keyboard wasd hands", "esports tournament arena",
    "gaming pc rgb build", "graphics card rgb computer",
    "gaming monitor ultrawide dark", "headset microphone gaming desk",
    # The clock running out, and the way back to the machine.
    "man walking night city alone", "man looking at phone street night",
    "man sleeping alarm morning tired",
]

PER_Q = 6                 # candidates pulled per query, before screening
MAX_BYTES = 90 * 1024**2  # a clip bigger than this is a 4K 60s plate, not a shot


def key():
    if not os.path.exists(ENV):
        sys.exit("no .env at %s — PIXABAY_API_KEY lives there (it is gitignored)." % ENV)
    for ln in open(ENV, encoding="utf-8"):
        if ln.strip().startswith("PIXABAY_API_KEY="):
            k = ln.split("=", 1)[1].strip().strip('"').strip("'")
            if k and k != "paste_it_here":
                return k
    sys.exit("PIXABAY_API_KEY is missing or unset in .env")


def get(url):
    return urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60)


def search(k, q, n):
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
        {"key": k, "q": q, "per_page": max(3, n * 3), "safesearch": "true", "order": "popular"})
    try:
        return json.loads(get(url).read().decode("utf-8")).get("hits", [])
    except Exception as e:                       # a dead query must not kill the harvest
        print("  ! %s: %s" % (q, e))
        return []


def pick_file(hit):
    """The smallest rendition at least 1080 on its short side.

    Bigger is not better here: every clip is composited into a 1080x1920 frame and
    cropped, so a 4K plate costs minutes of decode per render for pixels that are
    thrown away."""
    vids = hit.get("videos", {})
    best = None
    for v in vids.values():
        w, h, sz = v.get("width", 0), v.get("height", 0), v.get("size", 0)
        if not v.get("url") or min(w, h) < 1000 or sz > MAX_BYTES:
            continue
        if best is None or sz < best.get("size", 1 << 60):
            best = v
    return best


def screen(path):
    """Measure one frame. Returns (ok, why) — see the module docstring."""
    from PIL import Image
    import subprocess, imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    png = path + ".probe.png"
    subprocess.run([ff, "-v", "error", "-y", "-ss", "1.0", "-i", path,
                    "-frames:v", "1", "-vf", "scale=160:-1", png],
                   capture_output=True)
    if not os.path.exists(png):
        return False, "unreadable"
    im = Image.open(png).convert("RGB")
    px = list(im.getdata())
    os.remove(png)
    n = float(len(px))
    # A chroma key: green clearly dominant AND saturated, over a big share of frame.
    green = sum(1 for r, g, b in px if g > 90 and g > r * 1.45 and g > b * 1.45) / n
    lum = [0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px]
    mean = sum(lum) / n
    var = sum((x - mean) ** 2 for x in lum) / n
    if green > 0.22:
        return False, "green screen (%.0f%%)" % (green * 100)
    if mean > 118:
        return False, "daylight (luma %.0f)" % mean
    if var ** 0.5 < 11:
        return False, "flat (sd %.0f)" % var ** 0.5
    return True, "luma %.0f" % mean


# ── The picks ────────────────────────────────────────────────────────────────
# What survived BEING LOOKED AT, which is the only screen that matters. The key
# is the name the films use; the value is the candidate it came from. Recorded
# here, in the repo, so re-harvesting never means re-judging 146 clips — and so
# that a name on disk finally means what it says.
#
# Chosen against one brief: a dark room, at night, with a screen in it, and a
# person in front of the screen who is losing. The strongest material is the
# half nobody would think to search for — a face lit from below by a monitor —
# rather than the hardware, which any ad can buy.
KEEPERS = {
    # ── THE MAN AT THE MACHINE ───────────────────────────────────────────────
    # ⚠ EVERY FACE IN THIS LIBRARY IS A MAN, AND THAT IS A TARGETING DECISION,
    # not a casting preference. The audience for these ads is men who play ranked;
    # a woman on screen in the first second tells that viewer the ad is not for
    # him, and the first second is all an ad gets. Pass 1 shipped eight clips of
    # women out of the eleven that showed a face — including the one used as the
    # HOOK of all twenty films — because "person"/"someone at a screen" is
    # answered that way by the library, and no measurement in screen() can see it.
    # A clip added here has to have been LOOKED at, and the test is the same one
    # that catches a church tower: is this the person the ad is addressed to.
    "gamer-blue":   "frustrated-232663",  # glasses, screen-blue, looking up at it
    "gamer-glasses":"frustrated-243460",  # the same man, the monitor in the lens
    "gamer-side":   "frustrated-243459",  # profile, the screen itself in frame
    "headset-man":  "man-171598",         # a gaming headset, lit, cinematic
    "purple-man":   "man-36702",          # head down under a purple key
    "hud-face":     "man-83284",          # a face behind a glitching interface
    "coder":        "screen-348042",      # vertical, a terminal
    "face":         "screen-344923",      # vertical, lit from below
    "face2":        "screen-346879",      # the same room, a beat later
    "tired":        "screen-345077",      # rubbing an eye at the monitor
    # ── LOSING ───────────────────────────────────────────────────────────────
    # The problem half of every film. Bought as performance, not as atmosphere:
    # a man putting his hands over his face is the shot the copy is written to.
    "defeat":       "frustrated-345611",  # at the desk, then both hands up
    "defeat2":      "frustrated-345996",  # the same beat, held longer
    "exhausted":    "man-348275",         # rubbing the eyes, hands down
    "rage":         "angry-61294",        # black ground, shouting
    "rage2":        "angry-61299",        # the same man, teeth
    "cold-stare":   "angry-61300",        # the same man, gone quiet
    # ── HANDS AND HARDWARE ───────────────────────────────────────────────────
    "typing":       "gaming-44857",       # macro, hands crossing the keys
    "rig":          "gaming-33093",       # inside the case, a lit fan
    "monitors":     "young-26533",        # a wall of screens in a dark room
    "phone-man":    "man-142641",         # a man's hands on a phone, standing
    "wireframe":    "man-42670",          # a turning wireframe head
    "kb-rgb":       "gaming-180776",      # vertical, purple RGB
    "kb-blue":      "gaming-31806",
    "kb-dark":      "late-90453",         # a hand reaching over keys in the dark
    "kb-type":      "rgb-24527",
    "mouse-rgb":    "gaming-46688",
    "mouse-warm":   "game-336228",
    "fan":          "pc-8064",
    "phone-glow":   "phone-169445",       # a thumb on a bright screen, dark room
    # ── PLACES ───────────────────────────────────────────────────────────────
    "lan":          "gaming-150883",      # a room of machines, teal
    "desk":         "gaming-223892",      # vertical, an empty chair at a lit desk
    "old-tv":       "city-337120",
    "train":        "city-363703",        # neon through a window
    "corridor":     "led-84938",
    "tokyo":        "neon-24603",
    "street":       "pc-21116",
    "city-above":   "gaming-3134",
    "racks":        "server-14906",
    "night-lake":   "teenager-10339",
    "neon-rain":    "man-5278",           # reflected neon, figures crossing
    "night-drive":  "man-12126",          # a street at speed, long lens
    "clock-late":   "alarm-19044",        # a small screen reading the hour
    "clock-moon":   "alarm-8897",
    # ── TEXTURES, for the cuts between ───────────────────────────────────────
    "rain-glass":   "gaming-28236",
    "rain-bokeh":   "neon-11722",
    "rain-grey":    "city-74585",
}

# ⚠ DROPPED ON 2026-11-10, and recorded rather than silently deleted so the same
# clips are not re-promoted by the next pass. All but one are a woman on screen;
# the exception is `phone-hands`, where the hands and the bracelet read as one.
#   eyes, her-screen, thinking, thinking2, bed-phone, bed-phone2, bed-lying,
#   asleep, phone-hands
# `eyes` was the HOOK of all twenty batch-4 films.


def promote():
    """Copy the picks into _footage/ under their real names, and record where
    each came from. The old guessed-at clips are REPLACED, not added to."""
    import shutil
    cand = json.load(open(os.path.join(CAND, "candidates.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    creds = {}
    for name, slug in sorted(KEEPERS.items()):
        src = os.path.join(CAND, slug + ".mp4")
        if not os.path.exists(src):
            print("  ! %s: no candidate %s" % (name, slug)); continue
        shutil.copy(src, os.path.join(OUT, name + ".mp4"))
        creds[name] = dict(cand.get(slug, {}), candidate=slug)
        print("  + %-12s <- %s" % (name, slug))
    json.dump(creds, open(os.path.join(OUT, "credits.json"), "w", encoding="utf-8"),
              indent=2, sort_keys=True)
    # Anything in _footage/ that is not a pick is from the guessed-at first pass.
    for f in sorted(os.listdir(OUT)):
        if f.endswith(".mp4") and f[:-4] not in KEEPERS:
            os.remove(os.path.join(OUT, f)); print("  - %s (first pass, unverified)" % f)
    print("\n%d clips in %s" % (len(creds), OUT))


def main():
    if "--promote" in sys.argv:
        return promote()
    k = key()
    os.makedirs(CAND, exist_ok=True)
    seen, kept = set(), {}
    cp = os.path.join(CAND, "candidates.json")
    if os.path.exists(cp):
        kept = json.load(open(cp, encoding="utf-8"))
        seen = {v["id"] for v in kept.values()}

    for q in QUERIES:
        print(q)
        got = 0
        for hit in search(k, q, PER_Q):
            if got >= PER_Q or hit.get("id") in seen:
                continue
            v = pick_file(hit)
            if not v:
                continue
            slug = "%s-%d" % (q.split()[0], hit["id"])
            dst = os.path.join(CAND, slug + ".mp4")
            if not os.path.exists(dst):
                try:
                    with get(v["url"]) as r, open(dst, "wb") as f:
                        f.write(r.read())
                except Exception as e:
                    print("  ! download %s: %s" % (hit["id"], e)); continue
            ok, why = screen(dst)
            if not ok:
                # ⚠ A half-written or failed download leaves NO file, and screen()
                # reports that as "unreadable" like any other reject — so the
                # cleanup here must tolerate a path that is already gone, or one
                # dead URL ends the whole harvest and loses every candidate
                # gathered since the last write.
                if os.path.exists(dst):
                    os.remove(dst)
                seen.add(hit["id"])
                print("  - %-22s %s" % (slug, why)); continue
            seen.add(hit["id"]); got += 1
            kept[slug] = {"id": hit["id"], "q": q, "page": hit.get("pageURL", ""),
                          "author": hit.get("user", ""), "w": v["width"], "h": v["height"],
                          "licence": "Pixabay Content License", "note": why}
            print("  + %-22s %dx%d  %s" % (slug, v["width"], v["height"], why))
        json.dump(kept, open(cp, "w", encoding="utf-8"), indent=2, sort_keys=True)
    json.dump(kept, open(cp, "w", encoding="utf-8"), indent=2, sort_keys=True)
    print("\n%d candidates in %s" % (len(kept), CAND))


if __name__ == "__main__":
    main()
