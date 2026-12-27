"""The two things that live on Sublevel 9, sculpted in Blender from soft blobs: Longneck (runs you down) and Smiley (only moves when nobody looks).
Run:  python3 monsters.py OUT"""
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector as V, noise
OUT = os.path.abspath(sys.argv[1]); R = random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def pick(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
# Blender axes: z up, the monster looks along -y (which is +z in the game)
def build(name, balls, bones, paint, faces, bump, tris):
    """balls: (point, radius) chains. bones: name -> (head, tail, parent)"""
    mb = bpy.data.metaballs.new(name); mb.resolution = .03; mb.threshold = .12; o = bpy.data.objects.new(name, mb); S.collection.objects.link(o)
    for ch in balls:
        for (a, ra), (b, rb) in zip(ch, ch[1:]):
            a, b = V(a), V(b); n = max(1, int((b - a).length / (min(ra, rb) * .55)))
            for k in range(n + 1): t = k / n; e = mb.elements.new(); e.co = a.lerp(b, t); e.radius = (ra * (1 - t) + rb * t) * 1.32
    pick(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.view_layer.objects.active
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .011; bpy.ops.object.modifier_apply(modifier='r')
    me = o.data; N = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, N): v.co += n * bump(v.co, n)
    m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 2; m.factor = .4; bpy.ops.object.modifier_apply(modifier='s')
    hi = o.copy(); hi.data = o.data.copy(); S.collection.objects.link(hi); pick(o); me = o.data; me.calc_loop_triangles()
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / len(me.loop_triangles)); bpy.ops.object.modifier_apply(modifier='d')
    for p in o.data.polygons: p.use_smooth = True
    for p in hi.data.polygons: p.use_smooth = True
    # colour, painted on the fine sculpt and photographed onto the light one with its bumps
    ca = hi.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array([(*paint(v.co, v.normal), 1) for v in hi.data.vertices], 'f').ravel())
    hm = bpy.data.materials.new('hi'); hm.use_nodes = True; nt = hm.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; nt.links.new(at.outputs[0], b.inputs['Base Color']); hi.data.materials.clear(); hi.data.materials.append(hm)
    pick(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = .42; o.data.materials.clear(); o.data.materials.append(mt)
    S.render.engine = 'CYCLES'; S.cycles.samples = 8; B = S.render.bake; B.use_selected_to_active = True; B.cage_extrusion = .03; B.max_ray_distance = .06; B.margin = 8; T = {}
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o
    for k in ('col', 'nor'):
        i = bpy.data.images.new(name + k, 1024, 1024); i.colorspace_settings.name = 'sRGB' if k == 'col' else 'Non-Color'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = i; nt.nodes.active = t; T[k] = t
        if k == 'col': B.use_pass_direct = B.use_pass_indirect = False; B.use_pass_color = True; bpy.ops.object.bake(type='DIFFUSE')
        else: bpy.ops.object.bake(type='NORMAL')
    nt.links.new(T['col'].outputs[0], b.inputs['Base Color']); q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(T['nor'].outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal']); bpy.data.objects.remove(hi)
    # the hard bits: teeth, claws, eyes, mask
    bm = bmesh.new(); hard = []
    for mname, col, rough, glow, items in faces:
        fm = bpy.data.materials.new(mname); fm.use_nodes = True; fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); fb.inputs['Base Color'].default_value = (*col, 1); fb.inputs['Roughness'].default_value = rough
        if glow: fb.inputs['Emission Color'].default_value = (*col, 1); fb.inputs['Emission Strength'].default_value = glow
        P, F, W = [], [], []
        for bone, pts, fs in items: F += [[len(P) + i for i in f] for f in fs]; P += pts; W += [bone] * len(pts)
        me = bpy.data.meshes.new(mname); me.from_pydata(P, [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(fm); me.uv_layers.new(name='UVMap')
        for p in me.polygons: p.use_smooth = mname != 'teeth'
        h = bpy.data.objects.new(mname, me); S.collection.objects.link(h); hard.append((h, W))
    ad = bpy.data.armatures.new(name + '_rig'); A = bpy.data.objects.new(name + '_rig', ad); S.collection.objects.link(A); pick(A); bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p) in bones.items():
        e = ad.edit_bones.new(name[0] + '_' + n); e.head = h; e.tail = t; e.parent = ad.edit_bones[name[0] + '_' + p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); names = list(bones)
    X = np.array([v.co for v in o.data.vertices]); D = []
    for n in names:
        h, t = np.array(bones[n][0], float), np.array(bones[n][1], float); d = t - h; k = np.clip(((X - h) @ d) / (d @ d), 0, 1); D.append(np.linalg.norm(X - h - k[:, None] * d, axis=1))
    D = np.array(D).T; w = 1 / np.maximum(D - D.min(1, keepdims=True) + .02, .02) ** 3
    # a left arm never follows a right leg
    order = np.argsort(-w, 1)[:, :3]
    near = {n: {n, bones[n][2]} | {c for c in names if bones[c][2] == n} for n in names}
    G = {n: o.vertex_groups.new(name=name[0] + '_' + n) for n in names}
    for i in range(len(X)):
        top = names[order[i, 0]]; L = [(j, w[i, j]) for j in order[i] if names[j] in near[top]]; s = sum(x for _, x in L)
        for j, x in L: G[names[j]].add([i], float(x / s), 'REPLACE')
    for h, W in hard:
        for n in set(W): h.vertex_groups.new(name=name[0] + '_' + n).add([i for i, x in enumerate(W) if x == n], 1, 'REPLACE')
    for h in [o] + [h for h, _ in hard]: h.parent = A; h.modifiers.new('a', 'ARMATURE').object = A
    o.data.calc_loop_triangles(); print(name, len(o.data.loop_triangles)); return A
def cone(p, d, r, n=6):
    p, d = V(p), V(d); x = d.orthogonal().normalized(); y = d.normalized().cross(x); P = [p + (x * math.cos(k / n * math.tau) + y * math.sin(k / n * math.tau)) * r for k in range(n)] + [p + d]
    return P, [[k, (k + 1) % n, n] for k in range(n)] + [list(range(n))[::-1]]
def ball(p, r, n=10, sq=(1, 1, 1)):
    P, F = [], []
    for j in range(n + 1):
        for i in range(n * 2): a, b = j / n * math.pi, i / n * math.pi; P.append(V(p) + V((r * sq[0] * math.sin(a) * math.cos(b), r * sq[1] * math.sin(a) * math.sin(b), r * sq[2] * math.cos(a))))
    for j in range(n):
        for i in range(n * 2): F.append([j * n * 2 + i, j * n * 2 + (i + 1) % (n * 2), (j + 1) * n * 2 + (i + 1) % (n * 2), (j + 1) * n * 2 + i])
    return P, F
fb = lambda p, k: noise.fractal(V(p) * k, 1, 2, 4)
def mirror(ch): return [((-p[0], p[1], p[2]), r) for p, r in ch]

# ---------- Longneck: 2.6 m tall, all arms and neck, with a jaw that opens too far ----------
arm = [((.2, .02, 1.72), .085), ((.42, .06, 1.3), .055), ((.44, .1, 1.24), .062), ((.5, -.12, .72), .045), ((.5, -.16, .62), .06)]
fing = [[((.5 + dx * .4, -.17, .6), .042), ((.5 + dx, -.2, .46), .036), ((.5 + dx * 1.25, -.27, .3), .031)] for dx in (-.135, -.045, .045, .135)]
leg = [((.12, .08, 1.02), .11), ((.2, -.1, .58), .066), ((.2, -.08, .52), .07), ((.2, .1, .1), .045), ((.2, 0, .045), .05), ((.2, -.16, .035), .036)]
body = [((0, .1, .98), .14), ((0, .13, 1.2), .105), ((0, .1, 1.45), .165), ((0, .04, 1.7), .16), ((0, -.05, 1.84), .08), ((0, -.15, 2.05), .06), ((0, -.24, 2.26), .062)]
head = [((0, -.22, 2.42), .135), ((0, -.33, 2.4), .115), ((0, -.43, 2.36), .075)]
jaw = [((0, -.24, 2.25), .07), ((0, -.36, 2.17), .06), ((0, -.45, 2.15), .045)]
def bump(p, n):
    b = .006 * fb(p, 14) + .003 * fb(p, 45)
    if 1.12 < p.z < 1.75 and abs(p.x) < .26: b += .014 * math.sin(p.z * 62 + abs(p.x) * 9) * min(1, abs(p.x) * 9 + .25)      # ribs
    if p.y > .1 and abs(p.x) < .05 and 1 < p.z < 2.2: b += .022 * max(0, math.sin(p.z * 74))                                  # spine
    if p.z > 2.28:
        for s in (-1, 1): d = (V(p) - V((s * .062, -.435, 2.43))).length; b -= .055 * math.exp(-(d / .042) ** 2)            # eye holes
    return b
def paint(p, n):
    k = fb(p, 5) * .5 + .5; v = abs(fb(p + V((9, 0, 0)), 11)); c = V((.2, .15, .14)).lerp(V((.055, .04, .045)), min(1, max(0, k)))
    if v < .06: c = c.lerp(V((.09, .02, .035)), .8)
    wet = max(0, min(1, (.75 - p.z) * 2.2)) if abs(p.x) > .34 else (max(0, 1 - ((V(p) - V((0, -.44, 2.25))).length / .17)) * 1.6 if p.z > 2 else 0)
    if wet > 0 and fb(p, 16) * .6 + wet > .5: c = V((.13, .006, .006))
    if p.z > 2.3 and min((V(p) - V((s * .062, -.42, 2.43))).length for s in (-1, 1)) < .05: c = V((.008, .004, .004))
    return c
teeth = []
for k in range(13): t = (k / 12 - .5) * 2.5; x, y = math.sin(t) * .085, -.3 - math.cos(t) * .155; L = R.uniform(.05, .095); teeth += [('head', *cone((x, y, 2.335), (x * .1, -.015, -L), .0125, 5)), ('jaw', *cone((x * .92, y + .01, 2.185), (0, -.01, L * .85), .0115, 5))]
claws = [('hand' + s, *cone((q * (.5 + dx * 1.25), -.27, .305), (0, -.06, -.13), .0135)) for s, q in (('L', 1), ('R', -1)) for dx in (-.135, -.045, .045, .135)]
eyes = [('head', *ball((s * .062, -.42, 2.43), .0125, 8)) for s in (-1, 1)]
B = {'hips': ((0, .1, .98), (0, .13, 1.2), None), 'chest': ((0, .13, 1.2), (0, .02, 1.76), 'hips'), 'neck': ((0, .02, 1.76), (0, -.2, 2.28), 'chest'), 'head': ((0, -.2, 2.3), (0, -.42, 2.42), 'neck'), 'jaw': ((0, -.2, 2.27), (0, -.45, 2.15), 'head')}
for s, q in (('L', 1), ('R', -1)):
    B |= {'arm' + s: ((q * .2, .02, 1.72), (q * .43, .08, 1.27), 'chest'), 'fore' + s: ((q * .43, .08, 1.27), (q * .5, -.16, .64), 'arm' + s), 'hand' + s: ((q * .5, -.16, .64), (q * .5, -.26, .34), 'fore' + s),
          'leg' + s: ((q * .12, .08, 1.02), (q * .2, -.09, .55), 'hips'), 'shin' + s: ((q * .2, -.09, .55), (q * .2, .1, .1), 'leg' + s), 'foot' + s: ((q * .2, .1, .1), (q * .2, -.16, .035), 'shin' + s)}
L = build('Longneck', [body, head, jaw, arm, mirror(arm), leg, mirror(leg)] + fing + [mirror(f) for f in fing], B, paint, [('teeth', (.55, .47, .33), .35, 0, teeth), ('claw', (.02, .018, .016), .3, 0, claws), ('eyeL', (1, .93, .8), .2, 5, eyes)], bump, 11000)

# ---------- Smiley: a heavy black ape in a china mask ----------
arm = [((.34, .02, 1.38), .17), ((.55, .05, .92), .11), ((.56, .03, .86), .115), ((.55, -.16, .34), .1), ((.55, -.2, .2), .11)]
fing = [[((.55 + dx, -.24, .14), .05), ((.55 + dx * 1.4, -.38, .07), .042), ((.55 + dx * 1.4, -.46, .045), .032)] for dx in (-.075, 0, .075)]
leg = [((.17, .3, .74), .17), ((.27, .14, .42), .12), ((.27, .26, .12), .085), ((.27, .06, .06), .075)]
body = [((0, .3, .78), .22), ((0, .22, 1.02), .27), ((0, .06, 1.3), .31), ((0, -.12, 1.5), .19)]; head = [((0, -.26, 1.62), .2), ((0, -.3, 1.72), .17), ((0, -.33, 1.5), .13)]
def bump(p, n):
    s = noise.noise(V((p.x * 55, p.y * 55, p.z * 9))) ; return .013 * s + .009 * fb(p, 7) + .006 * noise.noise(V((p.x * 120, p.y * 120, p.z * 22)))
def paint(p, n):
    s = noise.noise(V((p.x * 60, p.y * 60, p.z * 10))) * .5 + .5; c = V((.012, .011, .013)).lerp(V((.06, .052, .056)), s)
    if p.z < .3 and abs(p.x) > .4 and fb(p, 12) > -.05: c = V((.09, .006, .006))
    return c
# the mask: a smooth oval shell, with holes painted on as black shapes just in front
MC = V((0, -.35, 1.62))
def onmask(u, v, out=0.):         # u across, v up, both -1 to 1
    x, z = u * .185, v * .245; return MC + V((x * (1 - .12 * max(0, -v)), -math.sqrt(max(0, 1 - u * u * .8 - v * v * .72)) * .155 - out, z))
P, F = [], []; NR, NS = 9, 36
for r in range(NR + 1):
    for s in range(NS): a = s / NS * math.tau; P.append(onmask(r / NR * math.cos(a), r / NR * math.sin(a)))
base = len(P)
for s in range(NS): a = s / NS * math.tau; P.append(onmask(math.cos(a), math.sin(a)) + V((0, .03, 0)))
for r in range(NR):
    for s in range(NS): t = (s + 1) % NS; F.append([r * NS + s, r * NS + t, (r + 1) * NS + t, (r + 1) * NS + s])
F += [[NR * NS + s, NR * NS + (s + 1) % NS, base + (s + 1) % NS, base + s] for s in range(NS)]
mask = [('head', P, F)]
def strip(top, bot, n, out=.004):
    P, F = [], []
    for k in range(n + 1):
        for q in range(5): u, v = [(a * (1 - q / 4) + b * q / 4) for a, b in zip(top(k / n), bot(k / n))]; P.append(onmask(u, v, out))
    for k in range(n):
        for q in range(4): F.append([k * 5 + q, k * 5 + q + 1, k * 5 + q + 6, k * 5 + q + 5])
    return 'head', P, F
grin = lambda t: (-.72 + 1.44 * t, -.3 - .32 * math.sin(math.pi * t) + .3 * abs(2 * t - 1) ** 2)
black = [strip(lambda t: (grin(t)[0], grin(t)[1] + .015 + .1 * math.sin(math.pi * t)), lambda t: (grin(t)[0], grin(t)[1] - .015 - .13 * math.sin(math.pi * t)), 30)]
for s in (-1, 1): black += [strip(lambda t: (s * .37 - .19 + .38 * t, .27 + .17 * math.sqrt(max(0, 1 - (2 * t - 1) ** 2))), lambda t: (s * .37 - .19 + .38 * t, .27 - .1 * math.sqrt(max(0, 1 - (2 * t - 1) ** 2))), 16)]
for k in range(4): x = R.uniform(-.5, .5); y = R.uniform(.5, .8); black.append(strip(lambda t: (x + .2 * t * (1 if x < 0 else -1) + .03 * math.sin(t * 9 + k), y - .35 * t + .008), lambda t: (x + .2 * t * (1 if x < 0 else -1) + .03 * math.sin(t * 9 + k) + .012, y - .35 * t - .008), 8, .003))
tth = []
for k in range(1, 12): t = k / 12; (u, v) = grin(t); h = .085 * math.sin(math.pi * t); P1 = [onmask(u - .042, v + h, .009), onmask(u + .042, v + h, .009), onmask(u + .036, v - h * .1, .012), onmask(u - .036, v - h * .1, .012)]; P2 = [onmask(u - .036, v - h * .3, .012), onmask(u + .036, v - h * .3, .012), onmask(u + .04, v - h * 1.35, .009), onmask(u - .04, v - h * 1.35, .009)]; tth += [('head', P1, [[0, 1, 2, 3]]), ('head', P2, [[0, 1, 2, 3]])]
eyes = [('head', *ball(onmask(s * .37, .3, .008), .0105, 8)) for s in (-1, 1)]
B = {'hips': ((0, .3, .78), (0, .22, 1.02), None), 'chest': ((0, .22, 1.02), (0, -.1, 1.46), 'hips'), 'head': ((0, -.12, 1.5), (0, -.3, 1.72), 'chest')}
for s, q in (('L', 1), ('R', -1)):
    B |= {'arm' + s: ((q * .34, .02, 1.38), (q * .56, .05, .89), 'chest'), 'fore' + s: ((q * .56, .05, .89), (q * .55, -.18, .26), 'arm' + s), 'hand' + s: ((q * .55, -.18, .26), (q * .55, -.42, .06), 'fore' + s), 'leg' + s: ((q * .17, .3, .74), (q * .27, .14, .42), 'hips'), 'shin' + s: ((q * .27, .14, .42), (q * .27, .26, .12), 'leg' + s), 'foot' + s: ((q * .27, .26, .12), (q * .27, .04, .05), 'shin' + s)}
M = build('Smiley', [body, head, arm, mirror(arm), leg, mirror(leg)] + fing + [mirror(f) for f in fing], B, paint, [('mask', (.72, .69, .62), .22, 0, mask), ('hole', (.004, .003, .003), .6, 0, black), ('tth', (.5, .42, .26), .3, 0, tth), ('eyeS', (1, .1, .05), .2, 6, eyes)], bump, 11000)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'monsters.glb'), export_format='GLB', use_selection=True, export_image_format='JPEG', export_image_quality=84, export_yup=True, export_animations=False, export_vertex_color='NONE')
print('KB', os.path.getsize(os.path.join(OUT, 'monsters.glb')) // 1024)
if 'look' in sys.argv:
    M.location.x = 1.6; w = bpy.data.worlds.new('w'); S.world = w; c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); S.collection.objects.link(co); co.location = (.8, -5.2, 1.7); co.rotation_euler = (math.radians(86), 0, 0); c.lens = 50; S.camera = co
    for p, e, col in (((-2, -3, 3.4), 160, (.8, .9, 1)), ((3.5, -2, 1), 60, (1, .3, .2)), ((.8, 2, 3), 160, (.7, .85, 1))): l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = .3; q = bpy.data.objects.new('l', l); q.location = p; S.collection.objects.link(q)
    S.cycles.samples = 32; S.render.resolution_x, S.render.resolution_y = 1100, 900; S.render.filepath = os.path.join(OUT, 'look.png'); bpy.ops.render.render(write_still=True)
