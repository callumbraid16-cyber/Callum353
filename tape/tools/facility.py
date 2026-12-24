"""Station 9: a pumping station that was turned into something else, and then shut. Built from a plan of 4 metre squares."""
from kit import *

PLAN = """
..BBBBGGGGGCCC.
..BBBBGGGGGCCC.
..BBBBGGGGGCCC.
LLhhhhhhhhhhhh.
LLhSSAAAAAWWWh.
LLhSSAAAAAWWWh.
LLhSSAAAAAWWWh.
oohhhAAAAAhhhh.
oohKKAAAAAhMMM.
oohKKhhhhhhMMM.
..hhhhDDDDhMMM.
......DDDD.....
......DDDD.....""".split()
NY, NX = len(PLAN), len(PLAN[0])
cellat = lambda i, j: PLAN[NY - 1 - j][i] if 0 <= i < NX and 0 <= j < NY else '.'
X = lambda i: i * 4 - 30
Y = lambda j: j * 4 - 26
HGT = dict(h=3.1, B=3.7, G=7.2, C=3.7, L=3.7, S=3.3, A=10.6, W=6, o=3.3, K=3.6, M=5.2, D=5.6)
WALL = dict(h='plaster', B='plaster', G='brick', C='concrete', L='tile', S='tile', A='brick', W='concrete', o='plaster', K='tile', M='brick', D='concrete')
TINT = dict(h=(.8, .92, .84), B=(1, 1, .92), G=1, C=.7, L=1, S=(.85, 1, .95), A=1, W=.75, o=(1, .88, .7), K=(1, .95, .8), M=.8, D=1)
FLOOR = dict(L='tile', S='tile', K='tile')
# doors: square, side it is on ('n' or 'e'), kind
DOORS = {(7, 2, 'n'): 'wide', (4, 2, 'n'): 0, (5, 2, 'e'): 'door', (9, 2, 'e'): 'door', (7, 3, 'n'): 'wide', (4, 5, 'e'): 'wide', (9, 5, 'e'): 'wide', (7, 8, 'n'): 'wide', (4, 7, 'e'): 'gap', (3, 9, 'n'): 'door', (5, 9, 'n'): 'gap', (8, 9, 'n'): 'wide', (12, 9, 'n'): 'door', (10, 11, 'e'): 'gap',
         (5, 11, 'e'): 'door', (1, 8, 'e'): 'door', (1, 6, 'e'): 'gap', (1, 4, 'e'): 'door', (0, 5, 'n'): 'door', (2, 7, 'e'): 'door', (4, 6, 'e'): 0, (2, 4, 'e'): 'door', (4, 4, 'e'): 'gap', (3, 3, 'n'): 0, (12, 7, 'e'): 'wide', (11, 5, 'n'): 'door', (9, 7, 'e'): 'gap', (10, 4, 'e'): 'door', (12, 4, 'n'): 'door', (10, 2, 'e'): 'door'}


def wall(a, b, ha, hb, ra, rb, kind):
    """one 4 m stretch from a to b (floor points). ra is the room on its left"""
    a, b = V((*a, 0)), V((*b, 0))
    d = (b - a).normalized()
    with at(a, math.atan2(d.y, d.x)):
        H = max(ha, hb) + .3
        w, z0, z1 = {'door': (1.5, 0, 2.35), 'wide': (2.8, 0, 2.75), 'gap': (1.5, 1.55, 2.6)}.get(kind, (0, 0, 0))
        parts = [(0, 4, 0, H)] if not w else [(0, 2 - w / 2, 0, H), (2 + w / 2, 4, 0, H), (2 - w / 2, 2 + w / 2, z1, H)] + ([(2 - w / 2, 2 + w / 2, 0, z0)] if z0 else [])
        for x0, x1, u0, u1 in parts:
            box('concrete', ((x0 + x1) / 2, 0, (u0 + u1) / 2), (x1 - x0, .24, u1 - u0), shade=.75)
            for s, r, hh in ((1, ra, ha), (-1, rb, hb)):
                if r == '.' or u0 >= hh: continue
                m = WALL[r]; top = min(u1, hh)
                q = [(x0, s * .126, u0), (x1, s * .126, u0), (x1, s * .126, top), (x0, s * .126, top)]
                quad(m, *(q[::-1] if s > 0 else q), TINT[r])
                if m == 'plaster' and u0 < 1.2:
                    q = [(x0, s * .131, max(u0, 0)), (x1, s * .131, max(u0, 0)), (x1, s * .131, min(1.25, u1)), (x0, s * .131, min(1.25, u1))]; quad('plaster', *(q[::-1] if s > 0 else q), (.3, .5, .45))
                if u0 == 0: box('dark', ((x0 + x1) / 2, s * .14, .07), (x1 - x0, .03, .14))
        if w and not z0:
            for s in (-1, 1): box('rust', (2 + s * (w / 2 + .02), 0, z1 / 2), (.09, .34, z1))
            box('rust', (2, 0, z1 + .04), (w + .16, .34, .09))
            if kind == 'door' and R.random() < .75:
                with at((2 + w / 2 - .02, .1, 0), rr(1.6, 2.2)): box('teal', (.74, 0, 1.15), (1.44, .05, 2.25), bev=.01, shade=rr(.7, 1.1)); box('glass', (.74, 0, 1.7), (.3, .06, .5)); box('steel', (1.3, .04, 1.05), (.12, .05, .04)); box('steel', (1.3, -.04, 1.05), (.12, .05, .04))
        elif w:
            for _ in range(7): ball('concrete', (2 + rr(-.8, .8), rr(-.9, .9), .1), (rr(.1, .3), rr(.1, .25), rr(.08, .2)), 1, .4, rr(0, 9))
            for k in range(4): tube('rust', [(2 - .75 + k * .4, 0, z1 + .1), (2 - .7 + k * .42, rr(-.1, .1), z1 - rr(.1, .3))], .012, 4)


for j in range(NY):
    for i in range(NX):
        c = cellat(i, j)
        if c != '.':
            x, y, H = X(i), Y(j), HGT[c]
            if c == 'W': pass
            else: quad(FLOOR.get(c, 'concrete'), (x, y, 0), (x + 4, y, 0), (x + 4, y + 4, 0), (x, y + 4, 0), .8)
            if not (c == 'A' and 6 <= i <= 8 and 5 <= j <= 7): quad('concrete', (x, y + 4, H), (x + 4, y + 4, H), (x + 4, y, H), (x, y, H), .5)
        for di, dj, side in ((1, 0, 'e'), (0, 1, 'n')):
            o = cellat(i + di, j + dj)
            if o == c: continue
            k = DOORS.get((i, j, side))
            if side == 'e': wall((X(i) + 4, Y(j)), (X(i) + 4, Y(j) + 4), HGT.get(c, 0), HGT.get(o, 0), c, o, k)
            else: wall((X(i) + 4, Y(j) + 4), (X(i), Y(j) + 4), HGT.get(c, 0), HGT.get(o, 0), c, o, k)
for j in range(NY):
    if cellat(0, j) != '.': c = cellat(0, j); wall((X(0), Y(j)), (X(0), Y(j) + 4), 0, HGT[c], '.', c, 0)
for i in range(6, 10): 
    if i in (6, 9): wall((X(i) + 4, Y(0)), (X(i), Y(0)), 0, HGT['D'], '.', 'D', 0)
# corridor beams, pipes and lights along every corridor square
for j in range(NY):
    for i in range(NX):
        if cellat(i, j) != 'h': continue
        x, y = X(i) + 2, Y(j) + 2
        ew = cellat(i - 1, j) == 'h' or cellat(i + 1, j) == 'h'; ns = cellat(i, j - 1) == 'h' or cellat(i, j + 1) == 'h'
        if ew and not ns:
            for dy, r, m in ((1.55, .09, 'rust'), (1.3, .05, 'steel'), (-1.6, .07, 'teal')): cyl(m, (x - 2, y + dy, 2.8), (x + 2, y + dy, 2.8), r, 7)
            box('steel', (x, y, 3.0), (.1, 3.8, .14))
        elif ns and not ew:
            for dx, r, m in ((1.55, .09, 'rust'), (1.3, .05, 'steel'), (-1.6, .07, 'teal')): cyl(m, (x + dx, y - 2, 2.8), (x + dx, y + 2, 2.8), r, 7)
            box('steel', (x, y, 3.0), (3.8, .1, .14))
        if (i * 7 + j * 3) % 3 == 0:
            on = (i * 5 + j) % 4 != 0
            tilt = rr(-.3, .3) if not on else 0
            box('white', (x, y, 2.98 - abs(tilt) * .5), (.24, 1.3, .06), ry=tilt, rx=tilt); box('~glowcold' if on else '~white', (x, y, 2.94 - abs(tilt) * .5), (.08, 1.2, .02), ry=tilt, rx=tilt)
            if on: lamp((x, y, 2.75), 17, (.78, .95, .9), .4)
        if R.random() < .5: ball('concrete', (x + rr(-1.5, 1.5), y + rr(-1.5, 1.5), .03), (rr(.1, .35), rr(.1, .3), .08), 1, .4, i * j)
        for _ in range(3): box('~paper', (x + rr(-1.8, 1.8), y + rr(-1.8, 1.8), .004), (.21, .3, .002), rz=rr(0, 6), shade=rr(.5, 1))


# ---------- furniture ----------
def locker(x, y, a, n=4):
    with at((x, y, 0), a):
        for i in range(n): op = R.random() < .25; box('green', (i * .42, 0, .95), (.41, .45, 1.9), bev=.01, shade=rr(.8, 1.3)); [box('~dark', (i * .42, .228, 1.6 + k * .06), (.22, .005, .015)) for k in range(3)]; box('steel', (i * .42 + .13, .235, 1.0), (.03, .02, .12))


def desk(x, y, a):
    with at((x, y, 0), a):
        box('wood', (0, 0, .74), (1.5, .75, .05), bev=.01); box('steel', (-.55, 0, .37), (.36, .68, .7)); box('steel', (.7, 0, .37), (.05, .68, .7))
        box('white', (.1, -.1, .98), (.42, .38, .38), bev=.03, shade=.7); box('black', (.1, .1, .99), (.34, .01, .28)); box('dark', (.1, .28, .78), (.4, .15, .03))
        for _ in range(4): box('~paper', (rr(-.6, .6), rr(-.3, .3), .772), (.21, .3, .004), rz=rr(0, 3), shade=rr(.6, 1))
    with at((x + rr(-.3, .3), y, 0), a + rr(-1, 1)): box('cloth', (0, .75, .45), (.42, .42, .06), bev=.02); box('cloth', (0, .97, .75), (.4, .05, .45), bev=.02); cyl('dark', (0, .75, 0), (0, .75, .43), .03, 6); cyl('dark', (0, .75, 0), (0, .75, .04), .24, 5)


def bed(x, y, a):
    with at((x, y, 0), a):
        box('white', (0, 0, .5), (.9, 1.95, .05)); box('cloth', (0, 0, .6), (.84, 1.85, .15), bev=.05, shade=(2.6, 2.9, 2.6)); box('cloth', (0, .75, .72), (.55, .32, .11), bev=.04, shade=(3, 3.2, 3))
        for sx in (-1, 1):
            for sy in (-1, 1): cyl('white', (sx * .43, sy * .97, 0), (sx * .43, sy * .97, .95 if sy > 0 else .8), .02, 6)
        for s_, z in ((1, .95), (-1, .8)): cyl('white', (-.43, s_ * .97, z), (.43, s_ * .97, z), .02, 6); [cyl('~white', (k * .14, s_ * .97, .5), (k * .14, s_ * .97, z), .008, 4) for k in range(-2, 3)]
        box('dark', (0, -.2, .69), (.95, .06, .01)); 


def shelf(x, y, a, L=2.4, H=2.3):
    with at((x, y, 0), a):
        for sx in (-1, 1):
            for sy in (-1, 1): box('stripe', (sx * L / 2, sy * .28, H / 2), (.05, .05, H))
        for z in (.25, .95, 1.65, 2.25): box('steel', (0, 0, z), (L, .6, .03))
        for z in (.27, .97, 1.67):
            for k in range(int(L / .5)):
                if R.random() < .65: s_ = rr(.25, .42); box('boards' if R.random() < .7 else 'teal', (-L / 2 + .3 + k * .5, 0, z + s_ / 2), (s_, s_, s_), rz=rr(-.2, .2))


def barrel(x, y, m='rust', z=0): cyl(m, (x, y, z), (x, y, z + .9), .3, 14, shade=rr(.8, 1.2)); [tube(m, [(x + math.cos(a) * .305, y + math.sin(a) * .305, z + u) for a in np.linspace(0, 2 * PI, 13)], .015, 4, cap=False) for u in (.3, .6)]


def fixture(x, y, z, w, col=(.8, .95, 1), g='glowcold', turn=0):
    with at((x, y, z), turn): box('white', (0, 0, 0), (1.6, .3, .08)); box('~' + g, (0, 0, -.05), (1.5, .16, .02)); [cyl('~dark', (s * .6, 0, .04), (s * .6, 0, .7), .01, 4) for s in (-1, 1)]; lamp((0, 0, -.25), w, col, .4)


# loading dock and the van
with at((2, -20, 0), PI): van()
for i in range(10): box('clad', (2, -26.05, 4.4 + i * .15), (8, .06, .14), rx=.12, shade=.7)
quad('asphalt', (-6, -34, -.02), (10, -34, -.02), (10, -26, -.02), (-6, -26, -.02), .6); box('black', (2, -34, 3), (18, .2, 8)); box('black', (-6.2, -30, 3), (.2, 8, 8)); box('black', (10.2, -30, 3), (.2, 8, 8)); box('black', (2, -30, 6.2), (18, 8.4, .2))
for y in (-24, -16): fixture(2, y, 5.0, 50, (1, .8, .55), 'glowwarm')
shelf(9.4, -17, PI / 2); shelf(9.4, -20, PI / 2); [barrel(-5.3, -24 + k * .7, m) for k, m in enumerate(('rust', 'teal', 'yellow'))]; box('boards', (-5, -16, .5), (1, 1, 1), rz=.3); box('boards', (-5.1, -17.2, .4), (.8, .8, .8), rz=-.2)
text('red', 'STATION 9', (2, -14.14, 4.4), .8, rz=0); text('red', 'NO ENTRY', (2, -14.14, 3.5), .4)
spot('spawn', (2, -15.4, 0), 0)

# the atrium: two rings of walkway, a dead tree growing up to the hole in the roof
AX0, AX1, AY0, AY1 = X(5), X(10), Y(4), Y(9)
cx, cy = (AX0 + AX1) / 2, (AY0 + AY1) / 2
for z in (3.7, 7.1):
    for (x0, x1, y0, y1) in ((AX0 + .15, AX1 - .15, AY1 - 2, AY1 - .15), (AX0 + .15, AX1 - .15, AY0 + .15, AY0 + 2), (AX0 + .15, AX0 + 2, AY0 + 2, AY1 - 2), (AX1 - 2, AX1 - .15, AY0 + 2, AY1 - 2)):
        if z > 5 and x0 > cx: continue
        box('steel', ((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, .08))
    L = [(AX0 + 2, AY0 + 2), (AX1 - 2, AY0 + 2), (AX1 - 2, AY1 - 2), (AX0 + 2, AY1 - 2)]
    for k in range(4):
        p, q = V((*L[k], z)), V((*L[(k + 1) % 4], z))
        if z > 5 and k == 1: continue
        n = 8
        for u in (.5, 1.0): cyl('yellow', p + V((0, 0, u)), q + V((0, 0, u)), .025, 5)
        for i in range(n + 1): c = p.lerp(q, i / n); cyl('yellow', c, c + V((0, 0, 1)), .025, 5)
    for x, y in L: cyl('steel', (x, y, 0), (x, y, z), .11, 8)
box('steel', (cx, cy, 3.7), (AX1 - AX0 - 4, 1.4, .07))
for i in range(19): z = .2 * i; box('steel', (AX0 + 3 + i * .3, AY0 + 2.7, z + .1), (.3, 1.1, .05))        # stairs up
for s in (2.12, 3.28): cyl('steel', (AX0 + 2.9, AY0 + s, 0), (AX0 + 8.6, AY0 + s, 3.75), .06, 6); cyl('yellow', (AX0 + 2.9, AY0 + s, .95), (AX0 + 8.6, AY0 + s, 4.7), .025, 5)
box('steel', (AX0 + 8.9, AY0 + 2.4, 3.7), (.9, 1.7, .07))
for i in range(12): cyl('steel', (AX0 + .5, AY1 - .2, 3.9 + i * .28), (AX0 + 1.0, AY1 - .2, 3.9 + i * .28), .02, 5)
path = [V((cx + 1.6, cy + 2.2, -.3)), V((cx + 1.4, cy + 2.4, 2)), V((cx + 1.0, cy + 2.0, 4.5)), V((cx + 1.3, cy + 1.6, 7)), V((cx + .9, cy + 1.9, 9.8)), V((cx + 1.2, cy + 2.2, 12.5))]
tube('bark', path, [.75, .5, .42, .36, .28, .15], 11, .2, 3)
for k in range(9): a = k * 2.2; p = path[1].lerp(path[4], k / 9); tube('bark', [p, p + V((math.cos(a) * 1.4, math.sin(a) * 1.4, .7)), p + V((math.cos(a) * 2.7, math.sin(a) * 2.7, .7 + rr(-.4, .5)))], [.17, .1, .03], 6, .15, k)
for k in range(6): a = k / 6 * 6.28; tube('bark', [(cx + 1.6, cy + 2.2, .4), (cx + 1.6 + math.cos(a) * 1.2, cy + 2.2 + math.sin(a) * 1.2, .16), (cx + 1.6 + math.cos(a) * 2.5, cy + 2.2 + math.sin(a) * 2.5, -.05)], [.32, .2, .07], 6, .2, k)
for k in range(26): a = rr(0, 6.28); r = rr(.5, 4.4); s_ = rr(.12, .55); ball('concrete', (cx + math.cos(a) * r, cy + math.sin(a) * r * .8, s_ * .3), (s_, s_ * rr(.6, 1), s_ * .6), 1, .5, k)
for k in range(5): a = k * 1.3; tube('rust', [(cx - 4 + k * 2, cy + 6.2 * (1 if k % 2 else -1) * .9, 10.6), (cx - 4 + k * 2 + .2, cy + 5.6 * (1 if k % 2 else -1) * .9, 9.7)], .02, 4)
lamp((cx, cy, 12.5), 420, (.55, .72, 1), 1.6); fixture(AX0 + 1.2, cy, 3.5, 14); fixture(AX1 - 1.2, AY1 - 1.2, 3.5, 14, (1, .3, .2), 'glowred')
text('dark', 'KEEP QUIET. IT LISTENS.', (cx, AY1 - .15, 5.6), .6, rz=0)
spot('anom0', (cx - 3, cy - 3, 1.6)); spot('perch0', (cx, cy, 3.5)); spot('perch1', (cx + 1, cy + 2, 7.2)); spot('perch2', (AX0 + 1, cy, 3.5)); spot('tri0', (cx, cy, 3.85))

# ward
for i in range(5): bed(X(2) + 1.2 + i * 3, Y(13) - 1.4, rr(-.1, .1)); bed(X(2) + 1.2 + i * 3, Y(10) + 4.6 - 2.6, PI + rr(-.4, .4)) if i != 1 else None
for i in range(3): tube('~steel', [(X(2) + 2.7 + i * 5, Y(13) - 3, 2.5), (X(2) + 2.7 + i * 5, Y(13) - .3, 2.5)], .015, 5); quad('canvas', (X(2) + 2.7 + i * 5, Y(13) - 3, .4), (X(2) + 2.72 + i * 5, Y(13) - 1.2, .4), (X(2) + 2.7 + i * 5, Y(13) - 1.2, 2.5), (X(2) + 2.7 + i * 5, Y(13) - 3, 2.5), .7)
fixture(X(4), Y(11) + 2, 3.4, 26); spot('anom1', (X(3), Y(12) - .5, 1.3)); spot('dark0', (X(2) + .9, Y(10) + 6, 0), -PI / 2); spot('perch3', (X(4), Y(11), 3.45)); with_ = [box('dark', (X(2) + 8, Y(10) + 6, 3.55), (.2, 6, .2))]
# generator hall
gx, gy = X(8) + 2, Y(11) + 1.5
with at((gx, gy, 0)):
    box('concrete', (0, 0, .2), (7, 3.4, .4), bev=.04); cyl('teal', (-3, 0, 1.7), (1.4, 0, 1.7), 1.25, 20); cyl('steel', (1.4, 0, 1.7), (2.1, 0, 1.7), .9, 16); box('teal', (2.7, 0, 1.4), (1.3, 1.8, 2), bev=.06)
    for x in (-2.6, -1.4, -.2, 1): tube('steel', [(x, math.cos(a) * 1.29, 1.7 + math.sin(a) * 1.29) for a in np.linspace(0, 2 * PI, 21)], .06, 6, cap=False)
    tube('rust', [(-1, 0, 2.9), (-1, 0, 5.2), (-1, 2.4, 6), (-1, 5, 6)], .28, 10); tube('rust', [(.6, 0, 2.9), (.6, 0, 6.9)], .2, 9); [box('~glowred', (2.0 + k * .25, -.92, 1.9), (.1, .02, .1)) for k in range(4)]
    lamp((2.4, -1.5, 2.1), 8, (1, .15, .08))
for x in (X(6) + .8, X(10) + 3.2): [box('dark', (x, Y(10) + 3 + k * 1.1, 1.1), (.7, 1.05, 2.2), bev=.02) for k in range(5)]; [box('~glowgreen' if k % 2 else '~glowred', (x + (.36 if x < gx else -.36), Y(10) + 3 + k * 1.1, 1.8), (.01, .06, .06)) for k in range(5)]
box('yellow', (gx, gy, 6.4), (15, .3, .3)); box('steel', (gx + 3, gy, 6.1), (.6, .6, .5)); cyl('dark', (gx + 3, gy, 4), (gx + 3, gy, 6), .02, 5); lamp((gx - 4, gy + 2, 6), 80, (1, .25, .12)); box('~glowred', (gx - 4, gy + 2, 6.6), (.4, .4, .1)); lamp((gx + 5, gy - 3, 5), 26, (1, .25, .12))
spot('anom2', (gx + 5.4, gy + 2.6, 1.4)); spot('dark1', (gx - 6, gy + 3.6, 0), PI); spot('perch4', (gx - 3, gy, 6.1)); spot('mon0', (gx, Y(10) + 1.4, 0))
# cells
for i in range(3):
    x = X(11) + i * 4
    box('concrete', (x + 3.95, Y(12) + 1.6, 1.85), (.2, 4.6, 3.7)) if i < 2 else None
    for k in range(17):
        if not (6 <= k <= 9): cyl('rust', (x + .2 + k * .23, Y(12) - .7, 0), (x + .2 + k * .23, Y(12) - .7, 3.7), .025, 5)
    box('rust', (x + 2, Y(12) - .7, 2.4), (3.9, .06, .08)); box('rust', (x + 2, Y(12) - .7, 3.4), (3.9, .06, .08)); box('cloth', (x + .9, Y(13) - 1.2, .4), (.9, 1.9, .16), bev=.04); box('steel', (x + .9, Y(13) - 1.2, .28), (.95, 2, .06))
    text('white', 'ABC'[i], (x + 2, Y(12) - .76, 3.05), .5)
    for k in range(9): box('~paper', (x + 1.4 + (k % 5) * .14, Y(13) - .14, 1.5 + (k // 5) * .3), (.012, .005, .22), rx=0, ry=0 if k % 5 < 4 else 1.1)
lamp((X(12) + 2, Y(11), 3.2), 18, (1, .2, .12)); box('~glowred', (X(12) + 2, Y(11), 3.6), (.3, .3, .08)); spot('anom3', (X(13) + 2, Y(12) + 1, 1.3)); spot('dark2', (X(11) + 3, Y(13) - 1, 0), PI); spot('mon1', (X(12) + 2, Y(10) + 1.6, 0))
# laboratory
for k in range(3): 
    box('white', (X(0) + 4, Y(6) + 1.6 + k * 3.4, .45), (4, 1, .9), bev=.02); box('dark', (X(0) + 4, Y(6) + 1.6 + k * 3.4, .92), (4.1, 1.1, .05))
    for q in range(5): cyl('glass', (X(0) + 2.4 + q * .7, Y(6) + 1.6 + k * 3.4, .95), (X(0) + 2.4 + q * .7, Y(6) + 1.6 + k * 3.4, .95 + rr(.15, .5)), rr(.05, .13), 9)
for k in range(3): c = (X(0) + .9, Y(7) + k * 2.6); cyl('dark', (*c, 0), (*c, .4), .62, 14); cyl('glass' if k != 1 else 'water', (*c, .4), (*c, 2.6), .52, 14); cyl('dark', (*c, 2.6), (*c, 3.2), .62, 14); box('~glowgreen', (c[0] + .6, c[1], .3), (.02, .3, .06))
lamp((X(0) + 1.9, Y(7) + 2.6, 1.6), 24, (.3, 1, .5)); fixture(X(1), Y(8) + 2, 3.4, 20); spot('anom4', (X(1) + 2, Y(9) - .8, 1.3)); spot('dark3', (X(0) + 1, Y(9) - .8 + 3.6, 0), PI); spot('mon2', (X(1) + 2.6, Y(6) + .8, 0))
# offices
for x, y, a in ((X(0) + 1.4, Y(3) + 2, PI / 2), (X(0) + 1.4, Y(4) + 2, PI / 2), (X(1) + 2.2, Y(3) + 1.4, 0), (X(1) + 1.6, Y(5) + 2.5, -PI / 2)): desk(x, y, a)
shelf(X(0) + .5, Y(5) + 1.8, PI / 2, 2.2, 2.3); lamp((X(1), Y(4) + 1, 2.2), 14, (1, .7, .4)); ball('~glowwarm', (X(1), Y(4) + 1, 2.35), .07, 1); cyl('~black', (X(1), Y(4) + 1, 2.4), (X(1), Y(4) + 1, 3.3), .008, 4); spot('dark4', (X(0) + 3, Y(5) + 3.2, 0), PI)
# showers
for k in range(4): cyl('steel', (X(3) + .3, Y(6) + 1.5 + k * 2.6, 1), (X(3) + .3, Y(6) + 1.5 + k * 2.6, 2.4), .025, 6); cyl('steel', (X(3) + .3, Y(6) + 1.5 + k * 2.6, 2.4), (X(3) + .75, Y(6) + 1.5 + k * 2.6, 2.3), .025, 6, .09); box('tile', (X(3) + 1, Y(6) + 2.8 + k * 2.6, 1), (1.8, .1, 2)) if k < 3 else None
locker(X(4) + 3.7, Y(6) + .8, PI / 2, 7); quad('~water', (X(3) + .3, Y(6) + .4, .012), (X(4) + 1.6, Y(6) + .4, .012), (X(4) + 1.2, Y(9) - .5, .012), (X(3) + .3, Y(9) - .4, .012)); fixture(X(4), Y(7), 3.0, 9, (.6, 1, .85)); spot('dark5', (X(3) + 1, Y(9) - 1, 0), PI); spot('perch5', (X(4), Y(8), 3.05))
# canteen
for k in range(2):
    with at((X(3) + 3 + k * 2.6, Y(3) + 4, 0), PI / 2): box('white', (0, 0, .75), (4.6, .8, .05), shade=.8); [box('boards', (0, s * .75, .45), (4.6, .3, .05)) for s in (-1, 1)]; [box('steel', (a, 0, .37), (.08, 1.6, .06)) for a in (-1.8, 1.8)]; [box('steel', (a, 0, .37), (.08, .08, .74)) for a in (-1.8, 1.8)]
box('steel', (X(3) + 1, Y(5) - .6, .5), (1.8, .7, 1), bev=.02); fixture(X(4), Y(4) + 1, 3.3, 18, (1, .85, .6), 'glowwarm'); spot('anom5', (X(4) + 2.8, Y(3) + 1, 1.2))
# water hall: two pools with walkways between them
wx0, wx1, wy0, wy1 = X(10), X(13), Y(6), Y(9)
box('concrete', ((wx0 + wx1) / 2, (wy0 + wy1) / 2, -2.6), (12, 12, .2), shade=.4)
for x0, x1, y0, y1 in ((wx0, wx1, wy0, wy0 + 2), (wx0, wx1, wy1 - 2, wy1), (wx0, wx0 + 1.6, wy0 + 2, wy1 - 2), (wx1 - 1.6, wx1, wy0 + 2, wy1 - 2), ((wx0 + wx1) / 2 - .8, (wx0 + wx1) / 2 + .8, wy0 + 2, wy1 - 2)): box('concrete', ((x0 + x1) / 2, (y0 + y1) / 2, -1.25), (x1 - x0, y1 - y0, 2.5), shade=.8)
quad('~water', (wx0, wy0, -.75), (wx1, wy0, -.75), (wx1, wy1, -.75), (wx0, wy1, -.75))
for s_ in (-1, 1): [box('yellow', ((wx0 + wx1) / 2 + s_ * k, wy0 + 6, -.04), (.08, 8, .1)) for k in (.8, 4.4)]
for k in range(3): tube('teal', [(wx0 + 2.8 + k * 3.2, wy1 - .2, 4.6), (wx0 + 2.8 + k * 3.2, wy1 - 3, 4.6), (wx0 + 2.8 + k * 3.2, wy1 - 3.6, 4.2), (wx0 + 2.8 + k * 3.2, wy1 - 3.6, -1.5)], .22, 10)
box('steel', ((wx0 + wx1) / 2, wy0 + 6, 5.5), (.2, 12, .3)); lamp((wx0 + 3, wy0 + 6, -.2), 22, (.2, .9, .7)); lamp((wx1 - 3, wy0 + 6, 4.5), 26, (.6, .9, .85)); spot('perch6', ((wx0 + wx1) / 2, wy0 + 6, 5.3)); spot('anom6', (wx1 - 3.2, wy0 + 6, .4)); spot('dark6', (wx1 - .9, wy1 - .9, 0), PI)
# machine room
for k in range(3):
    with at((X(11) + 2.4 + k * 3.6, Y(3) + 3.4, 0)): box('concrete', (0, 0, .15), (2, 3, .3)); cyl('rust', (0, -1, .9), (0, 1, .9), .6, 14); cyl('steel', (0, 1, .9), (0, 1.5, .9), .3, 10); tube('teal', [(0, 0, 1.4), (0, 0, 3.6), (0, 3, 4.2), (0, 6, 4.2)], .17, 9); [tube('red', [(.0 + math.cos(a) * .3, -.4 + math.sin(a) * .3, 2.4) for a in np.linspace(0, 2 * PI, 13)], .025, 5, cap=False)]
[barrel(X(13) + 3.3, Y(2) + 1 + k * .75, m) for k, m in enumerate(('teal', 'rust', 'rust', 'yellow'))]; shelf(X(11) + 2, Y(5) - .6, 0); lamp((X(12) + 2, Y(4), 4.6), 26, (1, .7, .4)); box('~glowwarm', (X(12) + 2, Y(4), 5.05), (.5, .5, .1)); spot('mon3', (X(13) + 1, Y(4) + 2.4, 0)); spot('dark7', (X(13) + 3, Y(5) - .9, 0), PI); spot('perch7', (X(12), Y(4), 4.4))
finish('facility.glb', sky=(.0015, .002, .0025), fine=.95, cell=12, samples=64, nav=(-30, -26, 60, 52, lambda x, y: 0 if cellat(int((x + 30) // 4), int((y + 26) // 4)) != '.' else None))
