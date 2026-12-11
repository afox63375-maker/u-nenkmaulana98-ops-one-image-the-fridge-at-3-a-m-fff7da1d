#!/usr/bin/env python3
"""The Leftovers' Union, 3 A.M. -- one fridge-night image, stdlib only.

Inside a cold blue fridge the leftovers hold a secret union meeting around
an open pizza box: a pickle-jar chairman bangs a spoon gavel, the cake
hides its missing slice behind its back, eggs watch from their carton,
and the milk stands guard by the crack of door light.  Drawn with a tiny
deterministic rasterizer (rects, ellipses, polygons, thick lines) and a
hand-rolled PNG encoder; no third-party code, no randomness.
"""
import math
import os
import struct
import zlib

W = H = 1024
INK = (24, 32, 54)          # deep navy outline
buf = bytearray(W * H * 3)


def px(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i + 1], buf[i + 2] = c
        else:
            t = a / 255.0
            buf[i] = int(buf[i] * (1 - t) + c[0] * t)
            buf[i + 1] = int(buf[i + 1] * (1 - t) + c[1] * t)
            buf[i + 2] = int(buf[i + 2] * (1 - t) + c[2] * t)


def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        dx = int(rx * math.sqrt(1 - dy * dy))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            px(x, y, c, a)


def ring(cx, cy, rx, ry, thick, c, a=255, a0=0.0, a1=360.0):
    steps = max(24, int((a1 - a0) * 1.2))
    for i in range(steps + 1):
        t = math.radians(a0 + (a1 - a0) * i / steps)
        ellipse(int(cx + rx * math.cos(t)), int(cy + ry * math.sin(t)),
                thick, thick, c, a)


def poly(points, c, a=255):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                px(x, y, c, a)


def line(x1, y1, x2, y2, thick, c, a=255):
    dist = max(1, int(math.hypot(x2 - x1, y2 - y1)))
    for i in range(dist + 1):
        t = i / dist
        ellipse(int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t),
                thick, thick, c, a)


def outline_poly(points, thick, c=INK):
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        line(x1, y1, x2, y2, thick, c)


def rrect(x0, y0, x1, y1, r, c, a=255):
    rect(x0 + r, y0, x1 - r, y1, c, a)
    rect(x0, y0 + r, x1, y1 - r, c, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, c, a)


def rrect_outline(x0, y0, x1, y1, r, thick, c=INK):
    line(x0 + r, y0, x1 - r, y0, thick, c)
    line(x0 + r, y1, x1 - r, y1, thick, c)
    line(x0, y0 + r, x0, y1 - r, thick, c)
    line(x1, y0 + r, x1, y1 - r, thick, c)
    ring(x0 + r, y0 + r, r, r, thick, c, a0=180, a1=270)
    ring(x1 - r, y0 + r, r, r, thick, c, a0=270, a1=360)
    ring(x0 + r, y1 - r, r, r, thick, c, a0=90, a1=180)
    ring(x1 - r, y1 - r, r, r, thick, c, a0=0, a1=90)


def eyes(cx, cy, gap, r, look_x=0, look_y=0, lid=0.0):
    """Two big cartoon eyes; lid>0 draws sleepy upper lids."""
    for s in (-1, 1):
        ex = cx + s * gap
        ellipse(ex, cy, r, int(r * 1.18), (255, 255, 255))
        ring(ex, cy, r, int(r * 1.18), max(2, r // 6), INK)
        ellipse(ex + look_x, cy + look_y, max(3, r // 2),
                max(3, int(r * 0.58)), INK)
        ellipse(ex + look_x - r // 5, cy + look_y - r // 4,
                max(2, r // 6), max(2, r // 6), (255, 255, 255))
        if lid > 0:
            ellipse(ex, cy - int(r * (1.18 - lid)), r, int(r * 0.8),
                    (24, 32, 54), 0)  # placeholder keeps shape math honest


def brows(cx, cy, gap, r, tilt=0):
    line(cx - gap - r, cy - tilt, cx - gap + r, cy + tilt, 5, INK)
    line(cx + gap - r, cy + tilt, cx + gap + r, cy - tilt, 5, INK)


def mouth(cx, cy, w, kind="o"):
    if kind == "o":
        ellipse(cx, cy, w, int(w * 1.25), INK)
        ellipse(cx, cy + w // 3, w // 2, w // 3, (214, 90, 90))
    elif kind == "flat":
        line(cx - w, cy, cx + w, cy, 5, INK)
    elif kind == "grin":
        ring(cx, cy - w // 2, w, w, 5, INK, a0=15, a1=165)
    elif kind == "wobble":
        pts = [(cx - w + i * w // 4, cy + (6 if i % 2 else -6))
               for i in range(5)]
        for i in range(4):
            line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 5, INK)


def cheek(cx, cy, r):
    ellipse(cx, cy, r, int(r * 0.6), (255, 150, 150), 110)


def shadow(cx, cy, rx, ry=16):
    ellipse(cx, cy, rx, ry, (10, 26, 52), 90)


# ---------------------------------------------------------------- scene
def fridge():
    rect(0, 0, W, H, (10, 16, 34))                       # dark kitchen
    # fridge cavity with a soft vertical gradient
    for y in range(36, 992):
        t = (y - 36) / 956.0
        c = (int(168 - 92 * t), int(206 - 96 * t), int(232 - 78 * t))
        rect(56, y, 968, y + 1, c)
    # side walls in perspective
    poly([(56, 36), (128, 104), (128, 924), (56, 992)], (120, 164, 205))
    poly([(968, 36), (896, 104), (896, 924), (968, 992)], (104, 148, 192))
    poly([(56, 36), (968, 36), (896, 104), (128, 104)], (196, 224, 242))
    poly([(56, 992), (128, 924), (896, 924), (968, 992)], (70, 108, 152))
    rrect_outline(56, 36, 968, 992, 26, 7)
    # back-wall vent slits + frost sparkle
    for i in range(5):
        rrect(430, 128 + i * 22, 594, 140 + i * 22, 6, (140, 182, 218))
    for (x, y, s) in [(180, 300, 7), (830, 250, 6), (250, 520, 5),
                      (790, 470, 7), (160, 700, 5), (860, 660, 5)]:
        line(x - s, y, x + s, y, 2, (235, 248, 255), 170)
        line(x, y - s, x, y + s, 2, (235, 248, 255), 170)
    # shelves
    for sy in (330, 924):
        rect(128, sy, 896, sy + 14, (226, 242, 252))
        rect(128, sy + 14, 896, sy + 22, (110, 152, 196))
        line(128, sy, 896, sy, 4, INK)
    # crisper drawer hint at the very bottom
    rrect(300, 946, 724, 986, 14, (150, 196, 228), 160)
    rrect_outline(300, 946, 724, 986, 14, 4, (60, 92, 132))


def bulb_glow():
    # warm pool from the fridge bulb, against the cold blue
    for r, a in ((430, 26), (350, 34), (270, 44), (195, 54), (130, 66)):
        ellipse(512, 470, r, int(r * 0.82), (255, 214, 140), a)
    rrect(468, 104, 556, 132, 10, (90, 110, 140))
    rrect_outline(468, 104, 556, 132, 10, 4)
    ellipse(512, 158, 34, 40, (255, 226, 150))
    ring(512, 158, 34, 40, 4, INK)
    ellipse(500, 146, 10, 14, (255, 252, 230))


def clock():
    cx, cy, r = 212, 208, 66
    shadow(cx + 6, cy + r + 8, 52, 10)
    ellipse(cx, cy, r, r, (255, 250, 238))
    ring(cx, cy, r, r, 7, INK)
    for k in range(12):
        t = math.radians(k * 30)
        r1 = r - (16 if k % 3 == 0 else 10)
        line(int(cx + r1 * math.cos(t)), int(cy + r1 * math.sin(t)),
             int(cx + (r - 5) * math.cos(t)), int(cy + (r - 5) * math.sin(t)),
             4 if k % 3 == 0 else 2, INK)
    line(cx, cy, cx, cy - 42, 7, INK)          # minute hand up: :00
    line(cx, cy, cx + 34, cy, 9, (214, 64, 64))  # hour hand at 3
    ellipse(cx, cy, 8, 8, INK)
    # sleepy Zzz drifting off the clock
    for (x, y, s) in [(296, 150, 13), (326, 118, 17)]:
        line(x - s, y - s, x + s, y - s, 5, (220, 240, 255))
        line(x + s, y - s, x - s, y + s, 5, (220, 240, 255))
        line(x - s, y + s, x + s, y + s, 5, (220, 240, 255))


def door_crack_and_milk():
    # wedge of warm hallway light leaking in on the right
    poly([(968, 60), (968, 968), (872, 924), (900, 104)],
         (255, 196, 110), 120)
    poly([(968, 60), (968, 968), (930, 940), (938, 90)], (255, 224, 160), 190)
    line(900, 104, 872, 924, 5, (255, 240, 200), 200)
    # milk carton guard, saluting toward the crack, celery spear in hand
    x0, y0, x1, y1 = 764, 462, 876, 924
    shadow(820, 932, 70, 15)
    line(862, 580, 892, 420, 7, (86, 168, 92))            # celery spear
    for i in range(4):
        ellipse(892 + (i % 2) * 14 - 7, 414 - i * 18, 16, 10, (120, 205, 120))
        ring(892 + (i % 2) * 14 - 7, 414 - i * 18, 16, 10, 3, (52, 120, 66))
    poly([(x0, y0 + 56), (x0 + 26, y0), (x1 - 26, y0), (x1, y0 + 56)],
         (240, 248, 255))                                  # gable top
    outline_poly([(x0, y0 + 56), (x0 + 26, y0), (x1 - 26, y0), (x1, y0 + 56)], 5)
    rect(x0, y0 + 56, x1, y1, (252, 253, 255))
    rect(x0, y0 + 56, x0 + 22, y1, (214, 232, 248))        # cold side shade
    poly([(x0, 792), (x1, 748), (x1, 832), (x0, 876)], (66, 140, 220))
    rect(x0, y0 + 56, x1, y1, INK, 0)
    rrect_outline(x0, y0 + 56, x1, y1, 4, 6)
    line(x0 + 26, y0, x0 + 26, y0 + 56, 4, INK)
    line(x1 - 26, y0, x1 - 26, y0 + 56, 4, INK)
    ellipse(820, 712, 24, 24, (255, 214, 120))             # sun badge
    ring(820, 712, 24, 24, 4, INK)
    eyes(820, 622, 25, 17, look_x=8)                       # eyes on the crack
    brows(820, 592, 25, 15, tilt=-6)
    mouth(820, 662, 13, "flat")
    # saluting arm up to the gable, spear arm down
    line(x0 + 8, 640, 724, 548, 11, INK)
    line(x0 + 8, 640, 724, 548, 6, (252, 253, 255))
    ellipse(720, 542, 15, 15, (252, 253, 255)); ring(720, 542, 15, 15, 4, INK)
    line(x1 - 6, 660, 866, 596, 11, INK)
    line(x1 - 6, 660, 866, 596, 6, (252, 253, 255))
    ellipse(868, 592, 14, 14, (252, 253, 255)); ring(868, 592, 14, 14, 4, INK)
    # nervous sweat drop
    poly([(740, 478), (727, 508), (753, 508)], (140, 210, 255))
    ellipse(740, 510, 13, 11, (140, 210, 255))
    ring(740, 508, 13, 13, 3, (70, 140, 200))


def pizza_table():
    # open pizza box as the meeting table, lid propped behind
    shadow(500, 900, 300, 26)
    lid = [(268, 640), (300, 452), (700, 452), (732, 640)]
    poly(lid, (232, 186, 128))
    poly([(292, 622), (318, 478), (682, 478), (708, 622)], (246, 206, 152))
    outline_poly(lid, 6)
    # agenda sheet pinned on the lid's left wing, clear of the chairman
    poly([(316, 492), (404, 492), (408, 586), (312, 586)], (255, 252, 240))
    outline_poly([(316, 492), (404, 492), (408, 586), (312, 586)], 4)
    for i in range(4):
        line(330, 518 + i * 17, 392 - (i % 2) * 24, 518 + i * 17, 4,
             (120, 140, 180))
    ellipse(360, 492, 9, 9, (214, 64, 64)); ring(360, 492, 9, 9, 3, INK)
    # gavel sound ticks on the lid's right wing
    for (x1, y1, x2, y2) in [(648, 510, 676, 492), (656, 544, 690, 544),
                             (648, 578, 676, 596)]:
        line(x1, y1, x2, y2, 6, (170, 110, 60))
    # box body + top
    poly([(238, 700), (762, 700), (724, 884), (276, 884)], (214, 164, 104))
    outline_poly([(238, 700), (762, 700), (724, 884), (276, 884)], 6)
    poly([(238, 700), (276, 884), (340, 884), (322, 700)], (196, 144, 84))
    top = [(238, 700), (300, 632), (700, 632), (762, 700)]
    poly(top, (240, 196, 138))
    outline_poly(top, 6)
    # the last pizza, half-eaten, as the table centrepiece
    ellipse(500, 668, 150, 40, (244, 196, 110))
    ring(500, 668, 150, 40, 5, (196, 128, 62))
    ellipse(500, 664, 128, 32, (250, 214, 96))
    for (x, y) in [(430, 656), (500, 676), (566, 654), (468, 682), (536, 684)]:
        ellipse(x, y, 17, 8, (206, 74, 62))
        ring(x, y, 17, 8, 3, (150, 44, 40))
    for (x, y) in [(458, 646), (528, 660), (492, 650)]:
        ellipse(x, y, 12, 6, (96, 176, 92))
    # crumbs + a tiny raised flag of surrender (a napkin on a toothpick)
    for (x, y) in [(330, 690), (668, 688), (386, 706), (612, 708)]:
        ellipse(x, y, 7, 5, (214, 164, 104))
    line(648, 652, 648, 576, 4, (160, 110, 60))
    poly([(648, 576), (700, 590), (648, 608)], (255, 252, 240))
    outline_poly([(648, 576), (700, 590), (648, 608)], 4)


def pickle_chairman():
    cx = 500
    shadow(cx, 640, 104, 14)
    # jar body (glass) with pickles inside
    rrect(cx - 92, 330, cx + 92, 632, 30, (196, 232, 214))
    for (x, y, lean) in [(cx - 52, 470, -14), (cx + 54, 470, 14),
                         (cx - 50, 560, 10), (cx + 52, 560, -10)]:
        poly([(x - 24, y + 60), (x - 20 + lean, y - 60),
              (x + 20 + lean, y - 60), (x + 24, y + 60)], (92, 168, 84))
        outline_poly([(x - 24, y + 60), (x - 20 + lean, y - 60),
                      (x + 20 + lean, y - 60), (x + 24, y + 60)], 4,
                     (52, 112, 58))
        for k in range(3):
            ellipse(x + lean // 2 + (k - 1) * 10, y - 30 + k * 30, 4, 4,
                    (140, 205, 120))
    rrect(cx - 92, 330, cx + 92, 632, 30, (220, 248, 240), 70)  # glass sheen
    line(cx - 66, 372, cx - 66, 560, 10, (255, 255, 255), 150)
    rrect_outline(cx - 92, 330, cx + 92, 632, 30, 7)
    # lid worn like a chairman's hat, tilted
    poly([(cx - 104, 344), (cx + 100, 316), (cx + 104, 276), (cx - 100, 304)],
         (214, 64, 64))
    outline_poly([(cx - 104, 344), (cx + 100, 316), (cx + 104, 276),
                  (cx - 100, 304)], 6)
    for i in range(6):
        x = cx - 78 + i * 32
        line(x, 300 - i * 4, x + 2, 336 - i * 4, 5, (170, 40, 40))
    # face on the glass
    eyes(cx, 448, 36, 24, look_y=4)
    brows(cx, 408, 36, 22, tilt=8)                 # stern chairman brows
    mouth(cx, 512, 20, "o")                        # mid-speech
    cheek(cx - 66, 500, 16); cheek(cx + 66, 500, 16)
    # bow tie
    poly([(cx, 566), (cx - 44, 544), (cx - 44, 590)], (64, 96, 200))
    poly([(cx, 566), (cx + 44, 544), (cx + 44, 590)], (64, 96, 200))
    outline_poly([(cx, 566), (cx - 44, 544), (cx - 44, 590)], 4)
    outline_poly([(cx, 566), (cx + 44, 544), (cx + 44, 590)], 4)
    ellipse(cx, 566, 11, 11, (44, 70, 160)); ring(cx, 566, 11, 11, 4, INK)
    # arm raised with a spoon gavel + motion arcs
    line(cx + 88, 520, cx + 168, 420, 15, INK)
    line(cx + 88, 520, cx + 168, 420, 8, (150, 220, 190))
    line(cx + 168, 420, cx + 214, 330, 9, (170, 178, 192))
    ellipse(cx + 224, 306, 30, 42, (206, 214, 228))
    ring(cx + 224, 306, 30, 42, 5, INK)
    ellipse(cx + 214, 292, 10, 16, (255, 255, 255))
    for (x1, y1, x2, y2) in [(cx + 268, 252, cx + 296, 228),
                             (cx + 282, 306, cx + 316, 306),
                             (cx + 268, 360, cx + 296, 384)]:
        line(x1, y1, x2, y2, 7, (255, 226, 150))
    # other arm pointing at the agenda
    line(cx - 88, 520, cx - 158, 566, 15, INK)
    line(cx - 88, 520, cx - 158, 566, 8, (150, 220, 190))
    ellipse(cx - 164, 570, 16, 16, (150, 220, 190))
    ring(cx - 164, 570, 16, 16, 4, INK)


def cake():
    # guilty cake, right of the table, hiding its missing slice behind it
    cx, base = 652, 924
    # the hidden slice peeking out behind, held low
    poly([(cx + 88, 796), (cx + 216, 874), (cx + 94, 912)], (255, 240, 214))
    poly([(cx + 88, 796), (cx + 216, 874), (cx + 190, 890), (cx + 86, 828)],
         (244, 160, 190))
    outline_poly([(cx + 88, 796), (cx + 216, 874), (cx + 94, 912)], 6)
    ellipse(cx + 112, 816, 15, 15, (214, 64, 84)); ring(cx + 112, 816, 15, 15, 4, INK)
    line(cx + 60, 830, cx + 112, 862, 13, INK)      # arm clutching the slice
    line(cx + 60, 830, cx + 112, 862, 7, (255, 226, 196))
    shadow(cx, base + 8, 104, 15)
    ellipse(cx, base - 6, 116, 22, (226, 238, 250))          # plate
    ring(cx, base - 6, 116, 22, 5, INK)
    # cake body with a wedge missing on the left
    poly([(cx - 96, base - 14), (cx - 96, 756), (cx - 30, 800),
          (cx + 96, 756), (cx + 96, base - 14)], (255, 240, 214))
    outline_poly([(cx - 96, base - 14), (cx - 96, 756), (cx - 30, 800),
                  (cx + 96, 756), (cx + 96, base - 14)], 6)
    poly([(cx - 96, 756), (cx - 30, 800), (cx + 96, 756), (cx + 60, 724),
          (cx - 60, 724)], (255, 248, 230))                  # cut faces
    ellipse(cx, 738, 96, 26, (244, 160, 190))                # pink frosting top
    ring(cx, 738, 96, 26, 5, INK)
    for i in range(7):                                       # frosting drips
        x = cx - 84 + i * 28
        ellipse(x, 762 + (i % 2) * 12, 13, 20 + (i % 3) * 7, (244, 160, 190))
    rect(cx - 96, 836, cx + 96, 856, (244, 190, 205))        # jam layer
    line(cx - 96, 836, cx + 96, 836, 4, (214, 120, 150))
    line(cx - 96, 856, cx + 96, 856, 4, (214, 120, 150))
    for (x, y) in [(cx - 52, 716), (cx + 6, 706), (cx + 58, 718)]:
        ellipse(x, y, 15, 15, (214, 64, 84)); ring(x, y, 15, 15, 4, INK)
        ellipse(x - 5, y - 5, 5, 5, (255, 190, 200))
    # guilty sideways glance, wobble mouth, sweat
    eyes(cx + 6, 806, 30, 20, look_x=-10, look_y=-4)
    brows(cx + 6, 770, 30, 18, tilt=-7)
    mouth(cx + 6, 886, 17, "wobble")
    cheek(cx - 48, 844, 15); cheek(cx + 60, 844, 15)
    poly([(cx - 88, 736), (cx - 100, 764), (cx - 76, 764)], (140, 210, 255))
    ellipse(cx - 88, 766, 12, 10, (140, 210, 255))
    # innocent shrug arm
    line(cx - 92, 830, cx - 146, 786, 13, INK)
    line(cx - 92, 830, cx - 146, 786, 7, (255, 226, 196))
    ellipse(cx - 150, 782, 14, 14, (255, 226, 196))
    ring(cx - 150, 782, 14, 14, 4, INK)


def noodle_leftovers():
    # takeout tub of noodles raising a hand to speak, left of the table
    cx, base = 236, 924
    shadow(cx, base + 8, 92, 14)
    # raised noodle arm with a fork
    line(cx - 66, 820, cx - 128, 706, 12, INK)
    line(cx - 66, 820, cx - 128, 706, 7, (250, 214, 130))
    line(cx - 128, 706, cx - 142, 646, 6, (170, 178, 192))
    for dx in (-14, 0, 14):
        line(cx - 142 + dx, 646, cx - 142 + dx, 618, 5, (170, 178, 192))
    line(cx - 156, 646, cx - 128, 646, 5, (170, 178, 192))
    for (x1, y1, x2, y2) in [(cx - 104, 600, cx - 122, 582),
                             (cx - 112, 634, cx - 136, 634)]:
        line(x1, y1, x2, y2, 6, (255, 226, 150))
    # tub
    poly([(cx - 88, 776), (cx + 88, 776), (cx + 68, base), (cx - 68, base)],
         (252, 250, 244))
    outline_poly([(cx - 88, 776), (cx + 88, 776), (cx + 68, base),
                  (cx - 68, base)], 6)
    poly([(cx - 88, 776), (cx - 40, 776), (cx - 34, base), (cx - 68, base)],
         (226, 232, 240))
    ellipse(cx, 892, 25, 25, (214, 64, 64))                  # red stamp circle
    ring(cx, 892, 25, 25, 4, (160, 36, 36))
    ellipse(cx, 892, 11, 11, (255, 240, 220))
    # noodle hair mound with dangling strands
    ellipse(cx, 762, 92, 44, (250, 214, 130))
    ring(cx, 762, 92, 44, 5, (206, 158, 74))
    for i in range(6):
        x = cx - 72 + i * 29
        ring(x, 760, 15, 22, 5, (232, 186, 96), a0=0, a1=180)
    for (x, ln) in [(cx - 80, 64), (cx + 82, 52), (cx - 44, 40)]:
        line(x, 786, x - 6, 786 + ln, 7, (250, 214, 130))
        line(x, 786, x - 6, 786 + ln, 3, (206, 158, 74))
    ellipse(cx - 26, 736, 13, 10, (96, 176, 92))             # peas + carrot
    ellipse(cx + 34, 728, 13, 10, (96, 176, 92))
    rect(cx + 2, 722, cx + 22, 738, (244, 140, 62))
    eyes(cx, 806, 28, 19, look_x=6, look_y=-5)               # eager to speak
    brows(cx, 770, 28, 16, tilt=-6)
    mouth(cx, 848, 15, "grin")


def egg_audience():
    # front-centre egg carton below the table: one asleep, one taking notes
    x0, y0, x1, y1 = 336, 852, 612, 924
    shadow(474, 932, 150, 15)
    eggs = [(382, 838), (446, 830), (510, 830), (568, 838),
            (414, 866), (478, 862), (540, 866)]
    for i, (x, y) in enumerate(eggs):
        ellipse(x, y, 29, 36, (255, 248, 236))
        ring(x, y, 29, 36, 5, INK)
        ellipse(x - 9, y - 14, 8, 11, (255, 255, 255))
        if i == 0:                                           # asleep
            ring(x - 12, y - 2, 9, 7, 4, INK, a0=10, a1=170)
            ring(x + 12, y - 2, 9, 7, 4, INK, a0=10, a1=170)
            ellipse(x, y + 18, 7, 9, INK)
            for (zx, zy, s) in [(x + 40, y - 44, 9), (x + 62, y - 68, 12)]:
                line(zx - s, zy - s, zx + s, zy - s, 4, (220, 240, 255))
                line(zx + s, zy - s, zx - s, zy + s, 4, (220, 240, 255))
                line(zx - s, zy + s, zx + s, zy + s, 4, (220, 240, 255))
        elif i == 5:                                         # note-taker
            eyes(x, y - 6, 11, 8, look_y=4)
            mouth(x, y + 17, 7, "flat")
        else:
            eyes(x, y - 6, 11, 8, look_x=3, look_y=-3)
            mouth(x, y + 17, 7, "o" if i % 2 else "grin")
    # carton front with scalloped rim, drawn over the eggs' bases
    poly([(x0, y1), (x0, y0 + 44)] +
         [(x0 + 36 + i * 36, y0 + 44 - (18 if i % 2 else 0))
          for i in range(7)] +
         [(x1, y0 + 44), (x1, y1)], (196, 164, 128))
    outline_poly([(x0, y1), (x0, y0 + 44), (x1, y0 + 44), (x1, y1)], 6)
    for i in range(4):
        x = x0 + 40 + i * 68
        poly([(x, y1), (x + 16, y0 + 62), (x + 44, y0 + 62), (x + 52, y1)],
             (178, 144, 106))
    # tiny notepad + pencil in front of the note-taker
    poly([(516, 888), (568, 882), (572, 918), (520, 924)], (255, 252, 240))
    outline_poly([(516, 888), (568, 882), (572, 918), (520, 924)], 4)
    for i in range(3):
        line(526, 894 + i * 9, 558 - i * 8, 892 + i * 9, 3, (120, 140, 180))
    line(568, 916, 596, 886, 8, (244, 196, 62))
    poly([(596, 886), (604, 870), (588, 878)], (255, 226, 196))
    outline_poly([(596, 886), (604, 870), (588, 878)], 3)


def top_shelf_extras():
    # sleepy jam jar + a tomato dozing on the top shelf (depth, not clutter)
    shadow(760, 338, 62, 10)
    rrect(706, 216, 814, 330, 18, (214, 74, 92))
    rrect_outline(706, 216, 814, 330, 18, 6)
    rect(698, 188, 822, 220, (244, 196, 62))
    rrect_outline(698, 188, 822, 220, 8, 5)
    line(722, 240, 722, 306, 9, (255, 190, 200), 160)
    ring(736, 272, 11, 8, 4, INK, a0=10, a1=170)     # closed sleepy eyes
    ring(784, 272, 11, 8, 4, INK, a0=10, a1=170)
    mouth(760, 300, 9, "o")
    shadow(872, 338, 44, 9)
    ellipse(872, 292, 42, 40, (226, 74, 62))
    ring(872, 292, 42, 40, 5, INK)
    ellipse(856, 276, 11, 8, (255, 170, 150))
    for dx in (-18, 0, 18):
        line(872, 256, 872 + dx, 238, 6, (74, 160, 84))
    ring(856, 296, 9, 7, 4, INK, a0=10, a1=170)
    ring(888, 296, 9, 7, 4, INK, a0=10, a1=170)
    # cheese wedge dozing on the top shelf, clear of the clock
    shadow(340, 338, 58, 10)
    poly([(284, 330), (396, 330), (396, 248)], (250, 206, 84))
    outline_poly([(284, 330), (396, 330), (396, 248)], 6)
    for (x, y, r) in [(362, 308, 13), (326, 322, 9), (380, 276, 8)]:
        ellipse(x, y, r, r, (232, 178, 56))
        ring(x, y, r, r, 3, (196, 140, 40))
    ring(348, 296, 9, 7, 4, INK, a0=10, a1=170)
    ring(376, 296, 9, 7, 4, INK, a0=10, a1=170)
    mouth(362, 318, 8, "o")


def vignette():
    for i in range(46):
        a = int(120 * (1 - i / 46))
        rect(0, i, W, i + 1, (4, 8, 20), a)
        rect(0, H - 1 - i, W, H - i, (4, 8, 20), a)
        rect(i, 0, i + 1, H, (4, 8, 20), a)
        rect(W - 1 - i, 0, W - i, H, (4, 8, 20), a)


def draw():
    fridge()
    bulb_glow()
    clock()
    top_shelf_extras()
    door_crack_and_milk()
    pizza_table()
    pickle_chairman()
    noodle_leftovers()
    cake()
    egg_audience()
    vignette()


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out:
        out = "/output" if os.access("/output", os.W_OK) else \
            os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
