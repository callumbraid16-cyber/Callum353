"""Gutcrawler: a body snapped over backwards that runs on six hands and drags its insides. Run: python3 gutcrawler.py OUT [quick] [look]"""
from kit import *
OUT = os.path.abspath(sys.argv[1]); quick = 'quick' in sys.argv; R = np.random.default_rng(5); NAME = 'gutcrawler'; S2 = (('L', 1), ('R', -1)); TAU = math.tau; s_, c_ = math.sin, math.cos
# limb: name -> root, knee, wrist, half of the walk it moves in
LM = {'a': ((.2, -.42, .78), (.5, -.52, 1.13), (.66, -.8, .1)), 'b': ((.2, -.06, .8), (.7, -.04, 1.27), (.92, -.06, .1)), 'c': ((.13, .56, .64), (.45, .74, 1.12), (.56, 1.06, .1))}
B = {'root': ((0, .1, 0), (0, .1, .3), None), 'hips': ((0, .58, .62), (0, .2, .82), 'root'), 'chest': ((0, .2, .82), (0, -.48, .78), 'hips'), 'neck': ((0, -.48, .78), (0, -.72, .76), 'chest'), 'head': ((0, -.72, .76), (0, -.9, .7), 'neck'), 'jaw': ((0, -.76, .76), (0, -.92, .92), 'head'), 'tongue': ((0, -.96, .9), (0, -1.0, .75), 'jaw'),
     'heart': ((.02, -.24, .84), (.02, -.24, .95), 'chest'), 'lungs': ((0, -.3, .8), (0, -.1, .8), 'chest'), 'gut1': ((0, .62, .6), (0, .85, .3), 'hips'), 'gut2': ((0, .85, .3), (0, 1.15, .06), 'gut1'), 'gut3': ((0, 1.15, .06), (0, 1.5, .04), 'gut2'), 'gut4': ((0, 1.5, .04), (0, 1.95, .04), 'gut3')}
for s, q in S2:
    m = lambda p: (p[0] * q, p[1], p[2]); B['rib' + s] = (m((.14, -.12, .8)), m((.2, -.12, 1.05)), 'chest'); B['side' + s] = (m((.16, .12, .84)), m((.24, .1, .55)), 'chest')
    for k, (a, b, c) in LM.items(): B |= {k + s: (m(a), m(b), 'hips' if k == 'c' else 'chest'), k + '2' + s: (m(b), m(c), k + s), k + '3' + s: (m(c), (c[0] * q * 1.08, c[1] - .08, .04), k + '2' + s), k + '4' + s: ((c[0] * q * 1.1, c[1] - .09, .05), (c[0] * q * 1.15, c[1] - .2, .02), k + '3' + s)}
flay = lambda p: fbm(p, 4, 21) - .06 + .6 * np.exp(-(((p - np.array([0, -.05, .98])) / np.array([.25, .42, .13])) ** 2).sum(1))
body = Part('body', .0065, 9500, flay); teeth = Hard('teeth'); eyes = Hard('eyes'); K = 'pale'
body.ell((0, -.27, .78), (.215, .25, .145), K, 'chest', .05, ax=(1, 0, 0)); body.ell((0, .02, .83), (.17, .24, .115), K, 'chest', .07, ax=(1, 0, 0)); body.ell((0, .3, .76), (.125, .2, .09), K, 'hips', .07, rot=(.4, 0, 0)); body.ell((0, .56, .63), (.165, .12, .11), K, 'hips', .06, rot=(.5, 0, 0), ax=(1, 0, 0))
# the wound, belly up
body.ell((0, -.16, .94), (.135, .26, .13), 'raw', 'chest', .03, True); body.ell((0, .18, .9), (.085, .22, .1), 'raw', 'chest', .03, True)
for q in (-1, 1):
    for j in range(10): y = -.38 + .075 * j; w = .135 * math.sqrt(max(.12, 1 - ((y + .05) / .4) ** 2)); body.seg([((q * w, y, .9), .013), ((q * (w + .035), y + .01, .925), .01), ((q * (w + .075), y + .015, .89 - .05 * R.random()), .003)], (K, 'fat')[j % 3 == 1], 'chest', .02, n=3)
# backbone, breaking through underneath and out behind
for t in np.linspace(0, 1, 17): y = -.46 + 1.06 * t; z = .8 - .16 + .07 * s_(math.pi * min(1, t * 1.1)) - .12 * max(0, t - .7); body.ell((0, y, z), (.028, .02, .034), 'bone', 'chest' if y < .2 else 'hips', .016); teeth.spike((0, y, z - .025), (0, .02, -.045 - .035 * s_(t * 3.1)), .013, 'chest' if y < .2 else 'hips', (0, .025, 0), 6, 3, (.5, .4, .25), (.3, .06, .03))
for j in range(7): t = j / 6; body.ell((.02 * s_(j), .66 + .045 * j, .64 + .035 * j - .004 * j * j), (.03 - .002 * j, .02, .026 - .002 * j), 'bone', 'hips', .008, rot=(.5, 0, 0)); teeth.spike((.02 * s_(j), .66 + .045 * j, .66 + .035 * j - .004 * j * j), (0, .03, .06 - .005 * j), .01, 'hips', (0, .02, 0), 6, 3, (.5, .4, .25), (.3, .06, .03))
for s, q in S2:
    m = lambda p: (p[0] * q, p[1], p[2]); body.seg([(m((.11, .5, .72)), .02), (m((.17, .56, .7)), .022), (m((.12, .64, .64)), .018)], 'bone', 'hips', .02, n=3); body.seg([(m((.02, -.46, .86)), .014), (m((.12, -.47, .89)), .012), (m((.22, -.43, .83)), .016)], 'bone', 'chest', .01, n=3)
    for k, (a, b, c) in LM.items():
        a, b, c = [np.array(m(p)) for p in (a, b, c)]; u, l, h, f = k + s, k + '2' + s, k + '3' + s, k + '4' + s; g = 1.2 if k == 'c' else .92 if k == 'b' else 1.; up = np.array((0, 0, 1.))
        body.ell(a, (.075 * g,) * 3, K, u, .05); mid = (a + b) / 2 + (0, 0, .02); body.seg([(a, .062 * g), (mid, .054 * g), (b, .034 * g)], K, u, .04, n=3); body.seg([(a + (b - a) * .15 - up * .05, .02), (mid - up * .05, .032 * g), (b - up * .01, .012)], 'meat', u, .015, n=3)
        e = b + norm(b - a) * .012; body.ell(e, (.037 * g, .037 * g, .043), 'bone', u, .018); out = norm(e - (a + c) / 2); teeth.spike(e, out * (.13 if k == 'b' else .085), .019, u, (0, 0, .02), 7, 4, (.5, .4, .25), (.35, .1, .06))   # bone through the elbow
        n = norm(np.cross(b - c, up)); mm = (b + c) / 2
        if k == 'b': body.seg([(b + n * .014, .023), (mm + n * .02 + out * .02, .012), (c + n * .01, .018)], 'bone', l, .012, n=4); body.seg([(b - n * .014, .021), (mm - n * .024 + out * .01, .012), (c - n * .01, .018)], 'bone', l, .012, n=4)
        else: body.seg([(b, .034 * g), (b * .7 + c * .3 + out * -.012, .042 * g), (c, .021 * g)], K, l, .03, n=3); body.seg([(b + out * .015, .016), (mm + out * .022, .012), (c + out * .008, .014)], 'bone', l, .01, n=3)
        for j in range(3): o = R.normal(0, .014, 3); body.seg([(b * .95 + c * .05, .018), (b * .65 + c * .35 + o, .02 if k == 'b' else .014), (c * .93 + b * .07 + o * .4, .006)], ('meat', 'raw')[j % 2], l, .01, n=3)
        d = np.array((q * .3, -1 if k != 'c' else .75, -.42 if k != 'c' else -.42)); hand(body, teeth, c, d, (0, d[1] * .3, 1), (h, f), 1.42 if k != 'b' else 1.25, K, .062, bare=(1, 2) if k == 'b' else (3,) if k == 'a' else ())
P = [(0, -.44, .8), (.02, -.55, .84), (0, -.66, .82), (0, -.74, .74)]
for p in catmull(P, 3): body.ell(p, (.034, .022, .034), 'bone', 'neck', .012)
for j in range(7): a = j / 7 * TAU; o = np.array((c_(a) * .062, 0, s_(a) * .05)); body.seg([(np.array(P[0]) + o * 1.4, .024), (np.array(P[1]) + o * .85, .015), (np.array(P[2]) + o * .75, .013), (np.array(P[3]) + o * .8, .016)], ('meat', K, 'raw')[j % 3], 'neck', .012, n=3)
inn = Part('organs', .005, 6000, uv=1.05); inn.smooth = .04
for j in range(9): inn.ell((0, -.36 + .08 * j, .8 + .02 * s_(j / 8 * 3)), (.03, .024, .028), 'bone', 'chest', .012)
for q in (-1, 1): inn.ell((q * .075, -.25, .86), (.052, .12, .055), 'lung', 'lungs', .01, rot=(0, 0, -q * .15)); inn.ell((q * .08, -.13, .86), (.045, .06, .05), 'lung', 'lungs', .01)
inn.ell((.02, -.22, .93), (.045, .056, .044), 'heart', 'heart', .01, rot=(0, 0, .4)); inn.ell((-.005, -.265, .925), (.034, .03, .034), 'heart', 'heart', .014)
for a, b, c in (((0, -.28, .935), (0, -.34, .95), (.05, -.38, .88)), ((.03, -.28, .93), (.06, -.33, .92), (.1, -.35, .85)), ((-.02, -.27, .93), (-.06, -.3, .94), (-.1, -.28, .87))): inn.seg([(a, .011), (b, .01), (c, .007)], 'vein', 'heart', .008, n=4)
inn.ell((-.05, -.03, .89), (.08, .06, .042), 'liver', 'chest', .01); inn.ell((.065, .0, .88), (.05, .055, .045), 'gut', 'chest', .012)
inn.seg([((.05 * (-1) ** i + .012 * s_(i * 5), .03 + .036 * i, .89 + .022 * s_(i * 2.1) - .003 * i), .023 + .003 * s_(i * 7)) for i in range(10)], 'gut', 'chest', .006, n=5)
for s, q in S2:   # loops that spill over the sides
    for y, low, r in ((.05, .5, .021), (.17, .34 if q > 0 else .58, .023)): inn.seg([((q * (.05 + .17 * min(1, 3 * s_(math.pi * i / 8)) + .012 * s_(i * 3)), y + (i / 8 - .5) * .13, .93 - (.93 - low) * s_(math.pi * i / 8) ** 2), r * (1 + .15 * s_(i * 2.7))) for i in range(9)], 'gut', 'side' + s, .006, n=5)
gb = lambda y: 'gut1' if y < .85 else 'gut2' if y < 1.15 else 'gut3' if y < 1.5 else 'gut4'
for x, end, r, sd in ((-.03, 1.95, .025, 0), (.05, 1.7, .021, 2), (.0, 1.45, .023, 4)):   # and the rest, dragged behind
    n = 18; P = [];
    for i in range(n): t = i / (n - 1); y = .56 + (end - .56) * t; z = max(r + .006, .6 * (1 - min(1, (y - .56) / .42)) ** 1.3 + r) + .012 * abs(s_(i * 2 + sd)); P.append(((x + .055 * s_(i * 1.25 + sd) * min(1, t * 4), y, z), r * (1 + .18 * s_(i * 2.4 + sd)) * (1 if t < .93 else .55)))
    C = catmull([(*p, w) for p, w in P], 4); inn_ = [(c[:3], max(.004, c[3])) for c in C]; [inn.seg([a, b], 'gut', gb(a[0][1]), .006) for a, b in zip(inn_, inn_[1:])]
rb = Part('ribs', .005, 3000, uv=1.1); rb.smooth = .01
for s, q in S2:
    for j in range(8):
        y = -.4 + .068 * j; w = 1 - .4 * abs(j - 3.5) / 3.5; P = [((q * .12, y, .8), .013), ((q * (.17 + .03 * w), y - .01, .92), .0145), ((q * (.18 + .03 * w), y - .03, 1.0 + .06 * w), .012), ((q * (.12 + .03 * w), y - .045, 1.07 + .13 * w + R.uniform(-.02, .02)), .008)]; rb.seg(P, 'bone', 'rib' + s, .008, n=4)
        a, b = np.array(P[2][0]), np.array(P[3][0]); d = norm(b - a); teeth.spike(b - d * .01, d * .06, .0086, 'rib' + s, (-q * .012, 0, 0), 7, root=(.35, .2, .11))
        if j < 7: rb.seg([((q * .165, y, .89), .01), ((q * .185, y + .033, .9), .0055), ((q * .165, y + .068, .89), .01)], ('meat', 'raw')[j % 2], 'rib' + s, .014, n=3)
        if j % 3 == 0: x, yy, z = P[2][0]; rb.seg([((x, yy, z), .012), ((x + q * .015, yy, z - .05), .005), ((x + q * .02, yy, z - .13), .0025)], 'raw', 'rib' + s, .01, n=3)
hd = Part('head', .0036, 5200, lambda p: fbm(p, 13, 14) - .02, 1.5, .55); HX = M.Translation((0, -.83, .7)) @ M.Rotation(.1, 4, 'Y') @ M.Rotation(math.pi, 4, 'Y') @ M.Rotation(-.12, 4, 'X') @ M.Scale(1.4, 4); head(hd, teeth, eyes, HX, gape=.72, seed=8, half=-1, mat=K, long=1.35, teeth=1.35, tongue=False, iris=(1., .75, .3))
hd.seg([((0, -.84, .87), .022), ((.01, -.93, .9), .022), ((.02, -.99, .85), .018), ((.03, -1.0, .74), .014), ((.02, -1.0, .62), .009), ((.03, -1.02, .53), .004)], 'tongue', ['jaw', 'tongue', 'tongue'], .008, n=4)
for j in range(46):   # long wet hair, hanging because the head is upside down
    a = R.uniform(-.2, math.pi + .2); r = R.uniform(.5, 1); x, y = c_(a) * .1 * r, -.81 + s_(a) * .12 * r; L = R.uniform(.16, .34); hd.seg([((x, y, .6), .006), ((x * 1.15 + R.normal(0, .012), y + .01, .55 - L * .35), .0048), ((x * 1.0 + R.normal(0, .025), y + R.normal(0, .02), .56 - L), .0022)], 'pit', 'head', .005, n=2)
A, BO = build(NAME, [body, inn, rb, hd], [teeth], eyes, B, OUT, -.02, quick=quick); rig = Rig(A, B)
def common(D, t, op=0., drag=1.):
    h = max(0, s_(t * TAU * 1.5)) ** 6; D['heart'] = M.Scale(1 + .2 * h, 4); D['lungs'] = M.Scale(1 + .05 * s_(t * TAU), 4); D['tongue'] = rot(.2 * s_(t * TAU + 1), .25 * s_(t * TAU / 2))
    for i, g in enumerate(('gut1', 'gut2', 'gut3', 'gut4')): D[g] = rot(0, 0, (.05 + .07 * i) * drag * s_(t * TAU / 2 - i * .9))
    for s, q in S2: D['rib' + s] = rot(y=q * op); D['side' + s] = rot(0, .12 * s_(t * TAU + q))
def limbs(D, off={}, tilt={}):
    for s, q in S2:
        for k, (a, b, c) in LM.items(): o = V(off.get(k + s, (0, 0, 0))); rig.reach(D, k + s, k + '2' + s, None, V((c[0] * q, c[1], c[2])) + o, k + '3' + s, rot(tilt.get(k + s, 0)))
def idle(u, t, D):
    b = s_(u * TAU * 2); common(D, t, .08 + .1 * b, .7); D['hips'] = (V((.03 * s_(u * TAU), 0, .015 * b)), rot(.02 * b, .05 * s_(u * TAU))); D['neck'] = rot(.1 * b, 0, .12 * s_(u * TAU)); tw = .5 * s_(u * 300) if .62 < u < .68 else 0; D['head'] = rot(.06 * b, .35 * s_(u * TAU) + tw, .3 * s_(u * TAU + .6)); D['jaw'] = rot(-.12 - .1 * b)
    tap = max(0, s_(u * TAU * 3)) * (u < .34); limbs(D, {'bL': (0, 0, .1 * tap), 'aR': (0, 0, .07 * tap)})
def gait(stride, lift, secs, wild):
    def f(u, t, D):
        common(D, t, .1 + .12 * s_(u * TAU * 2), 1.7); D['hips'] = (V((.03 * s_(u * TAU), 0, -.05 + .02 * s_(u * TAU * 2))), rot(.05 * s_(u * TAU * 2) * wild, .07 * s_(u * TAU), .06 * s_(u * TAU))); D['neck'] = rot(-.1, 0, .15 * s_(u * TAU)); D['head'] = rot(.1 * s_(u * TAU * 2), .25 * s_(u * TAU) * wild, .1 * s_(u * TAU)); D['jaw'] = rot(-.2 - .15 * s_(u * TAU * 2)); O = {}; T = {}
        for i, (k, s) in enumerate((('a', 'L'), ('b', 'R'), ('c', 'L'), ('a', 'R'), ('b', 'L'), ('c', 'R'))):
            v = (u + (0 if i < 3 else .5) + .05 * (i % 3)) % 1
            if v < .56: y, z = -stride * (1 - 2 * v / .56), 0
            else: x = (v - .56) / .44; y, z = stride * (1 - 2 * sm(x)), lift * s_(x * math.pi)
            O[k + s] = (0, y, z); T[k + s] = -.35 * z / lift
        limbs(D, O, T)
    return f
def env(u, *k): return float(np.interp(u, [a for a, _ in k], [b for _, b in k]))
sm = lambda x: x * x * (3 - 2 * x)
def attack(u, t, D):   # rears up on its back limbs, then falls on you with both front hands
    a = sm(env(u, (0, 0), (.32, 1), (.42, 0), (1, 0))); g = sm(env(u, (.34, 0), (.45, 1), (.7, 1), (1, 0))); common(D, t, .45 * a - .2 * g); D['hips'] = (V((0, .12 * a - .3 * g, .1 * a - .12 * g)), rot(-.55 * a + .14 * g)); D['neck'] = rot(.25 * a - .2 * g); D['head'] = rot(.3 * a - .1 * g, .5 * s_(t * 34) * g * .4); D['jaw'] = rot(-.6 * a - .45 * g * (.5 + .5 * s_(t * 26))); q = env(u, (.75, 0), (.87, 1), (1, 0)) * .12
    limbs(D, {'aL': (.05 * a - .3 * g, -.25 * a - .5 * g, 1.15 * a + q), 'aR': (-.05 * a + .3 * g, -.2 * a - .45 * g, 1.3 * a + q), 'bL': (-.05 * g, -.3 * g, .55 * a + q), 'bR': (.05 * g, -.3 * g, .4 * a + q)}, {'aL': -.9 * a, 'aR': -.9 * a, 'bL': -.5 * a, 'bR': -.5 * a})
    for s in 'LR': D['a4' + s] = rot(-.7 * a + .3 * g)
def scream(u, t, D):
    g = sm(env(u, (.08, 0), (.25, 1), (.8, 1), (1, 0))); j = g * s_(t * 47); common(D, t, .4 * g + .06 * j, 2); D['hips'] = (V((0, .03 * g, .04 * g)), rot(-.18 * g + .012 * j)); D['neck'] = rot(-.1 * g, .05 * j); D['head'] = rot(.1 * g + .03 * j, g * TAU * 0 + .7 * g + .08 * j, 0); D['jaw'] = rot(-.7 * g + .05 * j); limbs(D, {'aL': (.1 * g, -.15 * g, .3 * g), 'aR': (-.1 * g, 0, 0)}, {'aL': -.5 * g}); D['a4L'] = rot(-.5 * g + .1 * j)
rig.clip('idle', 4, idle); rig.clip('walk', 1.2, gait(.16, .14, 1.2, .6)); rig.clip('run', .53, gait(.27, .2, .5333, 1.3)); rig.clip('attack', 1.8, attack, loop=False); rig.clip('scream', 2.2, scream, loop=False); log('clips')
if 'look' in sys.argv: look(A, OUT, NAME, [('front', 32, 1.45, 4.2, .62, 'idle', .5), ('back', 140, 1.5, 4.5, .55, 'walk', .4), ('close', 12, 1.15, 2.1, .72, 'idle', 1), ('attack', 48, .9, 5, .95, 'attack', .56), ('scream', -25, .8, 4.2, .7, 'scream', 1.2)][:3 if quick else 9], samples=16 if quick else 48)
if not quick: export(A, BO, NAME, OUT)
