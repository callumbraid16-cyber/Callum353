"""Builds the city and its props in Blender. Run: MAPDATA=<map folder> MAPDEM=<height tiles> python build.py <out folder> [easterhouse.blend]
Needs: pip install bpy shapely numpy pillow mapbox_earcut"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
import world as w
OUT = sys.argv[1]; TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex')
bpy.ops.wm.read_factory_settings(use_empty=True)
GROUND = {'asphalt', 'grass', 'forest', 'paving', 'water'}; PIC = dict(walls='walls.jpg', tiles='tiles.jpg', slate='slate.jpg', leaves='leaves.png', concrete='paving.jpg', **{k: k + '.jpg' for k in ('asphalt', 'grass', 'forest', 'paving')})
def material(name):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .1 if name == 'water' else .85
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; mul.inputs[3].default_value = 2; nt.links.new(a.outputs[0], mul.inputs[0]); src = mul.outputs[0]
    if name in PIC:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, PIC[name]), check_existing=True); x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'
        nt.links.new(t.outputs[0], x.inputs[0]); nt.links.new(src, x.inputs[1]); src = x.outputs[0]
        if name == 'leaves': nt.links.new(t.outputs[1], b.inputs['Alpha'])
    if name == 'water': b.inputs['Base Color'].default_value = (.05, .08, .09, 1)
    else: nt.links.new(src, b.inputs['Base Color'])
    return m
def smooth_ground(p):
    e = 7; x, y = p[:, 0], p[:, 1]; q = np.c_[w.H(x - e, y) - w.H(x + e, y), w.H(x, y - e) - w.H(x, y + e), np.full(len(p), 2. * e)]; return q / np.linalg.norm(q, axis=1)[:, None]

rg_ = np.random.default_rng(1)
def lamp_on(n, mat): return np.repeat(rg_.random(n // 4 + 1), 4)[:n] if mat == 'walls' else np.ones(n)   # one number per wall square: is its window lit at night?

# ---------- the city, one object per map tile and material
city = bpy.data.collections.new('city'); bpy.context.scene.collection.children.link(city)
for (i, j), mats in sorted(w.chunks.items()):
    o = np.array([w.X0 + i * w.CH, w.Y0 + j * w.CH, 0], 'f4')
    for mat, q in mats.items():
        p, u, c, t = q.done(); me = bpy.data.meshes.new(f'c{i}_{j}_{mat}')
        me.vertices.add(len(p)); me.vertices.foreach_set('co', (p - o).ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index', t.ravel())
        me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(0, t.size, 3)); me.update(calc_edges=True)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', u[t.ravel()].ravel())
        ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[np.clip(c * .5, 0, 1), lamp_on(len(c), mat)].astype('f4').ravel())
        fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9; N = np.zeros_like(p); N[t.ravel()] = np.repeat(fn, 3, 0)
        if mat in GROUND: k = N[:, 2] > .8; N[k] = smooth_ground(p[k])
        N[np.linalg.norm(N, axis=1) < .5] = (0, 0, 1); me.normals_split_custom_set_from_vertices(N.astype('f4')); me.materials.append(material(mat))
        ob = bpy.data.objects.new(me.name, me); ob.location = o; city.objects.link(ob)
print('city objects', len(city.objects), 'vertices', sum(len(o.data.vertices) for o in city.objects), flush=True)

# ---------- props
props = bpy.data.collections.new('props'); bpy.context.scene.collection.children.link(props)
def finish(bm, name, mats, smooth=True, bevel=0, seg=2):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.color_attributes.active_color_index = me.color_attributes.render_color_index = 0; ob = bpy.data.objects.new(name, me); props.objects.link(ob)
    for m in mats: me.materials.append(material(m))
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38))
    if bevel:
        md = ob.modifiers.new('bevel', 'BEVEL'); md.width = bevel; md.segments = seg; md.limit_method = 'ANGLE'; md.harden_normals = True
    return ob
class Kit:
    """Paints each face as it is added."""
    def __init__(s): s.bm = bmesh.new(); s.col = s.bm.verts.layers.float_color.new('Color'); s.uv = s.bm.loops.layers.uv.new('UVMap')
    def paint(s, vs, c, mi=0):
        for v in vs: v[s.col] = (*[x * .5 for x in c], 1)
        for f in {f for v in vs for f in v.link_faces}: f.material_index = mi
    def box(s, c, size, at, rot=0, taper=1):
        r = bmesh.ops.create_cube(s.bm, size=1); 
        for v in r['verts']:
            if v.co.z > 0: v.co.x *= taper; v.co.y *= taper
        bmesh.ops.transform(s.bm, verts=r['verts'], matrix=Matrix.Translation(at) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((*size, 1))); s.paint(r['verts'], c); return r['verts']
    def tube(s, c, a, b, ra, rb, n=8, mi=0, caps=True):
        a, b = Vector(a), Vector(b); d = b - a; r = bmesh.ops.create_cone(s.bm, segments=n, radius1=ra, radius2=rb, depth=d.length, cap_ends=caps)
        bmesh.ops.transform(s.bm, verts=r['verts'], matrix=Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); s.paint(r['verts'], c, mi); return r['verts']
    def poly(s, c, pts, uv=None, mi=0):
        vs = [s.bm.verts.new(p) for p in pts]; f = s.bm.faces.new(vs); s.paint(vs, c, mi)
        if uv:
            for l, q in zip(f.loops, uv): l[s.uv].uv = q
        return f
STEEL = (.42, .44, .45); DARK = (.05, .05, .055)
# street lamp: 8 m column with one arm along +x
k = Kit(); k.tube(STEEL, (0, 0, 0), (0, 0, 1.3), .09, .09, 8); k.tube(STEEL, (0, 0, 1.3), (0, 0, 7.7), .06, .045, 8); k.tube(STEEL, (0, 0, 7.6), (1.1, 0, 8), .035, .03, 6); k.box((.3, .31, .32), (.62, .2, .1), (1.3, 0, 8.02)); k.box((1.9, 1.8, 1.5), (.45, .14, .03), (1.32, 0, 7.96)); finish(k.bm, 'lamp', ['paintwork'])
# bus shelter: opens towards +x
k = Kit(); G_ = (.55, .68, .72)
for y in (-1.9, 1.9):
    for x in (-.55, .7): k.box(DARK, (.07, .07, 2.4), (x, y, 1.2))
k.box((.12, .13, .14), (1.7, 4.2, .12), (.05, 0, 2.45)); k.box((.5, .09, .06), (.35, 3, .05), (-.25, 0, .55)); k.box(DARK, (.05, .05, .5), (-.25, 1.2, .28)); k.box(DARK, (.05, .05, .5), (-.25, -1.2, .28))
k.box(DARK, (.05, 3.8, .06), (-.55, 0, .3)); k.box(DARK, (.05, 3.8, .06), (-.55, 0, 2.2)); k.box((.9, .9, .88), (.08, 1.15, 1.75), (.1, 1.92, 1.25), math.pi / 2)
k.tube(STEEL, (1, -2.6, 0), (1, -2.6, 2.9), .04, .04, 6); k.box((.95, .7, .08), (.06, .45, .55), (1, -2.6, 2.65)); finish(k.bm, 'stop', ['paintwork'])
k = Kit(); k.box(G_, (.02, 3.7, 1.8), (-.55, 0, 1.25)); k.box(G_, (1.1, .02, 1.8), (.05, -1.9, 1.25)); finish(k.bm, 'stop_glass', ['glass'], False)
# traffic light facing -x
k = Kit(); k.tube(STEEL, (0, 0, 0), (0, 0, 3.2), .06, .06, 8); k.box((.03, .03, .032), (.22, .3, .95), (-.12, 0, 2.95)); k.box((.02, .02, .02), (.03, .46, 1.12), (0, 0, 2.95))
for z, c in ((3.24, (2, .08, .05)), (2.95, (.25, .13, .02)), (2.66, (.03, .16, .06))): k.tube(c, (-.232, 0, z), (-.25, 0, z), .1, .1, 12)
finish(k.bm, 'signal', ['paintwork'])
# pylon: arms along y
k = Kit(); C4 = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; hs = [0, 6, 11, 16, 20, 24, 28, 31.5]; wd = lambda z: 2.6 * (1 - z / 34) ** .85 + .25
for a, b in zip(hs, hs[1:]):
    for q in range(4):
        (x, y), (X, Y) = C4[q], C4[(q + 1) % 4]; k.tube(STEEL, (x * wd(a), y * wd(a), a), (x * wd(b), y * wd(b), b), .07, .07, 4, caps=False)
        k.tube(STEEL, (x * wd(a), y * wd(a), a), (X * wd(b), Y * wd(b), b), .035, .035, 3, caps=False); k.tube(STEEL, (X * wd(a), Y * wd(a), a), (x * wd(b), y * wd(b), b), .035, .035, 3, caps=False)
for z, r in ((20, 4.6), (24, 6), (28, 4.2)):
    for sg in (-1, 1):
        for x in (-1, 1): k.tube(STEEL, (x * wd(z), sg * wd(z), z), (0, sg * r, z), .045, .04, 4); k.tube(STEEL, (x * wd(z + 1.4), sg * wd(z + 1.4), z + 1.4), (0, sg * r, z), .04, .04, 4)
        k.tube((.3, .2, .15), (0, sg * r, z), (0, sg * r, z - 1.6), .09, .09, 6)
finish(k.bm, 'pylon', ['paintwork'])
# hatchback, nose along +x. The body is white so each copy can be tinted by the page
def car():
    k = Kit(); side = [(-2, .28), (-2.04, .62), (-1.98, .98), (-1.5, 1.02), (1.0, .98), (1.75, .84), (2.02, .66), (2.05, .3)]; cab = [(-1.9, .97), (-1.62, 1.4), (-1.2, 1.5), (.05, 1.5), (.42, 1.4), (1.12, .95)]
    def shell(pts, wb, wt, c, mi=0):
        zs = [p[1] for p in pts]; lo, hi = min(zs), max(zs); f = lambda z: wb + (wt - wb) * (z - lo) / (hi - lo)
        L = [k.bm.verts.new((x, -f(z), z)) for x, z in pts]; R_ = [k.bm.verts.new((x, f(z), z)) for x, z in pts]; k.bm.faces.new(L[::-1]); k.bm.faces.new(R_); n = len(pts)
        for i in range(n): k.bm.faces.new((L[i], L[(i + 1) % n], R_[(i + 1) % n], R_[i]))
        k.paint(L + R_, c, mi)
    shell(side, .87, .82, (1, 1, 1)); shell(cab, .8, .6, (1, 1, 1)); bmesh.ops.recalc_face_normals(k.bm, faces=k.bm.faces)
    ob = finish(k.bm, 'car_body', ['carpaint'], bevel=.06, seg=2)
    k = Kit(); gl = (.03, .04, .05)
    def pane(pts): k.poly(gl, pts)
    yw = lambda z: .8 - .2 * (z - .95) / .55 + .012
    for s in (-1, 1):
        for a, b, c, d in ((-1.62, -.52, -.5, -1.42), (-.42, .82, .24, -.42)):
            q = [(a, s * yw(1.03), 1.03), (b, s * yw(1.03), 1.03), (c, s * yw(1.4), 1.4), (d, s * yw(1.4), 1.4)]; pane(q[::s] if s < 0 else q[::-1])
    e = .03
    pane([(1.12 + e - .07, -.7, 1.02), (1.12 + e - .07, .7, 1.02), (.45 + e, .56, 1.4), (.45 + e, -.56, 1.4)]); pane([(-1.87 - e, .68, 1.06), (-1.87 - e, -.68, 1.06), (-1.64 - e, -.58, 1.38), (-1.64 - e, .58, 1.38)])
    for s in (-1, 1):
        k.box((1.8, 1.8, 1.7), (.12, .34, .14), (1.94, s * .6, .7)); k.box((.8, .03, .02), (.08, .3, .2), (-2.0, s * .62, .82))
        for x in (-1.28, 1.3): k.tube((.03, .03, .03), (x, s * .7, .32), (x, s * .9, .32), .32, .32, 16); k.tube((.45, .46, .48), (x, s * .895, .32), (x, s * .91, .32), .2, .19, 10)
        k.box((.05, .05, .05), (.12, .2, .12), (.78, s * .95, 1.0))
    k.box((1.3, 1.3, 1.2), (.03, .52, .11), (2.05, 0, .45)); k.box((1.2, .95, .1), (.03, .52, .11), (-2.05, 0, .55)); k.box(DARK, (3.7, 1.5, .2), (0, 0, .28)); finish(k.bm, 'car_trim', ['paintwork'], False)
car()
# trees: a branching trunk with cards of leaves
def tree(name, seed, h, spread, bark, leaf, tall):
    rg = random.Random(seed); k = Kit(); tips = []
    def grow(a, d, L, r, lv):
        b = a + d * L; k.tube(bark, a, b, r, r * .68, 7 if lv == 0 else 5 if lv == 1 else 3, 0, False)
        if lv >= 1: tips.append(a.lerp(b, .65))
        if lv == 2: tips.append(b); return
        n = 5 if lv == 0 else 3
        for i in range(n):
            t = i / n * math.tau + rg.random(); up = tall if lv == 0 else tall * .7
            grow(a.lerp(b, .6 + .4 * rg.random()) if i else b, (Vector((math.cos(t) * spread, math.sin(t) * spread, up)) + d * .35).normalized(), L * (.62 + .2 * rg.random()), r * .52, lv + 1)
    grow(Vector((0, 0, -.2)), Vector((rg.uniform(-.06, .06), rg.uniform(-.06, .06), 1)).normalized(), h * .42, h * .022, 0)
    top = max(t.z for t in tips); low = min(t.z for t in tips); mid = Vector((0, 0, (top + low) / 2)); lv = []
    for t in tips:
        for q in range(4):
            c = t + Vector([rg.uniform(-.5, .5) for _ in 'xyz']) * h * .07; s = h * rg.uniform(.11, .17); ax = Vector([rg.gauss(0, 1) for _ in 'xyz']).normalized(); u = ax.orthogonal().normalized(); v = ax.cross(u)
            sh = .55 + .5 * (c.z - low) / (top - low + .01) + rg.uniform(-.08, .08); f = k.poly([x * sh for x in leaf], [c - u * s - v * s, c + u * s - v * s, c + u * s + v * s, c - u * s + v * s], [(0, 0), (1, 0), (1, 1), (0, 1)], 1); lv.append(f)
    k.bm.normal_update(); me = finish(k.bm, name, ['bark', 'leaves'], False).data
    # leaves are lit as if the crown were one round ball, which looks much softer than flat cards
    N = []
    for p in me.polygons:
        for li in p.loop_indices: co = me.vertices[me.loops[li].vertex_index].co; N.append((co - mid).normalized() if p.material_index == 1 else p.normal)
    me.normals_split_custom_set(N)
tree('tree0', 4, 11, .95, (.2, .16, .12), (.95, 1.05, .8), .8); tree('tree1', 9, 13, .6, (.62, .6, .55), (1.15, 1.2, .75), 1.25); tree('tree2', 21, 9, 1.05, (.17, .14, .11), (.8, .95, .75), .62)

def export(col, path, uv=True):
    bpy.ops.object.select_all(action='DESELECT')
    for o in col.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_image_format='NONE', export_apply=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_yup=True, export_texcoords=uv, export_animations=False)
    print(path, os.path.getsize(path) >> 20, 'MB', flush=True)
export(props, f'{OUT}/props_raw.glb'); export(city, f'{OUT}/city_raw.glb'); json.dump(w.data, open(f'{OUT}/city.json', 'w'), separators=(',', ':'), ensure_ascii=False)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[2]), compress=True)
