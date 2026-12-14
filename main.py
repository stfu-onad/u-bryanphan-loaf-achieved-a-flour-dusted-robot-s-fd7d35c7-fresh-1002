#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

Procedural PIL illustration, deterministic. Writes a 1024x1024 PNG to
/output/entry.png (or a path given as argv[1], or ./entry.png locally).
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 2                 # supersampling factor (keeps the 60s sandbox happy)
W = H = 1024
rng = random.Random(20261214)


def P(v):
    return v * S


def box(x0, y0, x1, y1):
    return [P(x0), P(y0), P(x1), P(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(w, h, top, bottom):
    img = Image.new("RGB", (1, 256))
    px = img.load()
    for y in range(256):
        px[0, y] = lerp(top, bottom, y / 255)
    return img.resize((w, h))


def layer():
    return Image.new("RGBA", (P(W), P(H)), (0, 0, 0, 0))


def paste(base, lay, blur=0):
    if blur:
        # cheap soft blur: shrink, blur small, grow back
        small = lay.resize((P(W) // 4, P(H) // 4), Image.BILINEAR)
        small = small.filter(ImageFilter.GaussianBlur(max(1, P(blur) // 4)))
        lay = small.resize((P(W), P(H)), Image.BILINEAR)
    base.alpha_composite(lay)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def rrect(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=P(r), **kw)


def line(d, pts, fill, width, joint="curve"):
    d.line([(P(x), P(y)) for x, y in pts], fill=fill, width=P(width), joint=joint)
    for x, y in (pts[0], pts[-1]):
        ellipse(d, x, y, width / 2, width / 2, fill=fill)


def arc_pts(cx, cy, rx, ry, a0, a1, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def bez(p0, p1, p2, p3, n=36):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    return pts


def blob(d, cx, cy, rx, ry, wobble, fill, seed=1):
    r = random.Random(seed)
    pts = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        k = 1 + wobble * math.sin(a * 3 + seed) + r.uniform(-wobble, wobble) * 0.4
        pts.append((P(cx + rx * k * math.cos(a)), P(cy + ry * k * math.sin(a))))
    d.polygon(pts, fill=fill)


# ---------------------------------------------------------------- background
def background(img):
    img.paste(vgrad(P(W), P(H), (250, 222, 178), (233, 168, 116)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # warm radial glow behind the hero
    glow = layer()
    gd = ImageDraw.Draw(glow)
    ellipse(gd, 512, 500, 470, 470, fill=(255, 240, 200, 120))
    paste(img, glow, blur=90)
    d = ImageDraw.Draw(img, "RGBA")

    # wall tiles, faint
    for x in range(0, W + 1, 170):
        d.line([P(x), 0, P(x), P(880)], fill=(255, 255, 255, 15), width=P(3))
    for y in range(0, 881, 170):
        d.line([0, P(y), P(W), P(y)], fill=(255, 255, 255, 15), width=P(3))

    # arched window, left, morning light
    rrect(d, 58, 120, 268, 520, 90, fill=(146, 92, 58, 255))
    rrect(d, 74, 136, 252, 504, 78, fill=(255, 236, 190, 255))
    sun = layer()
    sd = ImageDraw.Draw(sun)
    ellipse(sd, 163, 300, 120, 120, fill=(255, 214, 130, 160))
    paste(img, sun, blur=35)
    d = ImageDraw.Draw(img, "RGBA")
    ellipse(d, 163, 300, 52, 52, fill=(255, 205, 105, 255))
    d.line([P(163), P(140), P(163), P(500)], fill=(146, 92, 58, 255), width=P(10))
    d.line([P(78), P(330), P(248), P(330)], fill=(146, 92, 58, 255), width=P(10))
    # curtains
    for cx, flip in ((86, 1), (240, -1)):
        pts = [(cx, 132), (cx + flip * 44, 150), (cx + flip * 30, 330),
               (cx + flip * 46, 470), (cx, 500)]
        d.polygon([(P(x), P(y)) for x, y in pts], fill=(214, 96, 84, 255))
        line(d, [(cx + flip * 18, 160), (cx + flip * 12, 330), (cx + flip * 20, 470)],
             (190, 74, 64, 255), 6)
    # plant on the sill
    rrect(d, 118, 486, 208, 540, 12, fill=(178, 84, 60, 255))
    for a in (-50, -25, 0, 25, 50):
        ex = 163 + 52 * math.sin(math.radians(a))
        ey = 486 - 62 * math.cos(math.radians(a))
        line(d, [(163, 492), (ex, ey)], (84, 140, 84, 255), 9)
        ellipse(d, ex, ey, 17, 11, fill=(104, 166, 96, 255))

    # shelf with jars, right
    rrect(d, 756, 300, 982, 326, 10, fill=(146, 92, 58, 255))
    rrect(d, 756, 512, 982, 538, 10, fill=(146, 92, 58, 255))
    jars = [(786, 300, 44, 86, (240, 200, 120)), (852, 300, 38, 70, (226, 140, 110)),
             (916, 300, 46, 96, (250, 240, 220)), (800, 512, 40, 76, (170, 205, 180)),
             (872, 512, 48, 88, (245, 220, 170)), (938, 512, 36, 64, (235, 170, 150))]
    for cx, base, w, h, col in jars:
        rrect(d, cx - w / 2, base - h, cx + w / 2, base, 12, fill=col + (255,))
        rrect(d, cx - w / 2 - 3, base - h - 14, cx + w / 2 + 3, base - h + 4, 7,
              fill=(150, 96, 60, 255))
        rrect(d, cx - w / 2 + 7, base - h + 14, cx - w / 2 + 15, base - 14, 4,
              fill=(255, 255, 255, 110))
    # hanging utensils under lower shelf
    for cx, kind in ((806, "spoon"), (876, "whisk"), (940, "spatula")):
        line(d, [(cx, 538), (cx, 586)], (120, 80, 52, 255), 6)
        if kind == "spoon":
            ellipse(d, cx, 612, 17, 26, fill=(196, 160, 120, 255))
        elif kind == "whisk":
            for dx in (-14, 0, 14):
                line(d, arc_pts(cx, 616, 15, 32, -90, 270)[::6] if dx == 0
                     else [(cx, 586), (cx + dx, 616), (cx, 646)],
                     (170, 170, 175, 255), 4)
        else:
            rrect(d, cx - 18, 586, cx + 18, 640, 9, fill=(214, 96, 84, 255))

    # string lights across the top
    pts = bez((-20, 60), (300, 150), (724, 150), (1044, 50), 60)
    line(d, pts, (120, 80, 52, 200), 4)
    bulb_glow = layer()
    bd = ImageDraw.Draw(bulb_glow)
    for i in range(3, 60, 6):
        x, y = pts[i]
        ellipse(bd, x, y + 22, 30, 30, fill=(255, 205, 110, 110))
    paste(img, bulb_glow, blur=18)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(3, 60, 6):
        x, y = pts[i]
        line(d, [(x, y), (x, y + 12)], (120, 80, 52, 255), 4)
        ellipse(d, x, y + 24, 11, 13, fill=(255, 220, 140, 255))
        ellipse(d, x - 4, y + 19, 4, 5, fill=(255, 250, 225, 255))

    # countertop the tiny robot stands on
    d.rectangle(box(0, 884, W, H), fill=(168, 108, 66, 255))
    d.rectangle(box(0, 884, W, 906), fill=(196, 134, 84, 255))
    for y in (936, 978):
        d.line([0, P(y), P(W), P(y)], fill=(146, 90, 54, 255), width=P(4))
    for x, y, ln in ((90, 958, 150), (620, 922, 190), (760, 996, 170), (200, 1002, 120)):
        line(d, [(x, y), (x + ln, y)], (146, 90, 54, 160), 4)
    # checkered cloth under the robot
    cloth = layer()
    cd = ImageDraw.Draw(cloth)
    cd.polygon([(P(268), P(884)), (P(756), P(884)), (P(812), P(968)), (P(212), P(968))],
               fill=(252, 244, 228, 255))
    for i in range(9):
        x = 268 + i * 61
        cd.line([P(x), P(884), P(x - 28), P(968)], fill=(214, 96, 84, 150), width=P(13))
    for y in (906, 932, 956):
        cd.line([P(240), P(y), P(784), P(y)], fill=(214, 96, 84, 150), width=P(11))
    paste(img, cloth)


# ------------------------------------------------------------------- props
def flour_bag(img):
    """Tipped-over flour bag at the robot's feet: he lost the fight."""
    sh = layer()
    sd = ImageDraw.Draw(sh)
    ellipse(sd, 168, 928, 130, 26, fill=(90, 50, 30, 110))
    paste(img, sh, blur=10)
    d = ImageDraw.Draw(img, "RGBA")
    # spilled flour pile
    blob(d, 252, 924, 66, 18, 0.10, (255, 252, 246, 255), seed=7)
    blob(d, 214, 916, 44, 14, 0.12, (255, 255, 250, 255), seed=8)
    # bag body, leaning
    body = [(66, 918), (78, 782), (118, 742), (196, 752), (226, 806), (222, 918)]
    d.polygon([(P(x), P(y)) for x, y in body], fill=(238, 222, 192, 255))
    d.polygon([(P(x), P(y)) for x, y in [(196, 752), (226, 806), (222, 918), (188, 918)]],
              fill=(222, 200, 164, 255))
    # folded top, burst open
    d.polygon([(P(x), P(y)) for x, y in [(104, 756), (140, 706), (186, 716), (208, 758),
                                         (160, 778), (118, 776)]],
              fill=(250, 240, 218, 255))
    blob(d, 158, 742, 44, 20, 0.16, (255, 255, 252, 255), seed=9)
    # label: wheat stalk
    rrect(d, 104, 812, 192, 892, 12, fill=(214, 96, 84, 255))
    line(d, [(148, 886), (148, 824)], (255, 240, 210, 255), 6)
    for i, y in enumerate(range(832, 878, 11)):
        for sgn in (-1, 1):
            ellipse(d, 148 + sgn * 13, y, 13, 7, fill=(255, 226, 160, 255))
    # flour handprint of defeat on the bag
    ellipse(d, 96, 800, 15, 17, fill=(255, 255, 255, 200))
    for dx, dy in ((-16, -20), (-6, -26), (5, -26), (15, -19)):
        ellipse(d, 96 + dx, 800 + dy, 6, 10, fill=(255, 255, 255, 200))


def rolling_pin_and_bowl(img):
    d = ImageDraw.Draw(img, "RGBA")
    # bowl, right
    sh = layer()
    sd = ImageDraw.Draw(sh)
    ellipse(sd, 852, 930, 104, 22, fill=(90, 50, 30, 110))
    paste(img, sh, blur=10)
    d = ImageDraw.Draw(img, "RGBA")
    pts = arc_pts(852, 856, 96, 78, 0, 180, 40)
    d.polygon([(P(x), P(y)) for x, y in pts], fill=(96, 168, 164, 255))
    ellipse(d, 852, 856, 96, 22, fill=(70, 140, 136, 255))
    blob(d, 852, 850, 74, 17, 0.08, (255, 252, 246, 255), seed=11)  # flour in bowl
    line(d, arc_pts(852, 872, 72, 52, 25, 155), (255, 255, 255, 120), 8)
    # spoon resting in it
    line(d, [(884, 848), (946, 762)], (196, 150, 100, 255), 13)
    ellipse(d, 952, 752, 17, 23, fill=(210, 166, 112, 255))
    # rolling pin front, below the cloth
    line(d, [(548, 986), (716, 972)], (222, 180, 128, 255), 34)
    line(d, [(548, 986), (716, 972)], (240, 204, 156, 255), 20)
    line(d, [(514, 989), (550, 986)], (178, 84, 60, 255), 17)
    line(d, [(714, 972), (750, 969)], (178, 84, 60, 255), 17)
    blob(d, 632, 976, 56, 11, 0.15, (255, 255, 255, 170), seed=12)


# ------------------------------------------------------------------- robot
TEAL = (47, 160, 152, 255)
TEAL_D = (32, 122, 116, 255)
CREAM = (255, 246, 228, 255)
INK = (58, 44, 40, 255)


def robot(img):
    # soft shadow
    sh = layer()
    sd = ImageDraw.Draw(sh)
    ellipse(sd, 512, 934, 215, 34, fill=(90, 50, 30, 130))
    paste(img, sh, blur=12)
    d = ImageDraw.Draw(img, "RGBA")

    # legs: knees bent, straining under the loaf
    for hip, knee, foot in (((468, 826), (436, 876), (442, 918)),
                            ((556, 826), (592, 876), (586, 918))):
        line(d, [hip, knee, foot], TEAL_D, 34)
        ellipse(d, knee[0], knee[1], 21, 21, fill=TEAL)
        ellipse(d, knee[0] - 6, knee[1] - 7, 7, 7, fill=(255, 255, 255, 140))
        # shoe
        rrect(d, foot[0] - 42, 908, foot[0] + 46, 940, 16, fill=(214, 96, 84, 255))
        rrect(d, foot[0] - 42, 928, foot[0] + 46, 940, 6, fill=(255, 246, 228, 255))
        blob(d, foot[0] + 8, 912, 30, 9, 0.2, (255, 255, 255, 190), seed=foot[0])

    # body
    rrect(d, 392, 640, 632, 856, 82, fill=TEAL)
    rrect(d, 392, 640, 462, 856, 82, fill=(255, 255, 255, 46))   # sheen
    ellipse(d, 512, 856, 120, 26, fill=TEAL_D)

    # apron, dusted white
    apron = [(440, 672), (584, 672), (622, 852), (402, 852)]
    d.polygon([(P(x), P(y)) for x, y in apron], fill=CREAM)
    line(d, [(440, 672), (402, 852)], (214, 96, 84, 255), 7)
    line(d, [(584, 672), (622, 852)], (214, 96, 84, 255), 7)
    line(d, [(402, 852), (622, 852)], (214, 96, 84, 255), 7)
    # neck strap + waist ties
    line(d, [(462, 674), (484, 636)], (214, 96, 84, 255), 11)
    line(d, [(562, 674), (540, 636)], (214, 96, 84, 255), 11)
    line(d, [(416, 744), (374, 726)], (214, 96, 84, 255), 10)
    line(d, [(608, 744), (650, 726)], (214, 96, 84, 255), 10)
    # pocket with a spoon
    rrect(d, 472, 778, 552, 838, 14, fill=(255, 255, 255, 255), outline=(214, 96, 84, 255), width=P(5))
    line(d, [(528, 784), (544, 736)], (196, 150, 100, 255), 10)
    ellipse(d, 547, 728, 12, 16, fill=(210, 166, 112, 255))
    # heart stitched on the bib
    hx, hy = 512, 742
    d.polygon([(P(hx - 20), P(hy - 6)), (P(hx + 20), P(hy - 6)), (P(hx), P(hy + 26))],
              fill=(232, 110, 110, 255))
    ellipse(d, hx - 10, hy - 10, 11, 11, fill=(232, 110, 110, 255))
    ellipse(d, hx + 10, hy - 10, 11, 11, fill=(232, 110, 110, 255))
    # flour smears + handprint on apron
    blob(d, 462, 742, 34, 20, 0.25, (255, 255, 255, 215), seed=21)
    blob(d, 566, 812, 40, 22, 0.25, (255, 255, 255, 200), seed=22)
    blob(d, 512, 846, 70, 13, 0.2, (255, 255, 255, 220), seed=23)
    ellipse(d, 452, 806, 14, 16, fill=(255, 255, 255, 230))
    for dx, dy in ((-15, -19), (-5, -25), (5, -25), (14, -18)):
        ellipse(d, 452 + dx, 806 + dy, 6, 10, fill=(255, 255, 255, 230))

    # arms raised, hoisting the board (drawn before head, hands after loaf)
    for sh_, el, ha in (((424, 690), (338, 540), (330, 372)),
                        ((600, 690), (700, 560), (726, 448))):
        line(d, [sh_, el, ha], TEAL_D, 36)
        line(d, [sh_, el, ha], TEAL, 26)
        ellipse(d, sh_[0], sh_[1], 30, 30, fill=TEAL)
        ellipse(d, el[0], el[1], 22, 22, fill=TEAL_D)
        ellipse(d, el[0] - 6, el[1] - 7, 7, 7, fill=(255, 255, 255, 150))
        # floury forearm
        blob(d, (el[0] + ha[0]) / 2, (el[1] + ha[1]) / 2, 17, 30, 0.3,
             (255, 255, 255, 150), seed=int(el[0]))

    # ears / side dials
    for cx in (322, 702):
        ellipse(d, cx, 540, 30, 38, fill=TEAL_D)
        ellipse(d, cx, 540, 17, 24, fill=(255, 196, 110, 255))
        ellipse(d, cx, 540, 7, 10, fill=TEAL_D)

    # head: big, round, hopeful
    ellipse(d, 512, 528, 196, 172, fill=TEAL)
    ellipse(d, 512, 540, 172, 148, fill=CREAM)                    # face plate
    sheen = layer()
    shd = ImageDraw.Draw(sheen)
    ellipse(shd, 420, 428, 96, 52, fill=(255, 255, 255, 90))
    paste(img, sheen, blur=22)
    d = ImageDraw.Draw(img, "RGBA")

    # flour dumped across the forehead + one cheek (lost the fight)
    blob(d, 470, 420, 104, 40, 0.22, (255, 255, 255, 235), seed=32)
    blob(d, 586, 448, 58, 30, 0.25, (255, 255, 255, 220), seed=33)
    blob(d, 402, 596, 44, 30, 0.25, (255, 255, 255, 210), seed=34)
    for _ in range(46):
        x = rng.gauss(500, 130)
        y = rng.gauss(470, 90)
        if 350 < x < 680 and 380 < y < 660:
            r = rng.uniform(2, 6)
            ellipse(d, x, y, r, r, fill=(255, 255, 255, rng.randint(120, 230)))

    # brows: raised, earnest
    line(d, arc_pts(446, 492, 42, 26, 195, 330), INK, 11)
    line(d, arc_pts(582, 488, 40, 24, 210, 345), INK, 11)

    # left eye: big, glowing, hopeful (looking up at the loaf)
    glow = layer()
    gd = ImageDraw.Draw(glow)
    ellipse(gd, 446, 528, 52, 58, fill=(255, 190, 90, 170))
    paste(img, glow, blur=14)
    d = ImageDraw.Draw(img, "RGBA")
    ellipse(d, 446, 528, 40, 47, fill=(255, 255, 255, 255))
    ellipse(d, 446, 520, 30, 36, fill=(255, 176, 66, 255))
    ellipse(d, 446, 516, 17, 21, fill=(74, 44, 28, 255))
    ellipse(d, 436, 504, 9, 11, fill=(255, 255, 255, 255))
    ellipse(d, 458, 532, 5, 6, fill=(255, 240, 210, 255))
    # right eye: squinting with pride
    line(d, arc_pts(584, 522, 38, 30, 15, 165), INK, 14)
    line(d, [(612, 540), (628, 532)], INK, 9)     # crow's-foot of pride

    # nose: a floury button
    ellipse(d, 516, 566, 13, 10, fill=(244, 178, 140, 255))
    blob(d, 516, 562, 13, 8, 0.3, (255, 255, 255, 230), seed=35)

    # cheeks
    for cx in (398, 630):
        blush = layer()
        bd = ImageDraw.Draw(blush)
        ellipse(bd, cx, 592, 34, 20, fill=(244, 140, 130, 150))
        paste(img, blush, blur=10)
    d = ImageDraw.Draw(img, "RGBA")

    # mouth: open, delighted, slightly strained
    mouth = arc_pts(514, 596, 46, 40, 8, 172, 40)
    d.polygon([(P(x), P(y)) for x, y in mouth], fill=(122, 52, 48, 255))
    tongue = arc_pts(514, 622, 30, 20, 0, 180, 30)
    d.polygon([(P(x), P(y)) for x, y in tongue], fill=(240, 130, 140, 255))
    rrect(d, 482, 596, 546, 614, 8, fill=(255, 255, 255, 255))   # top teeth
    line(d, arc_pts(514, 596, 46, 40, 8, 172), INK, 8)


# ------------------------------------------------------------------- loaf
def loaf_and_board(img):
    # board, tilted and thick: the loaf is winning
    board = layer()
    bd = ImageDraw.Draw(board)
    rrect(bd, 196, 322, 828, 376, 22, fill=(178, 124, 76, 255))
    rrect(bd, 196, 322, 828, 344, 11, fill=(222, 172, 116, 255))
    for x in range(252, 810, 92):
        bd.line([P(x), P(330), P(x - 8), P(368)], fill=(150, 100, 58, 255), width=P(4))
    blob(bd, 320, 334, 90, 10, 0.2, (255, 255, 255, 200), seed=41)
    blob(bd, 690, 336, 110, 10, 0.2, (255, 255, 255, 190), seed=42)
    board = board.rotate(4.5, resample=Image.BICUBIC, center=(P(512), P(349)))
    img.alpha_composite(board)
    d = ImageDraw.Draw(img, "RGBA")

    # lopsided loaf: proud dome left, heavy lobe sagging right off the board
    outline = []
    outline += bez((262, 330), (246, 208), (326, 116), (466, 100))
    outline += bez((466, 100), (592, 86), (668, 130), (720, 192))
    outline += bez((720, 192), (806, 230), (846, 310), (824, 392))   # the sag
    outline += bez((824, 392), (812, 446), (744, 452), (712, 404))   # droop lip
    outline += bez((712, 404), (646, 348), (416, 342), (262, 330))

    mask = layer()
    md = ImageDraw.Draw(mask)
    md.polygon([(P(x), P(y)) for x, y in outline], fill=(255, 255, 255, 255))
    crust = vgrad(P(W), P(H), (238, 168, 84), (168, 94, 40)).convert("RGBA")
    img.paste(crust, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")

    # toasted shading + highlight, clipped to the loaf
    shade = layer()
    shd = ImageDraw.Draw(shade)
    ellipse(shd, 720, 330, 190, 110, fill=(120, 58, 24, 130))
    ellipse(shd, 300, 340, 150, 70, fill=(120, 58, 24, 90))
    shade.putalpha(Image.composite(shade.split()[3], Image.new("L", shade.size, 0),
                                   mask.split()[3]))
    paste(img, shade, blur=26)
    hi = layer()
    hd = ImageDraw.Draw(hi)
    ellipse(hd, 440, 168, 190, 66, fill=(255, 226, 160, 170))
    hi.putalpha(Image.composite(hi.split()[3], Image.new("L", hi.size, 0),
                                mask.split()[3]))
    paste(img, hi, blur=24)
    d = ImageDraw.Draw(img, "RGBA")
    # outline
    line(d, outline + [outline[0]], (128, 66, 30, 255), 7)

    # flour dusting on top
    for cx, cy, rx, ry, seed in ((420, 150, 130, 34, 51), (580, 138, 96, 28, 52),
                                 (700, 196, 70, 26, 53), (330, 210, 62, 30, 54)):
        fl = layer()
        fd = ImageDraw.Draw(fl)
        blob(fd, cx, cy, rx, ry, 0.22, (255, 252, 244, 165), seed=seed)
        fl.putalpha(Image.composite(fl.split()[3], Image.new("L", fl.size, 0),
                                    mask.split()[3]))
        paste(img, fl, blur=5)
    d = ImageDraw.Draw(img, "RGBA")

    # score slashes: pale opened cuts with a toasted lip
    for cx, cy, ln, ang in ((392, 216, 118, -24), (522, 196, 128, -18), (646, 222, 104, -8)):
        dx, dy = ln / 2 * math.cos(math.radians(ang)), ln / 2 * math.sin(math.radians(ang))
        pts = bez((cx - dx, cy - dy), (cx - dx * 0.3, cy - dy * 0.3 - 16),
                  (cx + dx * 0.3, cy + dy * 0.3 - 16), (cx + dx, cy + dy))
        line(d, [(x, y + 9) for x, y in pts], (146, 78, 34, 255), 21)
        line(d, pts, (252, 232, 196, 255), 17)
        line(d, [(x, y - 3) for x, y in pts], (255, 246, 224, 255), 7)

    # cracks + speckles on the crust
    for _ in range(70):
        x, y = rng.uniform(290, 790), rng.uniform(130, 350)
        r = rng.uniform(2, 5)
        ellipse(d, x, y, r, r * 0.7, fill=(140, 76, 34, rng.randint(70, 150)))
    # a face-like pair of darker spots on the droop: it knows
    ellipse(d, 772, 352, 9, 12, fill=(110, 54, 26, 200))
    ellipse(d, 802, 366, 8, 11, fill=(110, 54, 26, 200))

    # crumbs escaping off the sagging edge
    for cx, cy, r in ((812, 472, 13), (838, 518, 10), (806, 556, 8), (850, 584, 6)):
        ellipse(d, cx, cy, r, r * 0.85, fill=(214, 146, 78, 255))
        ellipse(d, cx - r * 0.3, cy - r * 0.3, r * 0.4, r * 0.3, fill=(244, 196, 132, 255))
    for cx, cy in ((796, 442), (826, 494), (830, 548)):
        ellipse(d, cx, cy, 4, 4, fill=(190, 130, 74, 200))

    # steam curls of fresh bread
    for cx, cy, ph in ((396, 88, 0), (540, 74, 2), (668, 96, 4)):
        pts = [(cx + 16 * math.sin(ph + i / 8), cy - i * 2.6) for i in range(20)]
        line(d, pts, (255, 255, 255, 125), 8)

    # hands: left grips the board, right props up the sagging droop
    for cx, cy in ((326, 362), (730, 452)):
        ellipse(d, cx, cy, 34, 27, fill=TEAL)
        for dx in (-20, -7, 7, 20):
            ellipse(d, cx + dx, cy - 22, 10, 15, fill=TEAL)
            ellipse(d, cx + dx, cy - 30, 8, 7, fill=(255, 255, 255, 190))
        blob(d, cx, cy + 8, 26, 14, 0.25, (255, 255, 255, 170), seed=int(cx))


def flour_clouds_and_sparkles(img):
    cloud = layer()
    cd = ImageDraw.Draw(cloud)
    for cx, cy, rx, ry in ((238, 330, 74, 40), (800, 300, 66, 38), (512, 880, 240, 40),
                           (330, 700, 54, 34), (712, 668, 58, 36), (180, 760, 60, 36)):
        ellipse(cd, cx, cy, rx, ry, fill=(255, 255, 255, 105))
    paste(img, cloud, blur=20)
    d = ImageDraw.Draw(img, "RGBA")
    # drifting flour motes
    for _ in range(90):
        x, y = rng.uniform(60, 964), rng.uniform(80, 900)
        r = rng.uniform(1.5, 4.5)
        ellipse(d, x, y, r, r, fill=(255, 255, 255, rng.randint(70, 180)))
    # proud sparkles around the loaf
    for cx, cy, r in ((196, 168, 26), (856, 150, 30), (770, 84, 20), (262, 84, 18),
                      (884, 300, 20), (150, 420, 18)):
        pts = [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
               (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
               (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
               (cx - r * 0.28, cy - r * 0.28)]
        d.polygon([(P(x), P(y)) for x, y in pts], fill=(255, 214, 110, 235))
        ellipse(d, cx, cy, 5, 5, fill=(255, 248, 220, 255))


def vignette(img):
    # darken corners with a small blurred inverse ring, scaled up
    ring = Image.new("L", (256, 256), 0)
    rd = ImageDraw.Draw(ring)
    rd.ellipse([128 - 155, 128 - 155, 128 + 155, 128 + 155], fill=255)
    ring = ring.filter(ImageFilter.GaussianBlur(30)).resize((P(W), P(H)), Image.BILINEAR)
    dark = Image.new("RGBA", (P(W), P(H)), (96, 44, 24, 255))
    dark.putalpha(ring.point(lambda a: int((255 - a) * 0.42)))
    img.alpha_composite(dark)


def main():
    img = Image.new("RGBA", (P(W), P(H)), (250, 222, 178, 255))
    background(img)
    flour_bag(img)
    rolling_pin_and_bowl(img)
    robot(img)
    loaf_and_board(img)
    flour_clouds_and_sparkles(img)
    vignette(img)
    out = img.convert("RGB").resize((W, H), Image.LANCZOS)

    if len(sys.argv) > 1:
        dest = sys.argv[1]
    elif os.path.isdir("/output") and os.access("/output", os.W_OK):
        dest = "/output/entry.png"
    else:
        dest = os.path.join(os.getcwd(), "entry.png")
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    out.save(dest, "PNG", compress_level=6)
    print(dest, os.path.getsize(dest))


if __name__ == "__main__":
    main()
