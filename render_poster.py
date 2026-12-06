#!/usr/bin/env python3
"""Draw the front page of THE DAILY GLOBE for Sunday 6 December 2026.

A newspaper front page: masthead, one lead story and six boxed stories,
each with a small flat illustration drawn with Pillow primitives.
No photographs, no network, fully deterministic output.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

W, H = 1024, 1024
PAPER = (247, 241, 224)      # warm newsprint
INK = (26, 26, 26)           # near-black
RED = (164, 30, 34)          # headline red
NAVY = (31, 78, 121)         # illustration blue
BLUE = (47, 117, 181)        # lighter blue
GREY = (90, 84, 72)          # footer grey
GREEN = (46, 125, 50)
GOLD = (212, 160, 40)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_spaced(draw, cx, y, text, fnt, fill, tracking=6):
    """Draw text centred on cx with extra letter tracking."""
    widths = [draw.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = cx - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += w + tracking


def tag(draw, x, y, label, fill=INK):
    """Black pill with white label; returns the pill width."""
    fnt = SANS_B(15)
    tw = draw.textlength(label, font=fnt)
    pad, h = 10, 26
    draw.rounded_rectangle([x, y, x + tw + 2 * pad, y + h], radius=4, fill=fill)
    draw.text((x + pad, y + 5), label, font=fnt, fill=PAPER)
    return tw + 2 * pad


def headline_block(draw, x, y, max_w, text, size, leading=None):
    """Draw a wrapped bold serif headline; returns y after the block."""
    fnt = SERIF_B(size)
    leading = leading or int(size * 1.12)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=INK)
        y += leading
    return y


def body_block(draw, x, y, max_w, text, size=19, leading=None):
    """Draw a wrapped sans body; returns y after the block."""
    fnt = SANS(size)
    leading = leading or int(size * 1.32)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=INK)
        y += leading
    return y


# ---------------------------------------------------------------- icons
def icon_jet(d, x, y, s):
    """A fighter jet over waves, with a parachute above."""
    h = int(s * 0.78)
    # parachute canopy, kept clear of the jet below
    px, py = x + s * 0.70, y + 2
    d.pieslice([px - 36, py - 2, px + 36, py + 38], 180, 360, fill=RED)
    d.line([px - 32, py + 34, px, py + 52], fill=INK, width=3)
    d.line([px + 32, py + 34, px, py + 52], fill=INK, width=3)
    d.ellipse([px - 7, py + 50, px + 7, py + 64], fill=INK)
    # jet: fuselage bar, nose cone, tail fin, wing, cockpit
    jx, jy = x + 4, y + 62
    d.rectangle([jx + 18, jy + 12, jx + s * 0.72, jy + 30], fill=NAVY)
    d.polygon([(jx + s * 0.72, jy + 12), (jx + s - 2, jy + 21),
               (jx + s * 0.72, jy + 30)], fill=NAVY)                 # nose
    d.polygon([(jx + 18, jy + 12), (jx + 34, jy - 12),
               (jx + 52, jy + 12)], fill=BLUE)                       # tail fin
    d.polygon([(jx + s * 0.38, jy + 30), (jx + s * 0.50, jy + 52),
               (jx + s * 0.64, jy + 30)], fill=BLUE)                 # wing
    d.ellipse([jx + s * 0.52, jy + 14, jx + s * 0.66, jy + 28], fill=PAPER)
    d.rectangle([jx + 2, jy + 18, jx + 18, jy + 24], fill=RED)        # exhaust
    # waves
    for j, yy in enumerate([y + h - 16, y + h - 4]):
        pts = []
        for k in range(9):
            px2 = x + k * s / 8
            py2 = yy + (6 if k % 2 == 0 else -6)
            pts.append((px2, py2))
        d.line(pts, fill=BLUE if j == 0 else NAVY, width=5, joint="curve")


def icon_firing_squad(d, x, y, s):
    """A flag-draped post: three vertical stripes and a small star."""
    cx = x + s / 2
    d.rectangle([cx - 26, y + 10, cx + 26, y + s * 0.78], fill=NAVY)
    d.rectangle([cx - 26, y + 10, cx - 8, y + s * 0.78], fill=RED)
    d.rectangle([cx + 8, y + 10, cx + 26, y + s * 0.78], fill=RED)
    d.rectangle([cx - 26, y + s * 0.42, cx + 26, y + s * 0.50], fill=PAPER)
    # star
    sx, sy, r = cx, y + 26, 9
    pts = []
    for i in range(10):
        ang = -90 + i * 36
        rr = r if i % 2 == 0 else r * 0.45
        import math
        pts.append((sx + rr * math.cos(math.radians(ang)),
                    sy + rr * math.sin(math.radians(ang))))
    d.polygon(pts, fill=GOLD)


def icon_tunnel(d, x, y, s):
    """A tunnel mouth with smoke and flame."""
    h = int(s * 0.78)
    d.pieslice([x + 4, y + 10, x + s - 4, y + h], 180, 360, fill=NAVY)
    d.rectangle([x + 4, y + h / 2, x + s - 4, y + h], fill=NAVY)
    d.pieslice([x + 22, y + 28, x + s - 22, y + h - 8], 180, 360, fill=INK)
    d.rectangle([x + 22, y + h / 2 + 4, x + s - 22, y + h - 8], fill=INK)
    cx = x + s / 2
    d.polygon([(cx - 18, y + h - 8), (cx - 4, y + h - 46), (cx + 4, y + h - 30),
               (cx + 12, y + h - 56), (cx + 22, y + h - 28), (cx + 16, y + h - 8)],
              fill=RED)
    d.polygon([(cx - 9, y + h - 8), (cx, y + h - 30), (cx + 10, y + h - 8)],
              fill=GOLD)


def icon_mine(d, x, y, s):
    """A mine headframe (tower) over a pit."""
    h = int(s * 0.78)
    d.rectangle([x, y + h - 12, x + s, y + h], fill=INK)               # ground
    cx = x + s / 2
    d.polygon([(cx - 30, y + h - 12), (cx - 16, y + 8), (cx + 16, y + 8),
               (cx + 30, y + h - 12)], outline=NAVY, width=5)
    d.line([cx - 30, y + h - 12, cx + 16, y + 8], fill=NAVY, width=4)
    d.line([cx + 30, y + h - 12, cx - 16, y + 8], fill=NAVY, width=4)
    d.rectangle([cx - 20, y + 4, cx + 20, y + 20], fill=RED)           # wheel house
    d.ellipse([cx - 8, y + 22, cx + 8, y + 38], outline=INK, width=4)
    d.line([cx, y + 38, cx, y + h - 12], fill=INK, width=3)
    d.polygon([(cx - 10, y + h - 12), (cx, y + h - 34), (cx + 10, y + h - 12)],
              fill=GOLD)


def icon_spyglass(d, x, y, s):
    """A magnifying glass over a map strip."""
    h = int(s * 0.78)
    d.rectangle([x + 6, y + h - 26, x + s - 6, y + h - 18], fill=GREEN)
    cx, cy = x + s * 0.42, y + s * 0.32
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=NAVY, width=6)
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], outline=BLUE, width=2)
    d.line([cx + 18, cy + 18, cx + 34, cy + 34], fill=INK, width=7)


def icon_podium(d, x, y, s):
    """A speaker's podium with a microphone."""
    h = int(s * 0.78)
    d.polygon([(x + s * 0.18, y + h - 44), (x + s * 0.82, y + h - 44),
               (x + s * 0.72, y + h), (x + s * 0.28, y + h)], fill=NAVY)
    d.rectangle([x + s * 0.18, y + h - 44, x + s * 0.82, y + h - 32], fill=RED)
    d.line([x + s * 0.56, y + 30, x + s * 0.46, y + h - 38], fill=INK, width=4)
    d.ellipse([x + s * 0.50, y + 18, x + s * 0.64, y + 34], fill=INK)


def icon_rocket(d, x, y, s):
    """A missile arc over a city skyline."""
    h = int(s * 0.78)
    d.rectangle([x + 8, y + h - 30, x + s * 0.34, y + h], fill=NAVY)
    d.rectangle([x + s * 0.38, y + h - 44, x + s * 0.62, y + h], fill=BLUE)
    d.rectangle([x + s * 0.66, y + h - 22, x + s - 8, y + h], fill=NAVY)
    d.rectangle([x, y + h - 6, x + s, y + h], fill=INK)
    # missile with trail
    mx0, my0 = x + s * 0.30, y + 34
    mx1, my1 = x + s * 0.78, y + 8
    d.line([mx0, my0, mx1, my1], fill=RED, width=5)
    d.polygon([(mx1 - 4, my1 - 10), (mx1 + 14, my1 - 2), (mx1 - 2, my1 + 10)],
              fill=RED)
    for i in range(4):
        t = i / 4
        tx = mx0 + (mx1 - mx0) * t
        ty = my0 + (my1 - my0) * t + 8
        d.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], fill=GOLD)


ICONS = {
    "jet": icon_jet,
    "firing_squad": icon_firing_squad,
    "tunnel": icon_tunnel,
    "mine": icon_mine,
    "spyglass": icon_spyglass,
    "podium": icon_podium,
    "rocket": icon_rocket,
}

LEAD = {
    "tag": "LEAD  ·  STRAIT OF HORMUZ",
    "headline": "US jet down over Hormuz; five tankers ablaze",
    "body": ("A US F-16 goes down near Oman and its pilot is rescued by a "
             "drone boat; Iran says it was friendly fire. Five tankers "
             "catch fire in the strait as the US–Iran war rages on."),
    "icon": "jet",
}

STORIES = [
    {
        "tag": "FORT HOOD, TEXAS",
        "headline": "Fort Hood gunman executed by firing squad",
        "body": ("Nidal Hasan dies for the 2009 rampage that killed 13 — "
                 "the first US military execution in 65 years."),
        "icon": "firing_squad",
    },
    {
        "tag": "FUJIAN, CHINA",
        "headline": "Tunnel fire kills 26 in China",
        "body": ("A truck fire traps a bus and 58 vehicles in the Jikeng "
                 "tunnel; 26 people die."),
        "icon": "tunnel",
    },
    {
        "tag": "PAKISTAN",
        "headline": "Mine attack kills eight, hostages die",
        "body": ("Militants hit Barrick's Reko Diq mine; an Australian and "
                 "two South Africans are among the eight dead."),
        "icon": "mine",
    },
    {
        "tag": "DOHA",
        "headline": "MI6: 600,000 Russians killed in Ukraine",
        "body": ("Britain's spy chief puts Russian dead past 600,000, with "
                 "1.6 million casualties in all."),
        "icon": "spyglass",
    },
    {
        "tag": "WASHINGTON",
        "headline": "Trump defends foreign policy at Reagan Library",
        "body": ("The president defends his foreign policy after electoral "
                 "setbacks — and names a new press secretary."),
        "icon": "podium",
    },
    {
        "tag": "RIYADH",
        "headline": "Houthis threaten Riyadh for a third night",
        "body": ("The Saudi-led coalition downs a missile bound for the "
                 "capital as the Houthis vow to strike."),
        "icon": "rocket",
    },
]


def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 30                      # side margin
    right = W - mx

    # ---- masthead
    d.text((W / 2, 14), "THE DAILY GLOBE", font=SERIF_B(64),
           fill=INK, anchor="ma")
    d.rectangle([mx, 96, right, 100], fill=RED)
    draw_spaced(d, W / 2, 108, "SUNDAY 6 DECEMBER 2026", SANS_B(23), RED, 5)
    d.rectangle([mx, 140, right, 142], fill=INK)
    d.rectangle([mx, 145, right, 146], fill=INK)

    # ---- lead story
    ly, lh = 158, 224
    d.rectangle([mx, ly, right, ly + lh], outline=INK, width=2)
    tag(d, mx + 14, ly + 12, LEAD["tag"], fill=RED)
    hy = headline_block(d, mx + 14, ly + 48, 600, LEAD["headline"], 37)
    body_block(d, mx + 14, hy + 8, 600, LEAD["body"], 20)
    ICONS[LEAD["icon"]](d, right - 250, ly + 62, 210)

    # ---- story grid, 3 x 2
    gy, gh, gap = 394, 262, 12
    bw = (right - mx - 2 * gap) // 3
    for i, st in enumerate(STORIES):
        col, row = i % 3, i // 3
        x = mx + col * (bw + gap)
        y = gy + row * (gh + gap)
        d.rectangle([x, y, x + bw, y + gh], outline=INK, width=2)
        tag(d, x + 10, y + 10, st["tag"])
        ICONS[st["icon"]](d, x + bw - 96, y + 40, 76)
        hy = headline_block(d, x + 12, y + 122, bw - 24, st["headline"], 23)
        body_block(d, x + 12, hy + 6, bw - 24, st["body"], 15)

    # ---- footer
    fy = gy + 2 * gh + gap + 14
    d.rectangle([mx, fy, right, fy + 2], fill=INK)
    d.text((mx, fy + 10),
           "ALSO: France to halve Russian tourist visas in 2027. — AFP",
           font=SANS(16), fill=INK)
    d.text((mx, fy + 34),
           "Elon Musk's father, 80, in intensive care in Rome after a "
           "suspected mini-stroke. — Reuters",
           font=SANS(15), fill=INK)
    d.text((mx, fy + 58),
           "Man Utd end an 11-game winless run, beating Coventry 3–1. "
           "Sources in SOURCES.md. Drawn by a program; no photographs.",
           font=SANS(15), fill=GREY)
    return img


def main():
    img = draw_page()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print(out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
