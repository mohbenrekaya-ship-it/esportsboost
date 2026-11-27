#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Put real game logos into `assets-in/_logos/`, where the build picks them up.

`art.scene()` inlines a logo from `assets-in/_logos/<slug>.(svg|png|jpg|jpeg|webp)`
over the glow on that game's key art and band, and `art.emblem()` whitens it for
the feed thumbnails. A game with no file there falls back to a WORDMARK — its own
name set in the same slot — so nothing is broken without one; the logo is simply
the better version of the same thing.

The friction this removes is naming. The build matches on the SLUG, not on the
game's name, so a file downloaded as "Tekken 8 logo (1).svg" does nothing until
it is renamed `tekken-8.svg`. This matches a folder of downloads against the
catalogue and puts each one where the build will find it.

    python3 site/tools/logo_import.py                      # what is missing
    python3 site/tools/logo_import.py --dir ~/Downloads --dry-run
    python3 site/tools/logo_import.py --dir ~/Downloads
    python3 site/tools/logo_import.py -f logo.svg --slug tekken-8
    python3 site/tools/logo_import.py --remove tekken-8

⚠ WHAT THIS DOES NOT DECIDE. A game's logo is its publisher's trademark, and
this script neither fetches one nor judges whether you may use it — it only
files what you already have. Two things worth knowing before filling all 32:

  * `art.logo_uri()`'s own docstring says these were "fetched for an academic
    (non-commercial) project". This site takes payments through Stripe, so that
    justification does not describe it. Identifying a game you sell a service
    for is ordinary nominative use and is the operator's call; the note is stale
    and should not be read as cover.
  * Meta and Google reject ads carrying publisher IP without a rights grant, and
    that risks the AD ACCOUNT rather than just the asset. The films notes in
    CLAUDE.md say the same. Logos on your own site and logos in a paid ad are
    different decisions.

Prefer SVG: it is inlined as a nested vector and stays sharp at any density,
where a raster is rasterised once and goes soft on the game-page hero.
"""
import argparse
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src")
LOGOS = os.path.join(HERE, "..", "assets-in", "_logos")
sys.path.insert(0, SRC)

import data as D                                             # noqa: E402

# The order the build tries, best first — art.logo_uri()'s own list.
EXTS = (".svg", ".png", ".jpg", ".jpeg", ".webp")
MAX_BYTES = 2 * 1024 * 1024      # a logo this big is a screenshot, not a mark


def norm(s):
    """Lower-case, letters and digits only — so 'Tekken 8 logo (1).svg',
    'tekken8' and 'Tekken-8' all reduce to the same key."""
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def catalogue():
    """[(slug, name, short, publisher)] for every game the site sells."""
    return [(g["slug"], g["name"], g.get("short", ""),
             D.PUBLISHERS.get(g["slug"], "")) for g in D.GAMES]


def installed(slug):
    """The path of the logo currently filed for `slug`, or None."""
    for ext in EXTS:
        p = os.path.join(LOGOS, slug + ext)
        if os.path.isfile(p) and os.path.getsize(p) > 0:
            return p
    return None


def inspect(path):
    """(ok, note) — cheap sanity checks, not a validator. The point is to catch
    the three things that produce a silently broken card: an empty file, an SVG
    with no intrinsic size (it inlines into a nested <svg> and collapses), and
    an SVG that pulls a bitmap off the network at render time."""
    try:
        size = os.path.getsize(path)
    except OSError as e:
        return False, "unreadable (%s)" % e
    if size == 0:
        return False, "empty file"
    if size > MAX_BYTES:
        return False, "%.1f MB — too big for a logo, is this a screenshot?" % (size / 1024.0 / 1024)
    if path.lower().endswith(".svg"):
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                head = f.read(8000)
        except OSError as e:
            return False, "unreadable (%s)" % e
        if "<svg" not in head:
            return False, "not an SVG despite the extension"
        if "viewBox" not in head and not re.search(r'\bwidth\s*=', head):
            return False, "no viewBox and no width — it will collapse when inlined"
        if re.search(r'(href|src)\s*=\s*["\']https?://', head):
            return True, "warning: references a remote file; the build inlines "\
                         "the source, so that part will not render"
    return True, ""


def match(filename, cat):
    """Resolve a downloaded filename to a slug, or (None, reason).

    Exact keys first — slug, name, short code — then a unique containment, so
    "tekken8logo" finds tekken-8 while something matching two games is reported
    rather than guessed at. A wrong guess here files a logo under another game,
    which is worse than not filing it.
    """
    base = os.path.splitext(os.path.basename(filename))[0]
    # A browser's duplicate counter — "foo (1)", "foo-2" — before normalising,
    # while the brackets are still there to recognise it by. Done first because
    # afterwards it is indistinguishable from the 8 in "tekken8".
    base = re.sub(r"[\s._-]*\(\d+\)\s*$", "", base)
    stem = norm(base)
    if not stem:
        return None, "no usable name"
    # The words every download carries, which would otherwise defeat an exact key.
    for junk in ("logo", "logotype", "wordmark", "vector", "official", "transparent"):
        stem = stem.replace(junk, "")
    if not stem:
        return None, "nothing left after stripping 'logo' and friends"

    exact = {}
    for slug, name, short, _pub in cat:
        for key in (slug, name, short):
            k = norm(key)
            if k:
                exact.setdefault(k, set()).add(slug)
    if stem in exact and len(exact[stem]) == 1:
        return next(iter(exact[stem])), ""

    hits = {slug for key, slugs in exact.items() if key and (key in stem or stem in key)
            for slug in slugs}
    if len(hits) == 1:
        return next(iter(hits)), ""
    if len(hits) > 1:
        return None, "matches %d games (%s) — rename it to <slug>.svg" % (
            len(hits), ", ".join(sorted(hits)[:4]))
    return None, "no game in the catalogue matches it"


def cmd_status(cat):
    have = [(s, n) for s, n, _sh, _p in cat if installed(s)]
    miss = [(s, n, p) for s, n, _sh, p in cat if not installed(s)]
    print("%d of %d games have a real logo; %d fall back to a wordmark.\n"
          % (len(have), len(cat), len(miss)))
    if have:
        print("filed:")
        for slug, name in have:
            path = installed(slug)
            kind = "vector" if path.endswith(".svg") else "raster"
            ok, note = inspect(path)
            flag = "" if ok and not note else "   <-- " + note
            print("  %-28s %-26s %s %5.0f KB%s"
                  % (os.path.basename(path), name[:25], kind,
                     os.path.getsize(path) / 1024.0, flag))
        print()
    if miss:
        print("missing — drop a file named exactly this into assets-in/_logos/:")
        for slug, name, pub in miss:
            print("  %-30s %-27s %s" % (slug + ".svg", name[:26], pub))
    return 0


def install(src, slug, dry):
    ok, note = inspect(src)
    if not ok:
        print("  SKIP  %-26s %s" % (os.path.basename(src), note))
        return False
    ext = os.path.splitext(src)[1].lower()
    if ext not in EXTS:
        print("  SKIP  %-26s %s is not a format the build reads (%s)"
              % (os.path.basename(src), ext or "no extension", " ".join(EXTS)))
        return False
    dest = os.path.join(LOGOS, slug + ext)
    was = installed(slug)
    verb, done_verb = ("replace", "replaced") if was else ("add", "added")
    if dry:
        print("  %-7s %-24s -> %s%s" % (verb, os.path.basename(src), slug + ext,
                                        "   (" + note + ")" if note else ""))
        return True
    # A slug may already hold a different extension; the build takes the first
    # it finds, so leaving both would make the winner depend on EXTS order.
    for other in EXTS:
        p = os.path.join(LOGOS, slug + other)
        if other != ext and os.path.isfile(p):
            os.remove(p)
    shutil.copyfile(src, dest)
    print("  %-8s %-24s -> %s%s" % (done_verb, os.path.basename(src), slug + ext,
                                     "   (" + note + ")" if note else ""))
    return True


def cmd_dir(folder, cat, dry):
    if not os.path.isdir(folder):
        print("No such folder: %s" % folder)
        return 1
    files = sorted(f for f in os.listdir(folder)
                   if os.path.splitext(f)[1].lower() in EXTS)
    if not files:
        print("No image files in %s (looking for %s)" % (folder, " ".join(EXTS)))
        return 1
    print("Scanning %d file(s) in %s%s\n" % (len(files), folder,
                                             "  [dry run]" if dry else ""))
    done, skipped = 0, []
    for f in files:
        slug, why = match(f, cat)
        if not slug:
            skipped.append((f, why))
            continue
        if install(os.path.join(folder, f), slug, dry):
            done += 1
    if skipped:
        print("\nnot matched:")
        for f, why in skipped:
            print("  %-30s %s" % (f[:29], why))
    missing = [s for s, _n, _sh, _p in cat if not installed(s)]
    print("\n%d filed%s. %d game(s) still on a wordmark."
          % (done, " (dry run — nothing written)" if dry else "", len(missing)))
    if done and not dry:
        print("Run `python3 site/build.py` to regenerate the art.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="File real game logos for the build.")
    ap.add_argument("--status", action="store_true", help="what is filed and what is missing (default)")
    ap.add_argument("--dir", help="a folder of downloaded logos to match against the catalogue")
    ap.add_argument("-f", "--file", help="one logo file")
    ap.add_argument("--slug", help="the game slug for -f (required with it)")
    ap.add_argument("--remove", help="drop the logo filed for this slug")
    ap.add_argument("--dry-run", action="store_true", help="say what would happen, write nothing")
    a = ap.parse_args()

    if not os.path.isdir(LOGOS):
        os.makedirs(LOGOS)
    cat = catalogue()

    if a.remove:
        p = installed(a.remove)
        if not p:
            print("Nothing filed for %r." % a.remove)
            return 1
        if a.dry_run:
            print("would remove %s" % os.path.basename(p))
            return 0
        os.remove(p)
        print("removed %s — that game falls back to its wordmark on the next build."
              % os.path.basename(p))
        return 0

    if a.file:
        if not a.slug:
            print("-f needs --slug, so the file is filed under the right game.")
            return 1
        if a.slug not in {s for s, _n, _sh, _p in cat}:
            print("%r is not a game slug. Run --status for the list." % a.slug)
            return 1
        return 0 if install(a.file, a.slug, a.dry_run) else 1

    if a.dir:
        return cmd_dir(a.dir, cat, a.dry_run)

    return cmd_status(cat)


if __name__ == "__main__":
    sys.exit(main())
