#!/usr/bin/env python3
"""Build-time renderer for the news-image-20261127 entry.

Draws a newspaper front page entirely in code with PIL and writes
repo/entry.png. Build-time only: main.py (stdlib only) copies the PNG
to /output/entry.png at run time.

Deterministic: fixed palette, fixed fonts, no timestamps, no
randomness, no network. PNG saved with optimize=True and no metadata.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 26
CONTENT_W = W - 2 * MARGIN  # 972
GUTTER = 18

PAPER = (247, 242, 231)   # #f7f2e7 newsprint cream
INK = (17, 17, 17)        # near-black ink
RED = (179, 39, 30)       # #b3271e single red accent
BLUE = (27, 42, 74)       # #1b2a4a deep space blue (lead art only)
GREY = (90, 86, 78)       # muted grey for captions / rules

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Word-wrap text to max_w using the real font metrics."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    """Draw wrapped text; return y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def fit_size(draw, text, path, start, max_w, max_lines=2):
    """Largest font size (<= start) whose wrap fits in max_lines lines."""
    size = start
    while size > 10:
        fnt = font(path, size)
        if len(wrap(draw, text, fnt, max_w)) <= max_lines:
            return fnt
        size -= 1
    return font(path, 10)


def rule(draw, x0, x1, y, fill=INK, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text, size=14):
    fnt = font(SANS_B, size)
    draw.text((x, y), text, font=fnt, fill=RED)
    return y + size + 6


# ---------------------------------------------------------------- page setup
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
X0 = MARGIN
X1 = W - MARGIN

# ---------------------------------------------------------------- masthead
name_fnt = fit_size(d, "THE WORLD IN ONE PICTURE", SERIF_B, 58,
                    CONTENT_W, max_lines=1)
name = "THE WORLD IN ONE PICTURE"
nw = text_w(d, name, name_fnt)
d.text(((W - nw) / 2, 14), name, font=name_fnt, fill=INK)
rule(d, X0, X1, 86, fill=INK, width=3)
rule(d, X0, X1, 91, fill=INK, width=1)

dat_fnt = font(SANS_B, 14)
dat_fnt_r = font(SANS, 14)
d.text((X0, 98), "FRIDAY, 27 NOVEMBER 2026", font=dat_fnt, fill=INK)
mid = "ONE DAY · ONE PAGE · ALL THE NEWS"
mw = text_w(d, mid, dat_fnt_r)
d.text(((W - mw) / 2, 98), mid, font=dat_fnt_r, fill=INK)
right = "PRICE: FREE"
rw = text_w(d, right, dat_fnt)
d.text((X1 - rw, 98), right, font=dat_fnt, fill=INK)

# ---------------------------------------------------------------- lead story
y = 126
y = kicker(d, X0, y, "SPACE · THE ORBITAL DATA CENTRE", size=15)

head_fnt = fit_size(d, "A MILLION SATELLITES FOR AI IN ORBIT",
                    SERIF_B, 54, CONTENT_W, max_lines=2)
y = draw_wrapped(d, X0, y, "A MILLION SATELLITES FOR AI IN ORBIT",
                 head_fnt, CONTENT_W, leading=int(head_fnt.size * 1.08))
y += 4
rule(d, X0, X1, y, fill=INK, width=1)
y += 10

LEAD_W = 560
HERO_X = X0 + LEAD_W + GUTTER
HERO_W = X1 - HERO_X  # 394

# --- lead left column: deck + body (shortened to fit the 118-470 band)
deck_fnt = font(SERIF_I, 19)
dy = draw_wrapped(d, X0, y, "US regulators clear SpaceX to launch a million "
                  "orbital data centres — the biggest satellite constellation "
                  "ever approved — as astronomers warn the night sky will "
                  "never look the same.", deck_fnt, LEAD_W, leading=23)
dy += 6
body_fnt = font(SERIF, 14)
draw_wrapped(d, X0, dy, "The FCC on Wednesday authorised SpaceX's Starmind "
             "constellation of one million orbital compute modules to process "
             "AI workloads in space, powered by the sun. The first satellite "
             "is due by 2033, the full constellation by 2040, with launches "
             "from 2027. FCC chair Brendan Carr calls it \u201ca bold new "
             "frontier\u201d; the American Astronomical Society, Viasat and "
             "Amazon's Kuiper objected, and scientists are sceptical it can "
             "ever be built.", body_fnt, LEAD_W, leading=17)

# --- lead hero illustration: deep-blue space panel, drawn on its own
# canvas and pasted so the Earth arc can never spill past the panel
HX, HY, HW, HH = HERO_X, y, HERO_W, 150
hero = Image.new("RGB", (HW, HH), BLUE)
hd = ImageDraw.Draw(hero)
# fixed stars (deterministic positions)
stars = [(18, 14, 2), (64, 30, 1), (110, 10, 2), (150, 42, 1), (196, 18, 2),
         (240, 34, 1), (285, 12, 2), (330, 40, 1), (368, 20, 2), (40, 58, 1),
         (130, 66, 1), (220, 62, 2), (300, 70, 1), (355, 58, 1), (90, 84, 1),
         (175, 88, 1), (260, 86, 1), (330, 92, 1)]
for sx, sy, r in stars:
    hd.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(235, 240, 250))
# Earth arc at the bottom
hd.ellipse([-60, HH - 46, HW + 60, HH + 150], fill=(43, 94, 167))
hd.ellipse([-60, HH - 46, HW + 60, HH + 150], outline=(120, 180, 220),
           width=2)
hd.ellipse([40, HH - 30, 150, HH + 40], fill=(74, 140, 90))
hd.ellipse([250, HH - 36, 330, HH + 30], fill=(74, 140, 90))
# satellites: small bodies with solar panels, linked by laser lines
LASER = (159, 216, 232)
PANEL = (70, 110, 190)
sats = [(52, 30), (150, 62), (248, 34), (330, 66), (205, 96)]
for i, (sx, sy) in enumerate(sats):
    cx, cy = sx, sy
    hd.rectangle([cx - 16, cy - 3, cx - 4, cy + 3], fill=PANEL,
                 outline=(200, 220, 240))
    hd.rectangle([cx + 4, cy - 3, cx + 16, cy + 3], fill=PANEL,
                 outline=(200, 220, 240))
    hd.rectangle([cx - 4, cy - 5, cx + 4, cy + 5], fill=(220, 225, 235))
    if i + 1 < len(sats):
        nx, ny = sats[i + 1]
        hd.line([(cx, cy), (nx, ny)], fill=LASER, width=1)
img.paste(hero, (HX, HY))
# caption under the hero panel
cap_fnt = font(SERIF_I, 12)
draw_wrapped(d, HX, HY + HH + 6,
             "Starmind: one million AI data centres in orbit, "
             "if SpaceX can build them.", cap_fnt, HERO_W,
             fill=GREY, leading=15)


def story_thumb_box(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=INK, width=1)
    return x, y, w, h


# ---------------------------------------------------------------- row 2 (y 470-650)
rule(d, X0, X1, 470, fill=INK, width=2)
COL2_W = (CONTENT_W - GUTTER) // 2  # 477
R2_Y = 478
R2_THUMB_Y = 520
R2_THUMB_H = 88
R2_BODY_Y = 614

# --- Nvidia (left)
x = X0
y = kicker(d, x, R2_Y, "TECHNOLOGY", size=13)
h2_fnt = fit_size(d, "HUANG SAYS SORRY — AND THANKS TRUMP",
                  SERIF_B, 22, COL2_W, max_lines=1)
d.text((x, y), "HUANG SAYS SORRY — AND THANKS TRUMP", font=h2_fnt, fill=INK)
# thumbnail: green AI chip with gold crown + "sorry" speech bubble
tx, ty, tw, th = story_thumb_box(x, R2_THUMB_Y, COL2_W, R2_THUMB_H)
d.rectangle([tx + 1, ty + 1, tx + tw - 1, ty + th - 1], fill=(20, 60, 35))
# chip
cx0, cy0, cx1, cy1 = tx + 150, ty + 18, tx + 330, ty + 72
d.rectangle([cx0, cy0, cx1, cy1], fill=(46, 125, 50),
            outline=(201, 162, 39), width=2)
for px in range(cx0 + 8, cx1 - 4, 18):
    d.line([(px, cy0 - 8), (px, cy0)], fill=(201, 162, 39), width=3)
    d.line([(px, cy1), (px, cy1 + 8)], fill=(201, 162, 39), width=3)
d.rectangle([cx0 + 60, cy0 + 14, cx1 - 60, cy1 - 14], fill=(27, 94, 32))
d.text((cx0 + 72, cy0 + 20), "AI", font=font(SANS_B, 20), fill=(220, 235, 220))
# gold crown above the chip
d.polygon([(cx0 + 70, cy0 - 2), (cx0 + 82, cy0 - 16), (cx0 + 90, cy0 - 4),
           (cx0 + 98, cy0 - 18), (cx0 + 106, cy0 - 4), (cx0 + 114, cy0 - 16),
           (cx0 + 126, cy0 - 2)], fill=(201, 162, 39))
# speech bubble "sorry"
bx0, by0, bx1, by1 = tx + 350, ty + 12, tx + 460, ty + 46
d.rounded_rectangle([bx0, by0, bx1, by1], radius=10, fill=(255, 255, 255),
                    outline=INK, width=1)
d.polygon([(bx0 + 14, by1), (bx0 + 26, by1), (bx0 + 16, by1 + 10)],
          fill=(255, 255, 255), outline=INK)
d.text((bx0 + 14, by0 + 8), "sorry", font=font(SERIF_I, 16), fill=INK)
draw_wrapped(d, x, R2_BODY_Y, "Nvidia's reinstated chief Jensen Huang "
             "apologises to staff and says he is in therapy. Trump and "
             "Vance pressed the board to bring him back.",
             font(SERIF, 12), COL2_W, leading=15)

# --- Jazan refinery (right)
x = X0 + COL2_W + GUTTER
y = kicker(d, x, R2_Y, "MIDDLE EAST", size=13)
h2_fnt = fit_size(d, "HOUTHI STRIKE HITS SAUDI REFINERY",
                  SERIF_B, 22, COL2_W, max_lines=1)
d.text((x, y), "HOUTHI STRIKE HITS SAUDI REFINERY", font=h2_fnt, fill=INK)
tx, ty, tw, th = story_thumb_box(x, R2_THUMB_Y, COL2_W, R2_THUMB_H)
d.rectangle([tx + 1, ty + 1, tx + tw - 1, ty + th - 1], fill=(232, 222, 200))
# red sun disc
d.ellipse([tx + tw - 120, ty + 10, tx + tw - 50, ty + 80], fill=RED)
# smoke plume
for sx, sy, sr in [(90, 16, 14), (120, 10, 18), (152, 18, 15),
                   (182, 12, 17)]:
    d.ellipse([tx + sx - sr, ty + sy - sr, tx + sx + sr, ty + sy + sr],
              fill=(120, 118, 112))
# refinery towers (dark silhouettes)
for bx, bw, bh in [(30, 26, 52), (64, 20, 64), (92, 30, 44), (130, 18, 58)]:
    d.rectangle([tx + bx, ty + th - bh - 2, tx + bx + bw, ty + th - 1],
                fill=(40, 38, 34))
    d.rectangle([tx + bx + 4, ty + th - bh - 12, tx + bx + bw - 4,
                 ty + th - bh - 2], fill=(40, 38, 34))
# flame
d.polygon([(tx + 210, ty + th - 2), (tx + 222, ty + th - 34),
           (tx + 234, ty + th - 2)], fill=(230, 120, 20))
d.polygon([(tx + 216, ty + th - 2), (tx + 222, ty + th - 22),
           (tx + 228, ty + th - 2)], fill=(245, 200, 60))
draw_wrapped(d, x, R2_BODY_Y, "A hostile projectile hits Aramco's Jazan "
             "refinery, killing a Nepalese worker and wounding several "
             "others; operations halted, fire under control.",
             font(SERIF, 12), COL2_W, leading=15)

# ---------------------------------------------------------------- row 3 (y 650-830)
rule(d, X0, X1, 650, fill=INK, width=2)
COL3_W = (CONTENT_W - 2 * GUTTER) // 3  # 312
R3_Y = 658
R3_THUMB_Y = 700
R3_THUMB_H = 72
R3_BODY_Y = 778


def row3_story(x, kicker_text, headline, body_lines, thumb_fn):
    y = kicker(d, x, R3_Y, kicker_text, size=13)
    hf = fit_size(d, headline, SERIF_B, 20, COL3_W, max_lines=1)
    d.text((x, y), headline, font=hf, fill=INK)
    thumb_fn(x, R3_THUMB_Y, COL3_W, R3_THUMB_H)
    by = R3_BODY_Y
    for txt, fnt in body_lines:
        by = draw_wrapped(d, x, by, txt, fnt, COL3_W, leading=15)


def thumb_storms(x, y, w, h):
    d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=(168, 178, 190))
    for cx, cy, cr in [(60, 22, 22), (100, 16, 26), (150, 24, 24),
                       (210, 18, 22), (260, 26, 20)]:
        d.ellipse([x + cx - cr, y + cy - cr, x + cx + cr, y + cy + cr],
                  fill=(70, 78, 92))
    for rx in range(20, w - 10, 18):
        d.line([(x + rx, y + 46), (x + rx - 6, y + 62)],
               fill=(40, 60, 110), width=2)
    # grounded plane silhouette
    px, py = x + 110, y + 48
    d.ellipse([px, py - 4, px + 90, py + 6], fill=(30, 30, 34))
    d.polygon([(px + 88, py - 2), (px + 108, py - 12), (px + 108, py + 2)],
              fill=(30, 30, 34))
    d.polygon([(px + 40, py + 2), (px + 52, py + 14), (px + 62, py + 2)],
              fill=(30, 30, 34))


def thumb_ukraine(x, y, w, h):
    d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=(240, 234, 214))
    # dove (abstract white bird) above the line
    dx, dy = x + w // 2, y + 14
    d.ellipse([dx - 22, dy, dx + 22, dy + 12], fill=(255, 255, 255),
              outline=INK, width=1)
    d.polygon([(dx - 20, dy + 2), (dx - 44, dy - 10), (dx - 30, dy + 8)],
              fill=(255, 255, 255), outline=INK)
    d.polygon([(dx + 18, dy + 2), (dx + 42, dy - 8), (dx + 30, dy + 8)],
              fill=(255, 255, 255), outline=INK)
    d.ellipse([dx + 16, dy - 4, dx + 26, dy + 4], fill=(255, 255, 255),
              outline=INK, width=1)
    # two hands shaking across a barbed-wire line
    wy = y + h - 18
    d.line([(x + 6, wy), (x + w - 6, wy)], fill=INK, width=2)
    for bx in range(20, w - 10, 26):
        d.line([(x + bx, wy - 5), (x + bx, wy + 5)], fill=INK, width=2)
        d.line([(x + bx - 4, wy), (x + bx + 4, wy)], fill=INK, width=2)
    # forearms from each side meeting in the middle
    d.polygon([(x + 8, wy - 2), (x + 130, wy - 2), (x + 150, wy - 12),
               (x + 150, wy + 2), (x + 8, wy + 12)], fill=(205, 150, 110))
    d.polygon([(x + w - 8, wy - 2), (x + w - 130, wy - 2),
               (x + w - 150, wy - 12), (x + w - 150, wy + 2),
               (x + w - 8, wy + 12)], fill=(190, 135, 95))
    d.ellipse([x + w // 2 - 16, wy - 14, x + w // 2 + 16, wy + 4],
              fill=(215, 165, 120), outline=INK, width=1)


def thumb_nkorea(x, y, w, h):
    d.rectangle([x + 1, y + 1, x + w - 1, y + h - 1], fill=(238, 228, 210))
    d.ellipse([x + w - 92, y + 4, x + w - 12, y + 84], fill=RED)
    # launcher base + missile (diagonal, dark silhouette)
    d.rectangle([x + 30, y + h - 14, x + 150, y + h - 2], fill=(50, 48, 44))
    d.polygon([(x + 60, y + h - 14), (x + 200, y + 18), (x + 214, y + 30),
               (x + 74, y + h - 6)], fill=(30, 30, 34))
    d.polygon([(x + 200, y + 18), (x + 224, y + 12), (x + 214, y + 30)],
              fill=(30, 30, 34))
    # flame at the missile tail
    d.polygon([(x + 56, y + h - 8), (x + 40, y + h - 26), (x + 66, y + h - 2)],
              fill=(230, 120, 20))

row3_story(X0, "UNITED STATES", "STORMS SNARL THANKSGIVING TRAVEL",
           [("Storms disrupt Thanksgiving travel across the US on the "
             "busiest day of the year.", font(SERIF, 12)),
            ("GDP up: US growth revised to 4.3% in Q3.",
             font(SERIF_B, 12))],
           thumb_storms)
row3_story(X0 + COL3_W + GUTTER, "UKRAINE",
           "BIGGEST PRISONER SWAP \u2018SHORTLY\u2019",
           [("A US envoy says the largest Russia-Ukraine prisoner swap of "
             "the war is coming shortly; Europe joins December talks.",
             font(SERIF, 12))],
           thumb_ukraine)
row3_story(X0 + 2 * (COL3_W + GUTTER), "NORTH KOREA",
           "KIM VOWS TO EXPAND NUCLEAR ARSENAL",
           [("Kim Jong Un vows to expand North Korea's nuclear capabilities "
             "after Trump's outreach, calling for more warheads.",
             font(SERIF, 12))],
           thumb_nkorea)

# ---------------------------------------------------------------- IN BRIEF (y 830-972)
d.rectangle([X0, 830, X1, 854], fill=INK)
d.text((X0 + 10, 834), "IN BRIEF", font=font(SANS_B, 15), fill=PAPER)

BRIEFS = [
    ("MALI", "More than 300 Russians killed as Moscow backs Mali's junta."),
    ("GAZA", "Israeli strikes have killed 16 schoolchildren in Gaza this "
             "month, the Gaza ministry says."),
    ("FRANCE", "The political mainstream faces a presidential-vote debacle "
               "with no clear candidate."),
    ("INDONESIA", "Fourteen dead and twelve missing after flooding at an "
                  "illegal gold mine."),
    ("SERBIA", "Serbia sets 27 December for early presidential elections."),
    ("CALIFORNIA", "Exceptional tides and waves of nearly nine metres "
                   "strike the coast."),
    ("INDIA", "A politician facing murder charges hosts a 400,000-guest "
              "wedding."),
    ("KUWAIT", "Two Italians killed in an Iranian drone strike in Kuwait."),
]
brief_fnt = font(SERIF, 12)
brief_b_fnt = font(SERIF_B, 12)
for col in range(2):
    bx = X0 + col * (COL2_W + GUTTER)
    by = 860
    for i in range(4):
        label, text = BRIEFS[col * 4 + i]
        d.rectangle([bx, by + 2, bx + 8, by + 10], fill=RED)
        prefix = label + " — "
        pw = text_w(d, prefix, brief_b_fnt)
        # wrap: first line shares width with the bold prefix, later lines
        # use the full column width
        words = text.split()
        lines, cur, first = [], "", True
        for word in words:
            avail = COL2_W - 16 - pw if first else COL2_W - 16
            trial = (cur + " " + word).strip()
            if text_w(d, trial, brief_fnt) <= avail or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur, first = word, False
        if cur:
            lines.append(cur)
        lx = bx + 16
        d.text((lx, by), prefix, font=brief_b_fnt, fill=INK)
        d.text((lx + pw, by), lines[0], font=brief_fnt, fill=INK)
        ly = by + 13
        for extra in lines[1:]:
            d.text((lx, ly), extra, font=brief_fnt, fill=INK)
            ly += 13
        by = max(ly, by + 26) + 1

# ---------------------------------------------------------------- footer
rule(d, X0, X1, 978, fill=INK, width=1)
foot = "Drawn entirely in code · No photographs · Headlines as reported on Friday 27 November 2026"
ff = font(SANS, 12)
fw = text_w(d, foot, ff)
d.text(((W - fw) / 2, 984), foot, font=ff, fill=GREY)

img.save(OUT, format="PNG", optimize=True)
print("wrote", OUT)
