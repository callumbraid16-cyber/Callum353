"""The sandbox's own map: a sunny valley to build in, with trees and towers to climb, a rope bridge, a lake and islands in the sky.
Run: python3 fetch.py KITS && python3 sandbox.py KITS OUT [quick]  -> sandbox.glb, sandlight.webp, sandbox.json. Metres, +y is north."""
import bpy, bmesh, sys, os, math, random, json, time
import numpy as np
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
from PIL import Image
KITS, OUT = map(os.path.abspath, sys.argv[1:3]); QUICK = 'quick' in sys.argv; TMP = os.path.join(KITS, 'made'); os.makedirs(TMP, exist_ok=True)
R = random.Random(4); tau = math.tau; RANGE = 6.; HALF = 64
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
# ---------- pictures and materials ----------
def tex(src, out, f=None, size=1024):
    a = np.asarray(Image.open(os.path.join(KITS, 't', src)).convert('RGB').resize((size, size), Image.LANCZOS), float) / 255
    if f: a = f(a)
    p = os.path.join(TMP, out); Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(p, quality=86); return p
def flat(mean, k=1.):         # keep the detail of a picture, take its colour out, so the tint decides the colour
    def f(a): g = a.mean(2); g = g / g.mean(); return np.repeat((mean * (1 + (g - 1) * k))[..., None], 3, 2)
    return f
def mat(name, col=(1, 1, 1), rough=.9, pic=None, nor=None, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if pic: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(pic); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if nor: t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(nor); t.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1
    return m
MAT = {'ground': mat('ground', pic=tex('leafy_grass_d.jpg', 's_grass.jpg', flat(.72, .8)), nor=tex('leafy_grass_n.jpg', 's_grass_n.jpg', size=512)),
       'cliff': mat('cliff', pic=tex('rock_face_03_d.jpg', 's_rock.jpg', flat(.74, .9)), nor=tex('rock_face_03_n.jpg', 's_rock_n.jpg')),
       'rock': mat('rock', pic=os.path.join(TMP, 's_rock.jpg'), nor=os.path.join(TMP, 's_rock_n.jpg')),
       'bark': mat('bark', pic=tex('bark_brown_02_d.jpg', 's_bark.jpg', size=512), nor=tex('bark_brown_02_n.jpg', 's_bark_n.jpg', size=512)),
       'planks': mat('planks', pic=tex('brown_planks_03_d.jpg', 's_planks.jpg', lambda a: a * 1.25, 512), nor=tex('brown_planks_03_n.jpg', 's_planks_n.jpg', size=512), rough=.75)}
for n, c in dict(rope=(.42, .3, .16), red=(.55, .03, .025), white=(.8, .8, .78), gold=(.75, .46, .06), blue=(.04, .18, .5), steel=(.35, .38, .42), dark=(.04, .045, .05), stone=(.36, .34, .31), orange=(.75, .25, .03), leafblade=(.2, .4, .07), leafflower=(.85, .8, .7), leafflower2=(.8, .3, .35)).items(): MAT[n] = mat(n, c, .55 if n in ('blue', 'steel', 'red', 'gold', 'orange') else .9)
MAT['water'] = mat('water', (.03, .2, .24), .08)
for n, c in dict(glow_a=(1, .75, .3), glow_b=(.3, .9, 1)).items(): MAT[n] = mat(n, (0, 0, 0), emit=c)
# ---------- shapes ----------
FACES, BLOCK = {}, []
LEAF = dict(leaves=(.1, .24, .045), leaves2=(.17, .3, .05), leaves3=(.42, .2, .035), pine=(.035, .15, .06))      # all the greenery shares one picture, in different colours
MAT['foliage'] = mat('foliage', pic=tex('leafy_grass_d.jpg', 's_leaf.jpg', flat(.6, 1.5), 512), nor=tex('leafy_grass_n.jpg', 's_leaf_n.jpg', size=512))
def quad(m, p, uv=None, tint=(1, 1, 1), s=2.):
    p = [V(q) for q in p]
    if uv is None: n = (p[1] - p[0]).cross(p[-1] - p[0]); a = [abs(c) for c in n]; uv = [(q.x / s, q.y / s) if a[2] >= max(a[:2]) else ((q.y / s, q.z / s) if a[0] > a[1] else (q.x / s, q.z / s)) for q in p]
    if m in LEAF: tint = tuple(a * b * 1.7 for a, b in zip(LEAF[m], tint)); uv = [(u / .7, v / .7) for u, v in uv]; m = 'foliage'
    FACES.setdefault(m, []).append((p, uv, tint))
def box(m, M, d, s=2., along=0):
    """a box, cut into metre pieces so that the light on it has detail. along: which way planks run"""
    M = M if isinstance(M, Matrix) else Matrix.Translation(V(M)); x, y, z = (q / 2 for q in d); t = (1,) * 3 if m != 'planks' else (R.uniform(.75, 1.1),) * 3; o = R.random() * 3
    for q in ([(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [(-x, y, -z), (x, y, -z), (x, -y, -z), (-x, -y, -z)], [(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)], [(x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z)], [(x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)], [(-x, y, -z), (-x, -y, -z), (-x, -y, z), (-x, y, z)]):
        q = [V(p) for p in q]; a, b = (q[1] - q[0]).length, (q[3] - q[0]).length; na, nb = max(1, round(a)), max(1, round(b)); L = lambda u, v: q[0].lerp(q[1], u).lerp(q[3].lerp(q[2], u), v); U = lambda u, v: (u * a / s, v * b / s + o) if a >= b else (v * b / s, u * a / s + o)
        for i in range(na):
            for j in range(nb): c = [(i / na, j / nb), ((i + 1) / na, j / nb), ((i + 1) / na, (j + 1) / nb), (i / na, (j + 1) / nb)]; quad(m, [M @ L(*k) for k in c], [U(*k) for k in c], t)
def tube(m, P, r, n=10, tint=(1, 1, 1), cap=True, s=1.6):
    P = [V(p) for p in P]; r = r if isinstance(r, (list, tuple)) else [r] * len(P); rings = []; x = None; l = 0; ls = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); x = (d.orthogonal() if x is None else x - d * x.dot(d)).normalized(); y = d.cross(x); rings.append([p + (x * math.cos(k / n * tau) + y * math.sin(k / n * tau)) * r[i] for k in range(n)]); l += (p - P[i - 1]).length if i else 0; ls.append(l)
    w = max(1, round(max(r) * tau / s))
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for k in range(n): q = (k + 1) % n; quad(m, [a[k], a[q], b[q], b[k]], [(k / n * w, ls[i] / s), ((k + 1) / n * w, ls[i] / s), ((k + 1) / n * w, ls[i + 1] / s), (k / n * w, ls[i + 1] / s)], tint)
    if cap:
        for g, c, f in ((rings[0], P[0], -1), (rings[-1], P[-1], 1)):
            for k in range(n): q = (k + 1) % n; quad(m, [c, g[k], g[q]] if f > 0 else [c, g[q], g[k]], [(0, 0), (.3, 0), (.3, .3)], tint)
def lump(m, c, r, sq=(1, 1, 1), rough=.25, f=1., sub=3, tint=(1, 1, 1), s=2., shade=.0):
    """a rounded blob with bumps: leaves, rocks, islands"""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); o = V((R.random() * 50, R.random() * 50, R.random() * 50)); c = V(c)
    for v in bm.verts: k = 1 + rough * (noise.noise(v.co * 1.5 * f + o) + .5 * noise.noise(v.co * 3.3 * f + o)); v.co = V((v.co.x * sq[0], v.co.y * sq[1], v.co.z * sq[2])) * r * k + c
    for q in bm.faces: z = (q.calc_center_median().z - c.z) / (r * sq[2]); t = 1 + shade * z + (R.uniform(-.06, .06) if shade else 0); quad(m, [v.co.copy() for v in q.verts], None, tuple(max(0, u * t) for u in tint), s)
    bm.free()
def solid(x, y, r): BLOCK.append((x, y, r))
# ---------- the ground ----------
LAKE = (-23, 17); hyp = math.hypot; sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def height(x, y):
    a = math.atan2(y, x); n = noise.noise; w = 3.5 * n(V((math.cos(a) * 2.2, math.sin(a) * 2.2, 1))) ; r = hyp(x, y) + w
    h = sm(33, 47, r) * (2.6 + 2.2 * n(V((x * .06, y * .06, 3)))) + .5 * sm(33, 40, r) * n(V((x * .2, y * .2, 9)))
    k = sm(48.5, 52.5, r); h += k * (9 + 5 * n(V((x * .05, y * .05, 7))) + 2.4 * n(V((x * .17, y * .17, 5)))) + sm(52, 56.5, r) * (6 + 3 * n(V((x * .09, y * .09, 2))))
    for mx, my, mr, mh in ((21, 21, 9, 3.4), (30, -6, 7, 2.2), (-8, -31, 8, 2.8)): h += mh * (1 - sm(0, mr, hyp(x - mx, y - my)))
    l = hyp(x - LAKE[0], (y - LAKE[1]) * 1.15) + 1.2 * n(V((x * .2, y * .2, 0))); return h * sm(8.5, 13, l) - 1.5 * (1 - sm(4.5, 9.4, l))
PATHS = [[(0, -22), (0, -10), (3, 0), (12, 6), (17, 8)], [(0, -10), (-10, -2), (-16, 5), (-18, 9)], [(0, -22), (12, -20), (22, -14)], [(3, 0), (2, 14), (6, 26)]]
def near_path(x, y):
    d = 99; p = V((x, y))
    for L in PATHS:
        for a, b in zip(L, L[1:]): a, b = V(a), V(b); t = min(1, max(0, (p - a).dot(b - a) / (b - a).length_squared)); d = min(d, (p - a.lerp(b, t)).length)
    return d + .7 * noise.noise(V((x * .5, y * .5, 4)))
STEP = 1.; N_ = int(2 * HALF / STEP); Z = {}
P_ = lambda i, j: Z.setdefault((i, j), V((-HALF + i * STEP, -HALF + j * STEP, height(-HALF + i * STEP, -HALF + j * STEP))))
def ground_tint(p, up):
    n = noise.noise(V((p.x * .09, p.y * .09, 1))) + .5 * noise.noise(V((p.x * .33, p.y * .33, 6))); g = V((.34, .56, .13)).lerp(V((.52, .62, .17)), min(1, max(0, .5 + n * .8))); d = near_path(p.x, p.y); g = g.lerp(V((.68, .53, .35)), 1 - sm(.8, 1.7, d))
    l = hyp(p.x - LAKE[0], (p.y - LAKE[1]) * 1.15); g = g.lerp(V((.78, .68, .46)), 1 - sm(8.8, 10.6, l)); return tuple(g)
SHELL = {'ground': [], 'cliff': []}
for i in range(N_):
    for j in range(N_):
        c = [P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)]
        if min(hyp(p.x, p.y) for p in c) > HALF + 1: continue
        for t in ((0, 1, 2), (0, 2, 3)) if (i + j) % 2 else ((0, 1, 3), (1, 2, 3)):
            q = [c[k] for k in t]; up = (q[1] - q[0]).cross(q[2] - q[0]).normalized().z; m = 'cliff' if up < .72 else 'ground'
            if m == 'cliff': n = (q[1] - q[0]).cross(q[2] - q[0]); uv = [((p.y if abs(n.x) > abs(n.y) else p.x) / 5, p.z / 5) for p in q]; ti = [(.62 + .1 * noise.noise(p * .3), .56 + .08 * noise.noise(p * .3), .48) for p in q]
            else: uv = [(p.x / 2.6, p.y / 2.6) for p in q]; ti = [ground_tint(p, up) for p in q]
            SHELL[m].append((q, uv, ti))
gz = lambda x, y: height(x, y)
# water
for k in range(40): a, b = k / 40 * tau, (k + 1) / 40 * tau; quad('water', [V((*LAKE, -.32)), V((LAKE[0] + 9.6 * math.cos(a), LAKE[1] + 8.6 * math.sin(a), -.32)), V((LAKE[0] + 9.6 * math.cos(b), LAKE[1] + 8.6 * math.sin(b), -.32))])
# ---------- trees big enough to climb ----------
def tree(x, y, h=15, r=.8, kind='leaves', house=False):
    z = gz(x, y) - .3; lean = V((R.uniform(-.8, .8), R.uniform(-.8, .8), 0)); P = [V((x, y, z)) + lean * (t * t) + V((0, 0, h * t)) + V((R.uniform(-.12, .12), R.uniform(-.12, .12), 0)) * (t > 0) for t in np.linspace(0, 1, 13)]; rad = [r * (1.9 if k == 0 else 1.25 if k == 1 else 1 - .55 * k / 12) for k in range(13)]; tube('bark', P, rad, 16); solid(x, y, r * 1.6)
    for k in range(6): a = k / 6 * tau + R.random(); tube('bark', [V((x, y, z + 1.1)) + V((math.cos(a), math.sin(a), 0)) * r * .6, V((x, y, z + .45)) + V((math.cos(a), math.sin(a), 0)) * r * 1.6, V((x + math.cos(a) * r * 2.8, y + math.sin(a) * r * 2.8, gz(x + math.cos(a) * r * 2.8, y + math.sin(a) * r * 2.8) - .12))], [r * .45, r * .3, r * .1], 8)
    a = R.random() * 6
    for k in range(9):
        t = .3 + k / 9 * .62; a += 2.4 + R.uniform(-.3, .3); b = P[int(t * 12)]; l = h * R.uniform(.2, .3) * (1.15 - t * .45); d = V((math.cos(a), math.sin(a), R.uniform(.12, .5))); E = [b, b + d * l * .5 + V((0, 0, -.1)), b + d * l + V((0, 0, .5))]; tube('bark', E, [r * .38, r * .26, r * .13], 9)
        if t > .42: lump(kind, E[2] + V((0, 0, .5)), h * R.uniform(.1, .145), (1.2, 1.2, .72), .4, 1.2, 3, shade=.28)
    lump(kind, P[-1] + V((0, 0, .5)), h * .2, (1.15, 1.15, .75), .4, 1.2, 3, shade=.28)
    return P
def pine(x, y, h=9, xmas=False):
    z = gz(x, y) - .2; tube('bark', [(x, y, z), (x, y, z + h * .3)], h * .035, 10); solid(x, y, h * .12 + .3); n = 22; L = 7
    for t in range(L):
        z0 = z + h * (.14 + .115 * t); r = h * .29 * (1 - t / (L + .5)); top = V((x, y, z0 + h * .23)); ring = [V((x + r * (1.1 if k % 2 else .85) * math.cos(k / n * tau + t), y + r * (1.1 if k % 2 else .85) * math.sin(k / n * tau + t), z0 - (.22 if k % 2 else -.05))) for k in range(n)]
        for k in range(n):
            p, q = ring[k], ring[(k + 1) % n]; m1, m2 = p.lerp(top, .5), q.lerp(top, .5); T = (1 + .12 * (k % 2),) * 3; quad('pine', [p, q, m2, m1], None, T); quad('pine', [m1, m2, top], None, (1.15,) * 3); quad('pine', [q, p, V((x, y, z0 + .15))], None, (.6,) * 3)
            if xmas and k % 4 == t % 4: lump(('red', 'gold', 'blue', 'white')[(k // 4 + t) % 4], p, .2, rough=0, sub=2)
            elif xmas and k % 4 == (t + 2) % 4: lump('glow_a' if k % 8 < 4 else 'glow_b', p, .09, rough=0, sub=1)
    if xmas:
        s = V((x, y, z + h * 1.1)); 
        for f in (0, 1):
            for a in [math.pi / 2 + k * tau / 5 for k in range(5)]: e = lambda A, q: s + V((q * math.cos(A), .12 * (1 if f else -1) * (q < .5), q * math.sin(A))); tri = [s + V((0, .16 * (1 if f else -1), 0)), s + V((.3 * math.cos(a - .63), 0, .3 * math.sin(a - .63))), s + V((.85 * math.cos(a), 0, .85 * math.sin(a))), s + V((.3 * math.cos(a + .63), 0, .3 * math.sin(a + .63)))]; quad('glow_a', tri[::-1] if f else tri)
HOUSE = (17, 9)
T0 = tree(*HOUSE, 19, 1.25)
for x, y, h, r, k in ((-30, -8, 16, .9, 'leaves'), (-33, 2, 13, .75, 'leaves2'), (-12, 30, 17, .95, 'leaves'), (32, 8, 14, .8, 'leaves3'), (26, -26, 16, .9, 'leaves2'), (-24, -24, 18, 1.0, 'leaves'), (8, 34, 14, .8, 'leaves3'), (35, 22, 15, .85, 'leaves'), (-36, 27, 14, .8, 'leaves2'), (38, -14, 13, .75, 'leaves'), (-14, -39, 14, .8, 'leaves3'), (12, -38, 15, .85, 'leaves')): tree(x, y, h, r, k)
pine(9.5, -26, 9.5, True)
for x, y, h in ((-40, -18, 8), (-42, 12, 9), (-26, 36, 8), (22, 38, 9), (43, 2, 8), (34, -32, 9), (-32, -34, 8.5), (0, -44, 8), (44, 14, 7), (-4, 42, 8), (-44, -4, 7), (20, -42, 7)): pine(x, y, h)
# ---------- wooden towers, a tree house and a rope bridge ----------
def deck(x, y, z, w, d, rail='', hole=None):
    n = round(w / .5)
    for k in range(n):
        u = x - w / 2 + (k + .5) * w / n
        if hole and hole[0] < u < hole[1]: y0, y1 = hole[2], y + d / 2; box('planks', (u, (y0 + y1) / 2, z), (w / n - .03, y1 - y0, .12)) if y1 - y0 > .1 else None; y0, y1 = y - d / 2, hole[3]; box('planks', (u, (y0 + y1) / 2, z), (w / n - .03, y1 - y0, .12)) if y1 - y0 > .1 else None
        else: box('planks', (u, y, z), (w / n - .03, d, .12))
    for s in (-1, 1): box('bark', (x, y + s * (d / 2 - .25), z - .16), (w, .2, .2))
    for f in rail:
        a, b = {'n': ((x - w / 2, y + d / 2), (x + w / 2, y + d / 2)), 's': ((x - w / 2, y - d / 2), (x + w / 2, y - d / 2)), 'e': ((x + w / 2, y - d / 2), (x + w / 2, y + d / 2)), 'w': ((x - w / 2, y - d / 2), (x - w / 2, y + d / 2))}[f]; L = math.dist(a, b); q = max(1, round(L / 1.4))
        for k in range(q + 1): p = V(a).lerp(V(b), k / q); tube('bark', [(p.x, p.y, z), (p.x, p.y, z + 1.0)], .06, 8)
        for h_ in (.5, 1.0): tube('bark', [(*V(a).lerp(V(b), t), z + h_) for t in np.linspace(0, 1, q + 1)], .05, 7)
def ramp(a, b, w):
    a, b = V(a), V(b); d = b - a; n = round(d.length / .45); yaw = math.atan2(d.y, d.x); pit = -math.atan2(d.z, hyp(d.x, d.y))
    for k in range(n): box('planks', Matrix.Translation(a.lerp(b, (k + .5) / n)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(pit, 4, 'Y'), (d.length / n - .02, w, .1))
    side = V((-math.sin(yaw), math.cos(yaw), 0)) * (w / 2 - .1)
    for s in (-1, 1): tube('bark', [a + side * s - V((0, 0, .12)), a.lerp(b, .5) + side * s - V((0, 0, .12)), b + side * s - V((0, 0, .12))], .09, 7)
TX, TY = 22, -14; w = 5.
for sx in (-1, 1):
    for sy in (-1, 1): tube('bark', [(TX + sx * w / 2, TY + sy * w / 2, z) for z in np.linspace(-.2, 12.2, 11)], .2, 12)
for z, rail, hole in ((3.2, 'ens', None), (6.4, 'wns', None), (9.6, 'ews', None)): deck(TX, TY, z, w, w, rail)
ramp((TX - w / 2 - 6.2, TY - 1.2, .02), (TX - w / 2, TY - 1.2, 3.25), 1.7)
ramp((TX + w / 2 + .9, TY - 5.2 + .3, 3.2), (TX + w / 2 + .9, TY + 2.2, 6.4), 1.5); deck(TX + w / 2 + .9, TY - 5.6, 3.2, 1.8, 1.8, 'es'); box('planks', (TX + w / 2 + .3, TY - 3.7, 3.2), (1.4, 2.2, .12)); deck(TX + w / 2 + .9, TY + 2.9, 6.4, 1.8, 1.6, 'en')
ramp((TX - 3.4, TY + 2.4, 6.4), (TX - 3.4, TY - 4.0, 9.6), 1.4); deck(TX - 3.4, TY - 4.7, 9.6, 1.8, 1.6, 'ws'); box('planks', (TX - 2.2, TY - 3.4, 9.6), (2.4, 2.0, .12)); box('planks', (TX - 3.0, TY + 2.4, 6.4), (1.4, 1.2, .12))
# a pointed roof
for s in (0, 1, 2, 3):
    M = Matrix.Translation((TX, TY, 0)) @ Matrix.Rotation(s * tau / 4, 4, 'Z'); n = 7
    for k in range(n): a, b = k / n, (k + 1) / n; p = lambda u, t: M @ V((u * 3.3 * (1 - t), -3.3 * (1 - t), 12 + 3 * t)); quad('red', [p(-1, a), p(1, a), p(1, b), p(-1, b)], None, (.8 + .3 * (k % 2),) * 3); quad('dark', [p(1, a) - V((0, 0, .08)), p(-1, a) - V((0, 0, .08)), p(-1, b) - V((0, 0, .08)), p(1, b) - V((0, 0, .08))])
tube('bark', [(TX, TY, 14.8), (TX, TY, 17)], .06, 8); [quad('orange', q) for q in ([(TX, TY, 16.9), (TX, TY, 16.1), (TX + 1.4, TY + .1, 16.5)], [(TX, TY, 16.1), (TX, TY, 16.9), (TX + 1.4, TY + .1, 16.5)])]
solid(TX, TY, 4.4)
hx, hy = HOUSE; hz = 9.6
for k in range(20):     # the tree house: a ring of planks round the big trunk
    a = k / 20 * tau; box('planks', Matrix.Translation((hx + 2.35 * math.cos(a), hy + 2.35 * math.sin(a), hz)) @ Matrix.Rotation(a, 4, 'Z'), (2.7, .98, .12))
    if not 3.9 < a % tau < 5.4: p, q = (V((hx + 3.6 * math.cos(b), hy + 3.6 * math.sin(b), hz)) for b in (a, a + tau / 20)); tube('bark', [p, p + V((0, 0, 1))], .06, 8); [tube('rope', [p + V((0, 0, e)), p.lerp(q, .5) + V((0, 0, e - .08)), q + V((0, 0, e))], .03, 6) for e in (.5, 1)]
for k in range(5): a = k / 5 * tau; tube('bark', [(hx + .8 * math.cos(a), hy + .8 * math.sin(a), hz - 2.4), (hx + 3 * math.cos(a), hy + 3 * math.sin(a), hz - .1)], .12, 8)
def bridge(a, b, sag, w=1.5):
    a, b = V(a), V(b); L = (b - a).length; n = round(L / .42); P = lambda t, h=0: a.lerp(b, t) - V((0, 0, sag * 4 * t * (1 - t) - h)); d = (b - a).normalized(); side = V((-d.y, d.x, 0)).normalized(); yaw = math.atan2(d.y, d.x)
    for k in range(n): t = (k + .5) / n; e = P(t + .01) - P(t - .01); box('planks', Matrix.Translation(P(t)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-math.atan2(e.z, hyp(e.x, e.y)), 4, 'Y') @ Matrix.Rotation(R.uniform(-.05, .05), 4, 'Z'), (.36, w, .07))
    for s in (-1, 1):
        for h in (.02, 1.0): tube('rope', [P(t, h) + side * s * w / 2 for t in np.linspace(0, 1, 15)], .045, 7)
        for t in np.linspace(.03, .97, 16): tube('rope', [P(t) + side * s * w / 2, P(t, 1.0) + side * s * w / 2], .025, 5)
bridge((TX - .3, TY + w / 2 + .05, 9.62), (hx + .4, hy - 3.75, 9.66), 1.5)
# ---------- islands in the sky, joined by stepping rocks ----------
def island(x, y, z, r, top=True):
    lump('rock', (x, y, z - r * .55), r, (1, 1, .55), .22, 1, 4 if r > 3 else 3, (.75, .7, .62), 3); lump('rock', (x, y, z - r * .95), r * .62, (1, 1, .9), .35, 1, 3, (.7, .64, .56), 3)
    if top: lump('leaves2', (x, y, z - .28), r * .99, (1, 1, .13), .1, 1, 4 if r > 3 else 3, (1.15, 1.25, 1))
HOP = [(21, 21, 4.2, 0), (15.5, 25, 6.2, 1.5), (10, 23, 8.2, 1.4), (6, 18.5, 10.2, 1.5), (0.5, 17, 12.2, 1.4), (-5, 19.5, 14.0, 1.5)]
for x, y, z, r in HOP:
    if r: island(x, y, z, r)
island(-11, 14, 15.6, 5.2); island(-1, 7, 18.5, 2.3); island(6, 2, 21.5, 3.4)
tube('bark', [(-12.5, 15, 15.2), (-12.3, 15.1, 17), (-12.6, 14.9, 19)], [.42, .3, .2], 10); lump('leaves3', (-12.6, 14.9, 20.2), 2.0, (1.1, 1.1, .85), .4, 1.2, 3, shade=.28)
# a waterfall is too much to ask of a phone, but a star is not
tube('steel', [(6, 2, 21.2), (6, 2, 23)], .07, 8); lump('gold', (6, 2, 23.5), .5, rough=0, sub=3)
# ---------- standing stones to jump along, boulders, a rock arch ----------
for k in range(7): a = -2.2 + k * .33; x, y = 2 + 15.5 * math.cos(a + 3.4), 6 + 15.5 * math.sin(a + 3.4); h = 1 + k * .55; tube('rock', [(x, y, -.2), (x, y, h * .5), (x, y, h)], [.85, .75, .7], 9, (.85, .8, .72), s=2); solid(x, y, 1)
for x, y, r in ((-28, 27, 1.8), (-31, 13, 1.5), (30, 30, 2.4), (-20, -16, 1.6), (37, 0, 1.7), (3, 38, 2), (-37, -12, 2.1), (16, -33, 1.5), (-4, -36, 1.7), (28, 14, 1.3)): lump('rock', (x, y, gz(x, y) + r * .25), r, (1.15, 1, .8), .4, 1, 3, (.8, .76, .7), 2.4); solid(x, y, r * 1.2)
tube('rock', [(-34 + 7.5 * math.cos(t), -27 + 2 * math.cos(t), -1 + 8.5 * math.sin(t)) for t in np.linspace(-.1, math.pi + .1, 17)], [1.9 - .8 * math.sin(k / 16 * math.pi) + R.uniform(-.15, .15) for k in range(17)], 12, (.78, .72, .63), s=3); solid(-41.5, -29, 2.4); solid(-26.5, -25, 2.4)
# ---------- the lake's pier ----------
for k in range(16): box('planks', (LAKE[0] + 11.6 - k * .55, LAKE[1] - 6 + k * .16, .22), (.5, 1.9, .1))
for k in (0, 5, 10, 15):
    for s in (-1, 1): tube('bark', [(LAKE[0] + 11.6 - k * .55, LAKE[1] - 6 + k * .16 + s * .9, -1.8), (LAKE[0] + 11.6 - k * .55, LAKE[1] - 6 + k * .16 + s * .9, .9)], .11, 8)
solid(LAKE[0] + 8, LAKE[1] - 5, 3.5)
# ---------- quarter pipes to run up, facing each other ----------
def pipe(x, y, a, w=6, r=3.2):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'); n, k_ = 12, 6; p = lambda t, u: M @ V((r * math.sin(t), u, r - r * math.cos(t))); T = [k / n * math.pi / 2 for k in range(n + 1)]
    for i in range(n):
        for j in range(k_): u, v = -w / 2 + j * w / k_, -w / 2 + (j + 1) * w / k_; quad('blue' if i % 4 else 'white', [p(T[i], u), p(T[i + 1], u), p(T[i + 1], v), p(T[i], v)])
    box('steel', M @ Matrix.Translation((r + .6, 0, r / 2)), (1.2, w, r)); tube('orange', [M @ V((r, u, r)) for u in np.linspace(-w / 2, w / 2, 7)], .07, 8)
    for s in (-1, 1):
        for i in range(n): q = [M @ V((r * math.sin(T[i]), s * w / 2, 0)), M @ V((r * math.sin(T[i + 1]), s * w / 2, 0)), p(T[i + 1], s * w / 2), p(T[i], s * w / 2)]; quad('steel', q if s < 0 else q[::-1])
    c = M @ V((r * .75, 0, 0)); solid(c.x, c.y, 3.6)
pipe(-15, -13, math.pi - .35)
# ---------- the way back: a frame that the game fills with light ----------
DOOR = (-8, -24); px, py = DOOR
for s in (-1, 1): box('blue', (px + .2, py + s * 1.72, 1.6), (.4, .34, 3.2)); box('dark', (px + .22, py + s * 1.72, .15), (.56, .5, .3)); box('steel', (px + .42, py + s * 1.72, 1.7), (.03, .1, 2.4)); lump('glow_b', (px + .2, py + s * 1.72, 3.55), .16, rough=0, sub=2)
box('blue', (px + .2, py, 3.16), (.42, 3.78, .36)); box('dark', (px + .03, py, 1.5), (.06, 3.1, 3)); box('stone', (px + 1.4, py, .02), (3, 4.4, .08)); solid(px, py, 1.6)
# where you arrive: a round stone floor
for r0, r1, m in ((0, 1.3, 'stone'), (1.3, 1.6, 'blue'), (1.6, 3.4, 'stone'), (3.4, 3.7, 'dark')):
    for k in range(40): a, b = k / 40 * tau, (k + 1) / 40 * tau; quad(m, [V((r * math.cos(t), -22 + r * math.sin(t), .05)) for r, t in ((r0, a), (r1, a), (r1, b), (r0, b))], None, (.85 + .2 * ((k // 2) % 2),) * 3)
# presents under the Christmas tree
for x, y, s, c, d in ((11.6, -24.6, .7, 'red', 'gold'), (12.2, -26, .55, 'blue', 'white'), (10.6, -23.6, .5, 'white', 'red'), (7.4, -24.3, .8, 'blue', 'gold')): a = R.random(); M = Matrix.Translation((x, y, s * .4)) @ Matrix.Rotation(a, 4, 'Z'); box(c, M, (s, s, s * .8)); box(d, M, (s * .18, s * 1.03, s * .83)); box(d, M, (s * 1.03, s * .18, s * .83))
# grass, flowers. Nobody can bump into these (their names start with leafb and leaff)
for _ in range(2600):
    a = R.random() * tau; r = 46 * math.sqrt(R.random()); x, y = r * math.cos(a), r * math.sin(a); z = gz(x, y)
    if z < -.05 or near_path(x, y) < 1.3 or hyp(x, y + 22) < 4 or hyp(x - LAKE[0], y - LAKE[1]) < 10.8: continue
    b = R.random() * tau; q = R.uniform(.16, .34); t = R.uniform(.75, 1.35)
    for k in range(3): e = b + k * 2.1; d = V((math.cos(e), math.sin(e), 0)); s = V((-d.y, d.x, 0)) * .035; o = V((x, y, z - .02)) + d * .05; tip = o + d * q * .45 + V((0, 0, q)); quad('leafblade', [o - s, o + s, tip], None, (t,) * 3); quad('leafblade', [o + s, o - s, tip], None, (t,) * 3)
    if R.random() < .09:
        c = V((x, y, z + .3)); m = 'leafflower' if R.random() < .6 else 'leafflower2'
        for k in range(5): e = k / 5 * tau; f = (k + 1) / 5 * tau; quad(m, [c, c + V((math.cos(e), math.sin(e), .25)) * .09, c + V((math.cos(f), math.sin(f), .25)) * .09])
# ---------- where monsters can walk: flat, open ground only ----------
G = 50; ok = lambda x, y: hyp(x, y) < 47 and all(abs(gz(x + a, y + b)) < .13 for a in (-.6, 0, .6) for b in (-.6, 0, .6)) and all(hyp(x - bx, y - by) > br + .4 for bx, by, br in BLOCK)
OK = [[ok(-G + i + .5, G - j - .5) for i in range(2 * G)] for j in range(2 * G)]; get = lambda i, j: 0 <= i < 2 * G and 0 <= j < 2 * G and OK[j][i]
nav = [''.join('%x' % (sum(b for b, (a, c) in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if get(i + a, j + c)) if get(i, j) else 0) for i in range(2 * G)) for j in range(2 * G)]
json.dump({'nav': nav, 'origin': [-G, -G], 'spawn': [0, .1, 22], 'door': [px + .34, 0, -py], 'm0': [30, 0, -16.5] if get(80, 33) else [0, 0, -20], 'm1': [-30, 0, 5] if get(20, 55) else [-5, 0, -25], 'range': RANGE}, open(os.path.join(OUT, 'sandbox.json'), 'w')); print('walkable', sum(map(sum, OK)))
# ---------- meshes, light, export ----------
def mesh(name, src, weld):
    P, F, U, C, K = [], [], [], [], []; ms = list(src)
    for k, m in enumerate(ms):
        for p, uv, t in src[m]: F.append(range(len(P), len(P) + len(p))); P += p; U += uv; C += t if isinstance(t, list) else [t] * len(p); K.append(k)
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, 'f').ravel()); ca = me.color_attributes.new('Tint', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.c_[np.array(C, 'f'), np.ones(len(C), 'f')].ravel()); me.polygons.foreach_set('material_index', K); [me.materials.append(MAT[m]) for m in ms]
    bm = bmesh.new(); bm.from_mesh(me); soft = [f for f in bm.faces if not ms[f.material_index].startswith('leafb') and not ms[f.material_index].startswith('leaff')]; bmesh.ops.remove_doubles(bm, verts=list({v for f in soft for v in f.verts}), dist=.0008); 
    for f in bm.faces: f.smooth = True
    if weld < 3: bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) != 2 or e.link_faces[0].material_index != e.link_faces[1].material_index or e.calc_face_angle(0) > weld])
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
shell, parts = mesh('shell', SHELL, 9), mesh('parts', FACES, .7)
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.6; sun.color = (1, .93, .8); sun.angle = .02; so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(42), 0, math.radians(-38)); S.collection.objects.link(so)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None) or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.42, .62, 1, 1); bg.inputs[1].default_value = .6
shell.data.uv_layers.new(name='Light'); shell.data.uv_layers.active_index = 1; lu = shell.data.uv_layers['Light'].data; vi = np.empty(len(shell.data.loops), 'i'); shell.data.loops.foreach_get('vertex_index', vi); co = np.empty(len(shell.data.vertices) * 3, 'f'); shell.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lu.foreach_set('uv', ((co[vi][:, :2] / (HALF + 2) + 1) / 2).astype('f').ravel())
N = 1024 if QUICK else 2048; li = bpy.data.images.new('light', N, N, float_buffer=True, alpha=False)
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.max_bounces = 3; S.cycles.diffuse_bounces = 2; B = S.render.bake; B.use_pass_direct = B.use_pass_indirect = True; B.use_pass_color = False; B.margin = 8; t0 = time.time()
def pick(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
for m in shell.data.materials: nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = li; t.name = 'LM'; u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'Light'; u.name = 'LMU'; nt.links.new(u.outputs[0], t.inputs[0]); nt.nodes.active = t
pick(shell); S.cycles.samples = 24 if QUICK else 96; bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES'); print('ground baked', int(time.time() - t0), 's', flush=True)
for m in shell.data.materials: [m.node_tree.nodes.remove(m.node_tree.nodes[n]) for n in ('LM', 'LMU')]
ca = parts.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); parts.data.color_attributes.active_color = ca; pick(parts); S.cycles.samples = 24 if QUICK else 96; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS'); print('things baked', int(time.time() - t0), 's', flush=True)
# a corner hidden inside something else borrows the light of its neighbours, and the tint is folded into the light
c = np.empty(len(ca.data) * 4, 'f'); ca.data.foreach_get('color', c); c = c.reshape(-1, 4)[:, :3]; ed = np.empty(len(parts.data.edges) * 2, 'i'); parts.data.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
for _ in range(2): b = np.zeros_like(c); np.maximum.at(b, ed[:, 0], c[ed[:, 1]]); np.maximum.at(b, ed[:, 1], c[ed[:, 0]]); d = c.max(1, keepdims=True) < .1 * b.max(1, keepdims=True); c = np.where(d, b * .4, c)
ti = np.empty(len(parts.data.loops) * 4, 'f'); parts.data.color_attributes['Tint'].data.foreach_get('color', ti); ti = ti.reshape(-1, 4)[:, :3]; vi = np.empty(len(parts.data.loops), 'i'); parts.data.loops.foreach_get('vertex_index', vi); col = np.clip(c[vi] * ti / RANGE, 0, 1)
parts.data.color_attributes.remove(parts.data.color_attributes['Tint']); parts.data.color_attributes.remove(parts.data.color_attributes['Col']); ca = parts.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.c_[col, np.ones(len(col), 'f')].astype('f').ravel()); parts.data.color_attributes.active_color = ca
a = np.empty(N * N * 4, 'f'); li.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1, :, :3]
from scipy.ndimage import gaussian_filter
g = gaussian_filter(a, (.6, .6, 0)); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055); Image.fromarray((srgb(np.clip(g / RANGE, 0, 1)) * 255 + .5).astype('uint8')).save(os.path.join(OUT, 'sandlight.webp'), quality=90)
# split the things into quarters, so what is behind you is skipped
Q = [shell]
for qx in (0, 1):
    for qy in (0, 1):
        o = parts.copy(); o.data = parts.data.copy(); S.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median().x > 0) != bool(qx) or (f.calc_center_median().y > 0) != bool(qy)], context='FACES'); bm.to_mesh(o.data); bm.free(); Q.append(o)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in Q]
for o in Q: o.data.color_attributes.active_color_index = o.data.color_attributes.render_color_index = 0
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'sandbox.glb'), export_format='GLB', use_selection=True, export_yup=True, export_image_format='JPEG', export_jpeg_quality=82, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
print('done', int(time.time() - t0), 's', sum(len(p.vertices) - 2 for o in Q for p in o.data.polygons), 'triangles', os.path.getsize(os.path.join(OUT, 'sandbox.glb')) // 1024, 'KB')
