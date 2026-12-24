"""Blackpine Reserve: a bowl of forest with a creek, a drowned chapel, a radio mast and rope bridges between giant trees."""
from kit import *

N_ = lambda x, y, s, k=0: noise.noise(V((x / s + k, y / s - k, k * 1.7)))
S01 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
creek = lambda x: 5 + 7 * math.sin(x / 15) + 2 * math.sin(x / 6)


def raw(x, y):
    r = math.hypot(x, y)
    z = 2.6 * N_(x, y, 24) + 1.1 * N_(x, y, 11, 3) + .28 * N_(x, y, 3.4, 7)
    d = abs(y - creek(x))
    z -= 2.9 * math.exp(-(d / 3.4) ** 2)
    z += S01(50, 59, r + 4 * N_(x, y, 9, 5)) * (15 + 7 * N_(x, y, 6, 2))
    return z


SITES = {'van': (0, -45, 8), 'cabin': (-30, -16, 7), 'camp': (11, -22, 4), 'camper': (27, -30, 4), 'stones': (38, -4, 6), 'chapel': (-9, 33, 10), 'graves': (6, 35, 6), 'mast': (33, 22, 5), 'well': (-17, -30, 2.5), 'shroom': (-42, 6, 3)}
LEV = {k: raw(x, y) for k, (x, y, r) in SITES.items()}
LEV['graves'] = LEV['chapel'] = max(LEV['graves'], LEV['chapel'])


def h(x, y):
    z = raw(x, y)
    for k, (sx, sy, r) in SITES.items():
        w = 1 - S01(r, r + 5, math.hypot(x - sx, y - sy))
        z = z * (1 - w) + LEV[k] * w
    if y < -40:                                              # the road leaves to the south
        w = 1 - S01(3.5, 9, abs(x)); z = z * (1 - w) + LEV['van'] * w
    return z


G = lambda x, y, up=0: (x, y, h(x, y) + up)

# the ground: finer in the middle than out at the cliffs
t = bmesh.new()
n = 150
s = 128 / n
vs = [[t.verts.new((i * s - 64, j * s - 64, h(i * s - 64, j * s - 64))) for i in range(n + 1)] for j in range(n + 1)]
rock = bmesh.new()
rv = {}
for j in range(n):
    for i in range(n):
        q = (vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])
        zs = [v.co.z for v in q]
        if max(zs) - min(zs) > 1.0 or abs(q[0].co.y - creek(q[0].co.x)) < 1.6:
            rock.faces.new([rv.setdefault(v, rock.verts.new(v.co)) if v not in rv else rv[v] for v in q])
        else: t.faces.new(q)
bmesh.ops.delete(t, geom=[v for v in t.verts if not v.link_faces], context='VERTS')
merge('ground', t, None, True); merge('rock', rock, None, True)
# creek water, a sheet a little above its bed
for i in range(58):
    x = -58 + i * 2
    a, b = creek(x), creek(x + 2)
    quad('~water', (x, a - 2.4, h(x, a) + .28), (x + 2, b - 2.4, h(x + 2, b) + .28), (x + 2, b + 2.4, h(x + 2, b) + .28), (x, a + 2.4, h(x, a) + .28))

# the road and the shut tunnel it came through
for i in range(9): y = -40 - i * 2; quad('~asphalt', (-2.6, y - 2, LEV['van'] + .02), (2.6, y - 2, LEV['van'] + .02), (2.6, y, LEV['van'] + .02), (-2.6, y, LEV['van'] + .02), .8)
with at((0, -55.5, LEV['van'])):
    for sx in (-1, 1): box('concrete', (sx * 4, 0, 2.5), (1.4, 2.4, 5), bev=.1)
    box('concrete', (0, 0, 5.6), (9.4, 2.4, 1.6), bev=.1); box('black', (0, -.8, 2.4), (6.8, .2, 5)); text('dark', 'BLACKPINE RESERVE', (0, 1.23, 5.6), .62, rz=PI)
    for i in range(7): box('rust', (-2.8 + i * .93, .2, 2.3), (.07, .07, 4.6))
    for z in (.8, 2.3, 3.8): box('rust', (0, .2, z), (6.6, .06, .1))
with at((0, -46, LEV['van']), PI): van()
for x, y in ((-5, -40), (5, -50), (-14, -36)):
    with at(G(x, y, -.4)):
        cyl('bark', (0, 0, 0), (0, 0, 8), .15, 8, .11); box('wood', (0, 0, 7.4), (2, .12, .14)); [cyl('white', (a, 0, 7.45), (a, 0, 7.65), .05, 6) for a in (-.85, 0, .85)]
for a in (-.85, 0, .85): tube('~black', sag((-5 + a, -40, h(-5, -40) + 7.2), (5 + a, -50, h(5, -50) + 7.2), .5), .015, 4); tube('~black', sag((-5 + a, -40, h(-5, -40) + 7.2), (-14 + a, -36, h(-14, -36) + 7.2), .5), .015, 4)
with at(G(-5, -40, -.4)): tube('steel', [(0, 0, 5.6), (.7, .5, 5.9), (1.3, .9, 5.7)], .035, 6); box('dark', (1.45, 1, 5.68), (.5, .24, .1), rz=.6); box('~glowwarm', (1.45, 1, 5.62), (.4, .18, .02), rz=.6); lamp((1.5, 1.05, 5.4), 160, (1, .68, .34), .15)

# old friends from The Ravine's forest, thinned out
piece('cabin', (*SITES['cabin'][:2], LEV['cabin'] + .02), .4, keep=.28); lamp((*SITES['cabin'][:2], LEV['cabin'] + 1.9), 45, (1, .6, .28))
piece('camp', (*SITES['camp'][:2], LEV['camp'] + .02), 2.2, keep=.4); lamp((13, -22, LEV['camp'] + .5), 14, (1, .5, .2))
piece('camper', (*SITES['camper'][:2], LEV['camper'] + .03), 1.1, keep=.8)
piece('well', (*SITES['well'][:2], LEV['well'] + .02), .3, keep=.35)
piece('stones', (*SITES['stones'][:2], LEV['stones'] + .02), 0, keep=.4); lamp((38, -4, LEV['stones'] + .5), 16, (1, .5, .2))
piece('graves', (*SITES['graves'][:2], LEV['graves'] + .02), PI, keep=.3)
piece('shrooms', (*SITES['shroom'][:2], LEV['shroom'] + .02), .5, keep=.22); lamp((-42, 6, LEV['shroom'] + .8), 14, (.3, .8, 1))

# the chapel: roof gone, walls broken off at different heights
with at((-9, 33, LEV['chapel'] - .1), .12):
    box('stone', (0, 0, -.1), (8.6, 15, .5))
    for sx in (-1, 1):
        for i in range(15):
            y = -7 + i
            top = 4.6 + 1.6 * noise.noise(V((i * .5, sx * 3.3, 0))) - (2.4 if (i in (4, 5) and sx > 0) else 0)
            if i % 4 == 2: box('stone', (sx * 4, y, .7), (.6, 1, 1.4)); box('stone', (sx * 4, y, (top + 3.7) / 2), (.6, 1, max(.2, top - 3.7))); quad('~glass', (sx * 4, y - .5, 1.4), (sx * 4, y + .5, 1.4), (sx * 4, y + .5, 2.6), (sx * 4, y - .5, 2.2))
            else: box('stone', (sx * 4, y, top / 2), (.6, 1, top)); 
            if i % 4 == 0: box('stone', (sx * 4.5, y, 1.5), (.7, .8, 3), taper=.7)
    for i in range(9):
        x = -4 + i
        box('stone', (x, 7.4, (7 - abs(x) * .75) / 2), (1.02, .6, 7 - abs(x) * .75))
        if abs(x) > 1: box('stone', (x, -7.4, (6.4 - abs(x) * .6) / 2), (1.02, .6, 6.4 - abs(x) * .6))
        else: box('stone', (x, -7.4, 4.7), (1.02, .6, 2.6))
    for y in (-4, 0, 4): tube('wood', [(-4, y, 4.7), (-2, y, 6.1), (0, y, 7.1)] + ([(2, y, 6.1), (4, y, 4.7)] if y else []), .14, 6)
    tube('wood', [(0, -4, 7.1), (0, 4, 7.1)], .13, 6)
    for i in range(5):
        for sx in (-1, 1):
            if (i, sx) in ((1, 1), (3, -1)): box('boards', (sx * 1.9, -5 + i * 1.7, .35), (2.6, .1, .5), rz=.5 * sx, rx=.8); continue
            with at((sx * 1.95, -5 + i * 1.7, .15), rr(-.08, .08)): box('boards', (0, 0, .42), (2.7, .42, .06)); box('boards', (0, -.22, .75), (2.7, .06, .7)); [box('boards', (a, 0, .2), (.07, .42, .42)) for a in (-1.25, 1.25)]
    box('stone', (0, 5.6, .7), (2.4, .9, 1.1), bev=.05); box('cloth', (0, 5.6, 1.27), (1.5, 1, .03))
    for x in (-1, -.8, .9, 1.05, -.5): cyl('bone', (x, 5.5, 1.25), (x, 5.5, 1.42 + abs(x) * .1), .035, 8); ball('~glowwarm', (x, 5.5, 1.48 + abs(x) * .1), (.014, .014, .035), 1)
    lamp((0, 5.3, 1.9), 40, (1, .5, .2)); lamp((0, -2, 3.5), 8, (1, .5, .2))
    tube('wood', [(0, 6.9, 1.2), (0, 6.9, 4.6)], .09, 6); tube('wood', [(-.9, 6.9, 2.2), (.9, 6.9, 2.2)], .08, 6)   # upside down
    spot('anom0', (0, 1.2, 3.1)); spot('dark0', (-2.8, 5.8, .2), PI); spot('perch0', (0, 0, 6.9)); spot('perch1', (0, -4, 6.9))

# the radio mast
with at((33, 22, LEV['mast'] - .2)):
    H = 27
    w = lambda z: 1.7 - z / H * 1.25
    for sx in (-1, 1):
        for sy in (-1, 1): cyl('rust', (sx * w(0), sy * w(0), 0), (sx * w(H), sy * w(H), H), .085, 6); box('concrete', (sx * 1.75, sy * 1.75, .2), (.8, .8, .8), bev=.04)
    for k in range(14):
        z0, z1 = k * H / 14, (k + 1) * H / 14
        for a in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            p, q = c[a], c[(a + 1) % 4]
            cyl('steel', (p[0] * w(z1), p[1] * w(z1), z1), (q[0] * w(z1), q[1] * w(z1), z1), .035, 5)
            cyl('steel', (p[0] * w(z0), p[1] * w(z0), z0), (q[0] * w(z1), q[1] * w(z1), z1), .025, 5)
    for z in (9.6, 19.3):
        s_ = w(z) + 1.1
        for i in range(8): box('steel', (-s_ + (i + .5) * s_ / 4, 0, z), (s_ / 4 - .05, s_ * 2, .05)) if abs(i - 3.5) > 1 or z < 0 else [box('steel', (-s_ + (i + .5) * s_ / 4, a * s_ * .7, z), (s_ / 4 - .05, s_ * .6, .05)) for a in (-1, 1)]
        for a in range(4): c = [(-s_, -s_), (s_, -s_), (s_, s_), (-s_, s_)]; cyl('yellow', (*c[a], z + .9), (*c[(a + 1) % 4], z + .9), .025, 5); cyl('yellow', (*c[a], z), (*c[a], z + .9), .025, 5)
    ball('~glowred', (0, 0, H + .3), .16, 1); cyl('steel', (0, 0, H - .2), (0, 0, H + .2), .05, 6); lamp((0, 0, H + .4), 260, (1, .1, .05)); lamp((0, 0, 9), 18, (1, .1, .05))
    for a, z in ((.4, 15), (2.6, 17), (4.4, 22)): 
        with at((math.cos(a) * w(z), math.sin(a) * w(z), z), a - PI / 2): cyl('white', (0, .2, 0), (0, .5, 0), .12, 12, .65, cap=False); cyl('steel', (0, 0, 0), (0, .3, 0), .05, 5)
    box('concrete', (4.6, 0, 1.2), (2.6, 3, 2.4)); box('steel', (4.6, 0, 2.46), (3, 3.4, .12)); box('rust', (3.27, -.4, 1.05), (.06, .95, 2)); box('~glowwarm', (3.28, .9, 1.6), (.03, .5, .4)); lamp((2.8, .9, 1.6), 14, (1, .7, .35))
    tube('~black', sag((3.4, 1.3, 2.4), (1.5, 1.5, 3), .1), .03, 5)
    spot('anom1', (3.1, 2.6, 1.0)); spot('perch2', (0, 0, 9.2)); spot('dark1', (6.6, 0, 0), -PI / 2)

# rope bridges between giant trees
BIG = [(-15, -4), (-20, 13), (-3, 17), (12, 9), (15, -9)]
UPZ = [h(x, y) + z for (x, y), z in zip(BIG, (6.2, 8.8, 7.4, 8.6, 6.4))]
for k, (x, y) in enumerate(BIG):
    b = h(x, y)
    lean = V((rr(-1, 1), rr(-1, 1), 0))
    path = [V((x, y, b - 1)) + lean * (i / 12) ** 2 + V((0, 0, i / 12 * 25)) for i in range(13)]
    tube('bark', path, [1.55, 1.2, 1.02, .95, .9, .86, .8, .74, .66, .56, .46, .36, .22], 16, .16, k * 9)
    for i in range(7):
        a = i / 7 * 2 * PI + rr(-.2, .2); L = rr(2.2, 3.6); e = V((x + math.cos(a) * L, y + math.sin(a) * L, 0)); e.z = h(e.x, e.y) - .3; m_ = V((x + math.cos(a) * L * .55, y + math.sin(a) * L * .55, 0)); m_.z = h(m_.x, m_.y) + .3
        tube('bark', [(x + math.cos(a) * .7, y + math.sin(a) * .7, b + 1.7), (x + math.cos(a) * 1.15, y + math.sin(a) * 1.15, b + .8), m_, e], [.35, .36, .26, .08], 7, .15, i)
    for i in range(11):
        z = 9.5 + i * 1.3; a = i * 2.4 + k; L = (24 - z) * .33 + 1; p = path[min(12, int(z / 25 * 12 + .5))]; e = V((math.cos(a), math.sin(a), .12))
        c = V((p.x, p.y, b - 1 + z))
        tube('bark', [c, c + e * L * .5 + V((0, 0, .2)), c + e * L + V((0, 0, -.3))], [.24, .16, .05], 6, .1, i)
    z = UPZ[k]; c = path[int((z - b + 1) / 25 * 12)]
    with at((c.x, c.y, z), k):
        for i in range(18):
            a = i / 18 * 2 * PI; box('wood', (math.cos(a) * 1.75, math.sin(a) * 1.75, 0), (1.75, .56 + .02, .07), rz=a, shade=rr(.6, 1))
        tube('wood', [(math.cos(a) * 2.3, math.sin(a) * 2.3, -.1) for a in np.linspace(0, 2 * PI, 19)], .07, 6, cap=False)
        for i in range(5): a = i / 5 * 2 * PI; cyl('wood', (math.cos(a) * 2.2, math.sin(a) * 2.2, -.1), (math.cos(a) * .85, math.sin(a) * .85, -1.7), .08, 6)
        tube('bark', [(0, .8, 4.0), (0, 2.6, 4.3), (.3, 4, 4.2)], [.22, .17, .08], 7, .1, k)
        spot('perch%d' % (3 + k), (0, 2.7, 4.05)); spot('tri%d' % k, (0, 2.7, 4.5))
    UPZ[k] = V((c.x, c.y, z))
for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0)):
    p, q = UPZ[a], UPZ[b]; d = (q - p); d.z = 0; d.normalize(); p = p + d * 2.4; q = q - d * 2.4; sd = V((-d.y, d.x, 0)); L = (q - p).length; n = int(L / .42); P = sag(p, q, L * .035, n)
    for i in range(n):
        if R.random() < .1: continue
        c = (P[i] + P[i + 1]) / 2; e = P[i + 1] - P[i]; box('wood', c, (.3, 1.15, .05), rz=math.atan2(d.y, d.x), ry=-math.atan2(e.z, V((e.x, e.y, 0)).length), shade=rr(.55, 1))
    for s_ in (-1, 1):
        tube('rope', [c + sd * s_ * .55 for c in P], .035, 5); tube('~rope', [c + sd * s_ * .62 + V((0, 0, .95)) for c in P], .03, 5)
        for i in range(0, n, 3): tube('~rope', [P[i] + sd * s_ * .55, P[i] + sd * s_ * .62 + V((0, 0, .95))], .012, 4)
# planks up to the first platform
for i in range(5):
    p = V((-15, -4, h(-15, -4))); a = i * 1.1 + .5; box('wood', p + V((math.cos(a) * 1.35, math.sin(a) * 1.35, .9 + i * 1.05)), (.9, .3, .09), rz=a)

# two ways over the creek
for x in (0, -33):
    y = creek(x); z = max(h(x, y - 4.5), h(x, y + 4.5)) + .1
    for s_ in (-.7, .7): tube('bark', [(x + s_, y - 5.4, z - .15), (x + s_, y + 5.4, z - .15)], .17, 8, .1)
    for i in range(24):
        if i not in (9, 15): box('wood', (x, y - 5 + i * .43, z + .05), (1.9, .36, .06), rz=rr(-.05, .05), shade=rr(.55, 1))
piece('trunk', (22, creek(22), h(22, creek(22)) + 1.1), 1.3, 1.6)

# the hollow rock: a cave you can walk through
P = [V((13 + i * 1.5, 27 + 5 * math.sin(i / 4.5), 0)) for i in range(13)]
for p in P: p.z = h(p.x, p.y) - .4
rows = []
t = bmesh.new()
for i, p in enumerate(P):
    d = (P[min(12, i + 1)] - P[max(0, i - 1)]).normalized(); sd = V((d.y, -d.x, 0)); row = []
    for out in (0, 1):
        for j in range(15):
            a = -.1 + j / 14 * (PI + .2); r = (2.1, 3.9)[out]; r *= 1 + (.2, .3)[out] * noise.fractal(V((i * .5, j * .45, out * 7)), 1, 2, 3); r *= 1 if not out else .72 + .28 * math.sin(i / 12 * PI)
            row.append(t.verts.new(p + sd * math.cos(a) * r + V((0, 0, math.sin(a) * r * 1.15))))
    rows.append(row)
for i in range(12):
    for j in range(14): t.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])); t.faces.new((rows[i + 1][15 + j], rows[i + 1][16 + j], rows[i][16 + j], rows[i][15 + j]))
for i in (0, 12):
    for j in range(14): q = (rows[i][j], rows[i][15 + j], rows[i][16 + j], rows[i][j + 1]); t.faces.new(q if i == 0 else q[::-1])
bmesh.ops.recalc_face_normals(t, faces=t.faces[:])
merge('rock', t, None, True)
c = P[6]; spot('anom2', (c.x, c.y, h(c.x, c.y) + 1.4)); spot('dark2', (c.x + 1, c.y, h(c.x, c.y)), 1.5); spot('perch8', (c.x - 3, c.y, h(c.x, c.y) + 1.9)); lamp((c.x, c.y, c.z + 1.3), 6, (.3, .9, .7))

# places for strange things, hiding and arriving
for k, (x, y, up) in enumerate(((38, -4, 1.6), (-30, -8.5, 1.4), (-42, 10, 1.3), (-17, -32.5, 1.2), (6, 31, 1.4))): spot('anom%d' % (3 + k), G(x, y, up))
for k, (x, y) in enumerate(((-37, -18), (28, -26), (-26, 24), (30, 27), (8, 41), (-44, -4), (20, 34))): spot('dark%d' % (3 + k), G(x, y), rr(0, 6))
for k, (x, y) in enumerate(((-28, 34), (42, 10), (-46, 14), (20, 44), (44, -18), (-44, -26))): spot('mon%d' % k, G(x, y))
spot('spawn', (0, -41, LEV['van']), 0)

# trees, rocks and undergrowth: the same few shapes many times over
busy = [(x, y, r) for x, y, r in SITES.values()] + [(x, y, 3.2) for x, y in BIG] + [(p.x, p.y, 4.6) for p in P] + [(0, creek(0), 3), (-33, creek(-33), 3), (0, -40, 5), (0, -30, 2.5), (0, -20, 2.5), (0, -10, 2.5), (22, creek(22), 4)]
free = lambda x, y, r: all(math.hypot(x - a, y - b) > c * .95 + r for a, b, c in busy)
trees = []
tries = 0
while len(trees) < 175 and tries < 9000:
    tries += 1; x, y = rr(-55, 55), rr(-55, 55)
    if math.hypot(x, y) > 55 or not free(x, y, 1) or abs(y - creek(x)) < 3 or any(math.hypot(x - q[1], y - q[2]) < 3.3 for q in trees): continue
    trees.append(('tree%d' % R.choice((0, 0, 1, 1, 2, 3, 3, 4)), x, y, h(x, y) - .1, rr(0, 6.28), rr(.85, 1.25)))
low = []
for kind, cnt, edge in (('rock0', 26, 1), ('rock1', 24, 1), ('bush', 60, 1.4), ('fern0', 230, .2), ('fern1', 120, .2), ('grass0', 420, 0), ('twigs1', 30, .3)):
    k = 0
    while k < cnt:
        x, y = rr(-52, 52), rr(-52, 52)
        if math.hypot(x, y) > 53 or not free(x, y, edge - 1.5) or abs(y - creek(x)) < 2: continue
        k += 1; low.append((kind, x, y, h(x, y) + (.05 if kind[0] in 'rt' else .18 if kind[0] == 'f' else -.02), rr(0, 6.28), rr(.7, 1.7)))
OBJS = []
CAST = []
piece('page', (0, 0, -90))                               # makes sure the pieces are loaded
for name in ['tree%d' % i for i in range(5)] + ['far%d' % i for i in range(5)] + ['rock0', 'rock1', 'bush', 'fern0', 'fern1', 'grass0', 'twigs1']:
    L = _wood = __import__('kit')._w[name]
    lo = min((o.matrix_world @ V(c)).x for _, o in L for c in o.bound_box); hi = max((o.matrix_world @ V(c)).x for _, o in L for c in o.bound_box); ox = round((lo + hi) / 2 / 46) * 46
    for m, o in L:
        t = bmesh.new(); t.from_mesh(o.data); bmesh.ops.transform(t, matrix=Matrix.Translation((-ox, 0, 0)) @ o.matrix_world, verts=t.verts)
        me = bpy.data.meshes.new(name); t.to_mesh(me); t.free(); me.materials.append(o.data.materials[0])
        old = o.data.color_attributes[0]; new = me.color_attributes.get(old.name); new.name = 'Col'
        for a in list(me.attributes):
            if a.name.startswith('_'): me.attributes.remove(a)
        key = ('T_far_tree' + name[3:]) if name.startswith('far') else 'T_' + name
        q = bpy.data.objects.new(key + '-' + m, me); COL.objects.link(q); OBJS.append(q); q.hide_render = True
        if name.startswith('tree') or name.startswith('rock'):
            me2 = me.copy(); me2['hard'] = 1 if m != 'leavesplants' else 0
            CAST.append((me2, [Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(sc, 4) for k, x, y, z, a, sc in trees + low if k == name]))
_save = save


def save2(file, objs): _save(file, objs + OBJS)


import kit
kit.save = save2
for m in B: 
    if m.lstrip('~') == 'w_leavesplants': pass
finish('forest.glb', sky=(.016, .024, .036), sun=((-.45, -.3, .8), .42, (.62, .78, 1)), fine=1.5, cell=26, samples=48, extra_casters=CAST, nav=(-56, -56, 112, 112, lambda x, y: h(x, y) if math.hypot(x, y) < 51 else None),
       extras=dict(trees=[[k, round(x, 2), round(z, 2), round(-y, 2), round(a, 2), round(s_, 2)] for k, x, y, z, a, s_ in trees + low]))
