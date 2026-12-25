import os, math, random
from PIL import Image, ImageDraw

S = 2
W = 1024 * S
img = Image.new("RGB", (W, W), (246, 231, 205))
d = ImageDraw.Draw(img, "RGBA")
random.seed(7)

def sc(v): return v * S
def box(x0, y0, x1, y1): return [sc(x0), sc(y0), sc(x1), sc(y1)]
def ell(x0, y0, x1, y1, **k): d.ellipse(box(x0, y0, x1, y1), **k)
def rrect(x0, y0, x1, y1, r, **k): d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), **k)
def poly(pts, **k): d.polygon([(sc(x), sc(y)) for x, y in pts], **k)
def line(pts, fill, w=6): d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(w), joint="curve")
def arc(x0, y0, x1, y1, a0, a1, fill, w=6):
    # normalize wrap-around arcs so every Pillow version draws them the same
    if a1 < a0: a1 += 360
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(w))

INK = (74, 48, 32)
# wall + floor
d.rectangle(box(0, 0, 1024, 700), fill=(248, 234, 210))
d.rectangle(box(0, 700, 1024, 1024), fill=(196, 141, 92))
for y in range(740, 1024, 56):
    line([(0, y), (1024, y)], (170, 116, 72), 4)
for x in range(-200, 1200, 180):
    line([(x, 700), (x - 120, 1024)], (170, 116, 72), 3)
# rug
ell(90, 790, 934, 1010, fill=(168, 74, 74), outline=(128, 50, 52), width=sc(6))
ell(150, 825, 874, 985, outline=(232, 190, 140), width=sc(5))
# window + picture (tilted, collateral damage)
rrect(70, 70, 300, 360, 14, fill=(190, 224, 238), outline=INK, width=sc(7))
line([(185, 70), (185, 360)], INK, 6); line([(70, 215), (300, 215)], INK, 6)
ell(105, 100, 165, 160, fill=(252, 210, 90))
poly([(70, 330), (170, 240), (250, 330)], fill=(120, 178, 120))
poly([(180, 330), (260, 260), (300, 330)], fill=(96, 156, 104))
# crooked picture right
d.polygon([(sc(760), sc(120)), (sc(950), sc(90)), (sc(975), sc(255)), (sc(785), sc(290))], fill=(255, 248, 230), outline=INK, width=sc(7))
ell(815, 140, 880, 205, fill=(240, 170, 80), outline=INK, width=sc(4))
poly([(790, 275), (870, 205), (960, 250)], fill=(110, 170, 130))

# ---- exploded sofa ----
SOFA = (88, 128, 150); SOFA_D = (62, 98, 118); SOFA_L = (116, 158, 178)
rrect(120, 430, 904, 760, 42, fill=SOFA, outline=INK, width=sc(8))          # back
rrect(150, 455, 470, 650, 34, fill=SOFA_L, outline=INK, width=sc(5))        # left back cushion
rrect(554, 455, 874, 650, 34, fill=SOFA_L, outline=INK, width=sc(5))        # right back cushion
rrect(95, 560, 235, 800, 46, fill=SOFA_D, outline=INK, width=sc(8))         # arms
rrect(789, 560, 929, 800, 46, fill=SOFA_D, outline=INK, width=sc(8))
rrect(215, 640, 809, 800, 30, fill=SOFA, outline=INK, width=sc(7))          # seat base
rrect(235, 630, 500, 725, 26, fill=SOFA_L, outline=INK, width=sc(5))
rrect(524, 630, 789, 725, 26, fill=SOFA_L, outline=INK, width=sc(5))
for x in (180, 820):
    rrect(x, 795, x + 34, 850, 8, fill=(90, 60, 40), outline=INK, width=sc(4))
# giant rip in left cushion + stuffing bursting out
poly([(235, 500), (330, 470), (300, 545), (395, 520), (350, 610), (255, 580), (300, 540)], fill=(52, 74, 88), outline=INK, width=sc(5))
poly([(640, 490), (740, 520), (680, 565), (770, 600), (660, 630), (620, 555)], fill=(52, 74, 88), outline=INK, width=sc(5))

def fluff(cx, cy, r, n=9):
    for i in range(n):
        a = i / n * math.tau
        rr = r * random.uniform(0.55, 0.95)
        x, y = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.42
        ell(x - rr * 0.55, y - rr * 0.45, x + rr * 0.55, y + rr * 0.45,
            fill=(255, 252, 244), outline=(214, 200, 178), width=sc(3))
    ell(cx - r * 0.6, cy - r * 0.5, cx + r * 0.6, cy + r * 0.5, fill=(255, 254, 248))

fluff(320, 545, 95); fluff(690, 560, 85); fluff(512, 470, 60)
# torn cushion on floor left, fabric scrap right
poly([(120, 880), (300, 845), (345, 935), (175, 975), (105, 940)], fill=SOFA_L, outline=INK, width=sc(6))
poly([(180, 885), (260, 870), (240, 925), (175, 930)], fill=(52, 74, 88))
fluff(235, 905, 55)
poly([(760, 900), (905, 865), (935, 945), (800, 970)], fill=(232, 150, 90), outline=INK, width=sc(6))
fluff(845, 915, 48)

# ---- golden retriever, sitting proudly centre ----
GOLD = (232, 170, 84); GOLD_D = (198, 132, 54); CREAM = (252, 226, 170)
# tail wagging innocently
line([(640, 880), (760, 850), (820, 770)], GOLD_D, 42)
line([(640, 880), (760, 850), (820, 770)], GOLD, 30)
ell(785, 725, 860, 800, fill=CREAM)
# haunches + body
ell(330, 760, 520, 960, fill=GOLD, outline=INK, width=sc(7))
ell(505, 760, 695, 960, fill=GOLD, outline=INK, width=sc(7))
poly([(400, 560), (625, 560), (680, 940), (345, 940)], fill=GOLD, outline=INK, width=sc(7))
ell(430, 640, 595, 945, fill=CREAM)  # chest
# front legs straight, paws neat — a good boy
for x in (445, 540):
    rrect(x, 770, x + 52, 945, 24, fill=GOLD, outline=INK, width=sc(6))
    ell(x - 12, 925, x + 64, 972, fill=CREAM, outline=INK, width=sc(6))
    line([(x + 14, 940), (x + 14, 962)], INK, 4); line([(x + 38, 940), (x + 38, 962)], INK, 4)
# head held high
ell(372, 330, 652, 610, fill=GOLD, outline=INK, width=sc(8))
# floppy ears
poly([(390, 380), (320, 430), (335, 620), (425, 585), (430, 450)], fill=GOLD_D, outline=INK, width=sc(7))
poly([(634, 380), (704, 430), (689, 620), (599, 585), (594, 450)], fill=GOLD_D, outline=INK, width=sc(7))
# muzzle
ell(438, 480, 586, 600, fill=CREAM, outline=INK, width=sc(5))
ell(478, 492, 546, 540, fill=(52, 38, 34))  # nose
ell(490, 498, 516, 516, fill=(255, 255, 255, 180))
line([(512, 540), (512, 565)], INK, 5)
arc(462, 535, 512, 585, 20, 130, INK, 6)   # smug little smile
arc(512, 535, 562, 585, 50, 160, INK, 6)
# eyes looking pointedly away (side-eye), brows raised innocent
for cx in (452, 572):
    ell(cx - 34, 408, cx + 34, 472, fill=(255, 255, 255), outline=INK, width=sc(5))
    ell(cx + 2, 420, cx + 32, 462, fill=(52, 38, 34))  # pupils far right
    ell(cx + 18, 426, cx + 28, 438, fill=(255, 255, 255))
arc(415, 375, 490, 425, 200, 330, INK, 7)
arc(535, 375, 610, 425, 210, 340, INK, 7)
# blush of innocence + fluff stuck on head (the giveaway)
ell(395, 485, 455, 520, fill=(244, 160, 130, 150))
ell(570, 485, 630, 520, fill=(244, 160, 130, 150))
fluff(512, 335, 58)
fluff(610, 420, 34)
# collar with tag
arc(425, 555, 600, 665, 15, 165, (196, 62, 62), 20)
ell(492, 625, 532, 668, fill=(250, 205, 80), outline=INK, width=sc(4))

# fluff snow everywhere
for _ in range(46):
    x = random.uniform(60, 964); y = random.uniform(700, 990); r = random.uniform(14, 42)
    fluff(x, y, r, n=6)
for _ in range(16):
    x = random.uniform(80, 944); y = random.uniform(380, 700); r = random.uniform(10, 26)
    fluff(x, y, r, n=6)
fluff(512, 335, 52)  # redraw head fluff on top

out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out, exist_ok=True)
img.resize((1024, 1024), Image.LANCZOS).save(os.path.join(out, "entry.png"), optimize=True)
print("wrote entry.png")
