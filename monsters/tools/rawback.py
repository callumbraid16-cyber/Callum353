"""Rawback: a silverback with its hide torn off, 1.9 m tall on its knuckles. Run: python3 rawback.py OUT [quick] [look]"""
from kit import *
OUT = os.path.abspath(sys.argv[1]); quick = 'quick' in sys.argv; R = np.random.default_rng(31); NAME = 'rawback'; S2 = (('L', 1), ('R', -1)); TAU = math.tau; s_, c_ = math.sin, math.cos
MAT['hide'] = ((.034, .028, .027), 0, 0, 0, 1, .62, .08); MAT['mask'] = ((.05, .04, .038), 0, 0, 0, 1, .45, .12)
SH, EL, WR = (.44, -.24, 1.38), (.66, -.2, .82), (.6, -.4, .24); HP, KN, AN = (.2, .56, .84), (.36, .3, .5), (.33, .62, .13)
B = {'root': ((0, .1, 0), (0, .1, .3), None), 'hips': ((0, .58, .92), (0, .2, 1.12), 'root'), 'chest': ((0, .2, 1.12), (0, -.32, 1.4), 'hips'), 'neck': ((0, -.36, 1.46), (0, -.55, 1.56), 'chest'), 'head': ((0, -.55, 1.56), (0, -.85, 1.56), 'neck'), 'jaw': ((0, -.58, 1.5), (0, -.85, 1.32), 'head'), 'tongue': ((0, -.86, 1.34), (0, -.92, 1.18), 'jaw')}
for s, q in S2:
    m = lambda p: (p[0] * q, p[1], p[2]); B |= {'arm' + s: (m(SH), m(EL), 'chest'), 'fore' + s: (m(EL), m(WR), 'arm' + s), 'hand' + s: (m(WR), m((.6, -.5, .06)), 'fore' + s), 'fing' + s: (m((.6, -.5, .08)), m((.6, -.42, .03)), 'hand' + s), 'leg' + s: (m(HP), m(KN), 'hips'), 'shin' + s: (m(KN), m(AN), 'leg' + s), 'foot' + s: (m(AN), m((.38, .3, .03)), 'shin' + s)}
def flay(p):   # the hide is gone from the back, one arm and half of the chest
    g = lambda c, r: np.exp(-(((p - np.array(c)) / np.array(r)) ** 2).sum(1)); return fbm(p, 2.6, 13) - .16 + .85 * g((0, .1, 1.5), (.42, .55, .3)) + .75 * g((-.6, -.22, .9), (.22, .25, .55)) + .5 * g((.2, -.5, 1.15), (.22, .2, .25)) + .45 * g((.34, .4, .62), (.2, .2, .2)) - .3 * g((.64, -.3, .5), (.2, .25, .4))
body = Part('body', .0085, 11500, flay); K = 'hide'; P = body; teeth = Hard('teeth'); eyes = Hard('eyes'); fur = Hard('fur'); fur.bone = 0.
# barrel, hump, belly
P.ell((0, -.12, 1.24), (.4, .36, .33), K, 'chest', .1, rot=(.35, 0, 0), ax=(1, 0, .2)); P.ell((0, .2, 1.1), (.33, .32, .27), K, 'chest', .12, ax=(1, .2, 0)); P.ell((0, .48, .93), (.29, .24, .24), K, 'hips', .12, ax=(1, 0, 0)); P.ell((0, .16, .92), (.29, .3, .17), K, 'hips', .1)
for s, q in S2:
    P.ell((q * .2, -.4, 1.2), (.19, .1, .16), K, 'chest', .05, rot=(-.3, 0, q * .3), ax=(q, 0, .3)); P.ell((q * .2, .02, 1.42), (.18, .27, .1), K, 'chest', .08, rot=(.35, q * .35, 0), ax=(q, .5, 0))   # chest plates, shoulder blades
    P.seg([((q * .08, -.42, 1.56), .1), ((q * .24, -.26, 1.54), .1), ((q * .4, -.2, 1.44), .12)], K, 'chest', .08, n=3)                                              # the big neck muscles
    # arms like tree trunks; the right one is stripped down to rope and bone
    a, b, c = [np.array((p[0] * q, p[1], p[2])) for p in (SH, EL, WR)]; T_ = q > 0; P.ell(a + (q * .03, 0, .01), (.17, .18, .2), K, 'arm' + s, .08, rot=(0, -q * .3, 0)); P.seg([(a, .15), ((a + b) / 2 + (q * .02, 0, 0), .135), (b, .09)], K, 'arm' + s, .06, n=3); P.ell((a + b) / 2 + (q * .02, -.08, 0), (.07, .07, .17), 'meat', 'arm' + s, .03, rot=(0, -q * .35, 0)); P.ell((a + b) / 2 + (q * .03, .09, -.02), (.07, .06, .18), K if T_ else 'meat', 'arm' + s, .03, rot=(0, -q * .35, 0)); P.ell(b + (q * .02, .07, 0), (.055, .06, .065), 'bone', 'fore' + s, .025)
    if T_: P.seg([(b, .098), (b * .65 + c * .35 + (q * .02, .01, 0), .115), (b * .2 + c * .8, .075), (c, .068)], K, 'fore' + s, .05, n=3)
    else:
        for o in (-.034, .034): P.seg([(b + (o, 0, 0), .042), ((b + c) / 2 + (o * 1.6, .01, 0), .026), (c + (o, 0, 0), .036)], 'bone', 'fore' + s, .02, n=4)
        for j in range(8): o = R.normal(0, .036, 3) + (0, -.03, 0); P.seg([(b * .97 + c * .03 + o * .5, .04), (b * .62 + c * .38 + o * 1.1, .043), (c * .8 + b * .2 + o * .6, .014), (c + o * .5, .012)], ('meat', 'raw', 'meat')[j % 3], 'fore' + s, .012, n=4)
    # knuckles on the ground
    P.ell(c + (0, -.05, -.07), (.085, .075, .095), K if T_ else 'raw', 'hand' + s, .04, rot=(-.4, 0, 0))
    for j in range(4):
        dx = (j - 1.5) * .05; k = 'bone' if not T_ and j % 2 else K; x = c[0] + dx * 1.15; P.seg([((c[0] + dx, -.44, .19), .034), ((x, -.52, .085), .036)], k, 'hand' + s, .02); P.seg([((x, -.52, .08), .035), ((x, -.5, .036), .032), ((x, -.42, .034), .029)], k, 'fing' + s, .012, n=2); teeth.spike((x, -.425, .036), (0, .1, -.006), .018, 'fing' + s, (0, 0, .02), 7, 4, (.12, .09, .06), (.3, .16, .08))
    P.seg([((c[0] - q * .07, -.42, .2), .03), ((c[0] - q * .13, -.46, .11), .026), ((c[0] - q * .12, -.42, .05), .022)], K, 'hand' + s, .02, n=2)
    # legs, short and thick
    a, b, c = [np.array((p[0] * q, p[1], p[2])) for p in (HP, KN, AN)]; P.seg([(a, .19), ((a + b) / 2, .16), (b, .1)], K, 'leg' + s, .08, n=3); P.ell(b + (q * .01, -.07, .01), (.055, .045, .06), 'bone', 'leg' + s, .03); P.seg([(b, .1), (b * .6 + c * .4 + (0, .03, 0), .09), (c, .06)], K, 'shin' + s, .05, n=3); P.ell((q * .355, .43, .06), (.085, .2, .055), K, 'foot' + s, .045, ax=(0, 1, 0))
    for j in range(4): dx = (j - 1.5) * .042; P.seg([((q * .36 + dx, .32, .05), .03), ((q * .37 + dx * 1.35, .22 + .015 * abs(j - 1.5), .028), .024)], K, 'foot' + s, .014); teeth.spike((q * .37 + dx * 1.35, .21 + .015 * abs(j - 1.5), .034), (dx * .2, -.06, -.012), .015, 'foot' + s, (0, 0, -.012), 6, 3, (.1, .08, .055), (.28, .15, .08))
    P.seg([((q * .27, .4, .05), .03), ((q * .2, .32, .035), .026)], K, 'foot' + s, .02)
    # ribs that show in its side
    for j in range(6): y = -.2 + .085 * j; P.seg([((q * .1, y + .1, 1.47 - .045 * j), .016), ((q * .34, y + .05, 1.36 - .045 * j), .021), ((q * .4 - q * .012 * j, y, 1.18 - .03 * j), .019), ((q * .33, y - .05, 1.0 - .01 * j), .012)], 'bone', 'chest', .016, n=4)
# backbone, and the ribs that have burst out along it like a mane
bk = lambda t: (0, .66 - 1.12 * t, float(np.interp(t, [0, .2, .45, .7, .88, 1], [1.08, 1.2, 1.37, 1.53, 1.62, 1.64])))
for t in np.linspace(0, 1, 19): x, y, z = bk(t); bn = 'hips' if y > .25 else 'chest'; P.ell((x, y, z), (.042, .027, .044), 'bone', bn, .02, rot=(-.5, 0, 0)); teeth.spike((0, y, z + .02), (R.normal(0, .015), .05, .09 + .08 * s_(t * 3)), .022, bn, (0, .05, 0), 7, 4, (.5, .4, .25), (.3, .06, .03))
for s, q in S2:
    for j in range(7): t = .36 + .085 * j; x, y, z = bk(t); L = .2 + .2 * s_((j + .6) / 7.2 * math.pi) + R.uniform(-.04, .04); p = np.array((q * (.1 + .02 * (j % 2)), y + .02, z - .02)); d = norm(np.array((q * .75, .5, .75 + .06 * j))); e = p + d * L * .6 + (0, 0, .03); P.seg([(p - d * .05, .03), (p + d * L * .3, .023), (e, .019)], 'bone', 'chest', .018, n=3); teeth.spike(e - d * .015, d * L * .5 + (0, .03, .03), .0205, 'chest', (-q * .05, .02, .05), 8, 5, (.55, .45, .28), (.38, .2, .1)); P.seg([(p + d * .04, .022), (p + d * L * .35 + (0, 0, -.03), .008), (p + d * L * .5 + (0, 0, -.1 - .05 * R.random()), .003)], ('raw', 'meat')[j % 2], 'chest', .012, n=3)
# a bite taken out of its side, with what is behind it
P.ell((-.36, .1, 1.0), (.13, .2, .17), 'raw', 'chest', .03, True)
inn = Part('organs', .0062, 2600, uv=1.); inn.smooth = .04
inn.seg([((-.27 - .035 * s_(i * 1.9), -.03 + .03 * i, .93 + .055 * (i % 3)), .034 + .004 * s_(i * 2.6)) for i in range(9)], 'gut', 'chest', .006, n=4); inn.ell((-.25, .1, 1.1), (.06, .13, .05), 'liver', 'chest', .01); inn.ell((-.27, -.02, 1.07), (.06, .08, .06), 'lung', 'chest', .01)
# neck and skull: an ape's, with a crest, a shelf of a brow and a muzzle that does not close
P.seg([((0, -.32, 1.46), .19), ((0, -.48, 1.55), .16), ((0, -.58, 1.58), .12)], K, 'neck', .08, n=2)
for q in (-1, 1):
    for j in range(4): P.seg([((q * (.1 + .035 * j), -.4 + .03 * j, 1.3), .035), ((q * (.1 + .02 * j), -.52 + .03 * j, 1.42), .02), ((q * (.09 + .008 * j), -.6 + .02 * j, 1.5), .024)], ('meat', 'raw')[j % 2], 'neck', .014, n=3)
hd = Part('head', .0052, 6800, lambda p: fbm(p, 8, 6) - .02 + .5 * np.exp(-(((p - np.array([-.1, -.8, 1.55])) / .12) ** 2).sum(1)), 1.5, .55); X = M.Translation((0, -.68, 1.585)) @ M.Rotation(.16, 4, 'X') @ M.Diagonal((1.95, 1.95, 1.95, 1)); head(hd, teeth, eyes, X, gape=.62, seed=17, half=2, mat='mask', long=1.2, teeth=1.5, tongue='tongue', iris=(1., .16, .01))
g = lambda x, y, z: tuple(X @ V((x, y, z)))
hd.ell(g(0, .03, .075), (.15, .23, .13), 'mask', 'head', .05); hd.seg([(g(0, -.05, .1), .012), (g(0, .0, .15), .016), (g(0, .06, .165), .02), (g(0, .115, .13), .022), (g(0, .14, .06), .02)], 'mask', 'head', .04, n=4); hd.seg([(g(-.075, -.05, .036), .03), (g(-.035, -.094, .046), .037), (g(0, -.09, .042), .032), (g(.035, -.094, .046), .037), (g(.075, -.05, .036), .03)], 'mask', 'head', .025, n=3)
for q in (-1, 1):
    hd.seg([(g(q * .014, -.112, -.022), .019), (g(q * .024, -.118, -.04), .022), (g(q * .012, -.128, -.052), .015)], 'mask', 'head', .014, n=2); hd.ell(g(q * .013, -.134, -.036), (.012, .02, .014), 'pit', 'head', .008, True); hd.ell(g(q * .06, .0, .035), (.05, .13, .1), 'mask', 'head', .05)
    hd.ell(g(q * .031, -.1, .004), (.036, .045, .024), 'pit', 'head', .01, True); eyes.ball(g(q * .031, -.084, .006), .026, 'head', (q * -.08, -1, -.05), (1., .16, .01))
    for z0, L, w in ((-.07, -.13, .02),): x = .029 if w == .02 else .044; teeth.spike(g(q * x, -.1 if w == .02 else -.07, z0 + .008), (q * .008, -.03, L), w, 'head', (0, .035, 0), 8, 5, (.6, .5, .32), (.3, .06, .03))   # canines
    p = g(q * .033, -.138, -.13); teeth.spike(p, (q * .012, -.03, .12), .019, 'jaw', (0, .03, 0), 8, 5, (.6, .5, .32), (.3, .06, .03))
# what is left of the fur: matted, wet clumps where there is still hide
if True:
    r0 = body.res; body.res = .02; v, f = body.field(); body.res = r0; A_, _, _ = body.attrs(v); ok = (A_[:, 6] > .7) & (flay(v) < -.1) & (v[:, 2] > .16); v = v[ok]; ctr = np.array([0, .1, 1.05]); pick_ = R.permutation(len(v))[:1300 if not quick else 700]; names = list(B); _, _, W_ = body.attrs(v[pick_], names)
    segs = {b: (np.array(B[b][0]), np.array(B[b][1])) for b in B}
    for p, w in zip(v[pick_], W_):
        b = names[int(w.argmax())]; a, e = segs[b]; t = np.clip((p - a) @ (e - a) / max((e - a) @ (e - a), 1e-6), 0, 1); o = norm(p - a - t * (e - a)); L = R.uniform(.05, .11) * (1.35 if 'fore' in b or 'arm' in b else 1.); back = np.array((0, .5, 0)) if b in ('chest', 'hips', 'neck') else np.array((0, .12, 0)); d = norm(o * .55 + back + (0, 0, -.75) + R.normal(0, .16, 3)) * L; k = R.uniform(.5, 1.25); fur.spike(p - o * .006, d, R.uniform(.008, .015), b, (0, 0, -.35 * L), 3, 2, tuple(np.array((.05, .042, .04)) * k), tuple(np.array((.012, .009, .009)) * k))

A, BO = build(NAME, [body, inn, hd], [teeth, fur], eyes, B, OUT, .06, quick=quick); rig = Rig(A, B)
m = lambda p, q: V((p[0] * q, p[1], p[2])); FT = {s: m(AN, q) for s, q in S2}; HD = {s: m(WR, q) for s, q in S2}
def env(u, *k): return float(np.interp(u, [a for a, _ in k], [b for _, b in k]))
sm = lambda x: x * x * (3 - 2 * x)
def common(D, t, w=1.): D['tongue'] = rot(.18 * s_(t * TAU / 2) * w, 0, .15 * s_(t * TAU / 4))
def feet(D, L=(0, 0, 0), Rr=(0, 0, 0), p=(0, 0)):
    for (s, q), g, r in zip(S2, (L, Rr), p): rig.reach(D, 'leg' + s, 'shin' + s, None, FT[s] + V(g), 'foot' + s, rot(r))
def hands(D, L=(0, 0, 0), Rr=(0, 0, 0), p=(0, 0)):
    for (s, q), g, r in zip(S2, (L, Rr), p): rig.reach(D, 'arm' + s, 'fore' + s, None, HD[s] + V(g), 'hand' + s, rot(r)); D['fing' + s] = rot(-abs(r) * .4)
def idle(u, t, D):
    b = s_(u * TAU * 2); common(D, t); tw = 1 if .62 < u < .67 else 0; D['hips'] = (V((.02 * s_(u * TAU), 0, .01 * b)), rot(.012 * b)); D['chest'] = rot(-.03 * b, .025 * s_(u * TAU)) @ M.Scale(1 + .015 * b, 4); D['neck'] = rot(.06 * b, 0, .16 * s_(u * TAU)); D['head'] = rot(.05 * b, .1 * s_(u * TAU + 1), .3 * s_(u * TAU) + tw * .22 * s_(u * 300)); D['jaw'] = rot(-.22 + .1 * b); feet(D); hands(D)
def cyc(v, stride, lift, duty):
    v %= 1
    if v < duty: return -stride * (1 - 2 * v / duty), 0, 0
    x = (v - duty) / (1 - duty); return stride * (1 - 2 * sm(x)), lift * s_(x * math.pi), s_(x * math.pi)
def walk(u, t, D):
    common(D, t / 1.4 * 2, 1.4); w = s_(u * TAU); D['hips'] = (V((.04 * w, 0, -.03 - .015 * c_(u * TAU * 2))), rot(0, .05 * w, .08 * w)); D['chest'] = rot(.03 * c_(u * TAU * 2), -.09 * w, -.1 * w); D['neck'] = rot(-.02, 0, .05 * w); D['head'] = rot(.05 * s_(u * TAU * 2), 0, .1 * w); D['jaw'] = rot(-.15 + .08 * s_(u * TAU * 2)); G = [cyc(u + o, .24, .11, .62) for o in (0, .5)]; H = [cyc(u + o, .26, .14, .62) for o in (.75, .25)]
    feet(D, *[(0, y, z) for y, z, _ in G], [.35 * k for *_, k in G]); hands(D, *[(0, y, z) for y, z, _ in H], [.6 * k for *_, k in H])
def run(u, t, D):   # gallop: both arms reach, then both legs come through
    common(D, t / .7 * 2, 2.); w, c = s_(u * TAU), c_(u * TAU); D['hips'] = (V((0, .02 * w, .02 + .09 * s_(u * TAU + .6))), rot(.17 * w)); D['chest'] = rot(-.26 * s_(u * TAU + .5), .04 * c); D['neck'] = rot(.06 * w - .05); D['head'] = rot(.12 * s_(u * TAU + 1) - .08); D['jaw'] = rot(.05 + .15 * w); H = [cyc(u + o, .46, .3, .44) for o in (0, .1)]; G = [cyc(u + o, .4, .24, .42) for o in (.46, .54)]
    feet(D, *[(0, y, z) for y, z, _ in G], [.5 * k for *_, k in G]); hands(D, *[(0, y, z) for y, z, _ in H], [.9 * k for *_, k in H])
def rear(D, a, lean=0.): D['hips'] = (V((0, .06 * a, .16 * a)), rot(-.72 * a + lean)); D['chest'] = rot(-.3 * a); D['neck'] = rot(.42 * a); D['head'] = rot(.36 * a)
def attack(u, t, D):   # rears up and brings both fists down
    a = sm(env(u, (0, 0), (.3, 1), (.42, 1), (.5, 0), (1, 0))); g = sm(env(u, (.42, 0), (.52, 1), (.74, 1), (1, 0))); common(D, t, 2); rear(D, a, .16 * g); D['chest'] = rot(-.3 * a + .2 * g); D['head'] = rot(.36 * a - .25 * g, .2 * g * s_(t * 34)); D['jaw'] = rot(.12 * a + .2 * g - .3 * g * (s_(t * 17) > 0)); k = max(a, 0)
    feet(D, (0, 0, 0), (0, -.06 * g, 0)); hands(D, *[(q * -.25 * a - q * .22 * g, .1 * a - .42 * g, 2.25 * a + .02 * g) for _, q in S2], (-1.1 * a, -1.1 * a))
def scream(u, t, D):   # stands, beats its chest and roars
    a = sm(env(u, (0, 0), (.2, 1), (.8, 1), (1, 0))); g = sm(env(u, (.2, 0), (.3, 1), (.76, 1), (.9, 0), (1, 0))); common(D, t, 2); rear(D, a); D['head'] = rot(.36 * a - .42 * g + .03 * g * s_(t * 47), 0, .12 * g * s_(t * 7)); D['jaw'] = rot(-.2 + .42 * g + .04 * g * s_(t * 44)); G = []
    for k, (s, q) in enumerate(S2): h = max(0, s_(t * TAU * 3.33 + k * math.pi)) * g; G.append((q * (-.4 * a + .12 * h), .02 * a - .24 * h, 1.3 * a + .08 * h))
    feet(D); hands(D, *G, (-1.5 * a, -1.5 * a))
rig.clip('idle', 4, idle); rig.clip('walk', 1.4, walk); rig.clip('run', .7, run, every=1); rig.clip('attack', 2, attack, loop=False); rig.clip('scream', 2.4, scream, loop=False); log('clips')
if 'look' in sys.argv: look(A, OUT, NAME, [('front', 24, 1.5, 5, .95, 'idle', .5), ('scream', -20, 1.2, 5.6, 1.2, 'scream', 1.1), ('run', 78, 1.4, 5.6, .95, 'run', .2), ('attack', 48, 1.4, 5.6, 1.1, 'attack', .7), ('close', -10, 1.6, 2.6, 1.45, 'idle', 1), ('back', 145, 2.1, 4.8, 1.05, 'walk', .4)], samples=12 if quick else 24, size=(560, 640) if quick else (700, 900))
if not quick: export(A, BO, NAME, OUT, 19000)
