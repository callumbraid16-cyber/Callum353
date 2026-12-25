"""Blender toolkit for Dead Tape's maps. Everything here is in Blender's own space: metres, z up, +y is north.
A map script calls the shape helpers, then finish() cuts big faces up, bakes the light with Cycles into every
point (attribute _LIGHT), works out where monsters can walk, and writes a .glb the game loads.
Run a map with:  python3 forest.py   (needs the bpy module: pip install bpy)"""
import bpy, bmesh, math, os, random, time, json
import numpy as np
from mathutils import Vector as V, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', '..', 'ravine', 'tools', 'tex')
OUT = os.path.join(HERE, '..')
PI = math.pi
T0 = time.time()
R = random.Random(5)
rr = lambda a=0., b=1.: a + (b - a) * R.random()
log = lambda *a: print('%4.0fs' % (time.time() - T0), *a, flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection

# ---------- materials: name -> (texture or None, colour, roughness, metal, metres the picture covers) ----------
MATS = {
    'concrete': ('concrete', (.62, .62, .6), .95, 0, 2.6), 'tile': ('tile', (.75, .8, .76), .5, 0, 2), 'panel': ('panel', (.7, .72, .7), .6, .2, 2.2),
    'brick': ('f_brick', (.8, .75, .72), .95, 0, 2.2), 'boards': ('wood', (.62, .55, .48), .9, 0, 1.3), 'wood': ('wood', (.9, .85, .8), .85, 0, 1.6),
    'asphalt': ('f_asphalt', (.5, .5, .52), .95, 0, 3), 'rock': ('rock', (.8, .82, .85), .95, 0, 3.5), 'ground': ('ground', (.85, .85, .8), 1, 0, 3.2),
    'bark': ('bark', (.9, .88, .85), 1, 0, 2.2), 'stone': ('f_stone', (.6, .6, .6), .95, 0, 2.4), 'shingle': ('shingle', (.7, .7, .75), .95, 0, 2),
    'canvas': ('canvas', (.8, .78, .7), 1, 0, 1.5), 'clad': ('f_clad', (.7, .72, .74), .6, .3, 2),
    'steel': (None, (.23, .25, .27), .5, .55, 1), 'rust': (None, (.26, .12, .06), .85, .3, 1), 'dark': (None, (.035, .037, .04), .7, .1, 1),
    'black': (None, (.012, .012, .013), .45, 0, 1), 'white': (None, (.62, .61, .57), .5, 0, 1), 'vanpaint': (None, (.36, .4, .38), .35, .25, 1),
    'stripe': (None, (.75, .24, .05), .4, .1, 1), 'red': (None, (.42, .03, .025), .5, 0, 1), 'yellow': (None, (.65, .42, .05), .55, 0, 1),
    'green': (None, (.08, .2, .12), .65, 0, 1), 'teal': (None, (.05, .2, .22), .6, 0, 1), 'glass': (None, (.02, .03, .035), .08, 0, 1),
    'cloth': (None, (.16, .1, .075), 1, 0, 1), 'plaster': ('concrete', (1, 1, 1), .9, 0, 4.5), 'paper': (None, (.6, .56, .45), 1, 0, 1), 'rubber': (None, (.02, .02, .02), .95, 0, 1),
    'paving': ('f_stone', (.68, .6, .5), .95, 0, 1.6), 'skin': ('panel', (.42, .46, .5), .5, .4, 2.6), 'leaf': (None, (.035, .06, .025), 1, 0, 1), 'leaves': (None, (.05, .075, .03), 1, 0, 1), 'bluepaint': (None, (.05, .2, .42), .6, 0, 1), 'copper': ('wood', (.55, .26, .12), .8, 0, 1.4),
    'bone': (None, (.55, .5, .4), .8, 0, 1), 'rope': (None, (.22, .17, .1), 1, 0, 1), 'water': (None, (.012, .02, .02), .05, 0, 1),
    'glowwarm': (None, (1, .72, .38), 1, 0, 1), 'glowcold': (None, (.75, .92, 1), 1, 0, 1), 'glowred': (None, (1, .08, .04), 1, 0, 1), 'glowgreen': (None, (.2, 1, .45), 1, 0, 1),
}
_m = {}


def material(name):
    if name in _m: return _m[name]
    tex, col, rough, metal, _ = MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if tex:
        os.makedirs(os.path.join(HERE, '.tex'), exist_ok=True)
        for suffix, slot in (('', 'Base Color'), ('_n', 'Normal')):
            if not os.path.exists(os.path.join(SRC, tex + suffix + '.jpg')): continue
            small = os.path.join(HERE, '.tex', tex + suffix + '.jpg')
            if not os.path.exists(small): Image.open(os.path.join(SRC, tex + suffix + '.jpg')).convert('RGB').resize((640, 640), Image.LANCZOS).save(small, quality=82)
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = bpy.data.images.load(small)
            if suffix:
                t.image.colorspace_settings.name = 'Non-Color'
                n = nt.nodes.new('ShaderNodeNormalMap')
                nt.links.new(t.outputs[0], n.inputs['Color'])
                nt.links.new(n.outputs[0], p.inputs['Normal'])
            else: nt.links.new(t.outputs[0], p.inputs[slot])
    if name.startswith('glow'):
        p.inputs['Emission Color'].default_value = (*col, 1)
        p.inputs['Emission Strength'].default_value = 1
    _m[name] = m
    return m


# ---------- shapes. They pile up in one bmesh per material; '~' in front of a material name means "looks only, nothing can touch it" ----------
B = {}
PAINT = [1.]          # a shade for whatever is made next: colour of the vertices


def bucket(m):
    if m not in B:
        B[m] = bmesh.new()
        B[m].loops.layers.color.new('Col')
        B[m].loops.layers.uv.new('UVMap')
    return B[m]


class at:
    """with at((x,y,z), turn): everything inside is built relative to that spot"""
    stack = [Matrix()]

    def __init__(s, p=(0, 0, 0), rz=0, rx=0, ry=0, scale=1): s.m = Matrix.Translation(p) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
    def __enter__(s): at.stack.append(at.stack[-1] @ s.m); return s
    def __exit__(s, *a): at.stack.pop()


def world(p): return at.stack[-1] @ V(p)


def paint(bm, faces, shade=None):
    c = bm.loops.layers.color['Col']
    k = PAINT[0] if shade is None else shade
    k = k if isinstance(k, tuple) else (k, k, k)
    for f in faces:
        for l in f.loops: l[c] = (*k, 1)


def merge(m, tmp, shade=None, smooth=False):
    """copy a small bmesh into its material's pile"""
    bm = bucket(m)
    M = at.stack[-1]
    vs = {v: bm.verts.new(M @ v.co) for v in tmp.verts}
    fs = []
    for f in tmp.faces:
        try: q = bm.faces.new([vs[v] for v in f.verts])
        except ValueError: continue
        q.smooth = smooth
        fs.append(q)
    paint(bm, fs, shade)
    tmp.free()


def box(m, c, s, rz=0, rx=0, ry=0, bev=0., shade=None, taper=1.):
    t = bmesh.new()
    bmesh.ops.create_cube(t, size=1)
    for v in t.verts:
        k = taper if v.co.z > 0 else 1
        v.co = V((v.co.x * s[0] * k, v.co.y * s[1] * k, v.co.z * s[2]))
    if bev: bmesh.ops.bevel(t, geom=t.edges[:], offset=min(bev, min(s) * .45), segments=1, affect='EDGES')
    bmesh.ops.transform(t, matrix=Matrix.Translation(c) @ Euler((rx, ry, rz)).to_matrix().to_4x4(), verts=t.verts)
    merge(m, t, shade)


def cyl(m, a, b, r, n=10, r2=None, shade=None, cap=True):
    a, b = V(a), V(b)
    d = b - a
    t = bmesh.new()
    bmesh.ops.create_cone(t, cap_ends=cap, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    bmesh.ops.transform(t, matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(), verts=t.verts)
    merge(m, t, shade, n > 5)


def ball(m, c, s, sub=2, rough=0., seed=0, shade=None):
    s = s if hasattr(s, '__len__') else (s, s, s)
    t = bmesh.new()
    bmesh.ops.create_icosphere(t, subdivisions=sub, radius=1)
    for v in t.verts:
        k = 1 + rough * noise.fractal(v.co * 1.6 + V((seed, 0, 0)), 1, 2, 3)
        v.co = V((v.co.x * s[0] * k + c[0], v.co.y * s[1] * k + c[1], v.co.z * s[2] * k + c[2]))
    merge(m, t, shade, True)


def tube(m, pts, r, n=8, rough=0., seed=0, shade=None, cap=True):
    """a pipe, cable, branch or trunk along a path. r: one size, or one for each point"""
    pts = [V(p) for p in pts]
    L = len(pts)
    rs = r if hasattr(r, '__len__') else [r] * L
    t = bmesh.new()
    rows = []
    up = None
    for i, p in enumerate(pts):
        d = (pts[min(L - 1, i + 1)] - pts[max(0, i - 1)]).normalized()
        if up is None: up = V((1, 0, 0)) if abs(d.z) > .8 else V((0, 0, 1))
        s = d.cross(up).normalized()
        up = s.cross(d)
        row = []
        for j in range(n):
            a = j / n * 2 * PI
            o = s * math.cos(a) + up * math.sin(a)
            k = 1 + rough * noise.fractal((p + o * rs[i]) * 1.1 + V((seed, seed, 0)), 1, 2, 3) if rough else 1
            row.append(t.verts.new(p + o * rs[i] * k))
        rows.append(row)
    for i in range(L - 1):
        for j in range(n): t.faces.new((rows[i][j], rows[i][(j + 1) % n], rows[i + 1][(j + 1) % n], rows[i + 1][j]))
    if cap:
        t.faces.new(rows[0][::-1])
        t.faces.new(rows[-1])
    merge(m, t, shade, True)


def quad(m, a, b, c, d, shade=None):
    t = bmesh.new()
    t.faces.new([t.verts.new(p) for p in (a, b, c, d)])
    merge(m, t, shade)


def sag(a, b, drop, n=10):
    a, b = V(a), V(b)
    return [a.lerp(b, i / n) - V((0, 0, drop * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]


def text(m, s, c, size, rz=0, rx=PI / 2, deep=.01, shade=None, res=1):
    cu = bpy.data.curves.new('t', 'FONT')
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y, cu.resolution_u = s, size, deep, 'CENTER', 'CENTER', res
    o = bpy.data.objects.new('t', cu)
    COL.objects.link(o)
    bpy.context.view_layer.update()
    t = bmesh.new()
    t.from_mesh(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh())
    bpy.data.objects.remove(o)
    t.normal_update()
    if res > 1: bmesh.ops.delete(t, geom=[f for f in t.faces if f.normal.z < -.5], context='FACES')      # nobody sees the backs
    bmesh.ops.transform(t, matrix=Matrix.Translation(c) @ Euler((rx, 0, rz)).to_matrix().to_4x4(), verts=t.verts)
    merge('~' + m, t, shade)


# ---------- lamps and named spots the game asks for ----------
LAMPS = []
SPOTS = []


def lamp(p, watts, col=(1, .75, .45), size=.12): LAMPS.append((world(p), watts, col, size))


def spot(name, p, rz=0, w=0, h=0):
    """a named place. The game reads: where it is, which way it faces, and how big (for screens)"""
    q = world(p)
    f = at.stack[-1].to_3x3() @ V((-math.sin(rz), math.cos(rz), 0))
    SPOTS.append(dict(n=name, p=[round(q.x, 3), round(q.z, 3), round(-q.y, 3)], a=round(math.atan2(-f.x, f.y), 4), w=w, h=h))


# ---------- things modelled before, in Blender, for The Ravine's forest ----------
_w = {}


def piece(name, p, rz=0, scale=1, keep=1., skip=()):
    """put a piece of ravine/woods.glb in the map, with fewer triangles if keep < 1"""
    if not _w:
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, '..', 'ravine', 'woods.glb'))
        for i, o in enumerate(list(bpy.context.scene.objects)):
            if o.type != 'MESH':
                continue
            base, m = o.name.split('|')
            _w.setdefault(base, []).append((m.split('.')[0], o))
        log('forest pieces read', len(_w))
        for L in _w.values():
            for _, o in L: COL.objects.unlink(o)
    L = _w[name]
    lo = min(min((o.matrix_world @ V(c)).x for c in o.bound_box) for _, o in L)
    hi = max(max((o.matrix_world @ V(c)).x for c in o.bound_box) for _, o in L)
    ox = round((lo + hi) / 2 / 46) * 46
    with at(p, rz, scale=scale):
        for m, o in L:
            if m in skip: continue
            use = o
            if keep < 1 and len(o.data.polygons) > 300:
                use = o.copy()
                COL.objects.link(use)
                d = use.modifiers.new('d', 'DECIMATE')
                d.ratio = keep
                bpy.context.view_layer.update()
                me = bpy.data.meshes.new_from_object(use.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                bpy.data.objects.remove(use)
            else: me = o.data
            nm = ('~' if m in ('glow0', 'glow1', 'rope', 'softrope', 'leavesplants', 'wax', 'softwire') else '') + 'w_' + m
            if m not in _m: _m['w_' + m] = o.data.materials[0]; MATS.setdefault('w_' + m, (None, None, 1, 0, 1))
            bm = bucket(nm)
            M = at.stack[-1] @ Matrix.Translation((-ox, 0, 0)) @ o.matrix_world
            vs = [bm.verts.new(M @ v.co) for v in me.vertices]
            uv = me.uv_layers[0].data if me.uv_layers else None
            ca = me.color_attributes[0] if me.color_attributes else None
            U, C = bm.loops.layers.uv['UVMap'], bm.loops.layers.color['Col']
            for f in me.polygons:
                try: q = bm.faces.new([vs[i] for i in f.vertices])
                except ValueError: continue
                q.smooth = True
                for l, li in zip(q.loops, f.loop_indices):
                    if uv: l[U].uv = uv[li].uv
                    if ca:
                        c = ca.data[li if ca.domain == 'CORNER' else me.loops[li].vertex_index].color_srgb
                        l[C] = (c[0], c[1], c[2], 1)


# ---------- the van. It is the way in and out of every map ----------
def van():
    """nose to +y, back doors open at -y, floor .55 up. About 2.3 x 5.6 m"""
    P, S = 'vanpaint', 'steel'
    W, L0, L1, H0, H1 = 1.12, -2.7, 1.2, .55, 2.55
    box('steel', (0, -.4, H0 - .06), (2.2, 4.7, .12))
    box('boards', (0, -.75, H0 + .01), (2.06, 3.9, .03))
    for s in (-1, 1):
        box(P, (s * W, -.75, 1.02), (.07, 3.9, .95), bev=.02)
        box('stripe', (s * (W + .038), -.75, 1.32), (.012, 3.9, .16))
        box(P, (s * W * .985, -.75, 2.05), (.07, 3.9, 1.1), ry=-s * .05, bev=.02)
        box(P, (s * 1.06, -2.72, 1.5), (.14, .08, 2.0), bev=.02)
        for x in (-1, 1): box('dark', (s * (W + .02), -.75 + x * .98, 1.95), (.05, 1.5, .5), ry=-s * .05, bev=.05)
        for y in (-1.75, 1.95):
            cyl('rubber', (s * .88, y, .36), (s * 1.14, y, .36), .37, 18)
            cyl('steel', (s * 1.1, y, .36), (s * 1.16, y, .36), .2, 10)
            for k in range(5): a = k / 5 * 2 * PI; cyl('~dark', (s * 1.15, y + math.cos(a) * .12, .36 + math.sin(a) * .12), (s * 1.175, y + math.cos(a) * .12, .36 + math.sin(a) * .12), .02, 5)
            tube('dark', [(s * 1.13, y + math.cos(a) * .47, .36 + math.sin(a) * .47) for a in np.linspace(0, PI, 9)], .045, 5)
        box('dark', (s * 1.24, 1.55, 1.62), (.2, .1, .28), bev=.03)
        with at((s * 1.08, -2.76, 0), s * 1.95):   # back doors, swung open
            box(P, (-s * .52, 0, 1.55), (1.04, .06, 1.95), bev=.02)
            box('glass', (-s * .52, 0, 2.05), (.6, .075, .55), bev=.03)
            box('steel', (-s * .88, -.05, 1.35), (.05, .06, .25))
        box('~glowred', (s * 1.06, -2.77, 1.0), (.1, .02, .28))
    box(P, (0, -.75, H1 + .02), (2.12, 3.95, .08), bev=.03)
    box(P, (0, -2.72, 2.5), (2.1, .08, .16))
    # cab
    box(P, (0, 2.0, .98), (2.22, 1.75, .85), bev=.12)
    box(P, (0, 1.55, 2.5), (2.05, .95, .1), bev=.03)
    box('glass', (0, 2.22, 1.92), (1.9, .05, 1.05), rx=.42, bev=.02)
    for s in (-1, 1):
        box('glass', (s * 1.04, 1.55, 1.88), (.04, .8, .75), bev=.02)
        box(P, (s * 1.03, 1.1, 1.95), (.08, .16, 1.1)); box(P, (s * .98, 2.2, 1.95), (.07, .08, 1.15), rx=.42)
        ball('~glowwarm', (s * .8, 2.88, .98), (.15, .04, .11), 1)
    box('black', (0, 2.89, .95), (1.05, .04, .26), bev=.01)
    box('steel', (0, 2.95, .55), (2.2, .14, .2), bev=.04)
    box(P, (0, 1.14, 1.55), (2.1, .06, 2.0))
    # aerials and a light bar on the roof: it is a news van that has seen better days
    box('steel', (.55, .2, 2.68), (.7, .5, .16), bev=.03)
    cyl('steel', (.55, .2, 2.7), (.55, .2, 3.0), .03, 6)
    t = [(.55 + math.cos(a) * .02, .2, 3.0) for a in (0,)]
    for r0, z in ((.12, 3.0), (.3, 3.06), (.42, 3.16)): tube('white', [(.55 + math.cos(a) * r0, .2 + math.sin(a) * r0, z) for a in np.linspace(0, 2 * PI, 15)], .015, 4, cap=False)
    cyl('white', (.55, .2, 2.99), (.55, .2, 3.16), .06, 14, .43, cap=False)
    tube('~black', [(-.8, .6, 2.6), (-.82, .55, 3.3), (-.86, .5, 3.9)], .008, 4)
    text('white', 'DEAD TAPE', (W + .05, -.7, 1.32), .17, rz=PI / 2); text('white', 'DEAD TAPE', (-W - .05, -.7, 1.32), .17, rz=-PI / 2)
    # inside: shelves on the left, the upload desk on the right
    for z in (1.0, 1.5): box('steel', (-.84, -.85, z), (.42, 3.0, .03)); box('steel', (-.64, -.85, z + .04), (.02, 3.0, .08))
    for y in (-2.3, -.85, .6): box('steel', (-.66, y, 1.2), (.03, .04, 1.3))
    box('dark', (.82, .15, 1.13), (.5, 1.5, .05), bev=.01)
    for y in (-.55, .85): box('steel', (.82, y, .84), (.46, .04, .56))
    box('white', (.9, .15, 1.5), (.36, .62, .52), bev=.05)      # the upload screen: an old CRT
    box('black', (.715, .15, 1.5), (.02, .54, .42), bev=.01)
    box('dark', (.68, .15, 1.175), (.2, .42, .04), bev=.01)
    box('black', (.86, .65, 1.28), (.34, .32, .24), bev=.02); box('~glowgreen', (.685, .56, 1.3), (.01, .03, .03)); box('~glowred', (.685, .63, 1.3), (.01, .03, .03))
    box('steel', (.86, -.32, 1.22), (.32, .3, .1), bev=.02)     # put the camera here
    for k in range(3): tube('~black', [(.95, .3 + k * .1, 1.3), (1.0, .5 + k * .12, 1.8 + k * .1), (.98, .3, 2.45)], .012, 4)
    box('yellow', (0, 1.07, 1.45), (.36, .06, .5), bev=.02); box('red', (0, 1.02, 1.5), (.1, .08, .26), bev=.02)  # the GO lever
    text('black', 'GO', (0, 1.035, 1.28), .1)
    box('~glowcold', (0, -.7, 2.485), (.16, 1.4, .02))
    box('steel', (0, -2.95, .34), (1.5, .5, .06)); box('steel', (0, -3.2, .16), (1.5, .4, .05))
    lamp((0, -.7, 2.38), 22, (.85, .93, 1), .3); lamp((0, -2.2, 2.35), 9, (1, .8, .6))
    spot('van', (0, -.8, .57)); spot('upload', (.7, .15, 1.5), PI / 2, .5, .38); spot('dock', (.86, -.32, 1.3)); spot('lever', (0, .98, 1.5))
    for i in range(8): spot('rack%d' % i, (-.84, -2.05 + (i % 4) * .8, 1.03 if i < 4 else 1.53), PI / 2)


# ---------- finishing ----------
def obj(name, bm, mat):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    COL.objects.link(o)
    return o


def cut(bm, size):
    """cut long edges in half until none is longer than size, so shadows have points to land on"""
    for _ in range(7):
        e = [e for e in bm.edges if e.calc_length() > size]
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=e, cuts=1, use_grid_fill=True)


def unwrap(bm, scale):
    uv = bm.loops.layers.uv['UVMap']
    for f in bm.faces:
        n = f.normal
        a = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co
            l[uv].uv = ((c.y, c.z) if a == 0 else (c.x, c.z) if a == 1 else (c.x, c.y))
            l[uv].uv /= scale


def probes(objs, samples, bounce=3):
    """light on every point. Each gets a tiny triangle floating just off the surface, and Cycles bakes onto those"""
    P, N, keys = [], [], []
    for o in objs:
        me = o.data
        n = len(me.vertices)
        p = np.empty(n * 3); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3)
        q = np.empty(n * 3); me.vertices.foreach_get('normal', q); q = q.reshape(-1, 3)
        # pull each probe towards the middle of its faces, so points in a corner are not stuck inside the wall
        c = np.zeros((n, 3))
        k = len(me.polygons)
        fc = np.empty(k * 3); me.polygons.foreach_get('center', fc); lt = np.empty(k, int); me.polygons.foreach_get('loop_total', lt)
        lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv)
        np.add.at(c, lv, np.repeat(fc.reshape(-1, 3), lt, 0)); w = np.bincount(lv, minlength=n)
        d = c / np.maximum(w, 1)[:, None] - p
        l = np.linalg.norm(d, axis=1, keepdims=True)
        P.append(p + d / np.maximum(l, 1e-6) * np.minimum(l * .3, .12) + q * .025); N.append(q); keys.append(n)
    P, N = np.concatenate(P), np.concatenate(N)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
    h = np.where(np.abs(N[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]])
    t = np.cross(h, N); t /= np.linalg.norm(t, axis=1, keepdims=True)
    b = np.cross(N, t)
    e = .002
    T = np.stack([P + t * e, P - t * e * .5 + b * e * .87, P - t * e * .5 - b * e * .87], 1).reshape(-1, 3)
    me = bpy.data.meshes.new('probes')
    me.from_pydata(T.tolist(), [], np.arange(len(T)).reshape(-1, 3).tolist())
    o = bpy.data.objects.new('probes', me); COL.objects.link(o)
    m = bpy.data.materials.new('probe'); m.use_nodes = True
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (1, 1, 1, 1)
    me.materials.append(m)
    for x in ('visible_diffuse', 'visible_glossy', 'visible_shadow', 'visible_transmission'): setattr(o, x, False)
    ca = me.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER')
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
    samples = int(os.environ.get('SAMPLES', samples))      # SAMPLES=8 python3 forest.py: a rough, quick look
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = bounce; sc.cycles.diffuse_bounces = bounce
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
    a = np.empty(len(T) * 4, np.float32)
    me.color_attributes['light'].data.foreach_get('color', a)
    a = a.reshape(-1, 3, 4)[:, :, :3].mean(1)
    bpy.data.objects.remove(o)
    i = 0
    for ob, n in zip(objs, keys):
        at_ = ob.data.attributes.new('_LIGHT', 'FLOAT_VECTOR', 'POINT')
        at_.data.foreach_set('vector', np.minimum(a[i:i + n], 6).astype(np.float32).ravel()); i += n
    log('baked %d points, mean light %.3f' % (len(P), a.mean()))


def finish(file, sky=(.02, .03, .05), sun=None, fine=.9, cell=20, samples=64, extras=None, extra_casters=(), nav=None, light=True, sizes={}):
    """turn the piles into objects, bake, and write the file"""
    objs = []
    total = 0
    hard = []
    for m, bm in B.items():
        name = m.lstrip('~')
        if not name.startswith('w_'):
            if light and not name.startswith('glow'): cut(bm, sizes.get(name, fine))
            bm.normal_update()
            unwrap(bm, MATS[name][4])
        bm.normal_update()
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .7]
        bmesh.ops.split_edges(bm, edges=sharp)
        bm.normal_update()
        if m[0] != '~':
            t = bmesh.new(); me = bpy.data.meshes.new('t'); bm.to_mesh(me); t.from_mesh(me); hard.append(t)
        # squares, so the game only draws what is in front of you
        cells = {}
        for f in bm.faces:
            c = f.calc_center_median()
            cells.setdefault((math.floor(c.x / cell), math.floor(c.y / cell)), []).append(f.index)
        bm.faces.index_update()
        me = bpy.data.meshes.new('all'); bm.to_mesh(me); bm.free()
        for (i, j), idx in cells.items():
            t = bmesh.new(); t.from_mesh(me); t.faces.ensure_lookup_table()
            keep = set(idx)
            bmesh.ops.delete(t, geom=[f for f in t.faces if f.index not in keep], context='FACES')
            o = obj(('soft_' if m[0] == '~' else 'hard_') + '%s_%d_%d' % (name, i, j), t, _m[name] if name.startswith('w_') else material(name))
            objs.append(o); total += len(o.data.polygons)
    log('shapes', len(objs), 'faces', total)
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*sky, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
    for p, watts, col, size in LAMPS:
        l = bpy.data.lights.new('l', 'POINT'); l.energy = watts; l.color = col; l.shadow_soft_size = size
        o = bpy.data.objects.new('l', l); o.location = p; COL.objects.link(o)
    if sun:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun[1]; l.color = sun[2]; l.angle = .02
        o = bpy.data.objects.new('sun', l); o.rotation_euler = V(sun[0]).to_track_quat('Z', 'Y').to_euler(); COL.objects.link(o)
    for me, mats in extra_casters:
        for k, M in enumerate(mats): o = bpy.data.objects.new('cast', me); o.matrix_world = M; COL.objects.link(o)
    lit = [o for o in objs if '_glow' not in o.name]
    if light:
        for o in objs:
            if o not in lit: o.visible_shadow = False; o.visible_diffuse = False
        probes(lit, samples)
    # where monsters can walk
    ex = dict(spots=SPOTS, **(extras or {}))
    if nav:
        x0, y0, nx, ny, floor = nav
        V_, F_ = [], []
        for t in hard:
            b = len(V_); t.verts.index_update(); V_ += [v.co[:] for v in t.verts]; F_ += [tuple(v.index + b for v in f.verts) for f in t.faces]
        for me, mats in extra_casters:
            if me.get('hard'):
                for M in mats: b = len(V_); V_ += [(M @ v.co)[:] for v in me.vertices]; F_ += [tuple(i + b for i in f.vertices) for f in me.polygons]
        tree = BVHTree.FromPolygons(V_, F_)
        cells, hs = [], []
        for j in range(ny):
            for i in range(nx):
                x, y = x0 + i + .5, y0 + j + .5
                z = floor(x, y); ok = z is not None
                if ok:
                    for up in (.75, 1.35):
                        h = tree.find_nearest(V((x, y, z + up)), .5)
                        if h[0] is not None: ok = False; break
                    if ok:
                        h = tree.ray_cast(V((x, y, z + 1)), V((0, 0, -1)), 1.7)
                        if h[0] is None: ok = False
                        else: z = h[0].z
                cells.append('1' if ok else '0'); hs.append(round((z or 0) * 20) if ok else 0)
        ex['nav'] = dict(x=x0, z=-(y0 + ny), nx=nx, nz=ny, c=''.join(''.join(cells[(ny - 1 - j) * nx:(ny - j) * nx]) for j in range(ny)), h=[hs[(ny - 1 - j) * nx + i] for j in range(ny) for i in range(nx)])
        log('walkable squares', cells.count('1'), 'of', len(cells))
    for t in hard: t.free()
    for k, v in ex.items(): sc[k] = json.dumps(v, separators=(',', ':'))
    save(file, objs)


def save(file, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    path = os.path.join(OUT, file)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_attributes=True, export_vertex_color='NAME', export_vertex_color_name='Col', export_image_format='AUTO', export_jpeg_quality=80, export_animations=False, export_yup=True, export_tangents=False)
    pack(path)
    log('wrote', file, '%.1f MB' % (os.path.getsize(path) / 1e6))


def pack(path):
    """make the file about half as big: whole numbers for directions, colours and baked light (light is kept as sqrt(light / 6))"""
    import struct
    b = open(path, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    j = json.loads(b[20:20 + n]); data = b[28 + n:]
    kind = {}
    for m in j['meshes']:
        for p in m['primitives']:
            for k, a in p['attributes'].items(): kind[a] = k
            kind[p['indices']] = 'I'
    size = {5120: ('i1', 1), 5121: ('u1', 1), 5123: ('<u2', 2), 5125: ('<u4', 4), 5126: ('<f4', 4)}
    wide = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
    out, views = [], []
    off = 0

    def view(raw, stride=None, target=None):
        nonlocal off
        v = dict(buffer=0, byteOffset=off, byteLength=len(raw))
        if stride: v['byteStride'] = stride
        if target: v['target'] = target
        raw += b'\0' * (-len(raw) % 4)
        out.append(raw); off += len(raw); views.append(v)
        return len(views) - 1
    for i, a in enumerate(j['accessors']):
        v = j['bufferViews'][a['bufferView']]
        t, sz = size[a['componentType']]; w = wide[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or sz * w
        x = np.ndarray((a['count'], w), t, data, o, (st, sz)).astype(np.float64)
        k = kind.get(i); a.pop('byteOffset', None)
        q4 = lambda y, dt, fill: np.concatenate([y, np.full((len(y), 4 - y.shape[1]), fill)], 1).astype(dt).tobytes()
        if k == 'NORMAL': a.update(bufferView=view(q4(np.round(x * 127), np.int8, 0), 4, 34962), componentType=5120, normalized=True)
        elif k == '_LIGHT': a.update(bufferView=view(q4(np.round(np.sqrt(np.clip(x / 6, 0, 1)) * 255), np.uint8, 0), 4, 34962), componentType=5121, normalized=True); a.pop('min', 0); a.pop('max', 0)
        elif k == 'COLOR_0':
            full = {5121: 255, 5123: 65535}.get(a['componentType'], 1)
            y = np.round(np.clip(x[:, :3] / full, 0, 1) * 65535); a.update(bufferView=view(q4(y, '<u2', 65535), 8, 34962), componentType=5123, type='VEC4', normalized=True); a.pop('min', 0); a.pop('max', 0)
        elif k == 'I': big = x.max() > 65534; a.update(bufferView=view(x.astype('<u4' if big else '<u2').tobytes(), None, 34963), componentType=5125 if big else 5123)
        else: a['bufferView'] = view(x.astype(t).tobytes(), sz * w, 34962)
    for im in j.get('images', []): v = j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); im['bufferView'] = view(data[o:o + v['byteLength']])
    j['bufferViews'] = views; j['buffers'] = [dict(byteLength=off)]
    for k in ('extensionsUsed', 'extensionsRequired'): j[k] = sorted(set(j.get(k, [])) | {'KHR_mesh_quantization'})
    s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + off) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', off, 0x004E4942) + b''.join(out))
