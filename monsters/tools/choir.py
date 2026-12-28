"""The Choir: people melted into one huge body. Every mouth still screams. Run: python3 choir.py OUT [quick] [look]"""
from kit import *
OUT = os.path.abspath(sys.argv[1]); quick = 'quick' in sys.argv; R = np.random.default_rng(23); NAME = 'choir'; S2 = (('L', 1), ('R', -1)); TAU = math.tau; s_, c_ = math.sin, math.cos
AL, AR = [(.5, .06, 1.72), (.84, .1, 1.14), (.86, -.2, .5)], [(-.5, .04, 1.7), (-.76, .1, 1.2), (-.74, -.22, .74)]
B = {'root': ((0, .1, 0), (0, .1, .3), None), 'hips': ((0, .08, .82), (0, .1, 1.2), 'root'), 'chest': ((0, .1, 1.2), (0, .08, 1.85), 'hips'), 'belly': ((0, -.1, .92), (0, -.42, .8), 'hips'), 'head': ((0, -.22, 1.75), (0, -.5, 1.8), 'chest'), 'jaw': ((0, -.36, 1.72), (0, -.56, 1.6), 'head'), 'tongue': ((0, -.57, 1.6), (0, -.6, 1.42), 'jaw'),
     'headB': ((.38, -.12, 1.9), (.42, -.3, 2.0), 'chest'), 'jawB': ((.4, -.24, 1.88), (.4, -.4, 1.78), 'headB'), 'headC': ((-.3, -.24, 1.4), (-.35, -.4, 1.42), 'chest'), 'jawC': ((-.32, -.34, 1.38), (-.33, -.46, 1.28), 'headC'), 'headD': ((-.26, .2, 1.98), (-.3, .1, 2.15), 'chest'), 'jawD': ((-.28, .1, 2.04), (-.3, -.04, 1.98), 'headD'),
     'heart': ((.2, -.32, 1.42), (.2, -.42, 1.42), 'chest'), 'gut1': ((0, -.45, .86), (0, -.5, .55), 'belly'), 'gut2': ((0, -.5, .55), (0, -.48, .25), 'gut1'),
     'armL': (AL[0], AL[1], 'chest'), 'foreL': (AL[1], AL[2], 'armL'), 'handL': (AL[2], (.86, -.26, .2), 'foreL'), 'armR': (AR[0], AR[1], 'chest'), 'foreR': (AR[1], AR[2], 'armR'), 'handR': (AR[2], (-.74, -.27, .62), 'foreR'), 'fingR': ((-.74, -.27, .62), (-.74, -.34, .45), 'handR')}
SM = [('s1', (.12, .42, 1.8), (.24, .66, 1.98), (.18, .72, 2.26)), ('s2', (-.4, .3, 1.55), (-.62, .5, 1.62), (-.74, .52, 1.88)), ('s3', (.44, -.16, 1.24), (.6, -.38, 1.3), (.56, -.6, 1.18))]   # arms of the people inside
for n, a, b, c in SM: B |= {n: (a, b, 'chest'), n + 'b': (b, c, n), n + 'c': (c, tuple(np.array(c) + norm(np.array(c) - b) * .08), n + 'b')}
for s, q in S2: B |= {'leg' + s: ((q * .24, .1, .84), (q * .33, -.04, .46), 'hips'), 'shin' + s: ((q * .33, -.04, .46), (q * .33, .1, .12), 'leg' + s), 'foot' + s: ((q * .33, .1, .12), (q * .35, -.18, .03), 'shin' + s)}
wounds = [((.2, -.36, 1.42), .15), ((-.42, .2, 1.3), .17), ((.35, .38, 1.5), .2), ((.0, -.42, .95), .3), ((-.3, -.2, .75), .13), ((.6, .06, 1.6), .14)]
flay = lambda p: fbm(p, 3.1, 31) - .2 + sum(.75 * np.exp(-(((p - np.array(c)) / r) ** 2).sum(1)) for c, r in wounds)
body = Part('body', .0085, 9500, flay); teeth = Hard('teeth'); eyes = Hard('eyes'); K = 'dead'; P = body
P.ell((0, .0, 1.0), (.45, .42, .4), K, 'hips', .1, ax=(1, 0, 0)); P.ell((0, .1, 1.48), (.5, .36, .4), K, 'chest', .12, ax=(1, 0, .2)); P.ell((.06, .24, 1.8), (.42, .27, .27), K, 'chest', .12, ax=(1, 0, 0)); P.ell((0, -.22, .8), (.34, .24, .2), K, 'belly', .1, ax=(1, 0, 0)); P.ell((0, .12, .82), (.36, .28, .2), K, 'hips', .1)
for j in range(16): a, z = R.uniform(0, TAU), R.uniform(.85, 1.85); r = R.uniform(.035, .1); P.ell((c_(a) * .43, .06 + s_(a) * .37, z), (r, r, r * R.uniform(.7, 1.3)), K, 'hips' if z < 1.2 else 'chest', .05)   # lumps and tumours
for q, z0, y0 in ((1, 1.5, -.18), (-1, 1.65, -.16)):   # somebody else's ribs, pressed against the inside of the skin
    for j in range(6): z = z0 - .062 * j; P.seg([((q * .1, -.27 + .0 * j, z + .02), .012), ((q * .28, -.245, z), .016), ((q * .44, -.08, z - .035), .014), ((q * .47, .08, z - .02), .009)], ('bone', K)[j % 2], 'chest', .02, n=4)
for t in np.linspace(0, 1, 15): z = 1.0 + 1.0 * t; y = .06 + float(np.interp(t, [0, .3, .6, .85, 1], [.4, .41, .42, .4, .3])); P.ell((.05 * s_(t * 5), y, z), (.036, .042, .026), 'bone', 'hips' if z < 1.2 else 'chest', .025); teeth.spike((.05 * s_(t * 5), y + .02, z), (R.normal(0, .02), .1 + .1 * s_(t * 3.1), .03), .02, 'hips' if z < 1.2 else 'chest', (0, 0, -.03), 7, 4, (.5, .4, .25), (.3, .06, .03))
# the mouth in the belly
P.ell((0, -.42, .93), (.265, .3, .105), 'raw', 'hips', .04, True); n = 13
for j in range(n):
    t = j / (n - 1) * 2 - 1; x = t * .255; w = math.sqrt(1 - .92 * t * t); y = -.4 + .2 * t * t; L = R.uniform(.07, .125) * (.55 + .45 * w)
    P.ell((x, y + .01, .93 + .105 * w), (.028, .035, .022), 'raw', 'hips', .02); teeth.spike((x, y - .005, .93 + .1 * w), (-x * .1, -.015 + R.normal(0, .01), -L), .0165, 'hips', (0, .025, 0), 7, 4, (.55, .46, .3), (.3, .05, .03))
    if j < n - 1: x += .02; P.ell((x, y - .0, .93 - .105 * w), (.028, .035, .022), 'raw', 'belly', .02); teeth.spike((x, y - .01, .93 - .1 * w), (-x * .1, -.015 + R.normal(0, .01), L * .95), .0165, 'belly', (0, .025, 0), 7, 4, (.55, .46, .3), (.3, .05, .03))
# stitches: somebody tried to close it
for p, d, m in (((-.12, -.335, 1.22), (1, -.1, .55), 7), ((.28, -.28, 1.08), (.3, .3, 1), 5)):
    d = norm(np.array(d)); p = np.array(p); P.seg([(p - (0, .03, 0), .006), (p + d * .13 - (0, .035, 0), .007), (p + d * .27 - (0, .0, 0), .006)], 'raw', 'chest', .01, True, n=4)
    o = norm(np.cross(d, (0, -1, 0)))
    for j in range(m): c = p + d * .27 * (j + .5) / m + np.array((0, -.035 + .03 * abs(j / m - .5), 0)); P.seg([(c - o * .036 + (0, .03, 0), .0042), (c - (0, .012, 0), .0046), (c + o * .036 + (0, .03, 0), .0042)], 'pit', 'chest', .004, n=3)
# the great arm: it ends in a hammer of other people's bones
a, b, c = [np.array(p) for p in AL]; P.ell(a, (.17, .18, .19), K, 'armL', .1); P.seg([(a, .165), ((a + b) / 2 + (.05, 0, 0), .15), (b, .12)], K, 'armL', .08, n=3); P.ell((.79, -.04, 1.4), (.07, .06, .2), 'meat', 'armL', .03, rot=(0, -.5, 0)); P.ell(b + (.05, .07, 0), (.07, .07, .08), 'bone', 'armL', .03); P.seg([(b, .12), ((b + c) / 2 + (.02, .03, 0), .145), (c, .13)], K, 'foreL', .07, n=3)
for j in range(4): P.seg([(b + (.02 * j - .06, -.09, 0), .03), ((b + c) / 2 + (.05 * j - .08, -.12, 0), .035), (c + (.05 * j - .08, -.1, .1), .015)], 'meat', 'foreL', .02, n=3)
P.ell(c - (0, .04, .12), (.17, .17, .17), 'raw', 'handL', .06)
for j in range(15):
    d = norm(R.normal(0, 1, 3) * (1, 1, .8) - (0, .25, .25)); o = c - (0, .04, .12) + d * .13; e = norm(np.cross(d, R.normal(0, 1, 3))); L = R.uniform(.07, .13); P.seg([(o - e * L, .029), (o - e * L * .6, .016), (o + d * .02, .015), (o + e * L * .6, .016), (o + e * L, .027)], 'bone', 'handL', .008, n=2); d[2] = min(d[2], .5); teeth.spike(o, d * R.uniform(.1, .2), .024, 'handL', R.normal(0, .015, 3), 7, 3, (.5, .4, .25), (.35, .1, .06))
# the other arm: too long, torn, with a real hand
a, b, c = [np.array(p) for p in AR]; P.ell(a, (.13, .14, .14), K, 'armR', .08); P.seg([(a, .11), ((a + b) / 2, .088), (b, .06)], K, 'armR', .06, n=3); P.ell((a + b) / 2 + (0, -.05, 0), (.05, .05, .15), 'meat', 'armR', .03, rot=(0, .45, 0)); P.ell(b + (-.01, .03, 0), (.055, .06, .06), 'bone', 'foreR', .02)
for o in (-.024, .024): P.seg([(b + (o, 0, 0), .032), ((b + c) / 2 + (o * 1.5, .01, 0), .02), (c + (o * .8, 0, 0), .027)], 'bone', 'foreR', .02, n=4)
for j in range(5): o = R.normal(0, .025, 3); P.seg([(b * .96 + c * .04, .035), (b * .65 + c * .35 + o, .036), (c * .9 + b * .1 + o * .5, .012)], ('meat', 'raw')[j % 2], 'foreR', .014, n=3)
hand(P, teeth, c, (0, -.3, -1), (-.3, -1, .3), ('handR', 'fingR'), 2.1, K, .06, bare=(0, 2))
# arms of the people inside, still trying to get out
for n, a, b, c in SM: a, b, c = [np.array(p) for p in (a, b, c)]; P.seg([(a, .055), ((a + b) / 2, .038), (b, .028)], K, n, .05, n=3); P.seg([(b, .028), ((b + c) / 2, .026), (c, .017)], K, n + 'b', .02, n=3); hand(P, teeth, c, c - b, (0, -1, .2), (n + 'c', n + 'c'), 1.0, K, 0, bare=(1,))
for s, q in S2:
    P.seg([((q * .24, .1, .82), .2), ((q * .31, .02, .62), .155), ((q * .33, -.04, .46), .115)], K, 'leg' + s, .09, n=3); P.ell((q * .33, -.13, .46), (.055, .04, .06), 'bone', 'leg' + s, .025); P.seg([((q * .33, -.02, .45), .112), ((q * .33, .05, .28), .105), ((q * .33, .08, .11), .088)], K, 'shin' + s, .06, n=3); P.ell((q * .4, .06, .29), (.05, .06, .11), 'meat', 'shin' + s, .02); P.ell((q * .335, -.03, .06), (.105, .16, .062), K, 'foot' + s, .05, ax=(0, 1, 0))
    for j in range(4): dx = (j - 1.5) * .052; P.seg([((q * .335 + dx, -.13, .045), .032), ((q * .335 + dx * 1.25, -.21 + .02 * abs(j - 1.5), .03), .025)], K, 'foot' + s, .015); teeth.spike((q * .335 + dx * 1.25, -.225 + .02 * abs(j - 1.5), .035), (dx * .3, -.055, -.012), .016, 'foot' + s, (0, 0, -.012), 6, 3, (.1, .08, .055), (.28, .15, .08))
P.ell((.2, -.39, 1.42), (.09, .13, .1), 'raw', 'chest', .02, True); P.ell((-.44, .2, 1.3), (.1, .12, .14), 'raw', 'chest', .03, True)   # holes you can see in through
P.seg([((0, -.1, 1.78), .13), ((0, -.24, 1.79), .1), ((0, -.33, 1.79), .075)], K, 'chest', .06); [P.seg([((x, -.2, 1.68), .024), ((x * .75, -.33, 1.71), .018), ((x * .6, -.38, 1.74), .02)], 'meat', 'head', .015, n=3) for x in (-.1, -.05, .05, .1)]
inn = Part('organs', .0055, 5500, uv=1.05); inn.smooth = .04; I = inn
I.ell((.2, -.33, 1.41), (.062, .055, .075), 'heart', 'heart', .01, rot=(0, .4, 0)); I.ell((.175, -.33, 1.465), (.045, .045, .04), 'heart', 'heart', .014)
for a, b, c in (((.17, -.34, 1.48), (.16, -.36, 1.53), (.12, -.27, 1.57)), ((.21, -.34, 1.47), (.24, -.37, 1.52), (.3, -.26, 1.53)), ((.15, -.33, 1.46), (.1, -.36, 1.46), (.08, -.26, 1.42))): I.seg([(a, .015), (b, .014), (c, .012)], 'vein', 'heart', .008, n=4)
I.ell((-.42, .17, 1.35), (.075, .09, .09), 'lung', 'chest', .01); I.ell((-.43, .22, 1.24), (.07, .08, .05), 'liver', 'chest', .01); I.seg([((-.47, .1, 1.22), .025), ((-.53, .16, 1.14), .026), ((-.5, .24, 1.05), .024), ((-.52, .19, .97), .024), ((-.48, .12, 1.06), .023), ((-.46, .1, 1.2), .022)], 'gut', 'chest', .006, n=6)
I.seg([((.16 * (-1) ** i * (.5 + .5 * R.random()), -.3 - .05 * s_(i * 2), .845 + .012 * i), .032) for i in range(8)], 'gut', 'belly', .006, n=5)
gb = lambda z: 'belly' if z > .82 else 'gut1' if z > .55 else 'gut2'
for x, low, r, sd in ((-.13, .3, .031, 0), (.02, .16, .034, 1), (.14, .42, .029, 2), (.07, .6, .031, 3), (-.05, .5, .028, 5)):
    Q_ = []
    for i in range(12): t = i / 11; h = s_(math.pi * t) ** .7; Q_.append((x + (t - .5) * .13 + .02 * s_(i * 2.2 + sd), -.34 - .19 * min(1, 2.4 * s_(math.pi * t)) - .02 * c_(i * 1.7 + sd), .885 - (.885 - low) * h, r * (1 + .16 * s_(i * 2.6 + sd))))
    C = catmull(Q_, 5); [I.seg([(p[:3], p[3]), (w[:3], w[3])], 'gut', gb(p[2]), .006) for p, w in zip(C, C[1:])]
I.ell((.0, -.52, .8), (.075, .045, .05), 'liver', 'belly', .01)
hs = []
for i, (nm, hb, jb, X, kw) in enumerate((('head', 'head', 'jaw', M.Translation((0, -.45, 1.81)) @ M.Rotation(.1, 4, 'X') @ M.Scale(1.75, 4), dict(gape=.55, seed=2, half=2, mat=K, tongue='tongue', teeth=1.15, iris=(1., .45, .06))),
      ('headB', 'headB', 'jawB', M.Translation((.42, -.24, 1.97)) @ M.Rotation(.55, 4, 'Z') @ M.Rotation(.5, 4, 'Y') @ M.Rotation(-.25, 4, 'X') @ M.Scale(1.45, 4), dict(gape=.75, seed=6, half=1, mat=K, teeth=.75, iris=(.9, .8, .6))),
      ('headC', 'headC', 'jawC', M.Translation((-.33, -.32, 1.45)) @ M.Rotation(-.5, 4, 'Z') @ M.Rotation(-.45, 4, 'Y') @ M.Rotation(-.15, 4, 'X') @ M.Scale(1.35, 4), dict(gape=.8, seed=9, half=2, mat=K, teeth=.7, tongue=False, eyes=False)),
      ('headD', 'headD', 'jawD', M.Translation((-.3, .08, 2.08)) @ M.Rotation(-.35, 4, 'Z') @ M.Rotation(-.3, 4, 'Y') @ M.Rotation(-.35, 4, 'X') @ M.Scale(1.4, 4), dict(gape=.7, seed=12, half=0, tongue=False, teeth=.8, iris=(1., .1, .02))))):
    h = Part(nm, .0042, 4200 if i == 0 else 2600, lambda p, i=i: fbm(p, 12, 40 + i) - .1, 1.45 if i == 0 else 1.2, .55); head(h, teeth, eyes, X, hb=hb, jb=jb, long=1.15, **kw); hs.append(h)
    if i: # skin stretched from the big body up round the stolen head
        for j in range(8): a = j / 8 * TAU; p = X @ V((c_(a) * .075, .045 + s_(a) * .03, -.03 + .1 * s_(a))); o = X @ V((c_(a) * .1, .12, -.05 + .12 * s_(a))); h.seg([(p, .012), (o, .026)], (K, 'meat')[j % 3 == 0], hb, .03)
A, BO = build(NAME, [body, inn] + hs, [teeth], eyes, B, OUT, -.02, quick=quick); rig = Rig(A, B)
FT = {s: V((q * .33, .1, .12)) for s, q in S2}
def common(D, t, open_=0., wild=1., sing=.3):
    h = max(0, s_(t * TAU)) ** 6 + .5 * max(0, s_(t * TAU - .9)) ** 6; D['heart'] = M.Scale(1 + .2 * h, 4); D['belly'] = rot(open_); D['gut1'] = rot(.07 * s_(t * TAU / 2) * wild - open_ * .7, .09 * s_(t * TAU / 4) * wild); D['gut2'] = rot(.1 * s_(t * TAU / 2 - .8) * wild, .13 * s_(t * TAU / 4 - .7) * wild); D['tongue'] = rot(.12 * s_(t * TAU / 2))
    for i, k in enumerate('BCD'): D['jaw' + k] = rot(sing * (.5 + .5 * s_(t * TAU * (1 if i % 2 else 2) / 2 + i * 2)) - .3 * (1 - sing)); D['head' + k] = rot(.08 * s_(t * TAU / 2 + i * 2), .1 * s_(t * TAU / 4 * (1 + i % 2) + i), .08 * s_(t * TAU / 2 + i))
    for i in range(3): D[f's{i + 1}'] = rot(.18 * s_(t * TAU / 2 + i * 2) * wild, .15 * s_(t * TAU / 4 + i) * wild); D[f's{i + 1}b'] = rot(.3 * s_(t * TAU / 2 + i * 3 + 1) * wild, 0, .25 * s_(t * TAU / 4 + i * 2)); D[f's{i + 1}c'] = rot(.35 * s_(t * TAU + i * 2), .3 * s_(t * TAU / 2 + i))
def feet(D, L=(0, 0, 0), Rr=(0, 0, 0), p=(0, 0)):
    for (s, q), g, r in zip(S2, (L, Rr), p): rig.reach(D, 'leg' + s, 'shin' + s, None, FT[s] + V(g), 'foot' + s, rot(r))
def idle(u, t, D):
    b = s_(u * TAU * 2); common(D, t, .06 + .08 * b, .8, .45); D['hips'] = (V((.03 * s_(u * TAU), 0, -.015 + .012 * b)), rot(0, .02 * s_(u * TAU))); D['chest'] = (V((0, 0, .01 * b)), rot(.035 * b, .03 * s_(u * TAU)) @ M.Scale(1 + .012 * b, 4)); D['head'] = rot(.06 * b, .15 * s_(u * TAU + 1), .25 * s_(u * TAU)); D['jaw'] = rot(.06 + .12 * b)
    D['armL'] = rot(.04 * b, -.03 * b); D['armR'] = rot(.1 * s_(u * TAU), -.04); D['foreR'] = rot(-.12 + .06 * b); D['fingR'] = rot(-.15 + .25 * s_(u * TAU * 3)); feet(D)
def gait(stride, lift, lean, secs, k):
    def f(u, t, D):
        common(D, t * (1 / secs) * 2, .1 + .1 * s_(u * TAU * 2), 1.5, .6); D['hips'] = (V((.07 * s_(u * TAU), 0, -.05 - .03 * c_(u * TAU * 2))), rot(lean, .07 * s_(u * TAU), .13 * s_(u * TAU))); D['chest'] = rot(lean * .5 + .03 * s_(u * TAU * 2), -.05 * s_(u * TAU), -.22 * s_(u * TAU)); D['head'] = rot(-lean, 0, .12 * s_(u * TAU)); D['jaw'] = rot(.12 + .12 * s_(u * TAU * 2)); G = []; Z = []
        for o in (0, .5):
            v = (u + o) % 1
            if v < .6: G.append((0, -stride * (1 - 2 * v / .6), 0)); Z.append(0)
            else: x = (v - .6) / .4; G.append((0, stride * (1 - 2 * sm(x)), lift * s_(x * math.pi))); Z.append(.4 * s_(x * math.pi) * (1 - x))
        feet(D, *G, Z); w = s_(u * TAU); D['armL'] = rot(-.1 + .3 * w * k, -.05); D['foreL'] = rot(-.18 + .12 * w); D['armR'] = rot(-.15 - .42 * w * k, .05); D['foreR'] = rot(-.35 - .15 * w); D['fingR'] = rot(-.2)
    return f
def env(u, *k): return float(np.interp(u, [a for a, _ in k], [b for _, b in k]))
sm = lambda x: x * x * (3 - 2 * x)
def attack(u, t, D):   # lifts the bone hammer over its head and brings it down
    a = sm(env(u, (0, 0), (.4, 1), (.48, 0), (1, 0))); g = sm(env(u, (.4, 0), (.5, 1), (.68, 1), (1, 0))); common(D, t, .4 * a + .15 * g, 1.6, .8); D['hips'] = (V((0, .1 * a - .2 * g, -.05 * a - .14 * g)), rot(-.12 * a + .22 * g, 0, -.2 * a + .15 * g)); D['chest'] = rot(-.25 * a + .42 * g, .1 * a, -.3 * a + .3 * g); D['head'] = rot(.1 * a - .45 * g); D['jaw'] = rot(.2 * a + .4 * g)
    D['armL'] = rot(-2.3 * a - .75 * g, .25 * a); D['foreL'] = rot(-.75 * a + .05 * g); D['handL'] = rot(-.2 * a); D['armR'] = rot(-.5 * a + .4 * g, .3 * a); D['foreR'] = rot(-.7 * a - .3 * g); D['fingR'] = rot(.3 * a - .5 * g); feet(D, (0, -.24 * g, .1 * s_(math.pi * env(u, (.36, 0), (.5, 1), (1, 1))) + .06 * s_(math.pi * env(u, (.72, 0), (1, 1)))))
def scream(u, t, D):   # every mouth at once, the belly last and widest
    a = sm(env(u, (0, 0), (.16, 1), (.26, 0), (1, 0))); g = sm(env(u, (.16, 0), (.28, 1), (.82, 1), (1, 0))); j = g * s_(t * 47); common(D, t, .5 * g + .04 * j - .05 * a, 2.2, .3 + .7 * g); D['hips'] = (V((0, .04 * g, -.08 * a - .03 * g)), rot(.12 * a - .08 * g)); D['chest'] = rot(.2 * a - .26 * g + .01 * j); D['head'] = rot(.25 * a - .1 * g + .03 * j, .05 * j, .15 * s_(t * 5) * g); D['jaw'] = rot(-.15 * a + .55 * g + .04 * j)
    for i, k in enumerate('BCD'): D['jaw' + k] = rot(.35 * g + .06 * g * s_(t * 41 + i * 2) - .2 * a); D['head' + k] = rot(-.1 * g + .04 * j, .1 * g * s_(t * 9 + i * 2))
    D['armL'] = rot(-.2 * g, -.3 * g); D['foreL'] = rot(-.35 * g); D['armR'] = rot(-.3 * g, .55 * g); D['foreR'] = rot(-.7 * g); D['fingR'] = rot(.4 * g + .06 * j); feet(D)
rig.clip('idle', 4, idle); rig.clip('walk', 1.8, gait(.19, .1, .08, 1.8, .7)); rig.clip('run', 1., gait(.29, .16, .24, 1., 1.3)); rig.clip('attack', 2.2, attack, loop=False); rig.clip('scream', 2.6, scream, loop=False); log('clips')
if 'look' in sys.argv: look(A, OUT, NAME, [('front', 14, 1.4, 4.6, 1.12, 'idle', .5), ('back', 150, 1.7, 4.8, 1.12, 'walk', .4), ('close', -8, 1.75, 2.2, 1.55, 'idle', 1), ('attack', 48, 1.3, 5.6, 1.35, 'attack', .85), ('scream', -25, 1., 4.8, 1.15, 'scream', 1.2)][:3 if quick else 9], samples=16 if quick else 48)
if not quick: export(A, BO, NAME, OUT, 19000)
