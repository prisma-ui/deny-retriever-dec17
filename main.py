import os, struct, zlib, math, random

W = H = 1024
px = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        px[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy-ry), int(cy+ry)+1):
        if not (0 <= y < H):
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t*t)
        rect(cx-dx, y, cx+dx, y+1, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def polygon(points, c):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys))+1)):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i+1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            rect(nodes[i], y, nodes[i+1], y+1, c)

def line(x1, y1, x2, y2, c, w=4):
    steps = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(steps+1):
        t = i / steps
        circle(x1 + (x2-x1)*t, y1 + (y2-y1)*t, w/2, c)

def arc(cx, cy, rx, ry, a0, a1, c, w=5):
    steps = 60
    prev = None
    for i in range(steps+1):
        a = a0 + (a1-a0) * i / steps
        p = (cx + rx*math.cos(a), cy + ry*math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], c, w)
        prev = p

def rrect(x0, y0, x1, y1, r, c):
    rect(x0+r, y0, x1-r, y1, c)
    rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in [(x0+r, y0+r), (x1-r, y0+r), (x0+r, y1-r), (x1-r, y1-r)]:
        circle(cx, cy, r, c)

# ---- palette
WALL = (243, 231, 205); WALL2 = (235, 217, 182); FLOOR = (176, 124, 82)
FLOOR2 = (155, 105, 66); SOFA = (38, 105, 108); SOFA_D = (27, 78, 84)
SOFA_L = (58, 132, 133); GOLD = (222, 164, 76); GOLD_D = (188, 128, 50)
CREAM = (250, 226, 178); FLUFF = (252, 250, 244); FLUFF_S = (216, 214, 205)
INK = (43, 36, 32); RED = (190, 70, 58)

# ---- room
rect(0, 0, W, 700, WALL)
for x in range(0, W, 128):
    rect(x, 0, x+3, 700, WALL2)
rect(0, 700, W, H, FLOOR)
for y in range(720, H, 56):
    rect(0, y, W, y+4, FLOOR2)
for x in range(-200, W, 260):
    line(x, H, x+180, 700, FLOOR2, 4)
ellipse(512, 905, 430, 92, (168, 74, 62))          # rug
ellipse(512, 905, 380, 76, (188, 96, 78))
ellipse(512, 905, 300, 56, (205, 130, 96))

# crooked picture frame
polygon([(96,120),(300,88),(322,268),(118,300)], (120,84,50))
polygon([(116,136),(284,110),(302,252),(134,278)], (196,222,226))
circle(208, 182, 42, GOLD)                          # portrait dog
ellipse(168, 196, 18, 34, GOLD_D); ellipse(248, 196, 18, 34, GOLD_D)
ellipse(208, 208, 26, 18, CREAM); circle(208, 198, 8, INK)
circle(190, 172, 6, INK); circle(226, 172, 6, INK)
# tilted floor lamp
line(920, 700, 884, 300, INK, 9)
polygon([(812,300),(956,300),(924,180),(844,180)], (240,190,92))
polygon([(812,300),(956,300),(946,268),(822,268)], (222,164,70))
circle(884, 716, 46, INK)

# ---- sofa
rrect(120, 330, 904, 640, 56, SOFA)                 # back
rrect(120, 330, 904, 392, 40, SOFA_L)
line(392, 360, 392, 620, SOFA_D, 7)
line(640, 360, 640, 620, SOFA_D, 7)
rrect(84, 470, 216, 742, 48, SOFA_D)                # arms
rrect(808, 470, 940, 742, 48, SOFA_D)
ellipse(150, 492, 62, 30, SOFA_L); ellipse(874, 492, 62, 30, SOFA_L)
rect(150, 640, 874, 756, SOFA_D)                    # base
rrect(216, 560, 400, 676, 34, (52,124,126))         # intact left cushion
line(232, 640, 384, 640, SOFA_D, 5)
# exploded centre/right cushion: torn shell
polygon([(404,676),(404,586),(470,622),(528,578),(592,626),(652,580),
         (716,624),(790,584),(820,676)], (66,140,140))
polygon([(430,676),(470,626),(528,664),(592,622),(652,664),(716,624),
         (770,676)], (240,236,220))
# torn cushion-fabric shards flung onto the arms and floor
polygon([(238,470),(318,438),(300,502),(252,516)], (66,140,140))
polygon([(742,452),(826,486),(772,522),(726,498)], (52,124,126))
polygon([(196,842),(282,820),(262,874),(210,880)], (66,140,140))
line(238,470,300,502,FLUFF,7); line(742,452,772,522,FLUFF,7)
# springs poking out, clear of the dog
for sx in (300, 724):
    pts = [(sx + (26 if i % 2 else -26), 668 - i*24) for i in range(6)]
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], (105,110,118), 8)
    ellipse(sx, 536, 36, 13, (105,110,118))

random.seed(11)
def fluff_cloud(cx, cy, scale, n=16):
    for _ in range(n):
        a = random.uniform(0, 6.283); d = random.uniform(0, scale)
        r = random.uniform(scale*0.32, scale*0.62)
        x, y = cx + d*math.cos(a), cy + d*0.55*math.sin(a)
        circle(x, y, r, FLUFF_S)
        circle(x-r*0.14, y-r*0.18, r*0.86, FLUFF)

# fluff drifts behind / around the dog
fluff_cloud(300, 660, 105, 18)
fluff_cloud(724, 656, 112, 18)
fluff_cloud(512, 700, 150, 20)
for cx, cy, s in [(180,790,58),(846,796,64),(330,848,52),(700,856,56),
                  (512,880,66),(118,700,40),(910,690,42)]:
    fluff_cloud(cx, cy, s, 12)
# airborne tufts
for cx, cy, s in [(250,430,34),(790,410,38),(660,300,28),(360,286,26),
                  (880,540,30),(150,560,28),(540,240,24)]:
    fluff_cloud(cx, cy, s, 8)

# ---- the golden retriever, sitting proudly in the wreckage
ellipse(512, 760, 118, 26, (0,0,0))                 # (shadow redrawn below in brown)
ellipse(512, 758, 122, 24, (146,86,54))
# tail sweeping out to the right, mid-wag
arc(618, 712, 118, 62, -0.5, 1.15, GOLD, 44)
arc(618, 712, 118, 62, -0.5, 1.15, GOLD_D, 10)
# haunches and body
ellipse(420, 700, 76, 88, GOLD)
ellipse(604, 700, 76, 88, GOLD)
ellipse(512, 628, 112, 142, GOLD)
ellipse(512, 662, 72, 104, CREAM)                   # chest
# left front leg planted; right paw raised in denial
rrect(446, 636, 492, 782, 22, GOLD)
ellipse(469, 788, 36, 20, GOLD_D)
for tx in (450, 469, 488):
    line(tx, 776, tx, 794, INK, 4)
line(566, 618, 648, 540, GOLD, 52)                  # raised foreleg
ellipse(660, 522, 40, 48, GOLD)
ellipse(660, 522, 25, 32, CREAM)                    # paw pad facing viewer
for tx, ty in [(640,492),(660,484),(680,492)]:
    ellipse(tx, ty, 10, 15, GOLD_D)
ellipse(660, 530, 15, 19, (214,140,128))
# head, chin up
ellipse(414, 452, 44, 96, GOLD_D)                   # ears
ellipse(610, 452, 44, 96, GOLD_D)
ellipse(422, 470, 26, 72, (205,148,66))
ellipse(602, 470, 26, 72, (205,148,66))
circle(512, 438, 108, GOLD)
ellipse(512, 380, 84, 52, (232,182,96))
ellipse(512, 500, 64, 48, CREAM)                    # muzzle
ellipse(512, 472, 27, 19, INK)                      # nose
circle(503, 465, 7, (120,115,110))
arc(512, 492, 34, 26, 0.25, 1.35, INK, 6)           # smug half-smile
line(512, 490, 512, 506, INK, 5)
# eyes glancing sideways, brows raised: innocence itself
for ex in (462, 562):
    ellipse(ex, 424, 24, 27, (255,255,255))
    circle(ex+13, 420, 11, INK)                     # pupils slid to the side
    circle(ex+17, 415, 4, (255,255,255))
arc(462, 388, 30, 16, 3.35, 5.9, GOLD_D, 8)         # raised brows
arc(562, 388, 30, 16, 3.5, 6.05, GOLD_D, 8)
# a tuft of stuffing worn like a wig, and one strand in the mouth
fluff_cloud(512, 330, 58, 12)
fluff_cloud(452, 348, 34, 8)
fluff_cloud(576, 346, 36, 8)
arc(548, 516, 40, 30, 0.2, 2.4, FLUFF, 13)
circle(582, 540, 17, FLUFF)
# red collar with tag
arc(512, 522, 78, 52, 0.35, 2.8, RED, 20)
circle(512, 578, 17, (238,196,84))
circle(512, 578, 10, (250,220,130))
# fluff piled against his chest and paws (he sits IN it)
fluff_cloud(398, 756, 62, 12)
fluff_cloud(632, 762, 60, 12)
fluff_cloud(512, 800, 78, 12)

# ---- caption banner
rect(0, 928, W, H, INK)
rect(0, 928, W, 936, RED)
GLYPHS = {
 'A': [(0,1,.5,0),(.5,0,1,1),(.22,.62,.78,.62)],
 'B': [(0,0,0,1),(0,0,.62,0),(.62,0,.62,.45),(.62,.45,0,.45),(.62,.45,.7,.72),(.7,.72,.62,1),(.62,1,0,1)],
 'C': [(.85,.18,.4,0),(.4,0,.08,.3),(.08,.3,.08,.7),(.08,.7,.4,1),(.4,1,.85,.82)],
 'D': [(0,0,0,1),(0,0,.55,0),(.55,0,.9,.5),(.9,.5,.55,1),(.55,1,0,1)],
 'E': [(.8,0,0,0),(0,0,0,1),(0,1,.8,1),(0,.5,.65,.5)],
 'G': [(.88,.2,.42,0),(.42,0,.08,.32),(.08,.32,.08,.7),(.08,.7,.42,1),(.42,1,.88,.86),(.88,.86,.88,.56),(.88,.56,.52,.56)],
 'H': [(0,0,0,1),(1,0,1,1),(0,.5,1,.5)],
 'I': [(.5,0,.5,1),(.15,0,.85,0),(.15,1,.85,1)],
 'L': [(0,0,0,1),(0,1,.8,1)],
 'N': [(0,1,0,0),(0,0,1,1),(1,1,1,0)],
 'O': [(.3,0,.7,0),(.7,0,1,.3),(1,.3,1,.7),(1,.7,.7,1),(.7,1,.3,1),(.3,1,0,.7),(0,.7,0,.3),(0,.3,.3,0)],
 'P': [(0,1,0,0),(0,0,.7,0),(.7,0,.7,.48),(.7,.48,0,.48)],
 'S': [(.82,.15,.4,0),(.4,0,.1,.22),(.1,.22,.25,.48),(.25,.48,.75,.55),(.75,.55,.9,.78),(.9,.78,.6,1),(.6,1,.15,.85)],
 'T': [(0,0,1,0),(.5,0,.5,1)],
 'U': [(0,0,0,.7),(0,.7,.3,1),(.3,1,.7,1),(.7,1,1,.7),(1,.7,1,0)],
 'Y': [(0,0,.5,.45),(1,0,.5,.45),(.5,.45,.5,1)],
 '.': [(.42,.92,.58,.92)],
 ' ': [],
}
def draw_text(text, cx, cy, size, c):
    adv = size * 0.78
    x = cx - adv * len(text) / 2
    for ch in text:
        for x1, y1, x2, y2 in GLYPHS.get(ch, []):
            line(x + x1*size*0.62, cy + y1*size, x + x2*size*0.62,
                 cy + y2*size, c, max(3, size*0.13))
        x += adv

draw_text('ABSOLUTELY NOTHING HAPPENED.', 512, 950, 44, (252,248,238))

# ---- PNG encode (stdlib only)
def chunk(tag, data):
    return (struct.pack('>I', len(data)) + tag + data
            + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))
raw = b''.join(b'\x00' + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
png = (b'\x89PNG\r\n\x1a\n'
       + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
       + chunk(b'IDAT', zlib.compress(raw, 9))
       + chunk(b'IEND', b''))
os.makedirs('/output', exist_ok=True)
with open('/output/entry.png', 'wb') as f:
    f.write(png)
