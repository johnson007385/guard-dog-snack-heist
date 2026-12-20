
"""Wordless guard-dog snack heist: deterministic raster cartoon -> /output/entry.png.
Pure stdlib. Draws at 2x and box-downsamples for smooth edges. No text anywhere."""
import os, struct, zlib, math

S = 2            # supersample
W = H = 1024
w = h = W * S
px = bytearray(w * h * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK   = C("3a2a20"); WALL = C("f7e3b8"); WALL2 = C("f2d49b"); FLOOR = C("c98d5a")
WOOD  = C("9c6638"); WOOD2 = C("7d4f2a"); COUNTER = C("e8eef2"); CAB = C("5f8f7b")
DOG   = C("e8a94e"); DOG2 = C("c97f2e"); CREAM = C("fff3d6"); PINK = C("f28ba8")
GREY  = C("8d99a6"); GREY2 = C("5d6874"); WHITE = C("ffffff"); RED = C("d94f3d")
BLUE  = C("3d6fb4"); GOLD = C("f5c542"); GREEN = C("6db56d"); CHOCO = C("6b3f22")
COOKIE= C("d9a05b"); GLASS = C("bfe3ea")


def span(y, x0, x1, col):
    if y < 0 or y >= h: return
    x0 = max(0, x0); x1 = min(w-1, x1)
    if x1 < x0: return
    i = (y*w + x0)*3
    px[i:i+(x1-x0+1)*3] = bytes(col)*(x1-x0+1)

def rect(x0, y0, x1, y1, col):
    for y in range(int(y0*S), int(y1*S)):
        span(y, int(x0*S), int(x1*S)-1, col)

def ellipse(cx, cy, rx, ry, col, rot=0.0):
    # scanline spans; for rotated ellipse solve quadratic per row
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for yy in range(int((cy-R)*S), int((cy+R)*S)+1):
        dy = yy/S - cy
        # u=(dx*cr+dy*sr)/rx, v=(-dx*sr+dy*cr)/ry ; u^2+v^2<=1 quadratic in dx
        A = (cr/rx)**2 + (sr/ry)**2
        B = 2*dy*(cr*sr/rx**2 - sr*cr/ry**2)
        Cc = (dy*sr/rx)**2 + (dy*cr/ry)**2 - 1.0
        disc = B*B - 4*A*Cc
        if disc < 0: continue
        sq = math.sqrt(disc)
        x_lo = cx + (-B-sq)/(2*A); x_hi = cx + (-B+sq)/(2*A)
        span(yy, int(math.ceil(x_lo*S)), int(math.floor(x_hi*S)), col)

def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
        Y = yy/S; xs = []
        j = len(pts)-1
        for i in range(len(pts)):
            xi, yi = pts[i]; xj, yj = pts[j]
            if (yi > Y) != (yj > Y):
                xs.append((xj-xi)*(Y-yi)/(yj-yi)+xi)
            j = i
        xs.sort()
        for k in range(0, len(xs)-1, 2):
            span(yy, int(math.ceil(xs[k]*S)), int(math.floor(xs[k+1]*S)), col)

def line(x0, y0, x1, y1, thick, col):
    steps = max(2, int(math.hypot(x1-x0, y1-y0)*S/3))
    for i in range(steps+1):
        t = i/steps
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, thick/2, col)

def arc(cx, cy, r, a0, a1, thick, col):
    steps = 70
    for i in range(steps+1):
        a = a0 + (a1-a0)*i/steps
        circle(cx+r*math.cos(a), cy+r*math.sin(a), thick/2, col)

def out_ellipse(cx, cy, rx, ry, col, rot=0.0, ow=7):
    ellipse(cx, cy, rx+ow, ry+ow, INK, rot); ellipse(cx, cy, rx, ry, col, rot)

def cookie(cx, cy, r):
    circle(cx, cy, r+5, INK); circle(cx, cy, r, COOKIE)
    for dx, dy in [(-.4,-.2),(.25,-.45),(.45,.25),(-.15,.4),(.05,.02)]:
        circle(cx+dx*r, cy+dy*r, r*.16, CHOCO)

# --- kitchen ---
rect(0, 0, 1024, 760, WALL)
for x in range(0, 1024, 128): rect(x, 0, x+4, 760, WALL2)
rect(0, 760, 1024, 1024, FLOOR)
for i in range(9): line(i*140-80, 1024, i*140+180, 760, 5, WOOD)
rect(0, 752, 1024, 766, WOOD2)
# window with moon (night heist)
rect(66, 66, 330, 350, INK); rect(82, 82, 314, 334, C("27406b"))
circle(248, 150, 42, C("f7e8a0")); circle(228, 138, 38, C("27406b"))
for sx, sy in [(120,120),(170,200),(120,270),(280,260),(200,300)]:
    circle(sx, sy, 6, WHITE)
rect(190, 82, 206, 334, INK); rect(82, 200, 314, 216, INK)
# wall clock (no numbers)
circle(880, 140, 62, INK); circle(880, 140, 52, WHITE)
line(880, 140, 880, 104, 8, INK); line(880, 140, 912, 152, 8, INK); circle(880, 140, 8, RED)
# counter + cabinets right
rect(560, 560, 1024, 600, INK); rect(566, 548, 1024, 584, COUNTER)
rect(584, 600, 1024, 900, CAB)
for x in (584, 730, 876): rect(x, 600, x+8, 900, C("4a7261"))
rect(584, 600, 1024, 614, C("4a7261"))
for cx in (656, 802, 948): circle(cx, 650, 11, GOLD)
rect(560, 884, 1024, 912, WOOD2)
# snack shelf goods on counter: jars, cake, chips bag (wordless shapes)
for jx, col in [(620, RED), (700, GOLD)]:
    rect(jx, 452, jx+58, 548, INK); rect(jx+6, 458, jx+52, 542, GLASS)
    for k in range(5): circle(jx+16+(k%3)*15, 492+(k//3)*26, 11, col)
    rect(jx-2, 438, jx+60, 458, col)
# cake stand
ellipse(930, 512, 74, 18, INK); ellipse(930, 506, 70, 15, WHITE)
rect(922, 512, 938, 548, WHITE); ellipse(930, 548, 34, 8, WHITE)
rect(878, 452, 982, 506, PINK); rect(878, 452, 982, 470, WHITE)
for cx in (900, 930, 960): circle(cx, 444, 13, RED); line(cx, 436, cx+8, 420, 4, GREEN)
# open cookie jar tipped, cookies spilling
ellipse(812, 520, 52, 34, INK); ellipse(812, 518, 46, 29, GLASS)
cookie(772, 500, 24); cookie(820, 486, 26); cookie(862, 516, 22)

# --- big dopey guard dog, standing, boosting raccoon ---
# tail wagging (motion arcs)
arc(238, 700, 120, 2.6, 4.2, 10, DOG2); arc(238, 700, 88, 2.6, 4.2, 10, DOG2)
line(300, 730, 196, 640, 44, INK); line(300, 730, 196, 640, 32, DOG)
# legs / feet
line(392, 790, 372, 920, 74, INK); line(392, 790, 372, 920, 58, DOG)
line(520, 790, 548, 920, 74, INK); line(520, 790, 548, 920, 58, DOG)
ellipse(356, 934, 58, 26, INK); ellipse(356, 930, 52, 21, DOG)
ellipse(570, 934, 58, 26, INK); ellipse(570, 930, 52, 21, DOG)
for tx in (322, 352, 382, 536, 566, 596): line(tx, 918, tx, 938, 5, INK)
# body
out_ellipse(452, 680, 148, 168, DOG, rot=-0.08)
ellipse(478, 716, 96, 122, CREAM, rot=-0.08)
# guard vest (blue, gold star badge, no text)
poly([(356,560),(548,548),(578,760),(520,842),(392,846),(330,740)], BLUE)
poly([(356,560),(548,548),(578,760),(520,842),(392,846),(330,740)], BLUE)
line(356,560,330,740,10,INK); line(548,548,578,760,10,INK)
ellipse(478, 720, 88, 112, CREAM, rot=-0.08)
star=[]
for i in range(10):
    a=-math.pi/2+i*math.pi/5; r=34 if i%2==0 else 15
    star.append((392+r*math.cos(a), 618+r*math.sin(a)))
poly(star, GOLD)
# raised front legs holding a tray up toward counter (the "help")
line(540, 600, 690, 470, 62, INK); line(540, 600, 690, 470, 46, DOG)
line(500, 640, 646, 512, 62, INK); line(500, 640, 646, 512, 46, DOG)
ellipse(700, 462, 40, 30, INK); ellipse(700, 460, 34, 25, DOG)
ellipse(654, 506, 40, 30, INK); ellipse(654, 504, 34, 25, DOG)
# head: proud, eyes shut, huge grin, tongue out
ellipse(330, 372, 52, 104, INK, rot=0.35); ellipse(330, 372, 40, 92, DOG2, rot=0.35)   # ear L
ellipse(566, 360, 50, 100, INK, rot=-0.4); ellipse(566, 360, 38, 88, DOG2, rot=-0.4)  # ear R
out_ellipse(448, 400, 138, 124, DOG)
ellipse(448, 462, 86, 62, CREAM)                       # muzzle
ellipse(448, 428, 34, 24, INK)                         # nose
circle(438, 420, 9, WHITE)
arc(448, 452, 62, 0.25, math.pi-0.25, 9, INK)          # grin
ellipse(486, 516, 30, 46, INK); ellipse(486, 514, 24, 40, PINK)  # tongue
line(486, 486, 486, 540, 5, C("d96a8a"))
arc(372, 392, 34, math.pi*1.08, math.pi*1.92, 10, INK) # happy closed eye L
arc(516, 392, 34, math.pi*1.08, math.pi*1.92, 10, INK) # happy closed eye R
arc(372, 340, 36, math.pi*1.15, math.pi*1.85, 9, DOG2) # brow
arc(516, 340, 36, math.pi*1.15, math.pi*1.85, 9, DOG2)
circle(330, 452, 24, PINK); circle(566, 452, 24, PINK)  # blush
# guard cap
poly([(336,322),(560,322),(528,238),(368,238)], BLUE)
line(336,322,560,322,12,INK)
ellipse(448, 330, 150, 22, INK); ellipse(448, 326, 146, 18, C("2c4f7e"))
star2=[]
for i in range(10):
    a=-math.pi/2+i*math.pi/5; r=26 if i%2==0 else 12
    star2.append((448+r*math.cos(a), 282+r*math.sin(a)))
poly(star2, GOLD)
# collar + tag
arc(448, 500, 104, 0.35, math.pi-0.35, 20, RED)
circle(448, 606, 20, INK); circle(448, 606, 15, GOLD)

# --- tiny raccoon standing on dog's paws, stuffing a sack ---
# sack
ellipse(838, 430, 58, 66, INK); ellipse(838, 428, 51, 59, C("b08a57"))
poly([(806,378),(870,378),(852,348),(824,348)], C("96703f"))
cookie(838, 356, 22)
# tail striped
line(742, 452, 668, 520, 46, INK); line(742, 452, 668, 520, 34, GREY)
for t in (0.25, 0.5, 0.75):
    x = 742+(668-742)*t; y = 452+(520-452)*t
    line(x-14, y-14, x+14, y+14, 13, GREY2)
# body leaning toward jar
out_ellipse(768, 430, 66, 58, GREY, rot=-0.5)
ellipse(782, 448, 40, 36, C("d7dee6"), rot=-0.5)
# feet on paws
ellipse(716, 486, 30, 16, INK); ellipse(716, 484, 25, 12, GREY2)
ellipse(776, 500, 30, 16, INK); ellipse(776, 498, 25, 12, GREY2)
# arm reaching into cookie jar / holding cookie high
line(800, 404, 862, 356, 34, INK); line(800, 404, 862, 356, 24, GREY)
cookie(880, 340, 30)
line(752, 452, 812, 428, 34, INK); line(752, 452, 812, 428, 24, GREY)
# head: mask, smug pleased face
poly([(700,330),(724,282),(748,322)], GREY2); poly([(788,318),(820,276),(832,326)], GREY2)
poly([(708,324),(726,296),(742,320)], PINK); poly([(796,316),(816,292),(824,322)], PINK)
out_ellipse(766, 356, 62, 54, GREY)
ellipse(766, 352, 58, 30, GREY2)                        # mask band
ellipse(766, 392, 34, 24, C("e8edf2"))                  # muzzle
ellipse(766, 378, 13, 9, INK)                           # nose
arc(766, 388, 26, 0.3, math.pi-0.3, 7, INK)             # smug grin
circle(736, 350, 13, WHITE); circle(796, 350, 13, WHITE)
circle(740, 352, 7, INK); circle(792, 352, 7, INK)      # sideways guilty eyes
circle(742, 349, 2.5, WHITE); circle(794, 349, 2.5, WHITE)
# crumbs + falling snacks + sparkle pride marks
for cx, cy, r in [(640,560,16),(600,640,13),(900,600,15),(660,730,12)]:
    cookie(cx, cy, r)
for sx, sy in [(250,240),(640,220),(940,300),(180,520)]:
    line(sx-22, sy, sx+22, sy, 8, GOLD); line(sx, sy-22, sx, sy+22, 8, GOLD)
# paw prints on floor leading away
for px_, py_ in [(120,960),(220,990),(760,960),(860,990)]:
    ellipse(px_, py_, 20, 15, WOOD2)
    for dx in (-20,-7,7,20): circle(px_+dx, py_-20, 7, WOOD2)

# --- downsample + PNG ---
raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        acc = [0,0,0]
        for dy in range(S):
            base = ((y*S+dy)*w + x*S)*3
            for dx in range(S):
                i = base + dx*3
                acc[0]+=px[i]; acc[1]+=px[i+1]; acc[2]+=px[i+2]
        n = S*S
        raw += bytes((acc[0]//n, acc[1]//n, acc[2]//n))

def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)

png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))
os.makedirs("/output", exist_ok=True)
with open("/output/entry.png", "wb") as f:
    f.write(png)
