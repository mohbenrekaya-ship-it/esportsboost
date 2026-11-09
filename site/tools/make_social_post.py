#!/usr/bin/env python3
"""Feed images for Instagram and Facebook, drawn from the site's own brand data.

    <venv-with-Pillow> python3 site/tools/make_social_post.py

Writes into site/assets-out/social/:

    post-climb-1350.png   1080x1350  the portrait feed post (IG's best reach)
    post-climb-1080.png   1080x1080  the square, for the Facebook feed
    story-climb-1920.png  1080x1920  the 9:16 story / Reel cover

⚠ NOTHING HERE IS TYPED THAT THE SITE CAN QUOTE. The shard geometry is read out
of `art.favicon()` the way make_social_icon.py reads it, the ladder is a real
game's `tiers`, every rung is tinted with `D.tier_color()` — the same table the
rank plates, the live feed and the checkout climb line read — and the floor
price is `pricing.quote()` over every rung of every ladder. A second copy of any
of those is how an ad comes to advertise a figure the checkout does not charge.

⚠ WHAT IT DELIBERATELY DOES NOT SAY, and why each one is a rule rather than a
preference (see "Placeholder data" in CLAUDE.md):
  - no review score and no review count   — REVIEW_DIST is invented
  - no client count and no roster size    — STATS is invented
  - no "faster/cheaper than anyone else"  — D.STREAM_CLAIM_VERIFIED is False,
    and a comparative claim is falsifiable by one competitor
  - no bundle discount                    — bundles are off the storefront
The guarantees it DOES print are the contractual ones the site already states
publicly, which is the only kind of claim an ad should carry.

Developer script — never part of a build or a deploy.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SITE, "src"))

import art                                                     # noqa: E402
import data as D                                               # noqa: E402
import pricing as P                                            # noqa: E402

try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    sys.exit("needs Pillow:  python3 -m pip install Pillow")

OUT = os.path.join(SITE, "assets-out", "social")
F_DIR = "/System/Library/Fonts/Supplemental/"
F_HEAD = F_DIR + "Arial Black.ttf"
F_BOLD = F_DIR + "Arial Bold.ttf"
F_BODY = F_DIR + "Arial.ttf"

EMBER, EMBER_LIT = (0xFF, 0x4A, 0x1F), (0xFF, 0xB0, 0x46)
INK, INK_2, INK_3 = (0xF4, 0xF1, 0xEE), (0xB9, 0xB2, 0xAC), (0x8A, 0x83, 0x7E)
GOOD = (0x5F, 0xC9, 0x8A)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(path, size):
    return ImageFont.truetype(path, size)


def shard(size):
    """The mark, read from art.favicon() — never re-drawn. Same rule as
    make_social_icon.py: the site has ONE mark."""
    d = re.search(r'<path d="([^"]+)"', art.favicon()).group(1)
    n = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", d)]
    pts = list(zip(n[0::2], n[1::2]))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    k = float(size) / h
    poly = [((x - min(xs)) * k, (y - min(ys)) * k) for x, y in pts]
    img = Image.new("RGBA", (int(w * k) + 1, size), (0, 0, 0, 0))
    grad = Image.new("RGBA", img.size)
    g = ImageDraw.Draw(grad)
    for y in range(img.size[1]):
        t = y / float(max(1, img.size[1] - 1))
        g.line([(0, y), (img.size[0], y)],
               fill=tuple(int(a + (b - a) * t)
                          for a, b in zip(EMBER_LIT, (0xFF, 0x3D, 0x0F))) + (255,))
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    img.paste(grad, (0, 0), m)
    return img


def ground(w, h):
    """The site's ground, warmed toward the ember at the foot — `.hero-a` reads
    this way and the post has to look like the page the click lands on."""
    bg = hexc(art.BG)
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    warm = (0x18, 0x0C, 0x07)
    for y in range(h):
        t = (y / float(h - 1)) ** 1.5
        d.line([(0, y), (w, y)],
               fill=tuple(int(a + (b - a) * t) for a, b in zip(bg, warm)))
    # one ember glow, blurred — the page's own light source
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([w * 0.08, h * 0.44, w * 0.92, h * 0.86], fill=(0x3A, 0x12, 0x05))
    glow = glow.filter(ImageFilter.GaussianBlur(w // 7))
    return Image.blend(img, Image.blend(img, glow, 0.0), 0.0) if False else \
        Image.fromarray(__import__("numpy").clip(
            __import__("numpy").asarray(img, dtype=int)
            + __import__("numpy").asarray(glow, dtype=int), 0, 255).astype("uint8"))


def lockup(img, x, y, mark_h, label_size):
    m = shard(mark_h)
    img.paste(m, (x, y), m)
    d = ImageDraw.Draw(img)
    fb = font(F_BOLD, label_size)
    tx = x + m.size[0] + int(mark_h * 0.42)
    ty = y + (mark_h - label_size) // 2 - int(label_size * 0.12)
    d.text((tx, ty), "esports", font=fb, fill=INK)
    w = d.textlength("esports", font=fb)
    d.text((tx + w, ty), "boost", font=fb, fill=EMBER)
    return ty


def ladder(img, cx, y, total_w, bar_h, gap, tiers, game):
    """The climb, in the site's own tier colours. The bars grow because the
    thing being sold is the climb, not a list of ranks."""
    d = ImageDraw.Draw(img)
    n = len(tiers)
    bw = (total_w - gap * (n - 1)) / float(n)
    x = cx - total_w / 2.0
    for i, t in enumerate(tiers):
        col = hexc(D.tier_color(game, t))
        grow = 0.40 + 0.60 * (i / float(n - 1))
        h = bar_h * grow
        top = y + (bar_h - h)
        d.rounded_rectangle([x, top, x + bw, y + bar_h],
                            radius=int(bw * 0.18), fill=col)
        x += bw + gap
    return y + bar_h


def chips(img, cx, y, lines, size, pad):
    d = ImageDraw.Draw(img)
    f = font(F_BOLD, size)
    for text in lines:
        tw = d.textlength(text, font=f)
        bw = tw + pad * 2 + size * 1.9
        x = cx - bw / 2.0
        d.rounded_rectangle([x, y, x + bw, y + size + pad * 1.5],
                            radius=int((size + pad * 1.5) / 2),
                            fill=(0x16, 0x12, 0x10),
                            outline=(0x2E, 0x26, 0x21), width=2)
        # tick
        ty = y + (size + pad * 1.5) / 2
        tx = x + pad + size * 0.35
        d.line([(tx - size * 0.22, ty), (tx - size * 0.06, ty + size * 0.19),
                (tx + size * 0.26, ty - size * 0.24)], fill=GOOD,
               width=max(3, size // 7), joint="curve")
        d.text((x + pad + size * 1.25, y + pad * 0.72), text, font=f, fill=INK_2)
        y += size + pad * 1.5 + pad * 0.62
    return y


def fit(draw, lines, path, start, max_w):
    """Largest size at which the LONGEST line still fits the measure.

    Measured, never assumed: "THE RANK IS YOURS." at a typed 96px overflowed a
    1080 canvas on both edges, and a headline that runs off the frame is the one
    defect nobody forgives in a feed. Any copy change re-fits itself.
    """
    size = start
    while size > 24:
        f = font(path, size)
        if max(draw.textlength(l, font=f) for l in lines) <= max_w:
            return f
        size -= 2
    return font(path, 24)


def compose(w, h, headline, sub, floor, tiers, game):
    """Draw the block, then FIT IT TO THE FRAME.

    ⚠ The three sizes are not the same shape, and a layout measured against the
    1080x1350 portrait overflows the 1:1 square — "FROM $3" was pushed clean off
    the bottom edge, under the domain line. So the vertical metrics are searched
    rather than typed: the largest scale at which the whole block fits between
    the lockup and the domain wins. The story (1080x1920) has room to spare and
    simply lands on 1.0.
    """
    img = ground(w, h)
    d = ImageDraw.Draw(img)
    cx = w / 2.0
    s = w / 1080.0
    measure = w - int(112 * s)

    lockup(img, int(72 * s), int(74 * s), int(54 * s), int(40 * s))
    top, bottom = int(170 * s), h - int(150 * s)
    avail = bottom - top

    def metrics(vs):
        v = s * vs
        m = {
            "fh": fit(d, headline, F_HEAD, int(104 * v), measure),
            "fs": fit(d, sub, F_BODY, int(35 * v), measure),
            "fl": font(F_BOLD, int(27 * v)),
            "fp": font(F_HEAD, int(50 * v)),
            "chip_s": int(29 * v), "chip_p": int(21 * v),
            "bar_h": int(132 * v),
            "g1": int(42 * v), "g2": int(52 * v), "g3": int(26 * v),
            "g4": int(44 * v), "g5": int(26 * v),
        }
        m["block"] = (m["fh"].size * 1.08 * len(headline) + m["g1"]
                      + m["fs"].size * 1.42 * len(sub) + m["g2"]
                      + m["bar_h"] + m["g3"] + m["fl"].size + m["g4"]
                      + (m["chip_s"] + m["chip_p"] * 1.5
                         + m["chip_p"] * 0.62) * 3
                      + m["g5"] + m["fp"].size)
        return m

    m = metrics(1.0)
    for vs in (1.0, 0.94, 0.88, 0.82, 0.76, 0.70, 0.64, 0.58):
        m = metrics(vs)
        if m["block"] <= avail:
            break

    y = top + max(0, (avail - m["block"]) / 2.0)
    for line in headline:
        d.text((cx - d.textlength(line, font=m["fh"]) / 2, y), line,
               font=m["fh"], fill=INK)
        y += m["fh"].size * 1.08
    y += m["g1"]
    for line in sub:
        d.text((cx - d.textlength(line, font=m["fs"]) / 2, y), line,
               font=m["fs"], fill=INK_3)
        y += m["fs"].size * 1.42

    y = ladder(img, cx, y + m["g2"], int(860 * s), m["bar_h"], int(12 * s),
               tiers, game)

    lab = "%s  \u2192  %s" % (tiers[0].upper(), tiers[-1].upper())
    d.text((cx - d.textlength(lab, font=m["fl"]) / 2, y + m["g3"]), lab,
           font=m["fl"], fill=INK_3)

    y = chips(img, cx, y + m["g3"] + m["fl"].size + m["g4"],
              ["Finished, or refunded",
               "Money back until a booster claims it",
               "Nobody sees your name"], m["chip_s"], m["chip_p"])

    txt = "FROM $%d" % floor
    d.text((cx - d.textlength(txt, font=m["fp"]) / 2, y + m["g5"]), txt,
           font=m["fp"], fill=EMBER)

    fd = font(F_BOLD, int(31 * s))
    dom = "esportsboost.com"
    d.text((cx - d.textlength(dom, font=fd) / 2, h - int(96 * s)), dom,
           font=fd, fill=INK_2)
    return img



def hsl(h, sat, lig):
    """The game accent, from data.py's own `hue`. The catalogue tints its cards
    `hsl(var(--h) ...)` off exactly this number, so a title re-tinted on the site
    is re-tinted here with no second colour table to keep in step."""
    import colorsys
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, lig, sat)
    return (int(r * 255), int(g * 255), int(b * 255))


def game_grid(img, cx, y, total_w, games, size, pad, cols=3):
    """The nine titles, each led by its own hue. This is the whole point of the
    catalogue variant: one ladder's rung names (IRON, MASTER) say League to
    anyone who plays League and nothing at all to anyone who does not."""
    d = ImageDraw.Draw(img)
    f = font(F_BOLD, size)
    rows = (len(games) + cols - 1) // cols
    gap = int(size * 0.55)
    cw = (total_w - gap * (cols - 1)) / float(cols)
    ch = size + pad * 1.6
    for i, g in enumerate(games):
        r, c = divmod(i, cols)
        x = cx - total_w / 2.0 + c * (cw + gap)
        yy = y + r * (ch + gap * 0.72)
        d.rounded_rectangle([x, yy, x + cw, yy + ch], radius=int(ch * 0.28),
                            fill=(0x17, 0x13, 0x11),
                            outline=(0x2C, 0x24, 0x20), width=2)
        dot = hsl(g.get("hue", 20), 0.58, 0.58)
        dr = size * 0.26
        d.ellipse([x + pad * 0.9, yy + ch / 2 - dr, x + pad * 0.9 + dr * 2,
                   yy + ch / 2 + dr], fill=dot)
        name = g["name"]
        tf = f
        avail = cw - pad * 0.9 - dr * 2 - pad * 1.1
        sz = size
        while sz > 14 and d.textlength(name, font=tf) > avail:
            sz -= 1
            tf = font(F_BOLD, sz)
        d.text((x + pad * 0.9 + dr * 2 + pad * 0.6,
                yy + ch / 2 - sz * 0.62), name, font=tf, fill=INK_2)
    return y + rows * ch + (rows - 1) * gap * 0.72


def compose_titles(w, h, headline, sub, floor, games):
    """The catalogue post: every title we sell, not one ladder."""
    img = ground(w, h)
    d = ImageDraw.Draw(img)
    cx, s = w / 2.0, w / 1080.0
    measure = w - int(112 * s)
    lockup(img, int(72 * s), int(74 * s), int(54 * s), int(40 * s))
    top, bottom = int(170 * s), h - int(150 * s)
    avail = bottom - top
    rows = (len(games) + 2) // 3

    def metrics(vs):
        v = s * vs
        m = {"fh": fit(d, headline, F_HEAD, int(104 * v), measure),
             "fs": fit(d, sub, F_BODY, int(35 * v), measure),
             "fp": font(F_HEAD, int(50 * v)),
             "gsize": int(27 * v), "gpad": int(19 * v),
             "chip_s": int(28 * v), "chip_p": int(20 * v),
             "g1": int(42 * v), "g2": int(54 * v), "g3": int(52 * v),
             "g4": int(26 * v)}
        gh = m["gsize"] + m["gpad"] * 1.6
        m["grid_h"] = rows * gh + (rows - 1) * m["gsize"] * 0.55 * 0.72
        m["block"] = (m["fh"].size * 1.08 * len(headline) + m["g1"]
                      + m["fs"].size * 1.42 * len(sub) + m["g2"]
                      + m["grid_h"] + m["g3"]
                      + (m["chip_s"] + m["chip_p"] * 1.5
                         + m["chip_p"] * 0.62) * 2
                      + m["g4"] + m["fp"].size)
        return m

    for vs in (1.0, 0.94, 0.88, 0.82, 0.76, 0.70, 0.64, 0.58, 0.52):
        m = metrics(vs)
        if m["block"] <= avail:
            break

    y = top + max(0, (avail - m["block"]) / 2.0)
    for line in headline:
        d.text((cx - d.textlength(line, font=m["fh"]) / 2, y), line,
               font=m["fh"], fill=INK)
        y += m["fh"].size * 1.08
    y += m["g1"]
    for line in sub:
        d.text((cx - d.textlength(line, font=m["fs"]) / 2, y), line,
               font=m["fs"], fill=INK_3)
        y += m["fs"].size * 1.42

    y = game_grid(img, cx, y + m["g2"], int(880 * s), games,
                  m["gsize"], m["gpad"])

    y = chips(img, cx, y + m["g3"],
              ["Finished, or refunded", "Nobody sees your name"],
              m["chip_s"], m["chip_p"])

    txt = "FROM $%d" % floor
    d.text((cx - d.textlength(txt, font=m["fp"]) / 2, y + m["g4"]), txt,
           font=m["fp"], fill=EMBER)
    fd = font(F_BOLD, int(31 * s))
    dom = "esportsboost.com"
    d.text((cx - d.textlength(dom, font=fd) / 2, h - int(96 * s)), dom,
           font=fd, fill=INK_2)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    game = [g for g in D.GAMES if "League" in g["name"]][0]
    tiers = game["tiers"]
    floor = min(q for q in (
        P.quote({"service": "division", "game": g["name"],
                 "from": g["ladder"][i], "to": g["ladder"][i + 1],
                 "mode": "Solo", "addons": []})["total"]
        for g in D.GAMES for i in range(len(g["ladder"]) - 1)) if q)

    head = ["THE RANK IS YOURS.", "THE GRIND ISN'T."]
    sub = ["Verified boosters climb it for you.",
           "Watch it happen live, from your phone."]
    # The catalogue line counts D.GAMES rather than spelling a number, so a
    # tenth title cannot leave the post advertising nine.
    tsub = ["%s titles. One vetted roster." % len(D.GAMES),
            "Watch your booster play, live from your phone."]

    for name, w, h in (("post-climb-1350.png", 1080, 1350),
                       ("post-climb-1080.png", 1080, 1080),
                       ("story-climb-1920.png", 1080, 1920)):
        p = os.path.join(OUT, name)
        compose(w, h, head, sub, floor, tiers, game).save(p)
        print("->", os.path.relpath(p, SITE), "%dx%d" % (w, h))

    for name, w, h in (("post-titles-1350.png", 1080, 1350),
                       ("post-titles-1080.png", 1080, 1080),
                       ("story-titles-1920.png", 1080, 1920)):
        p = os.path.join(OUT, name)
        compose_titles(w, h, head, tsub, floor, D.GAMES).save(p)
        print("->", os.path.relpath(p, SITE), "%dx%d" % (w, h))


if __name__ == "__main__":
    main()
