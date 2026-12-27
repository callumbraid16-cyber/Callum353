"""The shop's hats, modelled around a gorilla's head (its middle is 0,0,0, it faces +y here).  Run: python3 hats.py OUT  -> OUT/hats.glb"""
import bpy, bmesh, sys, os, math
from mathutils import Vector as V, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; pi = math.pi; F = []; HATS = []
def quad(pts, col, glow=False): F.append(([V(p) for p in pts], col, glow))
def lathe(prof, col, M=Matrix(), n=28, sq=(1, 1), wave=None, glow=False, cols=None):
    """spin a line of (radius, height) round the z axis"""
    for k, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        for i in range(n):
            a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi; w = wave or (lambda t, z: 0); P = lambda r, z, t: M @ V((r * math.cos(t) * sq[0], r * math.sin(t) * sq[1], z + w(t, z)))
            quad([P(r0, z0, a), P(r0, z0, b), P(r1, z1, b), P(r1, z1, a)], cols[(k if len(cols) > 1 and wave is None else i) % len(cols)] if cols else col, glow)
def ball(c, r, col, n=12, glow=False, sq=(1, 1, 1)): lathe([(r * math.sin(k / 8 * pi) * sq[0] + 1e-4, -r * math.cos(k / 8 * pi) * sq[2]) for k in range(9)], col, Matrix.Translation(c), n, glow=glow)
def tube(pts, rad, col, n=10, glow=False):
    pts = [V(p) for p in pts]; rs = rad if isinstance(rad, (list, tuple)) else [rad] * len(pts); R = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); x = d.cross(V((.3, .9, .2))).normalized(); y = d.cross(x); R.append([p + (x * math.cos(t / n * 2 * pi) + y * math.sin(t / n * 2 * pi)) * rs[i] for t in range(n)])
    for a, b in zip(R, R[1:]):
        for t in range(n): quad([a[t], a[(t + 1) % n], b[(t + 1) % n], b[t]], col, glow)
def dome(r, z, h, col, n=28, cols=None, sq=(1, 1.08)): lathe([(r * math.cos(k / 9 * pi / 2) + 1e-4, z + h * math.sin(k / 9 * pi / 2)) for k in range(10)], col, n=n, sq=sq, cols=cols)
def done(name):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); lay = bm.loops.layers.float_color.new('Col')
    for pts, col, glow in F:
        f = bm.faces.new([bm.verts.new(p) for p in pts]); f.smooth = True; f.material_index = int(glow)
        for l in f.loops: l[lay] = (*col, 1)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.0003); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > .7: e.smooth = False
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('hat_' + name, me); S.collection.objects.link(o); me.materials.append(MAT); me.materials.append(GLOW); HATS.append(o); F.clear()
def mat(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; return m
MAT, GLOW = mat('hat'), mat('hatglow')
RED, WHITE, BLACK, GOLD, YEL, STEEL, BONE = (.5, .02, .02), (.75, .75, .72), (.012, .012, .014), (.75, .42, .06), (.75, .48, .02), (.32, .34, .37), (.62, .55, .4)
# cap
dome(.162, .1, .125, RED, cols=[RED, RED, RED, RED, (.36, .01, .01)] * 7, n=35); ball((0, 0, .228), .013, WHITE)
for i in range(16):
    a, b = (.5 + i / 16 * 2.14), (.5 + (i + 1) / 16 * 2.14); e = lambda t, r: V((r * math.cos(t), .02 + r * math.sin(t) * 1.08, .102 - max(0, r - .15) * .28 - .02 * abs(math.cos(t)))); h = V((0, 0, .008))
    quad([e(a, .15), e(a, .245), e(b, .245), e(b, .15)], (.36, .01, .01)); quad([e(a, .15) - h, e(b, .15) - h, e(b, .245) - h, e(a, .245) - h], BLACK); quad([e(a, .245), e(a, .245) - h, e(b, .245) - h, e(b, .245)], RED)
done('cap')
# beanie: ribbed, with a pompom
lathe([(.168, .075), (.178, .085), (.18, .125), (.17, .135)], RED, n=60, cols=[(.55, .02, .02), (.3, .008, .008)], wave=lambda t, z: 0); dome(.168, .125, .13, 0, n=60, cols=[(.55, .02, .02), (.42, .012, .012)])
for k in range(26): t, q = k * 2.4, k / 26 * pi; ball((.03 * math.cos(t) * math.sin(q), .03 * math.sin(t) * math.sin(q), .285 + .03 * math.cos(q)), .024, (.42, .4, .38), 7)
done('beanie')
# traffic cone
lathe([(.13, .12), (.105, .22), (.082, .3), (.055, .4), (.03, .48), (.022, .485), (1e-3, .485)], 0, n=28, cols=[(.8, .16, .01), WHITE, (.8, .16, .01), WHITE, (.8, .16, .01), BLACK]); 
for a, b in (((-.17, -.17), (.17, .17)),):
    for z in (.105, .125): quad([(a[0], a[1], z), (b[0], a[1], z), (b[0], b[1], z), (a[0], b[1], z)], (.7, .13, .01))
    for q in range(4): c = [V((-.17, -.17, 0)), V((.17, -.17, 0)), V((.17, .17, 0)), V((-.17, .17, 0))]; u, v = c[q], c[(q + 1) % 4]; quad([u + V((0, 0, .105)), v + V((0, 0, .105)), v + V((0, 0, .125)), u + V((0, 0, .125))], (.7, .13, .01))
done('cone')
# hard hat with a lamp
dome(.172, .1, .14, YEL); lathe([(.17, .1), (.215, .092), (.215, .1), (.172, .112)], YEL, sq=(1, 1.1))
for x in (-.045, 0, .045): tube([(x, .19 * math.cos(q), .1 + .152 * math.sin(q)) for q in [k / 14 * pi for k in range(15)]], .011, (.8, .55, .05), 6)
tube([(0, .17, .165), (0, .215, .165)], .034, BLACK, 14); tube([(0, .214, .165), (0, .219, .165)], [.028, .001], (1, .85, .5), 14, True); done('hardhat')
# party hat
lathe([(.12, .125), (.09, .22), (.06, .31), (.03, .4), (.002, .485)], 0, n=30, cols=[(.7, .05, .3), (.05, .35, .7), (.75, .5, .03), (.05, .5, .2)]); lathe([(.125, .118), (.132, .13), (.12, .142)], WHITE)
for k in range(18): t, q = k * 2.4, k / 18 * pi; ball((.02 * math.cos(t) * math.sin(q), .02 * math.sin(t) * math.sin(q), .49 + .02 * math.cos(q)), .014, YEL, 5)
done('party')
# top hat
lathe([(.0005, .33), (.15, .33), (.156, .325), (.135, .16), (.14, .11)], BLACK, sq=(1, 1.08)); lathe([(.142, .112), (.144, .145), (.141, .15)], RED, sq=(1, 1.08)); lathe([(.13, .1), (.225, .105), (.236, .114), (.225, .116), (.13, .112)], BLACK, sq=(1, 1.1), wave=lambda t, z: .016 * math.cos(2 * t)); done('tophat')
# santa hat: a cone that flops over to one side
P_ = [(0, 0, .1), (0, -.005, .16), (.004, -.01, .22), (.03, -.015, .28), (.085, -.02, .315), (.145, -.025, .3), (.185, -.03, .25), (.2, -.03, .205)]; tube(P_, [.165, .155, .125, .095, .07, .048, .03, .018], (.55, .012, .015), 26)
for k in range(30): t = k / 30 * 2 * pi; ball((.168 * math.cos(t), .176 * math.sin(t), .108 + .004 * math.sin(k * 2.3)), .03, WHITE, 8)
ball((.203, -.03, .185), .038, WHITE, 12); done('santa')
# viking helmet
dome(.17, .095, .15, STEEL); lathe([(.172, .09), (.182, .1), (.182, .125), (.17, .135)], GOLD, sq=(1, 1.08)); tube([(0, .19 * math.cos(q), .1 + .158 * math.sin(q)) for q in [k / 14 * pi for k in range(15)]], .014, GOLD, 6)
for s in (-1, 1): tube([(s * .155, 0, .15), (s * .215, 0, .165), (s * .262, .012, .215), (s * .275, .03, .28), (s * .255, .05, .335)], [.044, .038, .029, .017, .002], BONE, 12); tube([(s * .15, 0, .148), (s * .178, 0, .155)], .05, GOLD, 12)
for k in range(10): t = k / 10 * 2 * pi; ball((.184 * math.cos(t), .198 * math.sin(t), .112), .009, STEEL, 6)
done('viking')
# headphones
tube([(.168 * math.cos(q), 0, .02 + .215 * math.sin(q)) for q in [k / 18 * pi for k in range(19)]], .014, BLACK, 8); tube([(.155 * math.cos(q), 0, .02 + .2 * math.sin(q)) for q in [.6 + k / 12 * 1.94 for k in range(13)]], .02, (.12, .12, .13), 8)
for s in (-1, 1): M = Matrix.Translation((s * .15, 0, .01)) @ Matrix.Rotation(s * pi / 2, 4, 'Y'); lathe([(.001, .058), (.045, .058), (.06, .045), (.062, .02)], (.04, .16, .6), M); lathe([(.062, .02), (.07, .008), (.062, -.006), (.03, -.006)], BLACK, M); lathe([(.026, .0592), (.034, .0592)], (.1, .7, 1), M, glow=True)
done('headphones')
# antlers on a headband, with bells
tube([(.158 * math.cos(q), 0, .06 + .155 * math.sin(q)) for q in [k / 16 * pi for k in range(17)]], .013, (.45, .02, .02), 8); WOOD = (.2, .11, .05)
for s in (-1, 1):
    tube([(s * .075, 0, .19), (s * .1, -.01, .26), (s * .15, -.015, .32), (s * .165, -.01, .39), (s * .15, 0, .45)], [.02, .018, .016, .012, .004], WOOD, 8); tube([(s * .105, -.01, .265), (s * .07, .03, .32), (s * .065, .045, .37)], [.014, .011, .003], WOOD, 7); tube([(s * .152, -.015, .325), (s * .205, .01, .355), (s * .225, .02, .4)], [.013, .01, .003], WOOD, 7); ball((s * .12, .035, .165), .02, GOLD, 10)
done('antlers')
# crown with jewels
sp = lambda t, z: 0; n = 40
for i in range(n):
    a, b = i / n * 2 * pi, (i + 1) / n * 2 * pi; top = lambda t: .2 + .075 * abs(((t / (2 * pi) * 8) % 1) * 2 - 1) ** 1.2; P = lambda r, z, t: V((r * math.cos(t), r * 1.08 * math.sin(t), z))
    quad([P(.152, .11, a), P(.152, .11, b), P(.168, top(b), b), P(.168, top(a), a)], GOLD); quad([P(.143, .11, b), P(.143, .11, a), P(.16, top(a), a), P(.16, top(b), b)], (.4, .2, .03)); quad([P(.168, top(a), a), P(.168, top(b), b), P(.16, top(b), b), P(.16, top(a), a)], GOLD)
lathe([(.143, .1), (.16, .1), (.163, .115), (.157, .13)], (.8, .5, .1), sq=(1, 1.08))
for k in range(8): t = k / 8 * 2 * pi; ball((.169 * math.cos(t), .182 * math.sin(t), .28), .013, GOLD, 8); t += pi / 8; ball((.158 * math.cos(t), .171 * math.sin(t), .155), .015, ((.8, .02, .04), (.03, .2, .9), (.03, .6, .15))[k % 3], 8, glow=True)
dome(.135, .12, .09, (.25, .01, .06)); done('crown')
# halo, held up by a wire that nobody mentions
tube([(.115 * math.cos(t / 28 * 2 * pi), .115 * math.sin(t / 28 * 2 * pi), .33) for t in range(29)], .013, (1, .8, .3), 10, True); tube([(0, -.15, .12), (0, -.165, .22), (0, -.115, .325)], .004, STEEL, 5); done('halo')
for o in HATS: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(sys.argv[1], 'hats.glb'), export_format='GLB', use_selection=True, export_yup=True, export_attributes=False, export_vertex_color='MATERIAL')
print('hats', len(HATS), sum(len(p.vertices) - 2 for o in HATS for p in o.data.polygons), 'triangles', os.path.getsize(os.path.join(sys.argv[1], 'hats.glb')) // 1024, 'KB')
