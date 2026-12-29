"""Hush: 2.5 m of skin and bone that never makes a sound. Its mouth is sewn shut; the one in its chest is not. Run: python3 hush.py OUT [quick] [look]"""
from kit import *
OUT = os.path.abspath(sys.argv[1]); quick = 'quick' in sys.argv; R = np.random.default_rng(47); NAME = 'hush'; S2 = (('L', 1), ('R', -1)); TAU = math.tau; s_, c_ = math.sin, math.cos
MAT['wax'] = ((.33, .3, .255), 0, 0, 0, 1, .4, .06); MAT['thread'] = ((.012, .007, .006), 0, 0, 0, 0, .6, .1); K = 'wax'
AR = ((.215, .03, 1.95), (.33, .1, 1.4), (.31, -.1, .92)); UP = ((.1, .13, 1.9), (.5, .42, 2.3), (.72, .12, 1.8)); LO = ((.1, .16, 1.62), (.62, .42, 1.6), (.84, .14, 1.08))
B = {'root': ((0, .1, 0), (0, .1, .3), None), 'hips': ((0, .06, 1.2), (0, .08, 1.4), 'root'), 'chest': ((0, .08, 1.4), (0, .04, 2.0), 'hips'), 'neck': ((0, .03, 2.02), (0, -.06, 2.25), 'chest'), 'head': ((0, -.06, 2.25), (0, -.12, 2.5), 'neck'), 'jaw': ((0, -.07, 2.27), (0, -.2, 2.16), 'head'), 'hair': ((0, -.12, 2.42), (0, -.24, 2.0), 'head'), 'mawL': ((.12, -.04, 1.7), (.02, -.14, 1.7), 'chest'), 'mawR': ((-.12, -.04, 1.7), (-.02, -.14, 1.7), 'chest'), 'lick': ((0, -.02, 1.62), (0, -.16, 1.6), 'chest'), 'lick2': ((0, -.16, 1.6), (.02, -.2, 1.42), 'lick')}
for s, q in S2:
    m = lambda p: (p[0] * q, p[1], p[2])
    for n, (a, b, c), L in (('arm', AR, .42), ('up', UP, .34), ('lo', LO, .34)): d = norm(np.array(c) - b); e = np.array(c) + d * .1; B |= {n + s: (m(a), m(b), 'chest'), n + '2' + s: (m(b), m(c), n + s), n + '3' + s: (m(c), m(e), n + '2' + s), n + '4' + s: (m(e), m(e + d * .1), n + '3' + s)}
    B |= {'leg' + s: (m((.1, .06, 1.18)), m((.13, .0, .66)), 'hips'), 'shin' + s: (m((.13, .0, .66)), m((.12, .1, .12)), 'leg' + s), 'foot' + s: (m((.12, .1, .12)), m((.13, -.12, .03)), 'shin' + s)}
for i in range(6): a = (i + .5) / 6 * TAU; o = np.array((c_(a) * .15, .06 + s_(a) * .12, 0)); B |= {f'rag{i}': (tuple(o + (0, 0, 1.2)), tuple(o * (1.15, 1.15, 1) + (0, 0, .85)), 'hips'), f'rag{i}b': (tuple(o * (1.15, 1.15, 1) + (0, 0, .85)), tuple(o * (1.3, 1.3, 1) + (0, 0, .5)), f'rag{i}')}
flay = lambda p: fbm(p, 4.2, 3) - .34 + .5 * np.exp(-(((p - np.array([0, .16, 1.75])) / np.array([.16, .12, .4])) ** 2).sum(1))
body = Part('body', .0062, 11500, flay); P = body; teeth = Hard('teeth'); eyes = Hard('eyes'); hair = Hard('hair'); hair.bone = 0.
# a narrow trunk; every rib shows
P.ell((0, .05, 1.82), (.175, .115, .22), K, 'chest', .05, ax=(1, 0, 0)); P.ell((0, .07, 1.52), (.12, .085, .22), K, 'chest', .06, ax=(1, 0, 0)); P.ell((0, .06, 1.25), (.135, .1, .12), K, 'hips', .06, ax=(1, 0, 0)); P.ell((0, .06, 1.38), (.112, .088, .13), K, 'chest', .06, ax=(1, 0, 0)); P.seg([((-.19, .04, 1.96), .055), ((0, .05, 2.0), .06), ((.19, .04, 1.96), .055)], K, 'chest', .06)
for s, q in S2:
    P.seg([((q * .02, -.07, 1.99), .012), ((q * .11, -.075, 2.01), .011), ((q * .2, -.01, 1.99), .016)], 'bone', 'chest', .012, n=3); P.seg([((q * .1, .0, 1.3), .018), ((q * .145, -.02, 1.27), .02), ((q * .1, -.055, 1.18), .014)], 'bone', 'hips', .02, n=3)
    for j in range(9): z = 1.93 - .054 * j; w = .172 - .006 * j; P.seg([((q * .03, .165, z + .03), .01), ((q * w * .85, .12, z + .015), .012), ((q * w, .03, z), .0125), ((q * w * .8, -.055, z - .02), .009)], K, 'chest', .01, n=3)
    # legs like stilts
    P.seg([((q * .1, .06, 1.2), .075), ((q * .12, .03, .92), .052), ((q * .13, .0, .68), .036)], K, 'leg' + s, .05, n=3); P.ell((q * .13, -.018, .66), (.036, .036, .045), K, 'shin' + s, .02); P.seg([((q * .13, .0, .65), .034), ((q * .125, .06, .42), .034), ((q * .12, .1, .13), .022)], K, 'shin' + s, .03, n=3); P.seg([((q * .13, -.025, .62), .011), ((q * .12, .06, .3), .01), ((q * .12, .08, .16), .01)], 'bone', 'shin' + s, .01, n=3); P.seg([((q * .12, .1, .12), .026), ((q * .125, .02, .06), .026), ((q * .13, -.06, .035), .022)], K, 'foot' + s, .02, n=3)
    for j in range(5): dx = (j - 2) * .017; P.seg([((q * .13 + dx, -.05, .035), .014), ((q * .13 + dx * 1.7, -.13, .028), .012), ((q * .13 + dx * 2, -.18, .014), .009)], K, 'foot' + s, .008, n=2); teeth.spike((q * .13 + dx * 2, -.178, .016), (dx * .2, -.045, -.004), .008, 'foot' + s, (0, 0, -.008), 6, 3, (.1, .08, .055), (.28, .15, .08))
    # three pairs of arms: one hangs, two are folded away behind
    for n, (a, b, c), g in (('arm', AR, 1.), ('up', UP, .85), ('lo', LO, .85)):
        a, b, c = [np.array((p[0] * q, p[1], p[2])) for p in (a, b, c)]; u, l, h, f = n + s, n + '2' + s, n + '3' + s, n + '4' + s; k = K if n == 'arm' else 'raw'; P.ell(a, (.058 * g,) * 3, k, u, .04); P.seg([(a, .046 * g), ((a + b) / 2, .034 * g), (b, .026 * g)], k if n == 'arm' else K, u, .03, n=3); P.ell(b, (.032 * g, .032 * g, .036 * g), 'bone' if n != 'arm' else K, l, .015); P.seg([(b, .027 * g), (b * .7 + c * .3, .031 * g), (c, .018 * g)], K, l, .02, n=3)
        if n != 'arm': o = norm(b - (a + c) / 2); teeth.spike(b, o * .16, .017, u, (0, .02, .03), 7, 4, (.5, .4, .25), (.35, .1, .06)); P.seg([(a + (0, .03, .03), .02), ((a + b) / 2 + o * .02, .012), (b, .012)], 'meat', u, .012, n=3)
        d = norm(c - b); up = np.array((q * .3, -1., .15)) if n == 'arm' else np.array((0, -1, .6)); x = norm(np.cross(d, up)); up = np.cross(x, d); P.ell(c + d * .035, (.032, .03, .045), K, h, .018)
        for j in range(4):   # fingers as long as a forearm
            t = (j - 1.5); L = (.34 - .035 * abs(t)) * (1 if n == 'arm' else .85); p0 = c + d * .03 + x * t * .012; p1 = c + d * .1 + x * t * .021; p2 = p1 + d * L * .42 + x * t * .014 + up * .03; p3 = p1 + d * L * .85 + x * t * .02 - up * .01; P.seg([(p0, .012), (p1, .0115)], K, h, .01); P.seg([(p1, .0115), (p2, .0095), (p3, .0065)], (K, 'bone')[n != 'arm' and j % 2], f, .006, n=3); teeth.spike(p3 - d * .008, d * .1 - up * .02, .0078, f, up * -.03, 6, 4, (.09, .07, .05), (.3, .16, .08))
        P.seg([(c + d * .02, .013), (c + d * .07 + x * .045, .01), (c + d * .13 + x * .06 - up * .02, .007)], K, h, .01, n=3)
for t in np.linspace(0, 1, 19): z = 1.16 + .86 * t; y = float(np.interp(t, [0, .3, .7, 1], [.15, .165, .17, .11])); P.ell((0, y, z), (.02, .025, .018), 'bone', 'hips' if z < 1.4 else 'chest', .012, rot=(-.4, 0, 0)); teeth.spike((0, y + .01, z), (R.normal(0, .006), .045, -.015), .01, 'hips' if z < 1.4 else 'chest', (0, 0, -.015), 6, 3, (.5, .4, .25), (.3, .06, .03))
# the mouth in the chest: a slit from the collar to the belly, held shut by two lips of skin
mz = lambda z: math.sqrt(max(0, 1 - ((z - 1.68) / .28) ** 2)); P.ell((0, -.085, 1.68), (.09, .13, .265), 'raw', 'chest', .02, True)
LP = []
for s, q in S2:   # each lip is a piece of its own, or the two would grow together
    lips = Part('lip' + s, .0046, 2800, lambda p: fbm(p, 6, 8) - .3, 1.25); lips.smooth = .012; LP.append(lips); b = 'maw' + s
    for j in range(17):
        z = 1.415 + .0335 * j; w = mz(z); lips.seg([((q * (.045 + .07 * w), -.03, z), .017), ((q * (.03 + .045 * w), -.075 - .012 * w, z), .015), ((q * (.012 + .012 * w), -.094 - .022 * w, z), .0125), ((q * .009, -.09 - .02 * w, z), .0085)], (K, K, 'raw')[j % 6 == 5], b, .018, n=2)
        if w > .25 and j % 2 == 0: L = R.uniform(.05, .08) * (.5 + .5 * w); teeth.spike((q * (.035 + .035 * w), -.07, z + .01 * q), (-q * L * .45, L, R.normal(0, .008)), .0105, b, (-q * .02, 0, 0), 7, 4, (.6, .5, .33), (.35, .06, .04))
        if w > .3 and j % 2: L = R.uniform(.06, .1) * (.4 + .6 * w); teeth.spike((q * (.02 + .078 * w), -.035, z), (-q * L * .8, -.012, R.normal(0, .012)), .0115, 'chest', (0, -.02, 0), 7, 4, (.6, .5, .33), (.35, .06, .04))
        if j % 3 == 1 and w > .3:   # burst stitches: every thread hangs from one side
            x = q * .02; lips.seg([((x + q * .02, -.096 - .022 * w, z), .0035), ((x - q * .012, -.112 - .022 * w, z + .006), .0032), ((x - q * .02, -.108 - .02 * w, z - .035 - .03 * R.random()), .0018)], 'thread', b, .002, n=3); lips.ell((x + q * .022, -.094 - .022 * w, z), (.006, .006, .005), 'raw', b, .006)
inn = Part('organs', .0046, 2600, uv=1.); inn.smooth = .03
inn.seg([((0, .03, 1.62), .035), ((0, -.04, 1.63), .032), ((.004, -.075, 1.58), .026), ((.0, -.07, 1.5), .021), ((.01, -.068, 1.43), .013)], 'tongue', ['lick', 'lick2', 'lick2', 'lick2'], .006, n=4)
for j in range(7): z = 1.42 + .07 * j; inn.seg([((-.075, .0, z), .01), ((0, .035, z + .01), .012), ((.075, .0, z), .01)], ('gut', 'raw')[j % 2], 'chest', .006, n=3)
# rags of its own skin hang from the hips
rags = Part('rags', .0062, 4200, lambda p: fbm(p, 5, 77) - .22, .8); rags.smooth = .02
for i in range(6):
    a = (i + .5) / 6 * TAU
    for j in range(5):
        e = a + (j - 2) * .2; r = lambda k: np.array((c_(e) * .15 * k, .06 + s_(e) * .118 * k, 0)); low = .42 + .3 * R.random() + .06 * abs(j - 2); pts = [(tuple(r(.88) + (0, 0, 1.24)), .017), (tuple(r(1.02) + (0, 0, 1.08)), .015), (tuple(r(1.13) + (.006 * s_(j * 3), 0, .87)), .0135), (tuple(r(1.22) + (0, .008 * s_(j * 5), .5 * (.87 + low))), .011), (tuple(r(1.3) + (.015 * s_(j * 2 + i), 0, low)), .0035)]; rags.seg(pts, (K, K, 'meat', K, K)[(i + j) % 5], ['hips', f'rag{i}', f'rag{i}b', f'rag{i}b'], .02, n=2)
# neck and head: sewn shut
P.seg([((0, .05, 2.0), .062), ((0, .01, 2.12), .043), ((0, -.04, 2.26), .042)], K, 'neck', .04, n=3); [P.seg([((q * .08, .0, 2.0), .014), ((q * .045, -.03, 2.12), .01), ((q * .035, -.075, 2.24), .011)], 'meat', 'neck', .01, n=3) for q in (-1, 1)]
hd = Part('head', .0036, 5600, lambda p: fbm(p, 11, 5) - .36, 1.5, .5); X = M.Translation((0, -.12, 2.39)) @ M.Rotation(.1, 4, 'X') @ M.Diagonal((1.2, 1.25, 1.5, 1)); head(hd, teeth, eyes, X, gape=.05, seed=8, half=2, mat=K, long=1.05, teeth=.25, tongue=False, eyes=False, skull=False); g = lambda x, y, z: tuple(X @ V((x, y, z)))
hd.ell(g(0, -.068, -.085), (.07, .066, .062), K, 'head', .018); ym = lambda x, z: -.068 - .066 * math.sqrt(max(.02, 1 - (x / .07) ** 2 - ((z + .085) / .062) ** 2)); hd.seg([(g(x, ym(x, -.09 + 4 * x * x) - .001, -.09 + 4 * x * x), .0042) for x in np.linspace(-.056, .056, 9)], 'raw', 'head', .004, True, n=2)
for j in range(9): x = (j - 4) * .0125; z = -.09 + 4 * x * x; P3 = [g(x + dx, ym(x + dx, z + dz) - o, z + dz) for dx, dz, o in ((-.003, .02, .0), (0, 0, .005), (.003, -.02, .0))]; hd.seg([(P3[0], .0032), (P3[1], .0036), (P3[2], .0032)], 'thread', 'head', .002, n=3); [hd.ell(p, (.006, .0055, .006), 'raw', 'head', .004) for p in (P3[0], P3[2])]
hd.seg([(g(.05, -.07, -.075), .003), (g(.058, -.075, -.11), .0025), (g(.055, -.08, -.17), .0014)], 'thread', 'head', .002, n=3)
for q in (-1, 1): hd.ell(g(q * .031, -.095, .006), (.024, .035, .024), 'pit', 'head', .012, True); eyes.ball(g(q * .031, -.068, .004), .0085, 'head', (q * -.1, -1, -.1), (.95, .95, .8), (.02, .018, .015))
for j in range(5): a, b, c = R.uniform(-.05, .05), R.uniform(.05, .09), R.uniform(-.02, .02); hd.seg([(g(a, -.075, b), .0022), (g(a + c, -.07, b - .04), .002)], 'raw', 'head', .003, True)
# long wet hair, over half of the face
for j in range(170):
    a = R.uniform(-.3, math.pi + .3) if j % 6 else R.uniform(-1.3, -.4); t0 = R.uniform(.05, .8); L = R.uniform(.35, .8) * (.75 if s_(a) < 0 else 1); dome = lambda t, k: np.array(g(c_(a) * s_(t) * .067 * k, .026 + s_(a) * s_(t) * .11 * k, .05 + c_(t) * .096 * k)); o = np.array((c_(a), s_(a) * .9, 0)); E = dome(1.6, 1.1)
    C = [dome(t0, .97)] + [dome(t0 + (1.6 - t0) * k, 1.03 + .05 * k) for k in (.33, .66)] + [E, E + o * .012 + (0, 0, -L * .5), E + o * .004 + (R.normal(0, .02), 0, -L)]; C = catmull(C, 2); w = R.uniform(.005, .01); o_ = len(hair.v); n = 3
    for i, c in enumerate(C):
        k = w * (1 - (i / (len(C) - 1)) ** 3 * .85); T_ = V(norm(np.array(C[min(i + 1, len(C) - 1)]) - C[max(i - 1, 0)])); x = V((-s_(a), c_(a), 0)); y = T_.cross(x).normalized()
        for z in range(n): h = z / n * TAU; hair.v.append(V(c) + x * c_(h) * k * 1.7 + y * s_(h) * k * .6); hair.c.append([.011, .009, .009]); hair.b.append('head' if i < 7 else 'hair')
    for i in range(len(C) - 1):
        for z in range(n): hair.f.append([o_ + i * n + z, o_ + i * n + (z + 1) % n, o_ + i * n + n + (z + 1) % n, o_ + i * n + n + z])

A, BO = build(NAME, [body, *LP, inn, rags, hd], [teeth, hair], eyes, B, OUT, .02, quick=quick); rig = Rig(A, B)
FT = {s: V((q * .12, .1, .12)) for s, q in S2}
def env(u, *k): return float(np.interp(u, [a for a, _ in k], [b for _, b in k]))
sm = lambda x: x * x * (3 - 2 * x)
def common(D, t, maw=0., w=1., wind=0.):
    for i in range(6): a = (i + .5) / 6 * TAU; D[f'rag{i}'] = rot(.05 * s_(t * TAU / 2 + i) * w + wind, .04 * s_(t * TAU / 4 + i * 2) * w - .1 * c_(a) * maw); D[f'rag{i}b'] = rot(.1 * s_(t * TAU / 2 + i - .8) * w + wind * 1.3, .07 * s_(t * TAU / 4 + i * 2 - .7) * w)
    D['hair'] = rot(.03 * s_(t * TAU / 4) + wind * .8, 0, .04 * s_(t * TAU / 2) * w)
    for s, q in S2: D['maw' + s] = rot(z=q * 1.35 * maw)
    D['lick'] = rot(-.5 * maw + .15 * maw * s_(t * TAU)) @ M.Scale(1 + .5 * maw, 4); D['lick2'] = rot(-.9 * maw + .4 * maw * s_(t * TAU - .8), 0, .3 * maw * s_(t * TAU / 2))
def back(D, o, t=0., w=.04):   # the four arms behind: o=0 folded in, 1 spread wide
    for k, (s, q) in enumerate(S2):
        D['up' + s] = rot(-.25 + .2 * o + w * s_(t * TAU / 2 + k), q * (.55 - .75 * o), q * (.5 - .6 * o)); D['up2' + s] = rot(-.2 - .75 * o, q * (.55 - 1.35 * o)); D['up4' + s] = rot(-.4 * o + w * 3 * s_(t * TAU / 2 + k * 2)); D['lo' + s] = rot(.05 - .1 * o + w * s_(t * TAU / 2 + 2 + k), q * (.7 - .55 * o), q * (.6 - .8 * o)); D['lo2' + s] = rot(-.1 - .95 * o, q * (.3 - .75 * o)); D['lo4' + s] = rot(-.35 * o + w * 3 * s_(t * TAU / 2 + 1 + k * 2))
def feet(D, L=(0, 0, 0), Rr=(0, 0, 0), p=(0, 0)):
    for (s, q), g, r in zip(S2, (L, Rr), p): rig.reach(D, 'leg' + s, 'shin' + s, None, FT[s] + V(g), 'foot' + s, rot(r))
def idle(u, t, D):   # so still that you doubt it: only the hair and the head move
    b = s_(u * TAU); common(D, t); back(D, 0, t); D['chest'] = rot(.05 + .01 * b); D['neck'] = rot(.1); D['head'] = rot(.12, .32 + .04 * b, .05 * b); [D.update({'arm' + s: rot(-.03, q * -.06), 'arm2' + s: rot(-.05), 'arm4' + s: rot(-.12 + .06 * s_(u * TAU + i))}) for i, (s, q) in enumerate(S2)]; feet(D)
def gait(stride, lift, lean, secs, o, reach):
    def f(u, t, D):
        w = s_(u * TAU); common(D, t / secs * 2, .12 * o * (1 + w), 1.5, .22 + .3 * o); back(D, o * (.75 + .12 * s_(u * TAU * 2)), t / secs * 2, .1); D['hips'] = (V((.015 * w, 0, -.05 - .02 * c_(u * TAU * 2))), rot(lean, 0, .06 * w)); D['chest'] = rot(lean * .8, .03 * w, -.1 * w); D['neck'] = rot(-lean * .6); D['head'] = rot(-lean * .7, .05 * w + .3 * (1 - o), 0); G = []; Z = []
        for k in (0, .5):
            v = (u + k) % 1
            if v < .56: G.append((0, -stride * (1 - 2 * v / .56), 0)); Z.append(.3 * max(0, v / .56 - .7))
            else: x = (v - .56) / .44; G.append((0, stride * (1 - 2 * sm(x)), lift * s_(x * math.pi))); Z.append(.4 * s_(x * math.pi) * (1 - x))
        feet(D, *G, Z)
        for k, (s, q) in enumerate(S2): h = s_(u * TAU + k * math.pi); D['arm' + s] = rot(-reach * 1.25 + .3 * h * (1 - .6 * o), q * .08 * o); D['arm2' + s] = rot(-.15 - reach * .35 + .1 * h); D['arm3' + s] = rot(reach * .5); D['arm4' + s] = rot(-.2 + .2 * h * o)
    return f
def attack(u, t, D):   # all six arms close round you and the chest opens
    a = sm(env(u, (0, 0), (.22, 1), (.34, 0), (1, 0))); g = sm(env(u, (.2, 0), (.36, 1), (.78, 1), (1, 0))); bite = sm(env(u, (.4, 0), (.47, 1), (.53, .4), (.59, 1), (.66, .4), (.72, 1), (1, 0))); common(D, t, max(a, g * (1 - .75 * bite)), 1.5, .2 * g); back(D, max(a, .9 * g * (1 - .5 * bite)), t, .08); D['hips'] = (V((0, -.2 * g, -.06 * g)), rot(.12 * g - .08 * a)); D['chest'] = rot(.2 * g - .22 * a); D['head'] = rot(.25 * g - .2 * a, .12 * bite * s_(t * 40) + .3 * g, 0)
    for k, (s, q) in enumerate(S2): D['arm' + s] = rot(-.6 * a - 1.35 * g, q * (-.7 * a + .15 * g)); D['arm2' + s] = rot(-.6 * a - .45 * g - .5 * bite, 0, -q * .4 * bite); D['arm4' + s] = rot(.3 * a - .6 * bite)
    feet(D, (0, -.28 * g, .08 * s_(math.pi * env(u, (.2, 0), (.36, 1), (1, 1))) + .05 * s_(math.pi * env(u, (.78, 0), (1, 1)))))
def scream(u, t, D):   # no voice: the arms unfold and the chest opens as wide as it goes
    g = sm(env(u, (0, 0), (.2, 1), (.8, 1), (1, 0))); j = g * s_(t * 47); common(D, t, g + .06 * j, 2, .1 * g); back(D, 1.1 * g, t, .04 + .06 * g); D['hips'] = (V((0, .03 * g, -.03 * g)), rot(-.06 * g)); D['chest'] = rot(-.2 * g + .012 * j); D['neck'] = rot(-.2 * g); D['head'] = rot(.3 * g + .03 * j, .32 + .12 * g + .08 * j, .03 * j)
    for k, (s, q) in enumerate(S2): D['arm' + s] = rot(-.35 * g, q * -.85 * g); D['arm2' + s] = rot(-.75 * g, q * -.2 * g); D['arm4' + s] = rot(.3 * g + .08 * j)
    feet(D)
rig.clip('idle', 4, idle); rig.clip('walk', 1.3, gait(.24, .1, .06, 1.3, 0, .1)); rig.clip('run', .7, gait(.42, .2, .26, .7, 1, 1.)); rig.clip('attack', 2, attack, loop=False); rig.clip('scream', 2.4, scream, loop=False); log('clips')
if 'look' in sys.argv: look(A, OUT, NAME, [('front', 14, 1.5, 5, 1.28, 'idle', .5), ('scream', -22, 1.3, 5.4, 1.45, 'scream', 1.2), ('run', 60, 1.4, 5.6, 1.3, 'run', .2), ('attack', 40, 1.5, 5, 1.35, 'attack', .5), ('close', -12, 2.25, 1.9, 2.05, 'idle', 1), ('back', 150, 1.8, 5, 1.3, 'walk', .4)], samples=12 if quick else 24, size=(560, 640) if quick else (700, 900))
if not quick: export(A, BO, NAME, OUT, 18000)
