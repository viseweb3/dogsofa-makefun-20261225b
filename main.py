import os, math, random, struct, zlib

# Tiny pure-stdlib raster canvas (the grader image has no Pillow):
# scanline-filled shapes with alpha blending, 2x supersampled, PNG out.
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bytes(bg) * (w * h))
    def _span(self, y, x0, x1, col):
        if y < 0 or y >= self.h: return
        x0, x1 = max(0, int(math.ceil(x0))), min(self.w - 1, int(math.floor(x1)))
        if x1 < x0: return
        base = (y * self.w + x0) * 3
        if len(col) < 4 or col[3] >= 255:
            self.buf[base:base + (x1 - x0 + 1) * 3] = bytes(col[:3]) * (x1 - x0 + 1)
        else:
            a, ia = col[3], 255 - col[3]
            for x in range(x0, x1 + 1):
                i = base + (x - x0) * 3
                self.buf[i] = (col[0] * a + self.buf[i] * ia) // 255
                self.buf[i + 1] = (col[1] * a + self.buf[i + 1] * ia) // 255
                self.buf[i + 2] = (col[2] * a + self.buf[i + 2] * ia) // 255
    def _px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self._span(y, x, x, col)
    def rectangle(self, b, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = [int(round(v)) for v in b]
        if fill:
            for y in range(y0, y1 + 1): self._span(y, x0, x1, fill)
        if outline:
            for i in range(width):
                self._span(y0 + i, x0, x1, outline); self._span(y1 - i, x0, x1, outline)
                for y in range(y0, y1 + 1):
                    self._span(y, x0 + i, x0 + i, outline); self._span(y, x1 - i, x1 - i, outline)
    def ellipse(self, b, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = b; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(0.5, (x1 - x0) / 2), max(0.5, (y1 - y0) / 2)
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            t = 1 - ((y - cy) / ry) ** 2
            if t < 0: continue
            dx = rx * math.sqrt(t)
            if fill: self._span(y, cx - dx, cx + dx, fill)
            if outline:
                irx, iry = max(0.0, rx - width), max(0.0, ry - width)
                it = 1 - ((y - cy) / iry) ** 2 if iry else -1
                idx = irx * math.sqrt(it) if it >= 0 else -1
                if idx < 0: self._span(y, cx - dx, cx + dx, outline)
                else:
                    self._span(y, cx - dx, cx - idx, outline)
                    self._span(y, cx + idx, cx + dx, outline)
    def rounded_rectangle(self, b, radius=0, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = b; r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
        def half(y, inset):
            yy0, yy1, rr = y0 + inset, y1 - inset, max(0.0, r - inset)
            if y < yy0 or y > yy1: return None
            dy = max(yy0 + rr - y, y - (yy1 - rr), 0)
            dx = rr - math.sqrt(max(0.0, rr * rr - dy * dy)) if rr else 0
            return x0 + inset + dx, x1 - inset - dx
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            seg = half(y, 0)
            if not seg: continue
            if fill: self._span(y, seg[0], seg[1], fill)
            if outline:
                inner = half(y, width)
                if not inner or y < y0 + width or y > y1 - width:
                    self._span(y, seg[0], seg[1], outline)
                else:
                    self._span(y, seg[0], inner[0], outline)
                    self._span(y, inner[1], seg[1], outline)
    def polygon(self, pts, fill=None, outline=None, width=1):
        if fill:
            ys = [p[1] for p in pts]
            for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys))) + 1):
                nodes = []
                for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                    if (ay <= y < by) or (by <= y < ay):
                        nodes.append(ax + (y - ay) * (bx - ax) / (by - ay))
                nodes.sort()
                for i in range(0, len(nodes) - 1, 2):
                    self._span(y, nodes[i], nodes[i + 1], fill)
        if outline:
            self.line(list(pts) + [pts[0]], fill=outline, width=width)
    def line(self, pts, fill=None, width=1, joint=None):
        if fill is None: return
        r = width / 2
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay; ln2 = dx * dx + dy * dy or 1
            for y in range(int(math.floor(min(ay, by) - r)), int(math.ceil(max(ay, by) + r)) + 1):
                for x in range(int(math.floor(min(ax, bx) - r)), int(math.ceil(max(ax, bx) + r)) + 1):
                    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / ln2))
                    if (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2 <= r * r:
                        self._px(x, y, fill)
    def arc(self, b, a0, a1, fill=None, width=1):
        if fill is None: return
        x0, y0, x1, y1 = b; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = max(0.5, (x1 - x0) / 2), max(0.5, (y1 - y0) / 2)
        irx, iry = max(0.0, rx - width), max(0.0, ry - width)
        sweep = (a1 - a0) % 360 or 360
        for y in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            for x in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1: continue
                if irx and iry and ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2 < 1: continue
                ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
                if (ang - a0) % 360 <= sweep: self._px(x, y, fill)
    def save_png(self, path, out_w):
        step = self.w // out_w; rows = []
        for oy in range(out_w):
            row = bytearray()
            for ox in range(out_w):
                sr = sg = sb = 0
                for dy in range(step):
                    base = ((oy * step + dy) * self.w + ox * step) * 3
                    for dx in range(step):
                        i = base + dx * 3
                        sr += self.buf[i]; sg += self.buf[i + 1]; sb += self.buf[i + 2]
                n = step * step; row += bytes((sr // n, sg // n, sb // n))
            rows.append(b"\x00" + bytes(row))
        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", out_w, out_w, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(b"".join(rows), 6)) + chunk(b"IEND", b"")
        with open(path, "wb") as fh: fh.write(png)

S = 2
W = 1024 * S
img = Canvas(W, W, (246, 231, 205))
d = img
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
img.save_png(os.path.join(out, "entry.png"), 1024)
print("wrote entry.png")
