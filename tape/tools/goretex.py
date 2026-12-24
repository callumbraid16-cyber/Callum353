"""How flesh and blood look close up. Each surface is really modelled (a million-point relief, with fat, veins and torn strands
laid over it), then photographed from above by Blender's Cycles. They repeat without a seam. Writes ../tex/*
Colour pictures: meat, skin. The *_n pictures hold the slope in red and green and the height in blue. blood.png holds, for a pool,
a splash, a drag mark and a hand: how thick the blood is, and its slope."""
import sys, os, math, numpy as np, bpy
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'tex'); os.makedirs(OUT, exist_ok=True)
N = 1024; R = np.random.default_rng(4); Y, X = np.mgrid[0:N, 0:N] / N
FX = np.fft.fftfreq(N)[None, :] * N; FY = np.fft.fftfreq(N)[:, None] * N


def noise(fx, fy=None, sharp=2.):
    """noise that repeats: about fx blobs across and fy down, -1 to 1"""
    fy = fy or fx; k = np.hypot(FX / fx, FY / fy); a = np.fft.ifft2(np.fft.fft2(R.normal(size=(N, N))) * np.exp(-(k ** sharp))).real; a -= a.mean(); return np.clip(a / a.std() / 2.2, -1, 1)


def bend(a, dx, dy):
    """a, looked up a little to the side"""
    x = (X + dx) * N % N; y = (Y + dy) * N % N; i = np.floor(x).astype(int); j = np.floor(y).astype(int); u = x - i; v = y - j; i %= N; j %= N; I = (i + 1) % N; J = (j + 1) % N
    return (a[j, i] * (1 - u) + a[j, I] * u) * (1 - v) + (a[J, i] * (1 - u) + a[J, I] * u) * v


ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: np.asarray(a) * (1 - k[..., None]) + np.asarray(b) * k[..., None]


def cells(n):
    """distance to the edge of cracked cells, repeating"""
    p = R.random((n, 2)); d1 = np.full((N, N), 9.); d2 = d1.copy()
    for q in p:
        dx = np.abs(X - q[0]); dy = np.abs(Y - q[1]); d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1)
    return d2 - d1


def stage(res):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False; s.render.resolution_x = s.render.resolution_y = res; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; s.cycles.max_bounces = 0; s.render.dither_intensity = 0
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1; o = bpy.data.objects.new('c', c); o.location = (.5, .5, 2); s.collection.objects.link(o); s.camera = o; return s


def shader(kind, top=.05):
    m = bpy.data.materials.new(kind); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); n = t.nodes.new; e = n('ShaderNodeEmission'); o = n('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], o.inputs[0]); g = n('ShaderNodeNewGeometry')
    if kind == 'colour':
        a = n('ShaderNodeVertexColor'); a.layer_name = 'Col'; ao = n('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .03; ao.samples = 8; p = n('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.3; x = n('ShaderNodeVectorMath'); x.operation = 'SCALE'
        t.links.new(ao.outputs['AO'], p.inputs[0]); t.links.new(a.outputs[0], x.inputs[0]); t.links.new(p.outputs[0], x.inputs['Scale']); t.links.new(x.outputs[0], e.inputs[0])
    else:
        sn = n('ShaderNodeSeparateXYZ'); sp = n('ShaderNodeSeparateXYZ'); c = n('ShaderNodeCombineXYZ'); t.links.new(g.outputs['Normal'], sn.inputs[0]); t.links.new(g.outputs['Position'], sp.inputs[0]); hz = n('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = 0; hz.inputs['From Max'].default_value = top; t.links.new(sp.outputs[2], hz.inputs[0]); out = []
        for i in (0, 1): q = n('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = .5; q.inputs[2].default_value = .5; t.links.new(sn.outputs[i], q.inputs[0]); out.append(q.outputs[0])
        for i, q in enumerate([hz.outputs[0], *out] if kind == 'blood' else [*out, hz.outputs[0]]): t.links.new(q, c.inputs[i])
        t.links.new(c.outputs[0], e.inputs[0])
    return m


def mesh(v, f, col=None):
    me = bpy.data.meshes.new('m'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f').ravel()); k = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype('i').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype='i')); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True)
    if col is not None: a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype('f').ravel())
    o = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(o); return o


def relief(h, col):
    """the surface itself, with a border so light behaves at the edges"""
    b = 24; r = np.arange(-b, N + b + 1); w = r % N; H = h[np.ix_(w, w)]; C = col[np.ix_(w, w)]; n = len(r); gx, gy = np.meshgrid(r / N, r / N); i = np.arange(n * n).reshape(n, n); mesh(np.stack([gx, gy, H], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), C.reshape(-1, 3))


def strand(p, r, col, h, sink=.4):
    """a cord lying on the surface. Drawn again on the other side if it runs off the edge"""
    p = np.asarray(p, float); n = len(p); r = np.broadcast_to(r, n); z = h[(p[:, 1] * N).astype(int) % N, (p[:, 0] * N).astype(int) % N]; z = np.convolve(np.pad(z, 4, 'edge'), np.ones(9) / 9, 'valid') + r * (1 - sink); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; a = np.linspace(0, 2 * math.pi, 9)[:-1]
    ring = np.stack([p[:, None, 0] - d[:, None, 1] * np.cos(a) * r[:, None], p[:, None, 1] + d[:, None, 0] * np.cos(a) * r[:, None], z[:, None] + np.sin(a) * r[:, None] * .8], -1); i = np.arange(n * 8).reshape(n, 8); I = np.roll(i, -1, 1); f = np.stack([i[:-1], I[:-1], I[1:], i[1:]], -1).reshape(-1, 4)
    k = .8 + .4 * R.random(n * 8)[:, None]; c = np.asarray(col) * k; lo, hi = ring.reshape(-1, 3).min(0), ring.reshape(-1, 3).max(0)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            if hi[0] + ox > -.03 and lo[0] + ox < 1.03 and hi[1] + oy > -.03 and lo[1] + oy < 1.03: mesh(ring.reshape(-1, 3) + (ox, oy, 0), f, c)


def wander(x, y, a, n, step, turn, r):
    L = [(x, y)]
    for _ in range(n): a += R.normal() * turn; x += math.cos(a) * step; y += math.sin(a) * step; L.append((x, y))
    return np.array(L), np.linspace(r, r * .25, n + 1), a


def shoot(name, top):
    s = bpy.context.scene
    for kind, spp in (('colour', 24), ('slope', 6)):
        m = shader(kind, top); [(o.data.materials.clear(), o.data.materials.append(m)) for o in bpy.data.objects if o.type == 'MESH']; s.cycles.samples = spp; s.render.filepath = '/tmp/_g.png'; bpy.ops.render.render(write_still=True); im = Image.open('/tmp/_g.png').convert('RGB')
        if kind == 'colour': im = Image.fromarray((np.clip(np.asarray(im) / 255., 0, 1) ** (1 / 2.2) * 255).astype('uint8'))
        im.save(os.path.join(OUT, name + ('.jpg' if kind == 'colour' else '_n.jpg')), quality=84 if kind == 'colour' else 88, subsampling=0)


def meat():
    """fibres run left to right in bundles, with silver membrane in the gaps, fat, and clotted blood"""
    stage(1024); w = noise(2.2) * .035 + noise(6, 5) * .008; b = 9; ph = (Y + w) * b; edge = np.abs(ph - np.round(ph)) * 2; bun = np.sqrt(np.clip(1 - (1 - edge) ** 2.4, 0, 1)) * .024
    fine = bend(noise(5, 150), 0, w); mid = bend(noise(3, 52), 0, w); cross = bend(noise(90, 14), 0, w); h = .012 + bun + mid * .0052 + fine * .0028 + cross * .0008; gap = 1 - ss(.02, .30, edge)
    c = mix((.21, .012, .010), (.47, .055, .038), np.clip(.5 + mid * .5 + fine * .35, 0, 1)); c = mix(c, (.34, .022, .03), ss(.1, .9, noise(3)) * .5)
    c = mix(c, (.60, .36, .31), ss(.55, .95, bend(noise(4, 120), 0, w)) * .55)                                             # pale sinew between the fibres
    c = mix(c, (.66, .47, .42), gap * ss(-.2, .5, noise(6)) * .7); f = ss(.50, .86, bend(noise(5, 26), 0, w) + .22 * bend(noise(30, 60), 0, w)); lump = noise(46); h += f * (.005 + .003 * lump); c = mix(c, mix((.56, .30, .15), (.72, .50, .30), .5 + .5 * lump), f * .82)       # fat
    k = ss(.45, .85, noise(7)); h += k * .006 * (1 + .5 * noise(38)); c = mix(c, (.055, .003, .004), k * .92); h = np.clip(h, 0, .055); relief(h, np.clip(c, 0, 1))
    for _ in range(34): p, r, _a = wander(R.random(), R.random(), R.normal() * .25, 34, .009, .12, R.uniform(.0016, .0042)); strand(p, r, (.62, .33, .27) if R.random() < .5 else (.40, .03, .025), h)     # torn strands
    for _ in range(7):
        x, y, a = R.random(), R.random(), R.random() * 6.3
        for j in range(3): p, r, _a = wander(x, y, a + j * .7, 60, .0075, .22, .0036 / (1 + j * .5)); strand(p, r, (.16, .02, .07), h)
    shoot('meat', .06)


def skin():
    """dead: pores, creases, veins that show through, blisters, and sores that have opened"""
    stage(1024); c1, c2 = cells(900), cells(170); w = noise(4) * .012; h = .016 + .004 * noise(5) + .0022 * ss(0, .016, bend(c1, w, w)) + .0035 * ss(0, .03, bend(c2, w, -w)) + .0007 * noise(130); por = ss(.62, .9, noise(75)); h -= por * .003
    c = np.ones((N, N, 3)) * .5 * (1 + .16 * noise(11) + .10 * noise(60))[..., None]; c *= (.72 + .28 * ss(0, .016, bend(c1, w, w)))[..., None]; c = mix(c, (.36, .30, .40), ss(.15, .9, noise(3.4)) * .7); c = mix(c, (.42, .43, .28), ss(.2, .9, noise(3)) * .55); c = mix(c, (.22, .15, .12), ss(.62, .84, noise(24)) * .75); c = mix(c, (.16, .06, .055), por * .6)
    q = noise(8) + .35 * noise(34); s = ss(.86, 1.0, q); rim = ss(.62, .86, q) * (1 - s); h += rim * .007 - s * .009 + s * .003 * noise(70); c = mix(c, (.40, .13, .13), rim * .8); c = mix(c, mix((.25, .012, .012), (.10, .004, .006), .5 + .5 * noise(40)), s)
    bl = ss(.70, .95, noise(20)) * ss(.0, .6, noise(3)); h += bl * .007; c = mix(c, (.64, .52, .36), bl * .7); h = np.clip(h, 0, .05); relief(h, np.clip(c, 0, 1))
    def vein(x, y, a, n, r):
        p, rr_, a2 = wander(x, y, a, n, .0095, .26, r); strand(p, rr_, (.21, .17, .27), h, 1.25)
        for j in range(3 if r > .003 else 1):
            i = int(R.uniform(.2, .9) * n)
            if r > .0014: vein(*p[i], a + R.choice((-1, 1)) * R.uniform(.5, 1.1), int(n * .6), r * .55)
    for _ in range(8): vein(R.random(), R.random(), R.random() * 6.3, 56, R.uniform(.0034, .006))
    shoot('skin', .05)


def blood():
    """drops and runs melted together the way liquid does, so the edge is a rounded lip and the middle lies flat"""
    im = Image.new('RGB', (1024, 1024), (0, 128, 128))
    def put(P, vox, rnd_=6): 
        a = np.linspace(0, 2 * math.pi, 15)[:-1]; b = np.linspace(-1.35, 1.35, 7); S = np.array([(math.cos(q) * math.cos(p), math.cos(q) * math.sin(p), math.sin(q)) for q in b for p in a]); g = np.arange(98).reshape(7, 14); G = np.roll(g, -1, 1)
        F = np.r_[np.stack([g[:-1], G[:-1], G[1:], g[1:]], -1).reshape(-1, 4), [[g[e][k], g[e][k + 1], g[e][12 - k], g[e][13 - k]][::(1 if e else -1)] for e in (0, 6) for k in range(6)]]; P = np.array(P); V_ = (S[None] * P[:, None, [2, 2, 3]] + np.c_[P[:, :2], np.zeros(len(P))][:, None]).reshape(-1, 3); o = mesh(V_, (F[None] + (np.arange(len(P)) * 98)[:, None, None]).reshape(-1, 4)); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True; m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = rnd_
    U = R.uniform
    def pool():
        P = [(.5 + math.cos(a) * d, .5 + math.sin(a) * d, U(.07, .13), U(.016, .021)) for a, d in ((U(0, 6.3), .24 * math.sqrt(U(0, 1))) for _ in range(70))]
        for _ in range(9): a = U(0, 6.3); P += [(.5 + math.cos(a + k * .03) * (.22 + k * .022), .5 + math.sin(a + k * .03) * (.22 + k * .022), .05 - k * .004, .013) for k in range(int(U(3, 8)))]
        return P + [(.5 + math.cos(a) * d, .5 + math.sin(a) * d, U(.004, .02), U(.006, .011)) for a, d in ((U(0, 6.3), U(.36, .47)) for _ in range(46))], .005
    def splash():
        P = [(.5 + U(-.08, .08), .5 + U(-.08, .08), U(.03, .075), .015) for _ in range(22)]
        for _ in range(44):
            a = U(0, 6.3); l = U(.14, .45); w = U(.004, .013) * (1.35 - l); n = int(l / .008); s = U(.05, .2)
            P += [(.5 + math.cos(a) * d, .5 + math.sin(a) * d, max(.0028, w * (.45 + .55 * (d / l) ** 3)), .009) for d in np.linspace(s, l, n) if U(0, 1) > .12 + .5 * (d / l - .5) * (d < l * .9)]; P.append((.5 + math.cos(a) * l, .5 + math.sin(a) * l, w * 1.5, .013))
            if U(0, 1) < .8: P.append((.5 + math.cos(a) * min(.485, l + .035), .5 + math.sin(a) * min(.485, l + .035), w * .8, .009))
        return P + [(U(.05, .95), U(.05, .95), U(.0025, .007), .006) for _ in range(60)], .0032
    def drag():
        P = []
        for _ in range(120):
            x = .5 + R.normal() * .12; y0, y1 = U(.02, .4), U(.6, .98); r = U(.003, .012); wob = U(-.02, .02); P += [(x + wob * math.sin(y * 5), y, r * U(.7, 1.2), .0055) for y in np.arange(y0, y1, r * .9) if math.sin(y * 31 + x * 60) > -.86]
        return P + [(.5 + R.normal() * .11, U(.05, .95), U(.012, .035), .010) for _ in range(40)], .0036
    def hand():
        P = [(.5 + U(-.09, .09), .33 + U(-.10, .10), U(.03, .06), .010) for _ in range(34)]
        for a, l in ((-.42, .30), (-.14, .38), (.12, .39), (.38, .32), (1.1, .24)):
            for d in np.arange(.05, l, .012):
                if not (.62 < d / l < .67 and a < 1): P.append((.5 + math.sin(a) * d + U(-.004, .004), .34 + math.cos(a) * d, .036 * U(.8, 1.05), .009))
        for _ in range(8): x = .5 + U(-.1, .1); l = U(.08, .24); P += [(x + .003 * math.sin(k), .27 - k * .008, .009 * (1 - .5 * k * .008 / l), .007) for k in range(int(l / .008))]; P.append((x, .27 - l, .012, .011))
        return P, .0036
    for i, f in enumerate((pool, splash, drag, hand)):
        s = stage(512); P, vox = f(); put(P, vox, (45, 5, 4, 8)[i]); m = shader('blood', .024)
        for o in list(bpy.data.objects):
            if o.type == 'MESH':
                bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new('q', me); me.materials.clear(); me.materials.append(m); bpy.data.objects.remove(o); s.collection.objects.link(q)
        s.cycles.samples = 16; s.render.filepath = '/tmp/_b%d.png' % i; bpy.ops.render.render(write_still=True); a = np.asarray(Image.open('/tmp/_b%d.png' % i).convert('RGB')).copy(); a[a.max(-1) == 0] = (0, 128, 128); im.paste(Image.fromarray(a), (i % 2 * 512, i // 2 * 512))
    im.save(os.path.join(OUT, 'blood.png'), optimize=True)


for k in sys.argv[1:] or ('meat', 'skin', 'blood'): dict(meat=meat, skin=skin, blood=blood)[k]()
