"""Sculpting kit for the monsters: soft shapes -> fine sculpt -> flesh, bone and blood -> light game mesh, rig and animations.
Blender axes: z up, metres, every monster looks along -y (that is +z in the game)."""
import bpy, os, sys, math, time
import numpy as np
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from skimage.measure import marching_cubes
FPS = 30; T0 = time.time()
def log(*a): print('%5.1fs' % (time.time() - T0), *a, flush=True)
def norm(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
# ---------- noise ----------
def _h(i, s): return (np.sin(i[..., 0] * 127.1 + i[..., 1] * 311.7 + i[..., 2] * 74.7 + s * 17.3) * 43758.5453) % 1.0
def noise(p, k, s=0):
    p = np.asarray(p, float) * k + 100.; i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _h(i + np.array([a, b, c]), s) * abs(1 - a - f[..., 0]) * abs(1 - b - f[..., 1]) * abs(1 - c - f[..., 2])
    return r * 2 - 1
def fbm(p, k, s=0, o=4): return sum(noise(p, k * 2 ** j, s + j) * .5 ** j for j in range(o)) / 1.4
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- what things are made of: colour (linear), muscle strings, bone, slime, skin, roughness, blood ----------
MAT = {'skin': ((.25, .17, .135), 0, 0, 0, 1, .5, .12), 'dead': ((.19, .175, .145), 0, 0, 0, 1, .52, .1), 'pale': ((.3, .22, .19), 0, 0, 0, 1, .46, .12), 'meat': ((.27, .022, .016), 1, 0, 0, 0, .33, .35),
       'raw': ((.16, .009, .008), .5, 0, .4, 0, .25, .6), 'bone': ((.38, .3, .18), 0, 1, 0, 0, .5, .3), 'gut': ((.42, .15, .115), 0, 0, 1, 0, .2, .2), 'heart': ((.3, .018, .02), .35, 0, 1, 0, .2, .2),
       'lung': ((.4, .13, .125), 0, 0, 1, 0, .28, .22), 'liver': ((.13, .016, .012), 0, 0, 1, 0, .16, .1), 'fat': ((.5, .34, .13), 0, 0, 1, 0, .3, .3), 'tongue': ((.3, .035, .04), .2, 0, 1, 0, .2, .2), 'vein': ((.13, .012, .03), 0, 0, 1, 0, .2, .1), 'pit': ((.02, .002, .002), 0, 0, 0, 0, .5, .3)}
class Prim:
    def __init__(s, mat, bone, k, cut): s.mat, s.bone, s.k, s.cut = mat, bone, k, cut
class Seg(Prim):   # a rounded cone from a to b; sq squashes it sideways
    def __init__(s, a, b, ra, rb, *r): super().__init__(*r); s.a, s.b, s.ra, s.rb = np.array(a, float), np.array(b, float), ra, rb; m = max(ra, rb); s.lo = np.minimum(s.a, s.b) - m; s.hi = np.maximum(s.a, s.b) + m
    def t(s, p): d = s.b - s.a; return np.clip(((p - s.a) @ d) / max(d @ d, 1e-9), 0, 1)
    def d(s, p): t = s.t(p); return np.linalg.norm(p - s.a - t[..., None] * (s.b - s.a), axis=-1) - s.ra - (s.rb - s.ra) * t
    def loc(s, p):
        d = s.b - s.a; L = np.linalg.norm(d); d = d / max(L, 1e-9); q = p - s.a; h = q @ d; return norm(q - h[:, None] * d) * .5 * (s.ra + s.rb) + d * h[:, None] * .1
class Ell(Prim):   # an egg; R turns it, ax is the way its muscle strings run
    def __init__(s, c, r, R, ax, *q): super().__init__(*q); s.c, s.r, s.R, s.ax = np.array(c, float), np.array(r, float), np.array(R), np.array(ax, float); e = np.sqrt((s.R ** 2) @ (s.r ** 2)); s.lo, s.hi = s.c - e, s.c + e
    def d(s, p): q = (p - s.c) @ s.R; k0 = np.linalg.norm(q / s.r, axis=-1); k1 = np.linalg.norm(q / s.r ** 2, axis=-1); return np.where(k0 < 1e-4, -s.r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
    def loc(s, p): q = p - s.c; h = q @ s.ax; return q - s.ax * h[:, None] * .9
def catmull(P, n):
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; O = []
    for i in range(1, len(P) - 2):
        for k in range(n): t = k / n; a, b, c, d = P[i - 1:i + 3]; O.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return O + [P[-2]]
class Part:
    """One lump of monster, cut from a grid of its own. add order matters: cuts only go through what is already there."""
    def __init__(s, name, res, tris, flay=None, uv=1., rough=1., only=None): s.name, s.res, s.tris, s.flay, s.uv, s.P, s.X, s.bump, s.smooth = name, res, tris, flay, uv, [], None, rough, .025
    def _p(s, p): p = np.array(p, float); return p if s.X is None else np.array(s.X @ V(p))
    def _s(s): return 1 if s.X is None else s.X.to_scale().x
    def seg(s, pts, mat='skin', bone='hips', k=.03, cut=False, n=0):
        """pts: [((x,y,z), r), ...]; n smooths the path; bone may be a list along the path"""
        if n: C = catmull([(*p, r) for p, r in pts], n); pts = [(c[:3], max(.0015, c[3])) for c in C]
        q = s._s(); N = len(pts) - 1
        for i, ((a, ra), (b, rb)) in enumerate(zip(pts, pts[1:])): s.P.append(Seg(s._p(a), s._p(b), ra * q, rb * q, mat, bone if isinstance(bone, str) else bone[min(len(bone) - 1, int(i / N * len(bone)))], k * q, cut))
    def ell(s, c, r, mat='skin', bone='hips', k=.03, cut=False, rot=(0, 0, 0), ax=(0, 0, 1)):
        R = M.Rotation(rot[2], 3, 'Z') @ M.Rotation(rot[1], 3, 'Y') @ M.Rotation(rot[0], 3, 'X'); q = s._s(); ax = V(ax)
        if s.X is not None: W = s.X.to_quaternion().to_matrix(); R = W @ R; ax = W @ ax
        s.P.append(Ell(s._p(c), np.array(r) * q, R, ax.normalized(), mat, bone, k * q, cut))
    def field(s):
        h = s.res; lo = np.min([p.lo for p in s.P if not p.cut], 0) - 4 * h; hi = np.max([p.hi for p in s.P if not p.cut], 0) + 4 * h; n = np.ceil((hi - lo) / h).astype(int) + 1; D = np.full(n, 1., 'f')
        for p in s.P:
            m = p.k + 3 * h; a = np.maximum(((p.lo - m - lo) / h).astype(int), 0); b = np.minimum(((p.hi + m - lo) / h).astype(int) + 2, n)
            if (b <= a).any(): continue
            g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(a[i], b[i]) for i in range(3)], indexing='ij'), -1); e = p.d(g); z = (slice(a[0], b[0]), slice(a[1], b[1]), slice(a[2], b[2])); d = D[z]; k = max(p.k, 1e-5)
            if p.cut: q = np.maximum(k - np.abs(d + e), 0) / k; D[z] = np.maximum(d, -e) + q * q * k / 4
            else: q = np.maximum(k - np.abs(d - e), 0) / k; D[z] = np.minimum(d, e) - q * q * k / 4
        v, f, _, _ = marching_cubes(D, 0., spacing=(h,) * 3); return v + lo, f
    def attrs(s, p, bones=None):
        """what is at each point: material mix, muscle direction, bone weights"""
        n = len(p); best = np.full(n, 1e3); near = []
        for q in s.P:
            m = .05; i = np.nonzero(((p > q.lo - m) & (p < q.hi + m)).all(1))[0]
            if len(i): d = np.abs(q.d(p[i])) + (0 if not q.cut else -.002); best[i] = np.minimum(best[i], d); near.append((q, i, d))
        A = np.zeros((n, 9)); L = np.zeros((n, 3)); W = np.zeros((n, len(bones or []))); S = np.zeros(n)
        for q, i, d in near:
            w = np.exp(-(d - best[i]) / .0045); c, *r = MAT[q.mat]; A[i] += w[:, None] * np.array([*c, *r]); S[i] += w; e = d - best[i] < 1e-7; L[i[e]] = q.loc(p[i[e]])
            if bones and not q.cut: b = bones.index(q.bone); W[i, b] = np.maximum(W[i, b], np.exp(-(d - best[i]) / s.smooth))
        A /= np.maximum(S, 1e-9)[:, None]; return A, L, W
class Hard:
    """teeth, claws and splinters: bent spikes, each tied to one bone"""
    def __init__(s, name, uv=1.5): s.name, s.uv, s.v, s.f, s.c, s.b, s.X, s.bone = name, uv, [], [], [], [], None, 1.   # bone 0: hair, no yellow stains
    def spike(s, p, d, r, bone, bend=(0, 0, 0), n=6, seg=3, tip=(.55, .46, .3), root=(.2, .02, .012), blunt=0.):
        p, d, bend = V(p), V(d), V(bend)
        if s.X is not None: q = s.X.to_quaternion(); k = s.X.to_scale().x; p = s.X @ p; d = q @ d * k; bend = q @ bend * k; r *= k
        x = d.orthogonal().normalized(); y = d.normalized().cross(x); o = len(s.v)
        for j in range(seg):
            t = j / seg; c = p + d * t + bend * t * t; w = r * ((1 - t) ** .75 * (1 - blunt) + blunt * (1 - .25 * t))
            for i in range(n): a = i / n * math.tau; s.v.append(c + (x * math.cos(a) + y * math.sin(a)) * w); s.c.append([root[z] + (tip[z] - root[z]) * min(1, t * 1.8) for z in range(3)]); s.b.append(bone)
        s.v.append(p + d + bend); s.c.append(tip); s.b.append(bone)
        for j in range(seg - 1):
            for i in range(n): s.f.append([o + j * n + i, o + j * n + (i + 1) % n, o + j * n + n + (i + 1) % n, o + j * n + n + i])
        for i in range(n): s.f.append([o + (seg - 1) * n + i, o + (seg - 1) * n + (i + 1) % n, o + seg * n])
    def ball(s, c, r, bone, look=(0, -1, 0), iris=(.5, .02, .01), white=(.004, .0012, .001), n=10):
        c, look = V(c), V(look).normalized()
        if s.X is not None: c = s.X @ c; look = s.X.to_quaternion() @ look; r *= s.X.to_scale().x
        x = look.orthogonal().normalized(); y = look.cross(x); o = len(s.v); J = [0, .12, .24, .3, .5, .62, .9, 1.3, 2., 2.6]
        for a in J:
            for i in range(n): b = i / n * math.tau; s.v.append(c + (look * math.cos(a) + (x * math.cos(b) + y * math.sin(b)) * math.sin(a)) * r); s.c.append(iris if a < .27 else white if a < 1 else (.012, .002, .001)); s.b.append(bone)
        for j in range(len(J) - 1):
            for i in range(n): s.f.append([o + j * n + n + i, o + j * n + n + (i + 1) % n, o + j * n + (i + 1) % n, o + j * n + i])
# ---------- a rotten head. units: a real skull, face to -y; X puts it where it goes ----------
def head(P, H, E, X, hb='head', jb='jaw', gape=.6, seed=1, half=1, mat='skin', long=1., eyes=True, teeth=1., tongue=True, iris=(1., .1, .02), skull=True):
    """half: which side still has its face (1, -1 or 0 for none, 2 for both). P: Part, H: teeth, E: eyes"""
    r = np.random.default_rng(seed); P.X = H.X = E.X = X; B = 'bone' if skull else mat; k = .012
    P.ell((0, .022, .05), (.076, .098, .083), B, hb, k); P.ell((0, -.045, -.02), (.054, .052, .07), B, hb, .02); P.ell((0, -.066, -.056), (.036, .037, .03), B, hb, .015)
    P.seg([((-.062, -.056, .034), .013), ((-.03, -.085, .036), .0135), ((0, -.083, .026), .011), ((.03, -.085, .036), .0135), ((.062, -.056, .034), .013)], B, hb, .012, n=3)
    for q in (-1, 1):
        P.seg([((q * .028, -.082, -.03), .010), ((q * .058, -.056, -.024), .0125), ((q * .07, -.012, -.014), .009), ((q * .072, .03, -.006), .007)], B, hb, .01, n=3)
        P.ell((q * .078, -.035, .012), (.016, .034, .036), 'raw', hb, .012, True); P.ell((q * .056, -.03, -.055), (.02, .035, .028), 'raw', hb, .014, True)
        P.ell((q * .031, -.092, .006), (.0215, .036, .0185), 'pit', hb, .007, True, rot=(0, q * .25, 0)); P.ell((q * .0065, -.108, -.024), (.0065, .026, .017), 'pit', hb, .004, True, rot=(0, -q * .3, 0))
    P.ell((0, -.05, -.094), (.034, .055, .017), 'pit', hb, .01, True)
    for a in range(4): t = r.uniform(-1, 1); P.seg([((t * .07, -.05 + .02 * r.random(), .09 + .02 * r.random()), .0015), ((t * .06 + .01, -.01, .125), .0015), ((t * .05, .04, .135), .001)], 'pit', hb, .003, True, n=3)   # cracks
    if half:
        for q in ((-1, 1) if half == 2 else (half,)):   # what is left of the face, hanging over the skull
            P.ell((q * .03, .025, .055), (.057, .1, .087), mat, hb, .008); P.ell((q * .043, -.045, -.022), (.031, .044, .052), mat, hb, .012)
            P.ell((q * .031, -.094, .006), (.019, .03, .0125), 'pit', hb, .006, True, rot=(0, q * .3, 0)); P.seg([((q * .012, -.101, .0245), .0075), ((q * .034, -.1, .031), .0085), ((q * .056, -.078, .022), .008)], mat, hb, .008, n=3); P.seg([((q * .014, -.1, -.013), .005), ((q * .034, -.1, -.0165), .006), ((q * .055, -.076, -.006), .006)], mat, hb, .007, n=3)
            P.ell((q * .083, .012, -.005), (.007, .02, .029), mat, hb, .008)   # ear stub
            P.seg([((q * .045, -.07, -.05), .009), ((q * .05, -.062, -.085), .007), ((q * .049, -.058, -.108 - .03 * r.random()), .003)], mat, hb, .01, n=3)
    J = M.Translation((0, .005, -.035)) @ M.Rotation(gape, 4, 'X') @ M.Translation((0, -.005, .035)); g = lambda x, y, z: tuple(J @ V((x, y, z * long if z < -.06 else z)))
    U = [((q * .066, .008, -.03), (q * .063, .004, -.085), (q * .047, -.035, -.118), (q * .024, -.078, -.128)) for q in (-1, 1)]; W = [g(*p) for p in U[0]] + [g(0, -.09, -.13)] + [g(*p) for p in U[1][::-1]]
    P.seg([(p, a) for p, a in zip(W, (.009, .013, .0125, .0125, .015, .0125, .0125, .013, .009))], B, jb, .012, n=4)
    P.seg([(g(0, -.02, -.112), .014), (g(0, -.06, -.12), .02)], 'raw', jb, .02); P.seg([(g(q * .03, -.02, -.112), .01) for q in (-1, 0, 1)], 'raw', jb, .025)
    for q in (-1, 1):   # sinew that still holds the jaw
        for j in range(4): u = .02 + .016 * j; a = np.array((q * (.066 - .004 * j), -u * .9, -.024)); b = np.array(g(q * (.061 - .005 * j), -u * .75, -.098)); m = (a + b) / 2 + r.normal(0, .004, 3); P.seg([(a, .0055), (m, .0028), (b, .0055)], ('meat', 'raw')[j % 2], [hb, jb], .008, n=3)
        if half in (q, 2): P.seg([(g(*p), a) for p, a in zip(U[(q + 1) // 2], (.012, .017, .0165, .016))], mat, jb, .008, n=3)
    if tongue: t = [g(0, -.02, -.1), g(.004, -.07, -.098), g(.012, -.115, -.107), g(.018, -.145, -.15), g(.01, -.15, -.2), g(.02, -.158, -.235)]; P.seg([(p, a) for p, a in zip(t, (.016, .017, .015, .0125, .009, .004))], 'tongue', jb if isinstance(tongue, bool) else [jb, tongue], .006, n=4)
    for j in range(15):   # top and bottom teeth, long and crooked
        t = (j / 14 - .5) * 2.9; x, y = math.sin(t) * .034, -.052 - math.cos(t) * .047; L = r.uniform(.014, .03) * teeth * (1.35 if j in (4, 10) else 1); H.spike((x, y, -.071), (x * .15 + r.normal(0, .002), -.004, -L), .0052, hb, (0, .004, 0))
        x, y = math.sin(t) * .037, -.045 - math.cos(t) * .05; L = r.uniform(.012, .026) * teeth; p = V(g(x, y, -.116)); d = J.to_quaternion() @ V((x * .12 + r.normal(0, .002), -.003, L)); H.spike(p, d, .005, jb, (0, .003, 0))
    if eyes:
        for q in (-1, 1): E.ball((q * .031, -.071, .006), .0135 if half in (q, 2) else .012, hb, (q * -.08, -1, -.02), iris)
    P.X = H.X = E.X = None

def hand(P, H, w, d, up, bones, size=1., mat='skin', claws=.07, n=4, bare=()):
    """w: wrist, d: the way it points, up: the back of the hand; bones: (hand, fingers)"""
    w, d = V(w), V(d).normalized(); up = V(up); up = (up - d * up.dot(d)).normalized(); x = d.cross(up); a = lambda i, j, k: tuple(w + (x * i + d * j + up * k) * size)
    P.ell(a(0, .035, 0), np.array((.04, .04, .03)) * size, mat, bones[0], .025 * size)
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, n - 1); m = 'bone' if i in bare else mat; L = 1 - .5 * abs(u); q = a(u * .1, .075, .004)
        P.seg([(a(u * .06, .03, 0), .02 * size), (q, .0165 * size)], mat, bones[0], .014 * size); P.seg([(q, .016 * size), (a(u * .15, .075 + .07 * L, .024), .0125 * size), (a(u * .17, .075 + .135 * L, -.004), .0105 * size)], m, bones[1], .009 * size, n=3)
        if claws: H.spike(a(u * .17, .07 + .135 * L, -.002), tuple((d * .8 - up * .5 + x * u * .2) * claws * size), .0098 * size, bones[1], tuple(up * -.3 * claws * size), 6, 3, (.12, .09, .06), (.3, .16, .08))
    P.seg([(a(.035, .02, 0), .018 * size), (a(.08, .06, -.01), .013 * size), (a(.085, .105, -.025), .01 * size)], mat, bones[0], .014 * size, n=3)
    if claws: H.spike(a(.085, .1, -.024), tuple((d * .8 - up * .5) * claws * size), .0095 * size, bones[0], (0, 0, 0), 6, 3, (.12, .09, .06), (.3, .16, .08))
# ---------- from sculpt to game mesh ----------
def pick(*o):
    bpy.ops.object.select_all(action='DESELECT')
    for q in o: q.select_set(True)
    bpy.context.view_layer.objects.active = o[-1]
def mesh(name, v, f):
    me = bpy.data.meshes.new(name); f = np.asarray(f) if not isinstance(f, list) else f; me.from_pydata([tuple(x) for x in v], [], f if isinstance(f, list) else f.tolist()); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def attr(o, n, a): d = o.data.attributes.new(n, 'FLOAT_VECTOR', 'POINT'); d.data.foreach_set('vector', np.asarray(a, 'f').ravel())
def flesh(blood):
    """the surface everything is baked from: skin pores and veins, muscle strings, slime, chipped bone, wet blood"""
    m = bpy.data.materials.new('flesh'); m.use_nodes = True; T = m.node_tree; N = T.nodes; N.clear(); L = T.links.new
    def at(n): a = N.new('ShaderNodeAttribute'); a.attribute_name = n; s = N.new('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'], s.inputs[0]); return a.outputs['Vector'], *s.outputs
    def ma(op, a, b=None, c=None, cl=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = cl
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def rng(x, a, b): return ma('DIVIDE', ma('SUBTRACT', x, a), b - a, cl=True)
    def mix(f, a, b, mode='MIX'):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
        for i, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif isinstance(x, tuple): n.inputs[i].default_value = (*x, 1)
            else: L(x, n.inputs[i])
        return n.outputs[2]
    pos = N.new('ShaderNodeNewGeometry').outputs['Position']
    def noi(k, v=pos, det=4, dis=0.): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = k; n.inputs['Detail'].default_value = det; n.inputs['Distortion'].default_value = dis; L(v, n.inputs['Vector']); return n.outputs[0]
    def vor(k, f='F1', v=pos): n = N.new('ShaderNodeTexVoronoi'); n.feature = f; n.inputs['Scale'].default_value = k; L(v, n.inputs['Vector']); return n.outputs['Distance']
    col, *_ = at('Col'); _, fib, bone, slick = at('Kind'); _, skin, rough, blo = at('Kind2'); loc, *_ = at('Loc'); _, ao, edge, _ = at('Aux')
    n1 = noi(9); n2 = noi(38, det=5); n3 = noi(170, det=3); fn = noi(135, loc, 3, .3); fn2 = noi(45, loc, 2)
    wob = N.new('ShaderNodeVectorMath'); wob.operation = 'ADD'; L(pos, wob.inputs[0]); nn = N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 14; nn.inputs['Detail'].default_value = 3; L(pos, nn.inputs['Vector']); sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = .09; L(nn.outputs['Color'], sc.inputs[0]); L(sc.outputs[0], wob.inputs[1]); w = wob.outputs[0]
    ve = vor(9, 'DISTANCE_TO_EDGE', w); ve2 = vor(26, 'DISTANCE_TO_EDGE', w); vein = ma('MULTIPLY', ma('SUBTRACT', 1., rng(ve, .0, .045)), rng(n1, .36, .56)); vein2 = ma('MULTIPLY', ma('SUBTRACT', 1., rng(ve2, 0., .06)), rng(noi(6), .42, .6))
    pores = vor(150, 'F1'); wr = vor(60, 'DISTANCE_TO_EDGE', w)
    c = mix(1., col, ma('MULTIPLY_ADD', n2, .8, .6), 'MULTIPLY'); c = mix(ma('MULTIPLY', rng(n1, .45, .75), .6), c, mix(1., c, (.62, .36, .4), 'MULTIPLY'))
    c = mix(ma('MULTIPLY', skin, ma('MULTIPLY', vein, .75)), c, (.07, .03, .06)); c = mix(ma('MULTIPLY', skin, ma('MULTIPLY', vein2, .5)), c, (.2, .03, .035)); c = mix(ma('MULTIPLY', skin, ma('MULTIPLY', rng(noi(5, det=6), .55, .72), .7)), c, (.12, .075, .06))
    c = mix(ma('MULTIPLY', fib, ma('MULTIPLY', rng(fn, .53, .7), .55)), c, (.48, .2, .15)); c = mix(ma('MULTIPLY', fib, rng(fn, .47, .33)), c, (.055, .003, .004)); c = mix(ma('MULTIPLY', fib, ma('MULTIPLY', rng(fn2, .6, .7), .45)), c, (.5, .36, .26))
    c = mix(ma('MULTIPLY', slick, ma('MULTIPLY', vein2, .8)), c, (.16, .008, .018)); c = mix(ma('MULTIPLY', slick, ma('MULTIPLY', rng(n2, .52, .7), .35)), c, (.5, .3, .2))
    c = mix(ma('MULTIPLY', bone, ma('MULTIPLY', rng(n1, .42, .7), .75)), c, (.2, .1, .045)); c = mix(ma('MULTIPLY', bone, ma('MULTIPLY', rng(n3, .56, .7), .5)), c, (.09, .04, .02))
    c = mix(ma('MULTIPLY', edge, .85), c, (.2, .008, .008))
    # blood pools in the creases and runs down
    st = N.new('ShaderNodeMapping'); st.inputs['Scale'].default_value = (1, 1, .16); L(pos, st.inputs['Vector']); run = noi(34, st.outputs[0], 3, .2); spl = noi(11, det=7)
    b = ma('ADD', ma('MULTIPLY', blo, .75), ma('ADD', ma('MULTIPLY', ma('SUBTRACT', 1., ao), .3), ma('ADD', ma('MULTIPLY', run, .55), ma('MULTIPLY', spl, .75)))); b = rng(b, 1.16 - blood, 1.23 - blood)
    c = mix(ma('MULTIPLY', b, .9), c, mix(rng(n2, .35, .65), (.075, .002, .002), (.17, .004, .003))); c = mix(1., c, ma('MULTIPLY_ADD', ao, .9, .1), 'MULTIPLY')
    ro = ma('ADD', rough, ma('MULTIPLY', ma('SUBTRACT', n2, .5), .35)); ro = ma('ADD', ma('MULTIPLY', ro, ma('SUBTRACT', 1., b)), ma('MULTIPLY', b, .22), cl=True)
    H = [(skin, pores, .35), (skin, rng(wr, 0, .12), .35), (skin, vein, .7), (skin, n2, .5), (fib, fn, 1.7), (fib, fn2, 1.1), (slick, vein2, .7), (slick, n2, .8), (bone, n3, .35), (bone, n2, .8)]; h = None
    for k, x, g in H: e = ma('MULTIPLY', ma('MULTIPLY', k, x), g); h = e if h is None else ma('ADD', h, e)
    h = ma('MULTIPLY', h, ma('SUBTRACT', 1., ma('MULTIPLY', b, .45))); h = ma('ADD', h, ma('MULTIPLY', b, .3))
    bu = N.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .0055; bu.inputs['Strength'].default_value = 1; L(h, bu.inputs['Height'])
    d = N.new('ShaderNodeBsdfDiffuse'); L(bu.outputs[0], d.inputs['Normal']); e1, e2 = N.new('ShaderNodeEmission'), N.new('ShaderNodeEmission'); L(c, e1.inputs[0]); L(ro, e2.inputs[0]); out = N.new('ShaderNodeOutputMaterial')
    return m, {'nor': lambda: L(d.outputs[0], out.inputs[0]), 'col': lambda: L(e1.outputs[0], out.inputs[0]), 'rgh': lambda: L(e2.outputs[0], out.inputs[0])}
def build(name, parts, hards, eyes, bones, out, blood=.1, size=2048, quick=False):
    """bones: name -> (head, tail, parent)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.render.fps = FPS; names = list(bones); mat, use = flesh(blood); pairs = []; size = 1024 if quick else size
    for P in parts:
        if quick: P.res *= 1.6
        v, f = P.field(); o = mesh(P.name + '_hi', v, f); n = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('normal', n); n = n.reshape(-1, 3); A, Lo, _ = P.attrs(v); edge = np.zeros(len(v)); sk = A[:, 6].copy()
        if P.flay is not None:   # skin torn off: the muscle under it lies a little deeper
            fl = np.clip(P.flay(v), -1, 1); g = step(-.035, .035, fl) * (sk > .5); edge = np.exp(-(fl / .07) ** 2) * (sk > .5); m = MAT['meat']; A = A * (1 - g[:, None]) + g[:, None] * np.array([*m[0], *m[1:]]); v = v - n * (.007 * P.bump * g - .003 * P.bump * edge)[:, None]
        v = v + n * (P.bump * (.0035 * fbm(v, 22, 3) + .0045 * A[:, 3] * noise(Lo, 70, 5) + .002 * A[:, 5] * noise(v, 40, 8)))[:, None]
        o.data.vertices.foreach_set('co', v.astype('f').ravel()); o.data.update(); o.data.shade_smooth(); attr(o, 'Col', A[:, :3]); attr(o, 'Kind', A[:, 3:6]); attr(o, 'Kind2', A[:, 6:9]); attr(o, 'Loc', Lo); o.data.materials.append(mat); o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); o['e'] = 1; pairs.append([P, o, None, edge]); log(P.name, len(v))
    for H in hards:
        o = mesh(H.name + '_hi', H.v, H.f); o.data.shade_smooth(); n = len(H.v); attr(o, 'Col', H.c); attr(o, 'Kind', np.tile((0, H.bone, 0), (n, 1))); attr(o, 'Kind2', np.tile((0, .28, .15), (n, 1))); attr(o, 'Loc', np.zeros((n, 3))); o.data.materials.append(mat); o.data.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); pairs.append([H, o, None, np.zeros(n)])
    w = bpy.data.worlds.new('w'); S.world = w; w.light_settings.distance = .3; S.cycles.samples = 12 if quick else 40; S.render.bake.target = 'VERTEX_COLORS'; pick(*[p[1] for p in pairs]); bpy.ops.object.bake(type='AO'); S.render.bake.target = 'IMAGE_TEXTURES'
    for P, o, _, edge in pairs: a = np.empty(len(o.data.vertices) * 4, 'f'); o.data.color_attributes['AO'].data.foreach_get('color', a); ao = np.clip(a[::4], 0, 1) ** 1.3; attr(o, 'Aux', np.stack([ao, edge, ao], 1))
    log('ao')
    for p in pairs:
        P, o = p[:2]; l = o.copy(); l.data = o.data.copy(); l.name = P.name; S.collection.objects.link(l); l.data.materials.clear()
        for a in ('Col', 'Kind', 'Kind2', 'Loc', 'Aux', 'AO'): l.data.attributes.remove(l.data.attributes[a])
        if isinstance(P, Part): pick(l); l.data.calc_loop_triangles(); d = l.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, P.tris / len(l.data.loop_triangles)); bpy.ops.object.modifier_apply(modifier='d')
        p[2] = l
    los = [p[2] for p in pairs]; pick(*los); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=0.); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for P, _, l, _ in pairs: u = l.data.uv_layers[0].data; a = np.empty(len(u) * 2, 'f'); u.foreach_get('uv', a); u.foreach_set('uv', a * P.uv)
    pick(*los); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0025, rotate=True, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT'); log('uv')
    fm = bpy.data.materials.new(name); fm.use_nodes = True; T = fm.node_tree; bs = next(n for n in T.nodes if n.type == 'BSDF_PRINCIPLED'); im = {}
    for k in ('col', 'nor', 'rgh'): i = bpy.data.images.new(name + '_' + k, size, size); i.colorspace_settings.name = 'sRGB' if k == 'col' else 'Non-Color'; t = T.nodes.new('ShaderNodeTexImage'); t.image = i; im[k] = t
    B = S.render.bake; B.use_selected_to_active = True; B.margin = 6; B.cage_extrusion = .012; B.max_ray_distance = .03
    for l in los: l.data.materials.append(fm)
    for k in ('nor', 'col', 'rgh'):
        use[k](); T.nodes.active = im[k]; S.cycles.samples = 4 if k == 'nor' else 2
        for i, (_, h, l, _) in enumerate(pairs):
            for q in pairs: q[1].hide_render = q[1] is not h; q[2].hide_render = q[2] is not l
            pick(h, l); B.use_clear = i == 0; bpy.ops.object.bake(type='NORMAL' if k == 'nor' else 'EMIT')
        log('baked', k)
    L = T.links.new; L(im['col'].outputs[0], bs.inputs['Base Color']); s = T.nodes.new('ShaderNodeSeparateColor'); L(im['rgh'].outputs[0], s.inputs[0]); L(s.outputs[1], bs.inputs['Roughness']); q = T.nodes.new('ShaderNodeNormalMap'); L(im['nor'].outputs[0], q.inputs['Color']); L(q.outputs[0], bs.inputs['Normal']); bs.inputs['Metallic'].default_value = 0
    for _, h, l, _ in pairs: bpy.data.objects.remove(h); l.hide_render = False
    # eyes keep a material of their own so the game can make them glow
    if eyes.v:
        e = mesh(name + '_eyes', eyes.v, eyes.f); e.data.shade_smooth(); u = e.data.uv_layers.new(name='UVMap'); C = [tuple(c) for c in eyes.c]; pal = sorted(set(C)); im2 = bpy.data.images.new(name + '_eye', 16 * len(pal), 16); px = np.ones((16, 16 * len(pal), 4), 'f')
        for i, c in enumerate(pal): px[:, i * 16:i * 16 + 16, :3] = np.array(c) ** (1 / 2.2)
        im2.pixels.foreach_set(px.ravel()); im2.update(); im2.pack()
        for lp in e.data.loops: u.data[lp.index].uv = ((pal.index(C[lp.vertex_index]) + .5) / len(pal), .5)
        em = bpy.data.materials.new(name + '_eyes'); em.use_nodes = True; eb = next(n for n in em.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); t = em.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im2; em.node_tree.links.new(t.outputs[0], eb.inputs['Base Color']); em.node_tree.links.new(t.outputs[0], eb.inputs['Emission Color']); eb.inputs['Emission Strength'].default_value = 3; eb.inputs['Roughness'].default_value = .08; e.data.materials.append(em); em.use_backface_culling = fm.use_backface_culling = True; pairs.append([eyes, None, e, None])
    ad = bpy.data.armatures.new(name); A = bpy.data.objects.new(name, ad); S.collection.objects.link(A); pick(A); bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p) in bones.items(): e = ad.edit_bones.new(n); e.head = h; e.tail = t; e.parent = ad.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT')
    for P, _, l, _ in pairs:
        n = len(l.data.vertices); G = {b: l.vertex_groups.new(name=b) for b in names}
        if isinstance(P, Part):
            p = np.empty(n * 3, 'f'); l.data.vertices.foreach_get('co', p); _, _, W = P.attrs(p.reshape(-1, 3).astype(float), names); W[W.sum(1) < 1e-3, 0] = 1; o4 = np.argsort(-W, 1)[:, :4]
            for i in range(n):
                w = W[i, o4[i]]; w = np.where(w < .03 * w.max(), 0, w); w = w / w.sum()
                for j, x in zip(o4[i], w):
                    if x: G[names[j]].add([i], float(x), 'REPLACE')
        else:
            assert n == len(P.b), P.name
            for b in set(P.b): G[b].add([i for i, x in enumerate(P.b) if x == b], 1, 'REPLACE')
    los = [p[2] for p in pairs]; ey = [l for l in los if l.name.endswith('_eyes')]; body = [l for l in los if l not in ey]
    pick(*body); bpy.ops.object.join(); body = bpy.context.view_layer.objects.active; body.name = name + '_body'
    for o in [body] + ey: o.parent = A; o.modifiers.new('a', 'ARMATURE').object = A
    body.data.calc_loop_triangles(); log(name, 'triangles', len(body.data.loop_triangles)); return A, body

# ---------- animation: poses are turns in the monster's own space, with feet and hands pinned by two-bone reach ----------
def rot(x=0, y=0, z=0): return (Q((0, 0, 1), z) @ Q((0, 1, 0), y) @ Q((1, 0, 0), x)).to_matrix().to_4x4()
class Rig:
    def __init__(s, A, bones): s.A, s.B, s.n = A, bones, list(bones); s.rest = {b.name: b.matrix_local.copy() for b in A.data.bones}
    def clip(s, name, secs, pose, every=2, loop=True):
        """pose(u, t, D): fill D[bone] with a 4x4 turn (or a call that makes one from the parent's matrix); u runs 0 to 1"""
        A = s.A; A.animation_data_create(); act = bpy.data.actions.new(name); A.animation_data.action = act; n = int(secs * FPS / every) * every; last = {}
        for f in range(0, n + 1, every):
            D = {}; pose((f % n if loop else f) / n, f / FPS, D); X = {}
            for b in s.n:
                h, t, p = s.B[b]; up = X[p] if p else M(); d = D.get(b, M())
                if callable(d): d = d(up, X)
                mv, d = d if isinstance(d, tuple) else (V((0, 0, 0)), d); H = M.Translation(V(h)); d = M.Translation(mv) @ H @ d @ H.inverted(); X[b] = up @ d; q = A.pose.bones[b]; q.rotation_mode = 'QUATERNION'; l, r, c = (s.rest[b].inverted() @ d @ s.rest[b]).decompose()
                if b in last and last[b].dot(r) < 0: r.negate()
                last[b] = r.copy(); q.location, q.rotation_quaternion, q.scale = l, r, c
                for k in ('location', 'rotation_quaternion', 'scale'): q.keyframe_insert(k, frame=f)
        t = A.animation_data.nla_tracks.new(); t.name = name; z = t.strips.new(name, 0, act); A.animation_data.action = None; t.mute = True; return act
    def reach(s, D, a, b, end, goal, c=None, turn=None):
        """bend bones a and b so the end of b gets to goal; c (hand or foot) keeps its angle to the ground"""
        ha, hb = V(s.B[a][0]), V(s.B[b][0]); f = V(s.B[b][1]); box = {}
        def A(up, X):
            g = up.inverted() @ V(goal); u, v = ha - hb, f - hb; L = min(max((g - ha).length, abs(u.length - v.length) + .02), (u.length + v.length) * .998); now = u.angle(v); want = math.acos(max(-1, min(1, (u.length_squared + v.length_squared - L * L) / (2 * u.length * v.length)))); ax = u.cross(v).normalized(); box['b'] = Q(ax, want - now)
            e = hb + box['b'] @ v; return (e - ha).rotation_difference(g - ha).to_matrix().to_4x4()
        D[a] = A; D[b] = lambda up, X: box['b'].to_matrix().to_4x4()
        if c: D[c] = lambda up, X: up.to_quaternion().inverted().to_matrix().to_4x4() @ (turn or M())
def export(A, body, name, out, lite=16000):
    def go(f, q):
        bpy.ops.object.select_all(action='DESELECT'); A.select_set(True); [c.select_set(True) for c in A.children]; bpy.context.view_layer.objects.active = A
        bpy.ops.export_scene.gltf(filepath=os.path.join(out, f), export_format='GLB', use_selection=True, export_image_format='JPEG', export_image_quality=q, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_frame_step=2, export_optimize_animation_size=True, export_vertex_color='NONE', export_def_bones=False); log(f, os.path.getsize(os.path.join(out, f)) // 1024, 'KB')
    go(name + '.glb', 88)
    m = body.modifiers.new('l', 'DECIMATE'); m.ratio = lite / len(body.data.loop_triangles); body.modifiers.move(len(body.modifiers) - 1, 0); pick(body); bpy.ops.object.modifier_apply(modifier='l')
    for i in bpy.data.images:
        if i.size[0] >= 1024: i.scale(1024, 1024)
    go(name + '_lite.glb', 82)
def look(A, out, name, views, h=1.3, dist=4.2, size=(700, 900), samples=24, pose=None):
    """studio pictures; views: (label, angle, height, distance, look-at height, clip, seconds)"""
    S = bpy.context.scene; w = bpy.data.worlds.new('v'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .014, .018, 1); S.render.resolution_x, S.render.resolution_y = size; S.cycles.samples = samples; S.cycles.use_denoising = True; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .6
    c = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', c); S.collection.objects.link(C); S.camera = C; c.lens = 45; bpy.ops.mesh.primitive_plane_add(size=30); g = bpy.context.object; gm = bpy.data.materials.new('g'); gm.use_nodes = True; b = next(n for n in gm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.03, .028, .027, 1); b.inputs['Roughness'].default_value = .35; g.data.materials.append(gm)
    P = bpy.data.objects.new('p', None); S.collection.objects.link(P)
    for p, e, col, r in (((-1.8, -2.6, 3.2), 230, (1, .93, .82), .35), ((2.6, -1, 1.2), 60, (1, .25, .16), .5), ((1.2, 2.6, 2.8), 240, (.6, .78, 1), .4), ((-2.6, 1.6, 1.6), 90, (.6, .8, 1), .4)): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; q = bpy.data.objects.new('l', l); q.location = p; q.parent = P; S.collection.objects.link(q)
    for lab, a, z, d, lz, clip, sec in views:
        for t in A.animation_data.nla_tracks: t.mute = t.name != clip
        S.frame_set(int(sec * FPS)); a = math.radians(a); C.location = (math.sin(a) * d, -math.cos(a) * d, z); P.rotation_euler.z = a; C.rotation_euler = (V((0, 0, lz)) - C.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.join(out, f'{name}_{lab}.png'); bpy.ops.render.render(write_still=True)
    log('pictures')
