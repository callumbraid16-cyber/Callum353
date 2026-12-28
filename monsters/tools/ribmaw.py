"""Ribmaw: 2.7 m tall. Its chest has split open and the ribs bite. Run: python3 ribmaw.py OUT [quick] [look]"""
from kit import *
OUT = os.path.abspath(sys.argv[1]); quick = 'quick' in sys.argv; R = np.random.default_rng(11); NAME = 'ribmaw'
S2 = (('L', 1), ('R', -1))
B = {'root': ((0, .1, 0), (0, .1, .3), None), 'hips': ((0, .1, 1.22), (0, .12, 1.42), 'root'), 'chest': ((0, .12, 1.42), (0, .02, 2.05), 'hips'), 'neck': ((0, .0, 2.08), (0, -.2, 2.28), 'chest'), 'head': ((0, -.2, 2.28), (0, -.36, 2.42), 'neck'), 'jaw': ((0, -.22, 2.28), (0, -.4, 2.15), 'head'), 'tongue': ((0, -.42, 2.12), (0, -.47, 1.95), 'jaw'),
     'heart': ((.02, -.02, 1.74), (.02, -.08, 1.66), 'chest'), 'lungs': ((0, .02, 1.95), (0, -.02, 1.62), 'chest'), 'gut1': ((0, -.12, 1.36), (0, -.2, 1.1), 'hips'), 'gut2': ((0, -.2, 1.1), (0, -.2, .82), 'gut1'), 'gut3': ((0, -.2, .82), (0, -.2, .55), 'gut2')}
for s, q in S2:
    B |= {'rib' + s: ((q * .13, .04, 1.75), (q * .3, -.2, 1.75), 'chest'), 'arm' + s: ((q * .3, .03, 2.0), (q * .47, .1, 1.45), 'chest'), 'fore' + s: ((q * .47, .1, 1.45), (q * .5, -.14, .88), 'arm' + s), 'hand' + s: ((q * .5, -.14, .88), (q * .5, -.2, .72), 'fore' + s), 'fing' + s: ((q * .5, -.2, .72), (q * .5, -.27, .45), 'hand' + s), 'leg' + s: ((q * .13, .08, 1.2), (q * .2, -.12, .7), 'hips'), 'shin' + s: ((q * .2, -.12, .7), (q * .2, .17, .2), 'leg' + s), 'foot' + s: ((q * .2, .17, .2), (q * .2, -.12, .03), 'shin' + s)}
flay = lambda p: fbm(p, 3.4, 9) + .1 + .45 * np.exp(-(((p - np.array([0, -.15, 1.65])) / np.array([.28, .2, .5])) ** 2).sum(1))
body = Part('body', .0068, 9000, flay)
# trunk
body.ell((0, .06, 1.86), (.27, .17, .25), 'skin', 'chest', .05, rot=(.15, 0, 0), ax=(1, 0, .3)); body.ell((0, .1, 1.62), (.21, .145, .22), 'skin', 'chest', .06, ax=(1, 0, .2)); body.ell((0, .12, 1.36), (.125, .1, .2), 'skin', 'hips', .07); body.ell((0, .1, 1.2), (.17, .12, .11), 'skin', 'hips', .06, ax=(1, 0, 0))
for s, q in S2:
    body.ell((q * .13, .17, 1.95), (.12, .05, .19), 'skin', 'chest', .04, rot=(.1, 0, q * .3)); body.ell((q * .16, -.09, 1.98), (.13, .042, .085), 'skin', 'chest', .07, rot=(0, q * .4, 0), ax=(q, 0, .3)); body.seg([((q * .05, -.02, 2.11), .035), ((q * .3, .02, 2.06), .05)], 'skin', 'chest', .05)
    body.seg([((q * .03, -.13, 2.05), .014), ((q * .17, -.13, 2.08), .012), ((q * .3, -.03, 2.07), .017)], 'bone', 'chest', .01, n=3)           # collar bones
    body.seg([((q * .11, .02, 1.3), .02), ((q * .165, -.03, 1.27), .022), ((q * .13, -.06, 1.19), .016)], 'bone', 'hips', .02, n=3)               # hip bones through the skin
    # arm: shoulder, biceps, elbow, two bare forearm bones with strings of muscle
    body.ell((q * .315, .03, 1.98), (.08, .09, .11), 'skin', 'arm' + s, .05, rot=(0, -q * .3, 0)); body.seg([((q * .32, .03, 1.96), .062), ((q * .39, .05, 1.72), .058), ((q * .455, .09, 1.5), .038)], 'skin', 'arm' + s, .04, n=3); body.ell((q * .385, -.005, 1.74), (.036, .04, .13), 'meat', 'arm' + s, .02, rot=(0, -q * .3, 0)); body.ell((q * .47, .115, 1.45), (.04, .045, .045), 'bone', ['arm', 'fore'][0] + s, .02)
    body.seg([((q * .455, .08, 1.45), .024), ((q * .475, -.02, 1.16), .013), ((q * .475, -.14, .9), .02)], 'bone', 'fore' + s, .015, n=4); body.seg([((q * .495, .09, 1.44), .021), ((q * .525, .0, 1.16), .012), ((q * .52, -.13, .9), .018)], 'bone', 'fore' + s, .015, n=4)
    for j in range(5): a = R.uniform(-.03, .03, 3); body.seg([((q * .475, .07, 1.43), .02), ((q * .5 + a[0] * 1.2, .03 + a[1] - .02 * j, 1.28 + a[2]), .021), ((q * (.48 + .01 * j), -.06 + a[1] * .5, 1.05), .009), ((q * (.48 + .01 * j), -.13, .92), .007)], 'meat', 'fore' + s, .008, n=4)
    body.ell((q * .5, -.16, .84), (.046, .036, .06), 'skin', 'hand' + s, .025)
    for j in range(4): dx = (j - 1.5) * .031; body.seg([((q * (.5 + dx * .7), -.17, .82), .02), ((q * (.5 + dx * 1.4), -.2, .73), .017)], 'skin', 'hand' + s, .015); body.seg([((q * (.5 + dx * 1.4), -.2, .73), .016), ((q * (.5 + dx * 2.1), -.265, .64), .0125), ((q * (.5 + dx * 2.2), -.27, .55), .0115)], ('skin', 'bone')[j % 2], 'fing' + s, .01, n=3)
    body.seg([((q * .465, -.17, .84), .019), ((q * .425, -.24, .78), .014), ((q * .415, -.27, .71), .0115)], 'bone', 'hand' + s, .015, n=3)
    # leg: bent back like a dog's
    body.seg([((q * .13, .08, 1.18), .098), ((q * .185, -.02, .95), .08), ((q * .2, -.115, .72), .05)], 'skin', 'leg' + s, .05, n=3); body.ell((q * .19, -.07, .94), (.05, .045, .17), 'meat', 'leg' + s, .025, rot=(-.4, 0, 0)); body.ell((q * .2, -.14, .7), (.042, .035, .05), 'bone', 'leg' + s, .02)
    body.seg([((q * .2, -.1, .69), .05), ((q * .2, .05, .46), .047), ((q * .2, .16, .22), .027)], 'skin', 'shin' + s, .035, n=3); body.seg([((q * .2, -.135, .66), .016), ((q * .2, .0, .43), .015), ((q * .2, .12, .24), .015)], 'bone', 'shin' + s, .012, n=3); body.seg([((q * .2, .1, .47), .03), ((q * .2, .185, .3), .01), ((q * .2, .2, .2), .015)], 'meat', 'shin' + s, .012, n=3)
    body.seg([((q * .2, .17, .2), .032), ((q * .2, .03, .09), .034), ((q * .2, -.08, .045), .03)], 'skin', 'foot' + s, .03, n=3)
    for j in range(3): dx = (j - 1) * .05; body.seg([((q * (.2 + dx * .5), -.06, .05), .024), ((q * (.2 + dx * 1.2), -.15, .045), .02), ((q * (.2 + dx * 1.5), -.21, .022), .014)], 'skin', 'foot' + s, .015, n=3)
# spine: knuckles along the back, spikes come later
for z in np.arange(1.2, 2.08, .062): y = np.interp(z, [1.2, 1.4, 1.65, 1.9, 2.08], [.2, .21, .235, .225, .13]); body.ell((0, y, z), (.026, .034, .02), 'bone', 'chest' if z > 1.42 else 'hips', .018, rot=(-.4, 0, 0))
# neck: bare spine and strings
neck = [(0, .07, 2.08), (0, -.02, 2.2), (0, -.13, 2.29), (0, -.22, 2.35)]
for j, p in enumerate(catmull(neck, 3)): body.ell(p, (.032, .034, .019), 'bone', 'neck', .012, rot=(.7, 0, 0))
for q in (-1, 1):
    for j in range(4): body.seg([((q * (.06 + .035 * j), -.05 + .03 * j, 2.09), .021), ((q * (.045 + .012 * j), -.09 + .03 * j, 2.2), .011), ((q * .045, -.2 + .025 * j, 2.32), .013)], ('meat', 'raw')[j % 2], 'neck', .01, n=4)
body.seg([((.01, -.08, 2.06), .02), ((.015, -.14, 2.18), .017), ((0, -.24, 2.28), .015)], 'gut', 'neck', .01, n=4)
# the wound: open from collar to groin
body.ell((0, -.13, 1.72), (.14, .17, .3), 'raw', 'chest', .025, True); body.ell((0, -.1, 1.42), (.075, .13, .24), 'raw', 'hips', .025, True)
for q in (-1, 1):
    for j in range(9): z = 1.32 + .08 * j; w = .15 * math.sqrt(max(.1, 1 - ((z - 1.68) / .42) ** 2)); body.seg([((q * w, -.09 + .03 * abs(z - 1.7), z), .012), ((q * (w + .02), -.15, z - .02), .009), ((q * (w + .03 * R.random()), -.17, z - .05 - .06 * R.random()), .003)], ('skin', 'fat')[j % 3 == 0], 'chest' if z > 1.42 else 'hips', .02, n=3)   # torn edge
# innards
inn = Part('organs', .005, 5200, uv=1.1); inn.smooth = .04
for z in np.arange(1.42, 2.0, .055): inn.ell((0, .045, z), (.033, .03, .021), 'bone', 'chest', .012)
for q in (-1, 1): inn.ell((q * .072, -.015, 1.83), (.052, .06, .125), 'lung', 'lungs', .01, rot=(0, q * .12, 0)); inn.ell((q * .08, -.04, 1.72), (.045, .05, .06), 'lung', 'lungs', .008)
inn.seg([((0, -.06, 2.0), .016), ((0, -.03, 1.92), .015), ((.04, -.03, 1.86), .01)], 'gut', 'lungs', .01, n=3)
inn.ell((.02, -.085, 1.7), (.05, .046, .062), 'heart', 'heart', .01, rot=(0, .4, 0)); inn.ell((-.005, -.075, 1.745), (.038, .036, .034), 'heart', 'heart', .014)
for a, b, c in (((.0, -.07, 1.76), (.0, -.1, 1.82), (.05, -.05, 1.86)), ((.03, -.07, 1.76), (.045, -.09, 1.8), (.08, -.04, 1.79)), ((-.02, -.07, 1.75), (-.05, -.09, 1.79), (-.08, -.03, 1.84))): inn.seg([(a, .012), (b, .011), (c, .007)], 'vein', 'heart', .008, n=4)
inn.ell((-.045, -.04, 1.56), (.085, .06, .05), 'liver', 'chest', .01, rot=(0, .3, 0)); inn.ell((.06, -.035, 1.54), (.045, .05, .05), 'gut', 'chest', .012)
# bowels: a knot in the belly, then loops that hang to the knees
path = [(.06, -.03, 1.5), (-.05, -.08, 1.47), (.05, -.1, 1.44), (-.06, -.06, 1.41), (.04, -.12, 1.38), (-.05, -.13, 1.35), (.05, -.08, 1.31), (-.03, -.15, 1.29)]
inn.seg([(p, .024 + .003 * math.sin(i * 7)) for i, p in enumerate(path)], 'gut', 'hips', .006, n=5)
GB = ['hips', 'gut1', 'gut2', 'gut2', 'gut1', 'hips']
for x, low, r, sd in ((-.13, .74, .022, 0), (.1, .92, .021, 1), (-.02, 1.06, .024, 2), (.15, 1.1, .02, 4)):
    top = 1.36; P = []; bn = []
    for i in range(13): t = i / 12; z = top - (top - low) * math.sin(math.pi * t); P.append((((x + (t - .5) * (.2 - x) + .02 * math.sin(i * 2.3 + sd)) * (.22 + .78 * math.sin(math.pi * t) ** .8), -.12 - .13 * math.sin(math.pi * t) ** .6 - .015 * math.cos(i * 1.9), z), r * (1 + .16 * math.sin(i * 2.9))))
    zc = [p[0][2] for p in P]; bn = ['gut1' if z > 1.1 else 'gut2' if z > .82 else 'gut3' for z in zc[:-1]]; inn.seg(P, 'gut', bn, .006, n=5)
inn.seg([((.03, -.14, 1.3), .013), ((.06, -.2, 1.1), .009), ((.055, -.2, .9), .006), ((.06, -.2, .66), .004)], 'raw', ['gut1', 'gut2', 'gut3'], .006, n=5)
# rib jaws
rb = Part('ribs', .0052, 3600, uv=1.1); rb.smooth = .01; teeth = Hard('teeth'); eyes = Hard('eyes')
for s, q in S2:
    for j in range(8):
        z = 1.44 + .073 * j; w = 1 - .45 * abs(j - 4.2) / 4.2; out = .17 + .13 * w; fw = .16 + .2 * w; dr = R.uniform(-.015, .015); tipz = z - .05 + (j - 4) * .022 + dr
        P = [((q * .1, .02, z + .03), .013), ((q * (out * .82), -.05, z + .02), .0155), ((q * out, -.13, z), .0145), ((q * (out * .94), -.13 - fw * .55, z - .02), .012), ((q * (out * .62), -.13 - fw, tipz), .0085)]; rb.seg(P, 'bone', 'rib' + s, .008, n=4)
        a, b = P[3][0], P[4][0]; d = np.array(b) - np.array(a); d /= np.linalg.norm(d); teeth.spike(np.array(b) - d * .012, d * .075 + np.array((-q * .02, 0, 0)), .0092, 'rib' + s, (-q * .012, 0, -.006), 7, root=(.35, .2, .11))
        if j < 7: rb.seg([((q * out * .8, -.05, z + .02), .009), ((q * out * .9, -.08, z + .05), .005), ((q * out * .84, -.055, z + .092), .009)], ('meat', 'raw')[j % 2], 'rib' + s, .014, n=3)   # meat between them
        if j % 2: x, y, zz = P[3][0]; rb.seg([((x, y, zz), .012), ((x, y + .01, zz - .05), .005), ((x * .98, y + .005, zz - R.uniform(.09, .16)), .0025)], ('raw', 'skin')[j % 4 == 1], 'rib' + s, .01, n=3)   # rags
    for j in range(4): z = .55; dx = (j - 1.5) * .031; teeth.spike((q * (.5 + dx * 2.2), -.27, z + .012), (q * dx * .2, -.03, -.17), .0118, 'fing' + s, (0, .05, 0), 7, 4, (.12, .09, .06), (.3, .16, .08))
    teeth.spike((q * .415, -.27, .72), (-q * .01, -.05, -.11), .011, 'hand' + s, (0, .03, 0), 7, 3, (.12, .09, .06), (.3, .16, .08))
    for j in range(3): dx = (j - 1) * .05; teeth.spike((q * (.2 + dx * 1.5), -.2, .024), (q * dx * .2, -.08, -.004), .013, 'foot' + s, (0, 0, -.02), 6, 3, (.1, .08, .055), (.28, .15, .08))
for i, z in enumerate(np.arange(1.26, 2.06, .062)): y = np.interp(z, [1.2, 1.4, 1.65, 1.9, 2.08], [.2, .21, .235, .225, .13]); teeth.spike((0, y + .015, z), (R.normal(0, .008), .05 + .05 * math.sin(i / 13 * 3.1), -.03), .013, 'chest' if z > 1.42 else 'hips', (0, 0, -.02), 6, 3, (.5, .4, .25), (.3, .06, .03))
hd = Part('head', .0036, 5200, lambda p: fbm(p, 14, 4) + .05, 1.5, .55); head(hd, teeth, eyes, M.Translation((0, -.3, 2.4)) @ M.Rotation(.12, 4, 'X') @ M.Scale(1.42, 4), gape=.62, seed=3, half=1, long=1.25, teeth=1.25, tongue='tongue')
# strings of hair left on the scalp are thin, wet rags
for j in range(9): a = R.uniform(-2.2, .4); x, y = math.cos(a) * .1, -.27 - math.sin(a) * .11; hd.seg([((x * .8, y, 2.52), .006), ((x * 1.25, y + .02, 2.42), .005), ((x * 1.3, y + .03, 2.3 - .1 * R.random()), .002)], 'pit', 'head', .006, n=3)

A, BO = build(NAME, [body, inn, rb, hd], [teeth], eyes, B, OUT, -.02, quick=quick); rig = Rig(A, B); s_, c_ = math.sin, math.cos; TAU = math.tau
def common(D, t, beat=8, open_=0., w=1.):
    h = max(0, s_(t * beat)) ** 6 + .5 * max(0, s_(t * beat - .9)) ** 6; D['heart'] = M.Scale(1 + .2 * h, 4); D['gut1'] = rot(.06 * s_(t * TAU / 2) * w, .1 * s_(t * TAU / 4) * w); D['gut2'] = rot(.09 * s_(t * TAU / 2 - .8) * w, .12 * s_(t * TAU / 4 - .7) * w); D['gut3'] = rot(.12 * s_(t * TAU / 2 - 1.6) * w, .16 * s_(t * TAU / 4 - 1.4) * w); D['tongue'] = rot(.15 * s_(t * TAU / 2 + 1), .2 * s_(t * TAU / 4 + 2))
    for s, q in S2: D['rib' + s] = rot(z=q * open_)
FT = {s: V((q * .2, .17, .2)) for s, q in S2}; WR = {s: V((q * .5, -.14, .88)) for s, q in S2}
def feet(D, L, Rr, pitch=(0, 0)):
    for (s, q), g, p in zip(S2, (L, Rr), pitch): rig.reach(D, 'leg' + s, 'shin' + s, None, FT[s] + V(g), 'foot' + s, rot(p))
def idle(u, t, D):
    b = s_(u * TAU * 2); common(D, t, TAU * 1.0 if 0 else TAU, .1 + .1 * s_(u * TAU * 2 - .4)); tw = 1 if .44 < u < .5 else 0
    D['hips'] = (V((.02 * s_(u * TAU), 0, -.02 + .012 * b)), rot(.05)); D['chest'] = rot(.04 * b, .03 * s_(u * TAU)); D['lungs'] = M.Scale(1 + .06 * b, 4); D['neck'] = rot(-.05 * b, .12 * s_(u * TAU)); D['head'] = rot(.05 + .05 * b, .3 * s_(u * TAU) + tw * .35 * s_(u * 260), .15 * s_(u * TAU + 1)); D['jaw'] = rot(.08 + .1 * b)
    for k, (s, q) in enumerate(S2): D['arm' + s] = rot(.08 * s_(u * TAU + k), q * (.05 + .02 * b)); D['fore' + s] = rot(-.12); D['hand' + s] = rot(.1 * s_(u * TAU * 2 + k)); D['fing' + s] = rot(-.2 + .25 * s_(u * TAU * 3 + k * 2))
    feet(D, (0, 0, 0), (0, 0, 0))
def gait(stride, lift, lean, arms, secs):
    def f(u, t, D):
        common(D, t, TAU / secs * 2, .15 + .12 * s_(u * TAU * 2), 1.6); D['hips'] = (V((.03 * s_(u * TAU), 0, -.07 - .025 * c_(u * TAU * 2))), rot(lean, 0, .12 * s_(u * TAU))); D['chest'] = rot(lean * .6, .05 * s_(u * TAU), -.22 * s_(u * TAU)); D['neck'] = rot(-lean * .7); D['head'] = rot(-lean * .6 + .06 * s_(u * TAU * 2), .16 * s_(u * TAU)); D['jaw'] = rot(.15 + .1 * s_(u * TAU * 2)); G = []; Pt = []
        for k in (0, .5):
            v = (u + k) % 1
            if v < .58: x = v / .58; y = -stride * (1 - 2 * x); z = 0; p = .3 * max(0, x - .7)
            else: x = (v - .58) / .42; e = x * x * (3 - 2 * x); y = stride * (1 - 2 * e); z = lift * s_(x * math.pi); p = .5 * s_(x * math.pi) * (1 - x)
            G.append((0, y, z)); Pt.append(p)
        feet(D, *G, Pt)
        for k, (s, q) in enumerate(S2): w = s_(u * TAU + k * math.pi); D['arm' + s] = rot(-arms * .9 + .4 * w, q * .1); D['fore' + s] = rot(-.25 - arms * .7 + .2 * w); D['hand' + s] = rot(-.2); D['fing' + s] = rot(-.25 + .2 * w)
    return f
def env(u, *k): return float(np.interp(u, [a for a, _ in k], [b for _, b in k]))
sm = lambda x: x * x * (3 - 2 * x)
def attack(u, t, D):   # grabs with both arms, pulls you in and shuts its ribs on you
    a = sm(env(u, (0, 0), (.25, 1), (.36, 0), (1, 0))); g = sm(env(u, (.25, 0), (.38, 1), (.78, 1), (1, 0))); bite = sm(env(u, (.42, 0), (.5, 1), (.56, .55), (.62, 1), (.68, .6), (.74, 1), (1, 0))); common(D, t, TAU, .55 * a + .4 * g * (1 - bite) - .42 * bite, 2)
    D['hips'] = (V((0, -.28 * g + .1 * a, -.06 - .1 * g)), rot(.22 * g - .1 * a)); D['chest'] = rot(.3 * g - .3 * a - .1 * bite); D['neck'] = rot(-.25 * g + .1 * a); D['head'] = rot(-.1 * g - .3 * a + .2 * bite, .15 * bite * s_(t * 40)); D['jaw'] = rot(.35 * a + .4 * g - .45 * bite)
    for s, q in S2: D['arm' + s] = rot(-.7 * a - 1.25 * g, q * (.65 * a + .12 * g - .2 * bite), 0); D['fore' + s] = rot(-.5 * a - .45 * g - .7 * bite, 0, -q * .3 * bite); D['hand' + s] = rot(.5 * a - .4 * bite); D['fing' + s] = rot(.45 * a - .8 * bite)
    feet(D, (0, -.35 * g, .12 * s_(math.pi * env(u, (.2, 0), (.36, 1), (1, 1))) + .06 * s_(math.pi * env(u, (.78, 0), (1, 1)))), (0, .06 * g, 0))
def scream(u, t, D):
    a = sm(env(u, (0, 0), (.18, 1), (.26, 0), (1, 0))); g = sm(env(u, (.18, 0), (.28, 1), (.8, 1), (1, 0))); j = g * s_(t * 47); common(D, t, TAU * 2, .5 * g - .3 * a + .05 * j, 2); D['hips'] = (V((0, .06 * g, -.12 * a - .02 * g)), rot(.2 * a - .12 * g)); D['chest'] = rot(.35 * a - .38 * g + .015 * j); D['lungs'] = M.Scale(1 + .18 * a, 4); D['neck'] = rot(.2 * a + .15 * g); D['head'] = rot(.2 * a - .05 * g + .03 * j, .06 * j, .1 * g * s_(t * 5)); D['jaw'] = rot(-.3 * a + .6 * g + .04 * j)
    for s, q in S2: D['arm' + s] = rot(-.3 * a + .25 * g, q * (.1 * a + .75 * g)); D['fore' + s] = rot(-.8 * a - .55 * g, q * .1); D['hand' + s] = rot(.45 * g + .05 * j); D['fing' + s] = rot(.5 * g - .5 * a)
    feet(D, (0, 0, 0), (0, 0, 0))
rig.clip('idle', 4, idle); rig.clip('walk', 1.4, gait(.3, .16, .14, .15, 1.4)); rig.clip('run', .8, gait(.46, .26, .38, .8, .8)); rig.clip('attack', 2, attack, loop=False); rig.clip('scream', 2.4, scream, loop=False); log('clips')
if 'look' in sys.argv: look(A, OUT, NAME, [('front', 18, 1.5, 4.3, 1.32, 'idle', .5), ('back', 150, 1.7, 4.3, 1.32, 'walk', .4), ('close', -14, 2.0, 1.75, 1.95, 'idle', 1), ('attack', 48, 1.4, 4.4, 1.3, 'attack', .5), ('scream', -25, 1.1, 4.4, 1.35, 'scream', 1.2)][:3 if quick else 9], samples=16 if quick else 48)
if not quick: export(A, BO, NAME, OUT)
