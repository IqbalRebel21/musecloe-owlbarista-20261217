#!/usr/bin/env python3
"""Sleepy Owl Barista - cozy storybook scene drawn with PIL.
Writes /output/entry.png (1024x1024) when run in the grader,
and ./entry.png locally as a fallback preview.
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S
random.seed(20261217)

def C(hexs):
    hexs = hexs.lstrip('#')
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

# palette - warm morning cafe
WALL_TOP, WALL_BOT = C('#f7d9a8'), C('#eebd85')
WOOD_D, WOOD, WOOD_L = C('#7a4a2b'), C('#9c6338'), C('#c07f47')
TEAL, TEAL_D, TEAL_L = C('#2e7d74'), C('#1f5c55'), C('#4aa79b')
CREAM, PAPER = C('#fff6e3'), C('#fffaf0')
BROWN, BROWN_D, BROWN_L = C('#8a5a33'), C('#5f3c20'), C('#b07a45')
BELLY, FACE = C('#f6e3bd'), C('#fbeed2')
COFFEE, COFFEE_L = C('#6b3a1e'), C('#8a5228')
PINK, RED = C('#f2a49a'), C('#c94f42')
GOLD, INK = C('#e9a13b'), C('#3a2617')

img = Image.new('RGB', (W, H), WALL_TOP)
d = ImageDraw.Draw(img, 'RGBA')

def sc(v):  # scale a 1024-space value
    return v * S

def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]

def ell(x0, y0, x1, y1, **kw):
    d.ellipse(box(x0, y0, x1, y1), **kw)

def rrect(x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), **kw)

def line(pts, fill, width=4, joint='curve'):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(width)), joint=joint)

def poly(pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)

def arc(x0, y0, x1, y1, a0, a1, fill, width=4):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(sc(width)))

def bez(p0, p1, p2, p3, n=48):
    pts = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        x = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
        y = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

def heart_pts(cx, cy, size, tilt=0.0, squash=1.0, lopsided=0.0):
    """Parametric heart; lopsided inflates the left lobe (the gag)."""
    pts = []
    for i in range(121):
        t = 2 * math.pi * i / 120
        x = 16 * math.sin(t) ** 3
        y = 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)
        # inflate left lobe, shrink right lobe -> hilariously crooked
        if x < 0:
            x *= (1 + lopsided); y *= (1 + lopsided * 0.55)
        else:
            x *= (1 - lopsided * 0.45); y *= (1 - lopsided * 0.3)
        x, y = x * size / 17.0, -y * size / 17.0 * squash
        xr = x * math.cos(tilt) - y * math.sin(tilt)
        yr = x * math.sin(tilt) + y * math.cos(tilt)
        pts.append((cx + xr, cy + yr))
    return pts

# ---------- background wall gradient ----------
for y in range(H):
    t = y / H
    col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
    d.line([(0, y), (W, y)], fill=col)

# soft morning glow, upper left
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse(box(-260, -300, 620, 560), fill=(255, 236, 180, 120))
img.paste(Image.alpha_composite(img.convert('RGBA'), glow.filter(ImageFilter.GaussianBlur(sc(60)))).convert('RGB'), (0, 0))
d = ImageDraw.Draw(img, 'RGBA')

# wall panel stripes (subtle wallpaper)
for x in range(40, 1024, 92):
    line([(x, 0), (x, 790)], (255, 255, 255, 26), 10)

# ---------- arched window, left, morning sky ----------
rrect(48, 70, 300, 470, 120, fill=C('#ffe9b8'), outline=WOOD_D, width=int(sc(10)))
# sky inside (clipped look via inner shape)
rrect(66, 88, 282, 452, 104, fill=C('#bfe3ea'))
ell(96, 118, 196, 218, fill=C('#ffd95e'))                    # sun
ell(96, 118, 196, 218, outline=C('#f0b93e'), width=int(sc(5)))
for cx, cy, s in [(215, 165, 34), (240, 150, 26), (120, 300, 26), (150, 288, 20)]:
    ell(cx-s, cy-s*0.55, cx+s, cy+s*0.55, fill=(255, 255, 255, 225))
# distant rooftops
poly([(66, 452), (66, 392), (130, 356), (196, 392), (196, 452)], fill=C('#d98d63'))
poly([(180, 452), (180, 404), (238, 372), (282, 404), (282, 452)], fill=C('#c4744f'))
for wx, wy in [(104, 402), (150, 402), (222, 414)]:
    rrect(wx, wy, wx+22, wy+30, 4, fill=C('#ffe9a8'))
# window frame cross + sill
line([(174, 84), (174, 456)], WOOD_D, 9)
line([(60, 278), (288, 278)], WOOD_D, 9)
rrect(36, 458, 312, 486, 10, fill=WOOD, outline=WOOD_D, width=int(sc(4)))
# plant on sill
poly([(58, 458), (68, 420), (112, 420), (120, 458)], fill=C('#c96f4a'), outline=C('#9c4f30'), width=int(sc(3)))
for a in range(-70, 81, 28):
    ex = 90 + 46 * math.sin(math.radians(a)); ey = 420 - 52 * math.cos(math.radians(a)) + abs(a) * 0.25
    line([(90, 424), ((90+ex)/2, (424+ey)/2 - 8), (ex, ey)], C('#3e7d4e'), 6)
    ell(ex-13, ey-9, ex+13, ey+9, fill=C('#57a05f'))

# ---------- shelves with cups & jars, right ----------
for sy in (150, 300):
    rrect(712, sy, 990, sy+18, 8, fill=WOOD, outline=WOOD_D, width=int(sc(4)))
    for bx in (740, 950):
        poly([(bx, sy+18), (bx+16, sy+18), (bx, sy+48)], fill=WOOD_D)
# cups on top shelf
for i, col in enumerate([TEAL, RED, GOLD, C('#7a9cc4')]):
    cx = 758 + i * 62
    rrect(cx-22, 108, cx+22, 150, 8, fill=col, outline=(0, 0, 0, 60), width=int(sc(3)))
    arc(cx+12, 116, cx+40, 144, -80, 80, col, 7)
    ell(cx-22, 102, cx+22, 118, fill=PAPER)
# jars on lower shelf
for i, (col, lid) in enumerate([(C('#a9713f'), WOOD_D), (C('#e8dcc0'), RED), (C('#8a5a33'), TEAL_D)]):
    cx = 772 + i * 78
    rrect(cx-30, 222, cx+30, 300, 12, fill=col, outline=(0, 0, 0, 55), width=int(sc(3)))
    rrect(cx-32, 206, cx+32, 228, 8, fill=lid)
    rrect(cx-17, 242, cx+17, 278, 6, fill=(255, 246, 227, 215))
    ell(cx-6, 250, cx+6, 270, fill=C('#6b3a1e'))
    line([(cx, 252), (cx, 268)], C('#3d2210'), 3)

# bunting across the top
pts = bez((300, 40), (480, 110), (700, 110), (1010, 30))
line(pts, (122, 74, 43, 200), 4)
flag_cols = [RED, GOLD, TEAL, PINK, C('#7a9cc4')]
for i in range(9):
    p = pts[4 + i * 5]; q = pts[7 + i * 5]
    mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2 + 40
    poly([p, q, (mx, my)], fill=flag_cols[i % len(flag_cols)])

# ---------- counter ----------
# top surface plane (mug + saucer sit on it), then vertical front
poly([(-20, 758), (1044, 758), (1044, 945), (-20, 945)], fill=WOOD_L)
for gy in (792, 838, 888, 928):
    line([(-20, gy), (1044, gy)], (140, 88, 48, 140), 4)
rrect(-20, 750, 1044, 776, 12, fill=C('#cf9257'), outline=WOOD_D, width=int(sc(4)))
rrect(-20, 942, 1044, 1044, 0, fill=WOOD)
line([(-20, 942), (1044, 942)], WOOD_D, 7)
for x in range(30, 1024, 128):
    line([(x, 954), (x, 1024)], (95, 60, 32, 160), 5)
for i in range(60):
    gx, gy = random.uniform(0, 1024), random.uniform(782, 862)
    line([(gx, gy), (gx + random.uniform(18, 52), gy)], (122, 74, 43, 80), 3)
# checkered cloth runner under the mug area (on the surface)
for i in range(6):
    for j in range(3):
        if (i + j) % 2 == 0:
            d.rectangle(box(548 + i*74, 796 + j*24, 622 + i*74, 820 + j*24), fill=(201, 79, 66, 105))

# small props left on counter: croissant plate + beans jar
ell(40, 788, 228, 836, fill=PAPER, outline=C('#d8c9a8'), width=int(sc(4)))
ell(62, 798, 206, 830, fill=C('#f3e7cd'))
for k in range(5):  # croissant segments
    cx = 92 + k * 24; cy = 804 - 16 * math.sin(math.pi * k / 4)
    ell(cx-20, cy-17, cx+20, cy+17, fill=C('#d99a4e'), outline=C('#a96f2e'), width=int(sc(3)))
    arc(cx-13, cy-12, cx+13, cy+12, 200, 340, C('#a96f2e'), 4)

# ================================================================
# OWL  (big, centre-left, standing behind counter)
# ================================================================
OX, OY = 392, 470          # body centre
# ground / counter shadow
ell(180, 756, 620, 812, fill=(70, 40, 18, 90))

# tail feathers peeking left
for k, ang in enumerate((-38, -14, 12)):
    ex = OX - 196 + 10 * k; ey = OY + 218 + 26 * k
    poly([(OX-128, OY+150), (ex, ey), (OX-84, OY+196)], fill=BROWN_D)

# body: plump teardrop
body = []
for i in range(121):
    t = 2 * math.pi * i / 120
    rx = 196 * (1 - 0.10 * math.sin(t))
    ry = 252
    body.append((OX + rx * math.cos(t), OY + ry * math.sin(t) - 14 * math.cos(t) ** 2))
poly(body, fill=BROWN)
# body shading: darker right edge, warm light left
shade = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(shade)
sd.ellipse(box(OX+40, OY-260, OX+230, OY+270), fill=(70, 40, 16, 95))
sd.ellipse(box(OX-230, OY-280, OX-30, OY+120), fill=(255, 220, 160, 70))
mask = Image.new('L', (W, H), 0); md = ImageDraw.Draw(mask)
md.polygon([(sc(x), sc(y)) for x, y in body], fill=255)
img.paste(Image.alpha_composite(img.convert('RGBA'),
          Image.composite(shade.filter(ImageFilter.GaussianBlur(sc(36))),
                          Image.new('RGBA', (W, H), (0, 0, 0, 0)), mask)).convert('RGB'), (0, 0))
d = ImageDraw.Draw(img, 'RGBA')

# feather scallops on body sides
for row in range(6):
    for colx in range(7):
        fx = OX - 168 + colx * 56 + (28 if row % 2 else 0)
        fy = OY - 60 + row * 52
        if abs(fx - OX) < 118 and fy > OY - 30:
            continue  # belly area
        arc(fx-24, fy-16, fx+24, fy+22, 15, 165, (95, 60, 32, 130), 5)

# belly
ell(OX-128, OY-6, OX+128, OY+252, fill=BELLY)
for row in range(5):
    for colx in range(4):
        fx = OX - 84 + colx * 56 + (28 if row % 2 else 0)
        fy = OY + 52 + row * 44
        arc(fx-20, fy-13, fx+20, fy+18, 15, 165, (196, 158, 104, 170), 5)

# ---- apron (teal, over belly) ----
# neck straps up to the throat (drawn before bib + head)
line([(OX-88, OY-34), (OX-138, OY-108)], TEAL_D, 17)
line([(OX+88, OY-34), (OX+138, OY-108)], TEAL_D, 17)
apron = [(OX-104, OY-44), (OX+104, OY-44), (OX+142, OY+238), (OX-142, OY+238)]
# rounded bottom via ellipse blend, skirt reaches the counter back edge
poly(apron, fill=TEAL)
ell(OX-142, OY+150, OX+142, OY+292, fill=TEAL)
# apron shading + stitching
line([(OX-100, OY-28), (OX-132, OY+222)], TEAL_L, 7)
arc(OX-126, OY+150, OX+126, OY+276, 8, 172, (255, 246, 227, 190), 4)
line([(OX-104, OY-44), (OX+104, OY-44)], TEAL_D, 8)
# waist strap across the apron with a front knot
line([(OX-126, OY+92), (OX+126, OY+92)], TEAL_D, 16)
ell(OX-20, OY+76, OX+20, OY+110, fill=TEAL_D)
line([(OX-8, OY+106), (OX-30, OY+140)], TEAL_D, 11)
line([(OX+10, OY+106), (OX+34, OY+138)], TEAL_D, 11)
line([(OX-128, OY+96), (OX-196, OY+128)], TEAL_D, 12)   # bow tails
line([(OX-128, OY+96), (OX-188, OY+66)], TEAL_D, 12)
ell(OX-146, OY+80, OX-112, OY+112, fill=TEAL_D)
# pocket with tiny spoon + heart patch
rrect(OX-58, OY+128, OX+58, OY+206, 16, fill=TEAL_D, outline=(255, 246, 227, 200), width=int(sc(4)))
line([(OX+30, OY+132), (OX+52, OY+84)], C('#c9ccd4'), 9)
ell(OX+38, OY+62, OX+68, OY+92, fill=C('#dde1e8'), outline=C('#9aa0ac'), width=int(sc(3)))
poly(heart_pts(OX-26, OY+166, 30, tilt=-0.16, lopsided=0.12), fill=PINK)
# buttons
for bx in (OX-88, OX+88):
    ell(bx-11, OY+44, bx+11, OY+66, fill=GOLD, outline=C('#b97a24'), width=int(sc(3)))

# ---- head ----
HX, HY = OX + 6, OY - 196
# ruffled ear tufts (zigzag feathers)
for side in (-1, 1):
    base_x = HX + side * 118
    tuft = [(base_x, HY-88)]
    for k in range(5):
        tuft.append((base_x + side * (44 - k * 7), HY - 168 + k * 22))
        tuft.append((base_x + side * (10 - k * 2), HY - 128 + k * 22))
    tuft.append((base_x - side * 26, HY - 60))
    poly(tuft, fill=BROWN_D)
    line([(base_x, HY-92), (base_x + side*30, HY-150)], BROWN_L, 6)
# stray ruffled feathers on top
for ang, ln in [(-32, 56), (-8, 70), (18, 60), (42, 44)]:
    ex = HX + ln * math.sin(math.radians(ang)); ey = HY - 128 - ln * math.cos(math.radians(ang)) * 0.72
    line(bez((HX, HY-122), (HX + (ex-HX)*0.3, HY-158), (ex, ey+22), (ex + 12, ey)), BROWN_D, 11)

ell(HX-168, HY-140, HX+168, HY+142, fill=BROWN)
# face disc (heart-ish cream mask): two lobes + chin
ell(HX-138, HY-112, HX+6, HY+72, fill=FACE)
ell(HX-6, HY-112, HX+138, HY+72, fill=FACE)
poly([(HX-96, HY+34), (HX+96, HY+34), (HX, HY+128)], fill=FACE)
ell(HX-96, HY+6, HX+96, HY+128, fill=FACE)
# brow feather arcs
arc(HX-128, HY-118, HX-16, HY-30, 180, 330, (176, 122, 69, 200), 8)
arc(HX+16, HY-118, HX+128, HY-30, 210, 360, (176, 122, 69, 200), 8)

# LEFT eye: wide open, looking down-right at the mug (earnest)
EXL, EYL = HX - 66, HY - 6
ell(EXL-46, EYL-52, EXL+46, EYL+52, fill=PAPER, outline=(95, 60, 32, 160), width=int(sc(4)))
ell(EXL-30, EYL-34, EXL+38, EYL+40, fill=C('#4a2c14'))       # iris, shifted toward mug
ell(EXL-16, EYL-20, EXL+24, EYL+26, fill=C('#1d1108'))      # pupil
ell(EXL+2, EYL-26, EXL+22, EYL-6, fill=(255, 255, 255, 255))
ell(EXL-12, EYL+10, EXL+2, EYL+24, fill=(255, 255, 255, 200))
# upper lid line + lashes
arc(EXL-48, EYL-56, EXL+48, EYL+40, 185, 352, INK, 8)
for a in (215, 250, 292):
    x0 = EXL + 47 * math.cos(math.radians(a)); y0 = EYL - 8 + 50 * math.sin(math.radians(a))
    line([(x0, y0), (x0 - 12, y0 - 14)], INK, 6)

# RIGHT eye: HALF-SHUT, heavy sleepy lid (the brief's key trait)
EXR, EYR = HX + 70, HY - 2
ell(EXR-46, EYR-52, EXR+46, EYR+52, fill=PAPER, outline=(95, 60, 32, 160), width=int(sc(4)))
ell(EXR-26, EYR-16, EXR+34, EYR+44, fill=C('#4a2c14'))
ell(EXR-12, EYR-4, EXR+22, EYR+36, fill=C('#1d1108'))
ell(EXR+4, EYR+2, EXR+20, EYR+18, fill=(255, 255, 255, 255))
# heavy lid covering top ~60%: follows the eye ellipse, droopy lower edge
lid = []
for i in range(25):                      # over the top of the eye ellipse
    a = math.pi + math.pi * i / 24
    lid.append((EXR + 47 * math.cos(a), EYR + 53 * math.sin(a)))
for i in range(17):                      # back along the droopy lid line
    t = i / 16
    lid.append((EXR + 47 - 94 * t, EYR + 14 - 18 * math.sin(math.pi * t)))
poly(lid, fill=C('#c98f55'))
line([(EXR-48, EYR+2), (EXR-20, EYR+16), (EXR+16, EYR+16), (EXR+48, EYR-2)], INK, 9)
# sleepy lashes drooping from lid edge
for lx in (EXR-34, EXR-8, EXR+20, EXR+40):
    line([(lx, EYR+14), (lx - 4, EYR+30)], INK, 6)
# under-eye sleepy crease
arc(EXR-34, EYR+22, EXR+34, EYR+58, 20, 160, (176, 122, 69, 220), 5)
arc(EXL-34, EYL+26, EXL+34, EYL+60, 20, 160, (176, 122, 69, 160), 5)

# beak: small, slightly open with effort (tongue tip of concentration)
poly([(HX-24, HY+44), (HX+26, HY+44), (HX+2, HY+84)], fill=GOLD, outline=C('#b97a24'), width=int(sc(3)))
poly([(HX-13, HY+62), (HX+15, HY+62), (HX+2, HY+84)], fill=C('#e07a5f'))
line([(HX-24, HY+44), (HX+26, HY+44)], C('#b97a24'), 5)
# blush
ell(HX-142, HY+42, HX-84, HY+76, fill=(242, 164, 154, 150))
ell(HX+92, HY+42, HX+148, HY+74, fill=(242, 164, 154, 150))
# sleepy Zzz drifting up-right of head
def zzz(cx, cy, s, alpha):
    line([(cx-s, cy-s), (cx+s, cy-s), (cx-s, cy+s), (cx+s, cy+s)], (90, 110, 160, alpha), max(4, s*0.32))
zzz(HX+178, HY-72, 13, 235)
zzz(HX+210, HY-112, 17, 195)
zzz(HX+242, HY-150, 21, 150)

# ---- left wing resting on counter (steadying, sleepy lean) ----
wing_l = bez((OX-168, OY+30), (OX-238, OY+150), (OX-222, OY+268), (OX-150, OY+300))
wing_l += bez((OX-150, OY+300), (OX-118, OY+220), (OX-118, OY+110), (OX-104, OY+40))
poly(wing_l, fill=BROWN_D)
ell(OX-218, OY+14, OX-128, OY+102, fill=BROWN_D)   # rounded shoulder cap
for k in range(4):
    line(bez((OX-206+k*4, OY+96+k*46), (OX-196, OY+140+k*46), (OX-168, OY+168+k*42), (OX-140, OY+182+k*40)),
         (176, 122, 69, 170), 6)
# wingtip feathers on counter
for k in range(3):
    ell(OX-196+k*30, OY+282, OX-158+k*30, OY+316, fill=BROWN_D)

# ================================================================
# MUG (foreground right, big) + crooked heart latte art
# ================================================================
MX, MY = 742, 700           # mug centre / rim centre height
MW, MH = 330, 238           # width / body height
# saucer + shadow
ell(MX-228, MY+196, MX+228, MY+268, fill=(70, 40, 18, 90))
ell(MX-214, MY+182, MX+214, MY+252, fill=PAPER, outline=C('#d8c9a8'), width=int(sc(4)))
ell(MX-158, MY+196, MX+158, MY+240, fill=C('#f3e7cd'))
# handle (behind body right)
arc(MX+96, MY+30, MX+240, MY+182, -80, 84, RED, 34)
arc(MX+96, MY+30, MX+240, MY+182, -80, 84, C('#a83a2f'), 10)
ell(MX+142, MY+26, MX+180, MY+64, fill=RED)        # handle attach point
# mug body: tapered ceramic, warm red
body_mug = [(MX-MW//2, MY), (MX+MW//2, MY), (MX+MW//2-34, MY+MH-26),
            (MX+MW//2-70, MY+MH), (MX-MW//2+70, MY+MH), (MX-MW//2+34, MY+MH-26)]
poly(body_mug, fill=RED)
# ceramic shading + gloss
shade2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); s2 = ImageDraw.Draw(shade2)
s2.ellipse(box(MX+30, MY-30, MX+210, MY+MH+40), fill=(90, 20, 14, 110))
s2.ellipse(box(MX-190, MY-10, MX-60, MY+MH), fill=(255, 190, 160, 80))
mask2 = Image.new('L', (W, H), 0); m2 = ImageDraw.Draw(mask2)
m2.polygon([(sc(x), sc(y)) for x, y in body_mug], fill=255)
img.paste(Image.alpha_composite(img.convert('RGBA'),
          Image.composite(shade2.filter(ImageFilter.GaussianBlur(sc(30))),
                          Image.new('RGBA', (W, H), (0, 0, 0, 0)), mask2)).convert('RGB'), (0, 0))
d = ImageDraw.Draw(img, 'RGBA')
# cream band + polka dots on mug
line([(MX-MW//2+16, MY+150), (MX+MW//2-16, MY+150)], (255, 246, 227, 220), 7)
for i in range(5):
    dx = MX - 112 + i * 56
    ell(dx-11, MY+176, dx+11, MY+198, fill=(255, 246, 227, 235))
# little heart emblem on mug front (straight one, for contrast gag)
poly(heart_pts(MX, MY+92, 42, tilt=0.0, lopsided=0.0), fill=(255, 246, 227, 240))

# coffee surface (rim ellipse)
ell(MX-MW//2, MY-58, MX+MW//2, MY+58, fill=PAPER, outline=C('#d8c9a8'), width=int(sc(4)))
ell(MX-MW//2+18, MY-46, MX+MW//2-18, MY+46, fill=COFFEE)
ell(MX-MW//2+40, MY-36, MX+MW//2-90, MY+18, fill=(138, 82, 40, 130))
# THE crooked heart: clearly a heart, tilted, left lobe inflated, right shrunk
heart = heart_pts(MX+2, MY-4, 92, tilt=-0.26, squash=0.50, lopsided=0.38)
poly(heart, fill=CREAM)
line(heart + [heart[0]], (150, 96, 52, 200), 4)
# a drip escaping to the right (comedy)
ell(MX+118, MY+18, MX+140, MY+34, fill=CREAM)
# foam speckles / bubbles
for _ in range(26):
    bx = MX + random.uniform(-140, 140); by = MY + random.uniform(-36, 36)
    if ((bx-MX)/148)**2 + ((by-MY)/42)**2 < 0.92:
        r = random.uniform(2.5, 6)
        ell(bx-r, by-r*0.6, bx+r, by+r*0.6, fill=(255, 246, 227, 150))
# milk splash crown where stream lands
for a in range(0, 360, 45):
    sx = MX - 118 + 20 * math.cos(math.radians(a)); sy = MY - 22 + 9 * math.sin(math.radians(a))
    ell(sx-7, sy-5, sx+7, sy+5, fill=CREAM)

# ================================================================
# MILK PITCHER in right wing, pouring stream into mug
# ================================================================
PX, PY = 588, 452           # pitcher centre, tilted toward mug
# right wing reaching out holding pitcher (drawn first, behind pitcher)
wing_r = bez((OX+150, OY+36), (OX+248, OY+6), (PX-30, PY+66), (PX+6, PY+96))
wing_r += bez((PX+6, PY+96), (PX-70, PY+118), (OX+196, OY+128), (OX+128, OY+118))
poly(wing_r, fill=BROWN_D)
for k in range(3):
    line(bez((OX+168, OY+52+k*26), (OX+250, OY+30+k*26), (PX-56, PY+72+k*18), (PX-6, PY+92+k*10)),
         (176, 122, 69, 170), 6)

# pitcher body (stainless, tilted): trapezoid leaning right, spout at right
pitcher = [(PX-92, PY-72), (PX+66, PY-96), (PX+104, PY-58), (PX+78, PY+86),
           (PX+40, PY+112), (PX-58, PY+104), (PX-92, PY+70)]
poly(pitcher, fill=C('#c9ccd4'), outline=C('#8b909c'), width=int(sc(4)))
# metal shading bands
poly([(PX-92, PY-72), (PX-34, PY-80), (PX-40, PY+106), (PX-58, PY+104), (PX-92, PY+70)], fill=(255, 255, 255, 130))
poly([(PX+34, PY-90), (PX+66, PY-96), (PX+104, PY-58), (PX+78, PY+86), (PX+40, PY+112)], fill=(110, 116, 130, 120))
# milk surface at pitcher mouth
ell(PX-92, PY-92, PX+72, PY-52, fill=CREAM, outline=C('#8b909c'), width=int(sc(4)))
ell(PX-70, PY-84, PX+30, PY-60, fill=(255, 251, 240, 255))
# spout lip pointing down-right toward mug
poly([(PX+60, PY-92), (PX+128, PY-52), (PX+104, PY-34), (PX+66, PY-58)], fill=C('#dde1e8'),
     outline=C('#8b909c'), width=int(sc(3)))
# handle left
arc(PX-152, PY-58, PX-62, PY+62, 55, 305, C('#8b909c'), 17)
arc(PX-152, PY-58, PX-62, PY+62, 55, 305, C('#c9ccd4'), 8)
# wingtip feathers gripping pitcher
for k in range(3):
    ell(PX-108+k*8, PY+52+k*26, PX-52+k*8, PY+88+k*26, fill=BROWN_D)
    arc(PX-104+k*8, PY+56+k*26, PX-56+k*8, PY+84+k*26, 300, 90, BROWN_L, 5)

# pouring stream: from spout tip down to splash point on coffee
SPOUT = (PX + 122, PY - 44)
LAND = (MX - 118, MY - 24)
stream = bez(SPOUT, (SPOUT[0] + 26, SPOUT[1] + 92), (LAND[0] - 6, LAND[1] - 110), LAND)
line(stream, (255, 251, 240, 255), 15)
line(stream, (255, 255, 255, 255), 7)
# droplets along stream
for t in (0.30, 0.52, 0.74):
    i = int(t * (len(stream) - 1)); dx, dy = stream[i]
    ell(dx+16, dy-6, dx+30, dy+12, fill=(255, 251, 240, 235))

# steam curls rising from mug (avoid stream side)
for sx, ph in [(MX+58, 0.0), (MX+128, 1.4)]:
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((sx + 30 * math.sin(ph + t * 5.2) * (0.4 + t), MY - 66 - t * 190))
    line(pts, (255, 255, 255, 165), 13)
    line(pts, (255, 255, 255, 220), 6)

# scattered coffee beans on counter near mug
for bx, by, a in [(500, 822, 20), (548, 848, -30), (470, 856, 55), (952, 902, 40)]:
    ell(bx-17, by-12, bx+17, by+12, fill=C('#5a3418'), outline=C('#3d2210'), width=int(sc(3)))
    line([(bx-13, by), (bx+13, by)], C('#2e1a0a'), 4)
# spoon on saucer
line([(MX-196, MY+224), (MX-96, MY+206)], C('#c9ccd4'), 10)
ell(MX-104, MY+192, MX-58, MY+222, fill=C('#dde1e8'), outline=C('#9aa0ac'), width=int(sc(3)))

# warm vignette
vig = Image.new('RGBA', (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vig)
vd.ellipse(box(-240, -240, 1264, 1264), outline=(90, 45, 15, 120), width=int(sc(190)))
img.paste(Image.alpha_composite(img.convert('RGBA'),
          vig.filter(ImageFilter.GaussianBlur(sc(90)))).convert('RGB'), (0, 0))

out = img.resize((1024, 1024), Image.LANCZOS)
os.makedirs('/output', exist_ok=True)
try:
    out.save('/output/entry.png', optimize=True)
except OSError:
    pass
out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entry.png'), optimize=True)
print('wrote entry.png 1024x1024')
