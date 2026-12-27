"""Sublevel 9: the whole facility, built from a plan of 4 metre squares, filled with Poly Haven's CC0 Blender kits and lit in Cycles.
Run:  python3 fetch.py KITS && python3 map.py KITS OUT [quick]"""
import bpy, bmesh, sys, os, math, random, json, glob
import numpy as np
from mathutils import Vector as V, Matrix
from PIL import Image, ImageDraw, ImageFont
KITS, OUT = map(os.path.abspath, sys.argv[1:3]); QUICK = 'quick' in sys.argv
R = random.Random(9); TMP = os.path.join(KITS, 'made'); os.makedirs(TMP, exist_ok=True)
PLAN = """
.CCCC.WWWWWWW.
.CCCC.WWWWWWW.
.CCCC.WWWWWWW.
.CCCCvWWWWWWW.
hhhhhhWWWWWWW.
hBBBBhhhhhhhhh
hBBBBhPPPPPKKh
hBBBBhPPPPPKKh
hBBBBhPPPPPvvh
hhhhhhhhhhhhhh
.OOO.SSSS.EEE.
.OOO.SSSS.EEE.
.OOOvSSSS.EEE.
.....SSSS..X..
......MMM.....
......MMM.....
....GGGGGG....
....GGGGGG....
....GGGGGG....
....GGGGGG....""".split()
NY, NX = len(PLAN), len(PLAN[0])
cell = lambda i, j: PLAN[j][i] if 0 <= i < NX and 0 <= j < NY else '.'
HGT = dict(S=4.6, h=4.4, W=6.2, C=4.2, B=4.4, P=5.2, O=3.4, E=4.2, X=3.0, v=1.35, K=3.3, M=4.0, G=5.4)
WALLT = dict(S=1, h=.86, W=.9, C=(.82, .95, .9), B=.92, P=1.02, O=(1, .95, .85), E=.95, X=.7, v=.6, K=(.95, .92, .82), M=.95, G=(1.05, 1, .92))
# doors: the square, the side ('s' south or 'e' east), the kind
DOORS = {(7, 9, 's'): 'haz', (2, 3, 's'): 'open', (3, 3, 's'): 'open', (8, 4, 's'): 'open', (9, 4, 's'): 'open', (10, 4, 's'): 'open', (11, 4, 's'): 'open', (5, 4, 'e'): 'open', (2, 4, 's'): 'open', (3, 4, 's'): 'open',
         (4, 7, 'e'): 'open', (2, 8, 's'): 'open', (3, 8, 's'): 'open', (0, 6, 'e'): 'open', (5, 6, 'e'): 'open', (5, 7, 'e'): 'open', (7, 5, 's'): 'open', (8, 5, 's'): 'open', (9, 5, 's'): 'open', (7, 8, 's'): 'open', (8, 8, 's'): 'open', (9, 8, 's'): 'open', (2, 9, 's'): 'open',
         (11, 9, 's'): 'open', (10, 9, 's'): 'open', (11, 12, 's'): 'lift', (4, 3, 'e'): 'vent', (5, 3, 'e'): 'vent', (10, 8, 'e'): 'vent', (12, 8, 'e'): 'vent', (3, 12, 'e'): 'vent', (4, 12, 'e'): 'vent', (12, 5, 's'): 'haz', (7, 13, 's'): 'haz', (7, 15, 's'): 'wide'}
SIZE = dict(open=(3.6, 3.4), haz=(2.6, 2.7), wide=(2.8, 2.75), door=(2.0, 2.6), lift=(2.4, 2.6), vent=(1.3, 1.15))
X = lambda i: i * 4.; Y = lambda j: -j * 4.
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene

# ---------- pictures ----------
def tex(src, out, f=lambda a: a, size=1024):
    p = os.path.join(TMP, out); a = np.asarray(Image.open(os.path.join(KITS, 't', src)).convert('RGB').resize((size, size)), float) / 255
    Image.fromarray((np.clip(f(a), 0, 1) * 255).astype('uint8')).save(p, quality=88); return p
def grey(lo, hi, tint=(1, 1, 1), k=1.):
    def f(a):
        g = a.mean(2); g = (g - np.percentile(g, 1)) / (np.percentile(g, 99) - np.percentile(g, 1)); return (lo + (hi - lo) * np.clip(g, 0, 1) ** k)[..., None] * np.array(tint)
    return f
font = lambda s: ImageFont.truetype(next(iter(glob.glob('/usr/share/fonts/**/*Bold.ttf', recursive=True)), ''), s) if glob.glob('/usr/share/fonts/**/*Bold.ttf', recursive=True) else ImageFont.load_default(s)
# hazard stripes, scuffed
im = Image.new('RGB', (512, 128), (24, 23, 22)); d = ImageDraw.Draw(im)
for k in range(-2, 10): d.polygon([(k * 128, 128), (k * 128 + 64, 128), (k * 128 + 192, 0), (k * 128 + 128, 0)], fill=(196, 150, 22))
n = np.asarray(Image.open(os.path.join(KITS, 't', 'concrete_floor_02_d.jpg')).convert('L').resize((512, 128)), float) / 255
Image.fromarray((np.asarray(im) * (.45 + .9 * n)[..., None]).clip(0, 255).astype('uint8')).save(os.path.join(TMP, 'haz.png'))
SIGNS = ['LAB', 'STORAGE', 'BOILERS', 'TEST HALL', 'SPECIMENS', 'OFFICE', 'EXIT LIFT', 'KEEP OUT', 'SUBLEVEL 9', 'DO NOT LOOK AWAY', 'IT HEARS YOU RUN', 'POWER', 'VAULT', 'RECYCLER', 'SANDBOX', 'BE THE MONSTER', 'SHOP', 'HATS', 'GEAR', 'MONSTERS', 'DANGER', 'SEASON\'S GRIPPINGS']
im = Image.new('RGB', (1024, 1408), (214, 214, 206)); d = ImageDraw.Draw(im)
for k, s in enumerate(SIGNS):
    x, y = (k % 2) * 512, (k // 2) * 128; red = k in (7, 9, 10, 15, 20)
    d.rectangle([x, y, x + 511, y + 127], fill=(150, 24, 20) if red else (206, 206, 198)); d.rectangle([x + 8, y + 8, x + 503, y + 119], outline=(235, 232, 225) if red else (30, 32, 34), width=5)
    fs = 72
    while d.textlength(s, font=font(fs)) > 460: fs -= 3
    d.text((x + 256, y + 62), s, font=font(fs), anchor='mm', fill=(240, 236, 228) if red else (28, 30, 32))
im.save(os.path.join(TMP, 'signs.png'))
# marks to stick on walls and floors, four by four: stains, cracks, blood, prints, drips, papers, an arrow, claw marks
from scipy.ndimage import gaussian_filter as blur, zoom
RG = np.random.default_rng(5); Q = 512
def noise2(f):
    a = np.zeros((Q, Q)); w = 1.
    for o in range(5): s = f * 2 ** o + 1; a += w * zoom(RG.random((s, s)), Q / s, order=3 if o < 3 else 1)[:Q, :Q]; w *= .55
    a -= a.min(); return a / a.max()
yy, xx = np.mgrid[0:Q, 0:Q] / Q * 2 - 1; rr_ = np.hypot(xx, yy); edge = np.clip((1 - np.maximum(abs(xx), abs(yy))) * 8, 0, 1)
def flat(col, a, var=0): n = noise2(9)[..., None]; return np.dstack([np.broadcast_to(np.array(col), (Q, Q, 3)) * (1 - var + 2 * var * n), np.clip(a, 0, 1) * edge])
def drawn(f, col, var=.2, soft=1.2): i = Image.new('L', (Q, Q)); f(ImageDraw.Draw(i)); return flat(col, blur(np.asarray(i, float) / 255, soft), var)
def crack(d):
    for _ in range(3):
        p = [256 + R.uniform(-60, 60), 256 + R.uniform(-60, 60)]; a = R.random() * 6.3; w = 7
        while w > .8 and 10 < p[0] < 502 and 10 < p[1] < 502:
            q = [p[0] + math.cos(a) * 24, p[1] + math.sin(a) * 24]; d.line([*p, *q], fill=255, width=int(w)); 
            if R.random() < .3: b = a + R.choice((-1, 1)) * R.uniform(.5, 1.2); d.line([*q, q[0] + math.cos(b) * 60, q[1] + math.sin(b) * 60], fill=210, width=max(1, int(w * .5)))
            p = q; a += R.uniform(-.55, .55); w *= .93
def splat(d):
    for _ in range(26): t = R.random() * 6.3; l = R.uniform(30, 225) * R.random() ** .4; r = R.uniform(4, 34) * (1 - l / 300); x, y = 256 + l * math.cos(t), 256 + l * math.sin(t); d.ellipse([x - r, y - r, x + r, y + r], fill=255); d.line([256, 256, x, y], fill=255, width=max(2, int(r * .7)))
    d.ellipse([175, 185, 330, 325], fill=255)
def hand(d):
    d.ellipse([170, 240, 340, 430], fill=255)
    for k, (x, y, l) in enumerate(((180, 250, 150), (228, 235, 185), (280, 235, 180), (328, 255, 145))): d.line([x, y, x + (k - 1.5) * 26, y - l], fill=255, width=44); d.ellipse([x + (k - 1.5) * 26 - 22, y - l - 22, x + (k - 1.5) * 26 + 22, y - l + 22], fill=255)
    d.line([325, 380, 440, 310], fill=255, width=44)
def drips(d):
    for k in range(17): x = 40 + k * 27 + R.uniform(-8, 8); d.line([x, 8, x + R.uniform(-4, 4), R.uniform(90, 490)], fill=int(R.uniform(90, 255)), width=int(R.uniform(3, 15)))
def claws_(d):
    for k in range(4): x = 110 + k * 85; d.polygon([(x, 40 + k * 14), (x + 15, 60 + k * 14), (x - 22, 470 - k * 22), (x - 34, 440 - k * 20)], fill=255)
def paper(k):
    i = Image.new('RGBA', (Q, Q)); d = ImageDraw.Draw(i); d.rectangle([80, 20, 432, 492], fill=(206, 200, 182, 255)); d.text((104, 40), ('TEST LOG 114', 'MISSING')[k], font=font(44), fill=(40, 36, 32, 255))
    if k: d.ellipse([180, 120, 332, 300], fill=(28, 26, 26, 255)); d.ellipse([206, 160, 306, 270], fill=(120, 100, 84, 255)); d.text((256, 340), 'LAST SEEN', font=font(38), anchor='mm', fill=(150, 24, 20, 255)); d.text((256, 390), 'SUBLEVEL 9', font=font(38), anchor='mm', fill=(150, 24, 20, 255))
    for y in range(110 if not k else 430, 480, 24): d.line([104, y, R.uniform(300, 408), y], fill=(90, 86, 80, 255), width=5)
    a = np.asarray(i, float) / 255; a = a.copy(); a[..., :3] *= (.75 + .25 * noise2(5))[..., None]; return a
n1, n2 = noise2(3), noise2(4); mask = lambda n, c, s: np.clip((n * (1.35 - rr_ ** 2) - c) * s, 0, 1)
RED = (.17, .008, .006)
DEC = {'stain': flat((.03, .028, .024), mask(n1, .42, 3) * .72, .3), 'rustst': flat((.14, .06, .02), mask(n2, .45, 3) * .7, .4), 'grime': flat((.025, .027, .022), np.clip(1.05 - rr_, 0, 1) * (.35 + .5 * n2), .2), 'damp': flat((.05, .055, .05), mask(noise2(5), .38, 6) * .55, .2),
       'crack': drawn(crack, (.02, .02, .02)), 'crack2': drawn(crack, (.02, .02, .02)), 'blood': drawn(splat, RED, .35, 3), 'hand': drawn(hand, RED, .4, 4), 'smear': flat(RED, np.clip(1.1 - abs(xx) * 1.5, 0, 1) * np.clip(noise2(4)[:, :1] * 0 + zoom(RG.random((3, 26)), (Q / 3, Q / 26), order=1)[:Q, :Q] * 1.7 - .35, 0, 1), .3), 'drips': drawn(drips, (.035, .03, .024), .3, 3), 'blooddrip': drawn(drips, RED, .3, 2), 'claws': drawn(claws_, (.015, .014, .013), .1, 1.5),
       'paper': paper(0), 'missing': paper(1), 'arrow': flat((.5, .36, .05), np.asarray((lambda i: (ImageDraw.Draw(i).polygon([(256, 30), (440, 230), (320, 230), (320, 480), (192, 480), (192, 230), (72, 230)], fill=255), i)[1])(Image.new('L', (Q, Q))), float) / 255 * np.clip(n1 * 2.6 - .45, 0, .9), .2), 'scorch': flat((.012, .011, .01), np.clip(1.15 - rr_ * 1.2, 0, 1) ** .8 * (.45 + .7 * n1), .2)}
DK = list(DEC); sheet = np.zeros((Q * 4, Q * 4, 4)); 
for k, v in enumerate(DEC.values()): sheet[k // 4 * Q:(k // 4 + 1) * Q, k % 4 * Q:(k % 4 + 1) * Q] = np.dstack([np.clip(v[..., :3], 0, 1) ** (1 / 2.2) if k not in (12, 13) else v[..., :3], v[..., 3]])
Image.fromarray((sheet.clip(0, 1) * 255).astype('uint8')).resize((1024, 1024), Image.LANCZOS).save(os.path.join(TMP, 'dec.png'))
def img(p, data=False):
    i = bpy.data.images.load(p, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    return i
def mat(name, col=(1, 1, 1), rough=.7, metal=0., pic=None, nor=None, emit=None, k=1., alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if pic: t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(pic); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha'])
    if nor: t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(nor, True); q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = k
    return m
same = lambda a: a
MAT = {
    'wall': mat('wall', pic=tex('white_plaster_02_d.jpg', 'wall.jpg', grey(.44, .74, (.97, 1, 1.02))), nor=tex('white_plaster_02_n.jpg', 'wall_n.jpg'), rough=.85),
    'paint': mat('paint', pic=tex('painted_concrete_d.jpg', 'paint.jpg', lambda a: (a.mean(2, keepdims=True) ** 1.1 * .95 + .02) * np.where(a[..., 1:2] > a[..., 0:1] * 1.15, 1, 0) * [.5, .66, .7] + np.where(a[..., 1:2] > a[..., 0:1] * 1.15, 0, 1) * a.mean(2, keepdims=True) * [.86, .84, .8]), nor=tex('painted_concrete_n.jpg', 'paint_n.jpg'), rough=.55),
    'plate': mat('plate', pic=tex('metal_plate_d.jpg', 'plate.jpg', grey(.1, .34, (1, .97, .92)), 512), nor=tex('metal_plate_n.jpg', 'plate_n.jpg', size=512), rough=.45, metal=.6), 'wood': mat('wood', (.24, .15, .08), .85), 'glass': mat('glass', (.02, .03, .035), .06, .2), 'flesh': mat('flesh', (.12, .07, .06), .5), 'rubber': mat('rubber', (.012, .012, .013), .7), 'brass': mat('brass', (.45, .3, .1), .35, .8), 'redp': mat('redp', (.38, .03, .02), .45), 'white': mat('white', (.6, .62, .6), .6), 'snow': mat('snow', (.95, .97, 1), .9), 'plaster': mat('plaster', (.66, .65, .62), .75), 'leaf': mat('leaf', (.03, .1, .02), .7), 'stone': mat('stone', (.33, .33, .32), .8), 'glow_ice': mat('glow_ice', (0, .02, .03), emit=(.25, .8, 1), k=1.2), 'glow_panel': mat('glow_panel', (.03, .03, .03), emit=(1, .93, .8), k=1.7), 'green': mat('green', (.06, .36, .05), .45), 'glow_pink': mat('glow_pink', (.03, 0, .01), emit=(1, .1, .35), k=1.5), 'glow_warm': mat('glow_warm', (.03, .02, .01), emit=(1, .62, .28), k=1.3), 'gold': mat('gold', (.85, .52, .1), .25, .7), 'glow_bulb': mat('glow_bulb', (.03, .015, 0), emit=(1, .5, .1), k=1.6), 'glow_blueb': mat('glow_blueb', (0, 0, .03), emit=(.1, .3, 1), k=1.6), 'chalk': mat('chalk', (.62, .55, .36), .9),
    'dec': mat('dec', pic=os.path.join(TMP, 'dec.png'), rough=.75, alpha=True),
    'pillar': mat('pillar', pic=tex('white_plaster_02_d.jpg', 'pillar.jpg', grey(.26, .52, (.98, 1, 1.02)), 512), nor=os.path.join(TMP, 'wall_n.jpg'), rough=.85),
    'floor': mat('floor', pic=tex('large_floor_tiles_02_d.jpg', 'floor.jpg', grey(.2, .56, (.97, 1, 1.03))), nor=tex('large_floor_tiles_02_n.jpg', 'floor_n.jpg'), rough=.42),
    'floor2': mat('floor2', pic=tex('concrete_tiles_02_d.jpg', 'floor2.jpg', grey(.16, .47, (1, 1, 1))), nor=tex('concrete_tiles_02_n.jpg', 'floor2_n.jpg'), rough=.5),
    'ceil': mat('ceil', pic=tex('concrete_floor_02_d.jpg', 'ceil.jpg', grey(.2, .6, (.98, 1, 1.03))), rough=.95),
    'dark': mat('dark', (.028, .03, .034), .5, .5), 'steel': mat('steel', (.2, .22, .24), .45, .8), 'blue': mat('blue', (.03, .07, .16), .5, .4), 'cream': mat('cream', (.42, .4, .34), .55), 'orange': mat('orange', (.42, .14, .03), .55, .2),
    'rust': mat('rust', pic=tex('concrete_wall_006_d.jpg', 'rust.jpg', lambda a: a * [.75, .6, .52], 512), rough=.8, metal=.3),
    'haz': mat('haz', pic=os.path.join(TMP, 'haz.png'), rough=.6), 'signs': mat('signs', pic=os.path.join(TMP, 'signs.png'), rough=.5),
    'glow_tube': mat('glow_tube', (0, 0, 0), emit=(.8, .92, 1), k=6), 'dead_tube': mat('dead_tube', (.3, .32, .33), .3), 'glow_red': mat('glow_red', (0, 0, 0), emit=(1, .05, .03), k=6), 'glow_green': mat('glow_green', (0, 0, 0), emit=(.15, 1, .5), k=2.2),
    'glow_ledr': mat('glow_ledr', (.02, 0, 0), emit=(1, .04, .02), k=1.1), 'glow_ledg': mat('glow_ledg', (0, .02, 0), emit=(.08, 1, .3), k=.7), 'liquid': mat('liquid', (.05, .4, .24), .1, emit=(.04, .42, .22), k=.5)}
# ---------- shapes ----------
FACES = {}          # material -> list of (points, uvs, tint). 'shell' gets a light picture, the rest gets light at every corner
SHELL = {}
def quad(m, pts, uv=None, tint=1., s=2., shell=False):
    pts = [V(p) for p in pts]
    if uv is None:
        n = (pts[1] - pts[0]).cross(pts[3] - pts[0]); a = [abs(c) for c in n]
        uv = [(p.x / s, p.y / s) if a[2] >= max(a[:2]) else ((p.y / s, p.z / s) if a[0] > a[1] else (p.x / s, p.z / s)) for p in pts]
    (SHELL if shell else FACES).setdefault(m, []).append((pts, uv, tint if isinstance(tint, tuple) else (tint,) * 3))
def box(m, c, d, rz=0, s=2., bev=0, mx=None, skip=''):
    M = mx or Matrix.Translation(V(c)) @ Matrix.Rotation(rz, 4, 'Z'); x, y, z = d[0] / 2, d[1] / 2, d[2] / 2
    F = {'t': [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], 'b': [(-x, y, -z), (x, y, -z), (x, -y, -z), (-x, -y, -z)], 's': [(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)], 'n': [(x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z)], 'e': [(x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)], 'w': [(-x, y, -z), (-x, -y, -z), (-x, -y, z), (-x, y, z)]}
    for k, q in F.items():
        if k in skip: continue
        q = [M @ V(p) for p in q]; a, b = (q[1] - q[0]).length, (q[3] - q[0]).length; na, nb = (max(1, round(l / .95)) if l > 1.3 and min(d) > .015 else 1 for l in (a, b)); L_ = lambda u, v: q[0].lerp(q[1], u).lerp(q[3].lerp(q[2], u), v)
        for i in range(na):
            for j in range(nb): quad(m, [L_(i / na, j / nb), L_((i + 1) / na, j / nb), L_((i + 1) / na, (j + 1) / nb), L_(i / na, (j + 1) / nb)], s=s, uv=None if s != 1 or m != 'haz' else [((p - q[0]).dot((q[1] - q[0]).normalized()) / 1, (p - q[0]).dot((q[3] - q[0]).normalized()) / .25) if a > b else ((p - q[0]).dot((q[3] - q[0]).normalized()) / 1, (p - q[0]).dot((q[1] - q[0]).normalized()) / .25) for p in (L_(i / na, j / nb), L_((i + 1) / na, j / nb), L_((i + 1) / na, (j + 1) / nb), L_(i / na, (j + 1) / nb))])
def cyl(m, a, b, r, n=14, caps=True, r2=None, s=1.):
    if (V(b) - V(a)).length > 1.4 and r > .04 and r2 is None:
        k = max(2, round((V(b) - V(a)).length))
        for i in range(k): cyl(m, V(a).lerp(V(b), i / k), V(a).lerp(V(b), (i + 1) / k), r, n, False)
        if caps: cyl(m, V(a), V(a) + (V(b) - V(a)) * .001, r, n); cyl(m, V(b) - (V(b) - V(a)) * .001, V(b), r, n)
        return
    a, b = V(a), V(b); z = (b - a).normalized(); x = z.orthogonal().normalized(); y = z.cross(x); L = (b - a).length; r2 = r if r2 is None else r2; P = [(math.cos(t * math.tau / n), math.sin(t * math.tau / n)) for t in range(n + 1)]
    for t in range(n):
        p, q = P[t], P[t + 1]; quad(m, [a + (x * p[0] + y * p[1]) * r, a + (x * q[0] + y * q[1]) * r, b + (x * q[0] + y * q[1]) * r2, b + (x * p[0] + y * p[1]) * r2], [(t / n * 3, 0), ((t + 1) / n * 3, 0), ((t + 1) / n * 3, L / s), (t / n * 3, L / s)])
        if caps:
            for o, rr, sg in ((a, r, -1), (b, r2, 1)):
                c = [o, o + (x * p[0] + y * p[1]) * rr, o + (x * q[0] + y * q[1]) * rr]; c = c if sg > 0 else [c[0], c[2], c[1]]; quad(m, [c[0], c[1], c[2], c[2]], [(0, 0), (1, 0), (1, 1), (1, 1)])
SIGNED = []
def sign(name, p, face, w=1.5):
    SIGNED.append((V(p), w * .45)); sign_(name, p, face, w)
def ell(m, c, r, sq, n=7):
    P = lambda i, j: V((c[0] + r * sq[0] * math.sin(i / n * math.pi) * math.cos(j / n * math.pi), c[1] + r * sq[1] * math.sin(i / n * math.pi) * math.sin(j / n * math.pi), c[2] + r * sq[2] * math.cos(i / n * math.pi)))
    for i in range(n):
        for j in range(n * 2): quad(m, [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], [(0, 0), (1, 0), (1, 1), (0, 1)])
def sign_(name, p, face, w):
    """a sign hung on a wall. face: which way it looks, 'n' 's' 'e' 'w'"""
    k = SIGNS.index(name); u, v = (k % 2) / 2, 1 - (k // 2) / 11; h = w / 4; a = {'s': 0, 'e': math.pi / 2, 'n': math.pi, 'w': -math.pi / 2}[face]; M = Matrix.Translation(V(p)) @ Matrix.Rotation(a, 4, 'Z')
    box('dark', 0, (w + .06, .03, h + .06), mx=M); quad('signs', [M @ V(q) for q in ((-w / 2, -.02, -h / 2), (w / 2, -.02, -h / 2), (w / 2, -.02, h / 2), (-w / 2, -.02, h / 2))], [(u, v - 1 / 11), (u + .5, v - 1 / 11), (u + .5, v), (u, v)])
GLOWS = []; 
def area(p, power, col, sx=1.2, sy=.3, rot=(0, 0, 0)):
    l = bpy.data.lights.new('L', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = col; o = bpy.data.objects.new('L', l); o.location = p; o.rotation_euler = rot; S.collection.objects.link(o)
def point(p, power, col, r=.12):
    l = bpy.data.lights.new('P', 'POINT'); l.energy = power; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('P', l); o.location = p; S.collection.objects.link(o)
COOL = (.8, .92, 1)
def lamp(x, y, z, power=60, turn=0, on=True, drop=.05):
    power *= 2.5 if z < 3.4 else 2.1
    M = Matrix.Translation((x, y, z - drop)) @ Matrix.Rotation(turn, 4, 'Z'); box('steel', 0, (1.5, .34, .07), mx=M)
    for s in (-.08, .08): box('glow_tube' if on else 'dead_tube', 0, (1.36, .06, .04), mx=M @ Matrix.Translation((0, s, -.05)))
    if drop > .2:
        for s in (-.6, .6): cyl('dark', M @ V((s, 0, 0)), M @ V((s, 0, drop)), .01, 5, False)
    if on: GLOWS.append((x, y, z - drop - .09, 0)); area((x, y, z - drop - .1), power, COOL, 1.3, .25, (0, 0, turn)); point((x, y, z - drop - .42), power * .2, COOL, .2)
def alarm(x, y, z, face, power=70):
    d = V({'s': (0, -1, 0), 'n': (0, 1, 0), 'e': (1, 0, 0), 'w': (-1, 0, 0)}[face]); p = V((x, y, z)); box('dark', p + d * .03, (.26, .26, .34)); cyl('glow_red', p + d * .1, p + d * .24, .09, 12); point(p + d * .42, power, (1, .06, .035)); GLOWS.append((*(p + d * .26), 1))

# ---------- floors, ceilings, walls ----------
T = .12; WALLS = []; PAINT = dict(M=1.15, G=1.2, K=1.1, h=1.15, W=1.4, B=1.15, C=1.3, E=1.15, O=1.0)
for j in range(NY):
    for i in range(NX):
        c = cell(i, j)
        if c == '.': continue
        x0, x1, y1, y0 = X(i), X(i + 1), Y(j), Y(j + 1); H = HGT[c]
        quad('floor2' if c in 'hvBX' else 'floor', [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], shell=True)
        quad('ceil', [(x0, y1, H), (x1, y1, H), (x1, y0, H), (x0, y0, H)], s=4, shell=True)
        for side, di, dj, a, b in (('n', 0, -1, (x0, y1), (x1, y1)), ('s', 0, 1, (x1, y0), (x0, y0)), ('e', 1, 0, (x1, y1), (x1, y0)), ('w', -1, 0, (x0, y0), (x0, y1))):
            o = cell(i + di, j + dj)
            if o == c: continue
            key = {'n': (i, j - 1, 's'), 's': (i, j, 's'), 'e': (i, j, 'e'), 'w': (i - 1, j, 'e')}[side]; kind = DOORS.get(key) if o != '.' else None
            a, b = V((*a, 0)), V((*b, 0)); d = (b - a) / 4; n = V((d.y, -d.x, 0)); w, h = SIZE.get(kind, (0, 0)); h = min(H, HGT[o]) - .35 if kind == 'open' else h; g0, g1 = 2 - w / 2, 2 + w / 2     # a to b runs left to right as seen from inside
            P = lambda u, z, t=T: a + d * u + n * t + V((0, 0, z))
            for u0, u1, z0, z1 in ([(0, 4, 0, H)] if not w else [(0, g0, 0, H), (g1, 4, 0, H), (g0, g1, h, H)]):
                # corners: walls stand proud of the line by T, so pull the ends in where they meet another wall
                zs = [z0, PAINT[c], z1] if z0 == 0 and c in PAINT else [z0, z1]
                for q0, q1 in zip(zs, zs[1:]): quad('paint' if len(zs) > 2 and q0 == 0 else 'wall', [P(u0, q0), P(u1, q0), P(u1, q1), P(u0, q1)], tint=WALLT[c], shell=True)
                if z0 == 0 and c != 'v': M = Matrix.Translation(P((u0 + u1) / 2, .08, T + .012)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'); box('dark', 0, (u1 - u0, .024, .16), mx=M, skip='b')
            WALLS.append((a, d, n, c, H, kind, i, j, side))
            if w and side in 'se':          # the frame, once for both sides
                M = Matrix.Translation(a) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'); D = 2 * T + .1; f = 'steel' if kind in ('vent', 'lift') else 'dark'
                for u in (g0, g1): box(f, 0, (.12, D, h), mx=M @ Matrix.Translation((u, 0, h / 2)))
                box(f, 0, (w + .24, D, .12), mx=M @ Matrix.Translation((2, 0, h + .02)))
                if kind in ('haz', 'lift'):
                    B = M @ Matrix.Translation((2, 0, h + .26)); x, y, z = w / 2 + .12, T + .07, .2; box('dark', 0, (2 * x, 2 * y - .01, 2 * z), mx=B)
                    for sg in (-1, 1): quad('haz', [B @ V(q) for q in ((-x * sg, -y * sg, -z), (x * sg, -y * sg, -z), (x * sg, -y * sg, z), (-x * sg, -y * sg, z))], [(0, 0), (1, 0), (1, 1), (0, 1)])
# where a corridor turns, the two walls stop short of each other by T: close the corner
for j in range(1, NY):
    for i in range(1, NX):
        four = {(sx, sy): cell(i - (sx < 0), j - (sy > 0)) for sx in (-1, 1) for sy in (-1, 1)}
        for (sx, sy), o in four.items():
            c = [v for k, v in four.items() if k != (sx, sy)]
            if c[0] == '.' or c[0] == o or len(set(c)) > 1: continue
            x, y, H = X(i), Y(j), HGT[c[0]]
            for p, q, n in (((x - sx * T, y - sy * T), (x, y - sy * T), (0, -sy)), ((x - sx * T, y - sy * T), (x - sx * T, y), (-sx, 0))):
                w = [(*p, 0), (*q, 0), (*q, H), (*p, H)]
                if (V(w[1]) - V(w[0])).cross(V(w[3]) - V(w[0])).dot(V((*n, 0))) < 0: w = [w[1], w[0], w[3], w[2]]
                quad('wall', w, tint=WALLT[c[0]], shell=True)
mid = lambda i, j: (X(i) + 2, Y(j) - 2)

# ---------- Poly Haven's Blender kits ----------
PROPS = []; KIT = {}
def kit(n, want=None, tris=1200, drop=''):
    """bring in one model, joined to a single mesh and thinned out"""
    key = (n, want)
    if key in KIT: return KIT[key]
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(KITS, 'm', n, n + '.gltf')); new = [o for o in bpy.data.objects if o not in old]; L = []
    for o in new:
        if o.type != 'MESH' or want and want not in o.name or drop and drop in o.name: continue
        me = o.data.copy(); me.transform(o.matrix_world); L.append(bpy.data.objects.new('k', me))
    for o in new: bpy.data.objects.remove(o)
    for o in L: S.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.data.calc_loop_triangles(); t = len(o.data.loop_triangles)
    if t > tris:
        for q in range(2):
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0006); bm.to_mesh(o.data); bm.free()
            m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / t); bpy.ops.object.modifier_apply(modifier='d'); o.data.calc_loop_triangles(); t = len(o.data.loop_triangles)
            if t <= tris * 1.15: break
    b = np.array([v.co for v in o.data.vertices]); lo, hi = b.min(0), b.max(0); o.data.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    S.collection.objects.unlink(o); KIT[key] = (o.data, hi - lo); return KIT[key]
BLOCK = []; BOXES = []
def put(n, x, y, z=0, a=0, s=1., want=None, tris=1200, rot=None, block=True, drop=''):
    me, sz = kit(n, want, tris, drop); o = bpy.data.objects.new('prop', me.copy()); M = Matrix.Translation((x, y, z)) @ (rot or Matrix.Rotation(a, 4, 'Z')) @ Matrix.Diagonal((s, s, s, 1)); o.data.transform(M); S.collection.objects.link(o); PROPS.append(o)
    v = np.array([q.co for q in o.data.vertices]); lo, hi = v.min(0), v.max(0)
    BOXES.append((lo, hi))
    if block and lo[2] < 2: BLOCK.append((lo[0], lo[1], hi[0], hi[1]))
    return hi[2]
def solid(x0, y0, x1, y1): BLOCK.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
def barrels(x, y, n):
    for k in range(n): t = k * 2.4 + R.random(); r = 0 if n == 1 else .4 + .1 * k; put(R.choice(['Barrel_01', 'Barrel_02', 'barrel_03']), x + r * math.cos(t), y + r * math.sin(t), 0, R.random() * 6, tris=420)
def crate(x, y, z=0, a=0, s=1.6): return put('wooden_crate_02', x, y, z, a, s, tris=520)
def boxes(x, y, z, n, w=1.):
    for k in range(n): put('cardboard_box_01', x + (k - (n - 1) / 2) * w / n + R.uniform(-.03, .03), y, z, R.uniform(-.3, .3), R.uniform(.7, 1.0), tris=130, block=False)
PIPE = 'modular_industrial_pipes_01'
def pipes(a, b, s=1.):
    """a run of kit pipes from a to b"""
    a, b = V(a), V(b); d = b - a; L = d.length; seg = 1.95 * s; n = max(1, round(L / seg)); q = V((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    for k in range(n): put(PIPE, *(a + d * (k / n)), rot=q @ Matrix.Diagonal((1, 1, L / n / seg, 1)), s=s, want='pipe02', tris=260, block=False)
def duct(a, b):
    a, b = V(a), V(b); d = b - a; L = d.length; n = max(1, round(L / 1.8)); yaw = math.atan2(d.y, d.x) - math.pi / 2
    for k in range(n): put('modular_airduct_rectangular_01', *(a + d * ((k + .5) / n)), rot=Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Diagonal((1.15, L / n / 1.8, 1.05, 1)), want='tripple_01', tris=260, block=False)
def shelf(x, y, a):
    """tall blue storage racks, like a warehouse has"""
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z')
    for u in (-1.45, 1.45):
        for v in (-.42, .42): box('blue', 0, (.09, .09, 3.5), mx=M @ Matrix.Translation((u, v, 1.75)))
        for z in (.7, 1.9, 3.1): box('blue', 0, (.05, .8, .05), mx=M @ Matrix.Translation((u, 0, z)))
    for z in (.35, 1.5, 2.65):
        for v in (-.42, .42): box('orange', 0, (2.9, .06, .12), mx=M @ Matrix.Translation((0, v, z)))
        box('steel', 0, (2.86, .84, .04), mx=M @ Matrix.Translation((0, 0, z + .06)))
        for k in range(3):
            if R.random() < .74:
                p = M @ V((-.95 + k * .95, R.uniform(-.08, .08), z + .08)); w = R.random()
                if w < .5: put('cardboard_box_01', *p, a + R.uniform(-.2, .2) + math.pi / 2, R.uniform(1.4, 1.75), tris=130, block=False)
                elif w < .75: put('wooden_crate_01', *p, a + R.uniform(-.1, .1), 1, tris=420, block=False)
                else: put('industrial_pastic_container', *p, a + R.uniform(-.1, .1) + math.pi / 2, 1.1, tris=420, block=False)
    c = [M @ V((u, v, 0)) for u in (-1.5, 1.5) for v in (-.47, .47)]; solid(min(p.x for p in c), min(p.y for p in c), max(p.x for p in c), max(p.y for p in c))
SPOT = {}; STASH = []
def stash(x, y, z): STASH.append((x, y, z))

# --- the lab: you start here, with the computer in front of you ---
cx = X(7); dy = Y(12) - 1.35; SPOT['spawn'] = (cx, dy - 2, 0); SPOT['computer'] = (cx, dy, .79)
put('metal_office_desk', cx, dy, 0, 0, tris=1100); 
# the computer: a fat old monitor. The game draws the picture and the keyboard
box('cream', (cx, dy + .27, 1.17), (.96, .3, .7), skip='s'); box('cream', (cx, dy + .5, 1.15), (.72, .24, .52)); box('dark', (cx, dy + .24, .81), (.6, .36, .05))
for u, w, z, h in ((0, .96, 1.49, .06), (0, .96, .86, .08), (-.445, .07, 1.17, .7), (.445, .07, 1.17, .7)): box('cream', (cx + u, dy + .1, z), (w, .06, h))
area((cx, dy + .05, 1.18), 9, (.35, 1, .6), .8, .5, (-math.pi / 2, 0, 0))
put('metal_trash_can', cx + 1.5, dy + .1, want='metal_trash_can', drop='rust', tris=600)
for x, on in ((X(6), 1), (X(8), 1)): lamp(x, Y(12) - 2, 4.6, 75, 0, on, .6)
lamp(X(6), Y(10) - 3, 4.6, 45, 0, False, .6); lamp(X(8), Y(10) - 3, 4.6, 55, 0, True, .6)
alarm(X(5) + .13, Y(11) - 1, 3.1, 'e', 85)
for z, x in ((4.1, .42), (3.72, .42)): pipes((X(5) + x, Y(14) + .1, z), (X(5) + x, Y(10) - .1, z), 1.1)
for k in range(5): box('dark', (X(5) + .4, Y(10) - 1 - k * 3.4, 4.35), (.8, .06, .5))
duct((X(9) - .55, Y(14) + .2, 3.9), (X(9) - .55, Y(10) - .2, 3.9))
barrels(X(5) + 1, Y(13) - 2.6, 3); crate(X(9) - .9, Y(13) - 2.4, 0, 0); crate(X(9) - .95, Y(13) - 1.1, 0, .1); crate(X(9) - .9, Y(13) - 1.8, .72, .05)
put('utility_box_02', X(5) + 2.2, Y(10) - .45, tris=700); put('utility_box_01', X(5) + 3.1, Y(10) - .45, tris=600); put('steel_frame_shelves_02', X(9) - .5, Y(11) - 1.5, 0, math.pi / 2, 1, tris=900); put('steel_frame_shelves_02', X(9) - .5, Y(11) - 2.2, 0, math.pi / 2, 1, tris=900)
boxes(X(9) - .5, Y(11) - 1.5, .98, 1); put('industrial_microscope', X(9) - .5, Y(11) - 2.2, .98, 2, 1, tris=700, block=False)
box('glow_green', (X(5) + 2.2, Y(10) - .7, .8), (.3, .02, .18)); area((X(5) + 2.2, Y(10) - .75, .8), 5, (.15, 1, .5), .3, .18, (-math.pi / 2, 0, 0))
put('korean_fire_extinguisher_01', X(8) + .5, Y(10) - .4, 0, 0, tris=600); put('fire_alarm', X(8) + .5, Y(10) - .16, 1.5, 0, 1.4, tris=300, block=False)
sign('SUBLEVEL 9', (X(6) + .7, Y(10) - .15, 3.1), 's', 2.4); put('security_camera_01', X(9) - .4, Y(10) - .4, 3.6, 2.4, 1.2, tris=700, block=False)
SPOT['board'] = (X(6) - .4, Y(10) - .14, 2.05)
box('steel', (X(6) - .4, Y(10) - .13, 2.05), (2.2, .03, 1.35))
area((X(6) - .4, Y(10) - 1, 3.2), 14, (1, .92, .8), .8, .2, (-.5, 0, 0))

# --- the corridors ---
for i in range(0, 14):
    for j in (4, 5, 9):
        if cell(i, j) != 'h': continue
        x, y = mid(i, j)
        if i % 2 == (j % 2): lamp(x, y, 4.4, 62, 0, R.random() < .8)
for j in (6, 7, 8):
    for i in (0, 5, 13):
        if j != 7: lamp(*mid(i, j), 4.4, 58, math.pi / 2, R.random() < .8)
pipes((X(0) + .1, Y(9) - 3.6, 4.0), (X(6), Y(9) - 3.6, 4.0), .9); pipes((X(9), Y(9) - 3.6, 4.0), (X(14) - .1, Y(9) - 3.6, 4.0), .9); pipes((X(0) + .35, Y(4) - .2, 3.95), (X(0) + .35, Y(10) + .2, 3.95), .9); pipes((X(14) - .35, Y(5) - .2, 3.95), (X(14) - .35, Y(8), 3.95), .9)
duct((X(6), Y(5) - .55, 3.8), (X(14) - .5, Y(5) - .55, 3.8))
alarm(X(0) + .13, Y(4) - 2, 2.5, 'e', 45); alarm(X(14) - .13, Y(9) - 2, 2.5, 'w', 55); alarm(X(5) + 2, Y(4) - .13, 2.6, 's', 35)
barrels(X(0) + .8, Y(9) - 3, 2); crate(X(13) + 3.2, Y(5) - .9, 0, .2); crate(X(13) + 3.2, Y(6) - 3.4, 0, 0); put('hand_truck', X(5) + 3.4, Y(8) - 3.2, 0, 1.2, 1, tris=800)
put('metal_trash_can', X(9) + 1.6, Y(9) - .5, want='metal_trash_can', drop='rust', tris=600); put('WetFloorSign_01', X(5) + 2.4, Y(5) - 2.6, 0, .5); put('trashbag', X(5) + .6, Y(4) - .5, tris=400); put('trashbag', X(5) + 1.1, Y(4) - .45, 0, 1, tris=400)
put('industrial_storage_cart', X(10) + .4, Y(5) - 3.1, 0, 0, tris=1200)
for n, x, y, f in (('LAB', X(7) + 2, Y(10) + .15, 'n'), ('BOILERS', X(5) + .6, Y(9) - .15, 's'), ('TEST HALL', X(6) + 4, Y(9) - .15, 's'), ('OFFICE', X(1) + 2, Y(10) + .15, 'n'), ('EXIT LIFT', X(12) + 3.6, Y(10) + .15, 'n'), ('SPECIMENS', X(1) + 2, Y(4) - .15, 's'), ('STORAGE', X(8) + .6, Y(5) - .15, 's')):
    sign(n, (x, y, 2.4 if n in ('OFFICE', 'SPECIMENS') else 2.96), f, 1.1) if n in ('OFFICE', 'SPECIMENS') else sign(n, (x + (-2.0), y, 2.2), f, 1.1)
lamp(X(0) + 2.2, Y(9) - 2, 4.4, 56); lamp(X(0) + 2, Y(6) - 2, 4.4, 50, math.pi / 2); lamp(X(3), Y(4) - 2, 4.4, 56); stash(X(0) + 1, Y(5) - 2, .25); stash(X(13) + 2.9, Y(6) - 1, .25)

# --- storage: racks, crates, a deck to climb on ---
for x, y, a in ((X(7), Y(1) - 1.4, math.pi / 2), (X(7), Y(2) - .8, math.pi / 2), (X(9), Y(1) - 1.4, math.pi / 2), (X(9), Y(2) - .8, math.pi / 2), (X(8) + .2, Y(0) - .75, 0), (X(9) + .6, Y(0) - .75, 0), (X(11) + 1, Y(4) - 1.2, 0)): shelf(x, y, a)
dx0, dx1, dy0, dy1 = X(11) - .5, X(13) - .15, Y(2), Y(0) - .15      # the deck
box('steel', ((dx0 + dx1) / 2, (dy0 + dy1) / 2, 2.9), (dx1 - dx0, dy1 - dy0, .14)); box('haz', ((dx0 + dx1) / 2, dy0 - .02, 2.9), (dx1 - dx0, .04, .2), s=1); box('haz', (dx0 - .02, (dy0 + dy1) / 2, 2.9), (.04, dy1 - dy0, .2), s=1)
for x in (dx0 + .2, dx1 - .2):
    for y in (dy0 + .2, dy1 - .2): box('blue', (x, y, 1.42), (.18, .18, 2.84)); solid(x - .1, y - .1, x + .1, y + .1)
for x in np.linspace(dx0 + 2.6, dx1, 6): cyl('orange', (x, dy0 + .06, 2.95), (x, dy0 + .06, 3.9), .025, 6)
cyl('orange', (dx0 + 2.6, dy0 + .06, 3.9), (dx1, dy0 + .06, 3.9), .03, 6)
crate(dx0 - .7, Y(1) - 1, 0, 0, 1.9); crate(dx0 - .7, Y(1) + .1, 0, 0, 1.9); crate(dx0 - .65, Y(1) + .1, .86, .06, 1.9); crate(dx0 - .6, Y(0) - 1.2, 0, 0, 1.9); crate(dx0 - .6, Y(0) - 1.2, .86, 0, 1.9); crate(dx0 - .6, Y(0) - 1.1, 1.72, .1, 1.7)
crate(X(12), Y(0) - 1, 2.97, 0, 1.5); boxes(X(12) + 1.6, Y(0) - 1, 2.97, 2, 1.4); barrels(X(6) + 1, Y(0) - 1.2, 4); barrels(X(12) + 3, Y(3) - .6, 3); crate(X(6) + 1, Y(4) - .6, 0, .1); crate(X(6) + 1, Y(3) - 2.8, 0, 0); crate(X(6) + 1, Y(4) + .1, .72, 0)
put('wooden_military_crate', X(9) + 2.6, Y(3) - 1.2, 0, .3, 1.2, tris=900); put('wooden_military_crate', X(9) + 2.6, Y(3) - 1.15, .5, .5, 1.2, tris=900); put('old_military_compressor', X(12) + 2.9, Y(4) - 1, 0, 0, 1, tris=1800); put('hand_truck', X(10) + .3, Y(0) - .6, 0, 3, 1, tris=800); put('propane_tank', X(9) + 3.8, Y(3) - 1, tris=400)
for x, y, on in ((X(8), Y(1) - .8, 1), (X(8), Y(3), 1), (X(10), Y(1) - .8, 1), (X(10), Y(3), 1), (X(12), Y(3), 0), (X(12), Y(1), 1), (X(8), Y(4) - 2, 0), (X(11), Y(4) - 1, 1)): lamp(x, y, 6.2, 120, 0, on, .05)
alarm(X(10), Y(0) - .13, 4.4, 's', 60); duct((X(6) + .6, Y(5) + .3, 5.4), (X(6) + .6, Y(0) - .3, 5.4)); sign('IT HEARS YOU RUN', (X(12), Y(5) + .15, 2.4), 'n', 1.8)
stash(X(12) + 2, Y(0) - 2.4, 3.2); stash(X(7), Y(2) - .8, 1.85); stash(X(6) + 2.3, Y(1), .25)

# --- boilers: black pillars, beams and old tanks ---
def boiler(x, y, r=.85, h=2.7):
    cyl('rust', (x, y, .18), (x, y, h), r, 20); cyl('steel', (x, y, h), (x, y, h + .35), r, 20, r2=r * .55); cyl('dark', (x, y, 0), (x, y, .18), r + .1, 20); cyl('steel', (x, y, h + .3), (x, y, 4.4), .16, 12)
    for z in (.7, 1.5, 2.3): cyl('dark', (x, y, z), (x, y, z + .07), r + .025, 20)
    solid(x - r, y - r, x + r, y + r)
for x, y in ((X(1) + 1.2, Y(5) - 1.3), (X(1) + 1.2, Y(5) - 3.7), (X(4) + 2.7, Y(5) - 1.3), (X(1) + 1.2, Y(8) - 2.6)): boiler(x, y)
for x in (X(2) + 1, X(4) - 1):
    for y in (Y(6) - 1.2, Y(8) + .4): cyl('dark', (x, y, 0), (x, y, 4.4), .42, 18, False); cyl('steel', (x, y, 0), (x, y, .3), .52, 18); cyl('steel', (x, y, 3.9), (x, y, 4.05), .5, 18); solid(x - .45, y - .45, x + .45, y + .45)
for k in range(5): box('dark', (X(3), Y(5) - 1.4 - k * 3.3, 4.27), (15.8, .22, .26))
mx, my = X(3), Y(7) + .2      # the control desk between the pillars
box('steel', (mx, my, .55), (2.2, .8, 1.1)); box('dark', (mx, my, 1.15), (2.3, .9, .1)); solid(mx - 1.2, my - .5, mx + 1.2, my + .5)
for sx in (-.55, .55):
    for sy in (-1, 1): box('glow_green', (mx + sx, my + sy * .405, .75), (.42, .02, .34)); area((mx + sx, my + sy * .45, .75), 7, (.15, 1, .45), .4, .3, (math.pi / 2 * -(-sy if sy > 0 else 1), 0, 0) if sy < 0 else (math.pi / 2, 0, 0))
put('Television_01', mx - .5, my, 1.2, .2, 1, tris=700, block=False); barrels(X(4) + 3, Y(8) - 2.9, 3); crate(X(4) + 3, Y(6) - 3, 0, 0); crate(X(4) + 3, Y(6) - 3, .72, .1); put('small_lpg_tank', X(1) + .7, Y(7) - 2, tris=600); put('metal_tool_chest', mx + .6, my, 1.2, .4, 1, tris=800, block=False)
for x, y, on in ((X(2), Y(5) - 2, 1), (X(4), Y(5) - 2, 1), (X(3), Y(7) - 1.2, 1), (X(2), Y(8) - 2, 0), (X(4), Y(8) - 2, 1)): lamp(x, y, 4.2, 58, 0, on, .1)
alarm(X(1) + .13, Y(7) - .6, 3, 'e', 95); pipes((X(1) + .3, Y(5) - .2, 3.7), (X(1) + .3, Y(9) + .2, 3.7), 1.2); pipes((X(5) - .35, Y(5) - .2, 3.6), (X(5) - .35, Y(9) + .2, 3.6), 1.2)
stash(X(1) + 2.6, Y(5) - 2.5, .25); stash(X(4) + 3, Y(6) - 3, 1.7); stash(X(1) + 1.1, Y(9) + .7, .6)

# --- the test hall: white and nearly empty ---
for x, y, on in ((X(7), Y(6) - 2.4, 1), (X(9), Y(6) - 2.4, 1), (X(7), Y(8) - 1.6, 0), (X(9), Y(8) - 1.6, 1), (X(10) + 2, Y(7) - 2, 1)): lamp(x, y, 5.2, 85, math.pi / 2, on, .5)
alarm(X(6) + .13, Y(8) - 1, 3.3, 'e', 110)
for z in (4.4, 3.95): pipes((X(6) + .4, Y(6) - .2, z), (X(6) + .4, Y(9) + .2, z), 1.3)
for y in (Y(6) - .4, Y(9) + .4): box('dark', (X(8) + 2, y, 4.95), (19.8, .3, .4))
for x in (X(7) + 2, X(9) + 2):
    box('pillar', (x, Y(7) - 2, 2.6), (.9, .9, 5.2)); box('haz', (x, Y(7) - 2, .5), (.94, .94, .5), s=1); solid(x - .5, Y(7) - 2.5, x + .5, Y(7) - 1.5)
crate(X(10) + 3, Y(6) - 1, 0, 0); crate(X(10) + 3, Y(6) - 1, .72, .15); put('utility_box_02', X(6) + 3.4, Y(6) - .45, tris=700); put('power_box_01', X(10), Y(6) - .18, 1.4, 0, 1.5, tris=500, block=False); put('SchoolDesk_01', X(8) + 2, Y(7) - 1.6, 0, .2, 1.1, tris=900); put('WetFloorSign_01', X(8), Y(8) - 2, 0, 1); sign('DO NOT LOOK AWAY', (X(8) + 2, Y(6) - .15, 3.4), 's', 2.4)
stash(X(8) + 2, Y(7) - 2.7, .25); stash(X(10) + 3.3, Y(7) - 1, .25); stash(X(11) + 2, Y(8) - 2, .25)

# --- specimens: glass tanks, two of them broken open ---
TANKS = []
def tank(x, y, broken=False):
    cyl('dark', (x, y, 0), (x, y, .45), .78, 22); cyl('steel', (x, y, .45), (x, y, .55), .7, 22); cyl('dark', (x, y, 2.75), (x, y, 3.2), .78, 22); cyl('steel', (x, y, 3.2), (x, y, 4.2), .2, 10); solid(x - .8, y - .8, x + .8, y + .8)
    if not broken:
        E = lambda p, r, sq: ell('flesh', (x + p[0], y + p[1], p[2]), r, sq)
        E((0, .05, 1.72), .2, (1, .8, 1.35)); E((0, -.13, 2.1), .15, (.95, 1.1, 1.05)); E((0, -.1, 1.4), .17, (1.1, .9, .9))
        for s in (-1, 1): [cyl('flesh', a_, b_, r_, 7) for a_, b_, r_ in (((x + s * .17, y, 1.9), (x + s * .3, y - .12, 1.55), .055), ((x + s * .3, y - .12, 1.55), (x + s * .13, y - .3, 1.3), .045), ((x + s * .1, y - .05, 1.35), (x + s * .2, y - .28, 1.12), .065), ((x + s * .2, y - .28, 1.12), (x + s * .15, y - .05, .85), .045))]
        for k in range(3): cyl('rubber', (x + .05 * k, y + .1, 1.9), (x + .12 * k - .1, y + .12, 2.75), .014, 5, False)
    if not broken: cyl('liquid', (x, y, .55), (x, y, 2.75), .56, 22); point((x, y - 1.1, 1.6), 9, (.12, 1, .5), .4); point((x, y + 1.1, 1.6), 9, (.12, 1, .5), .4)
    TANKS.append((x, y, broken))
for x, y, b in ((X(1) + 1.6, Y(0) - 1.6, 0), (X(2) + 1.6, Y(0) - 1.6, 1), (X(3) + 2, Y(0) - 1.6, 0), (X(4) + 2.2, Y(0) - 1.6, 0), (X(1) + 1.6, Y(2) - 1, 0), (X(4) + 2.4, Y(1) - 2.6, 1)): tank(x, y, b)
put('metal_office_desk', X(3), Y(2) - .2, 0, .1, tris=1100); put('Television_01', X(3) - .4, Y(2) - .2, .8, .3, 1, tris=700, block=False); put('industrial_microscope', X(3) + .5, Y(2) - .2, .8, .3, 1, tris=700, block=False); put('metal_stool_02', X(3) + .3, Y(2) + .9, tris=500); put('metal_stool_02', X(3) - 1.8, Y(2) + .7, .22, 1, rot=Matrix.Rotation(1.5, 4, 'X'), tris=500)
put('drawer_cabinet', X(1) + 1, Y(3) - 3.5, 0, math.pi, tris=1100); put('worn_metal_rack', X(1) + .5, Y(3) - 1, 0, math.pi / 2, tris=700); boxes(X(1) + .5, Y(3) - 1, 1.0, 1); put('trashbag', X(4) + 3.4, Y(3) - .7, tris=400)
for x, y, on in ((X(2) + 1, Y(1) - 2, 1), (X(4), Y(3) - 1.5, 1), (X(2), Y(3) - 1.5, 1)): lamp(x, y, 4.2, 58, 0, on, .1)
alarm(X(5) - .13, Y(2) - 1.6, 3, 'w', 50); stash(X(2) + 1.6, Y(0) - 2.1, .8); stash(X(1) + .7, Y(1) - 1.2, .25)

# --- the office ---
put('metal_office_desk', X(2), Y(11) - 1, 0, math.pi / 2, tris=1100); put('Television_01', X(2), Y(11) - .6, .8, 1.4, 1, tris=700, block=False); put('clipboard', X(2), Y(11) - 1.5, .8, 1, 1, tris=300, block=False); put('metal_office_desk', X(3) + 1.6, Y(11) + .4, 0, 0, tris=1100); put('drawer_cabinet', X(1) + .45, Y(10) - 2, 0, math.pi / 2, tris=1100); put('drawer_cabinet', X(1) + .45, Y(10) - 3.3, 0, math.pi / 2, tris=1100); put('worn_metal_rack', X(1) + 2.6, Y(13) + .5, tris=700); boxes(X(1) + 2.6, Y(13) + .5, 1, 2); put('metal_stool_02', X(2) + 1.1, Y(11) - 1, tris=500); put('metal_trash_can', X(4) - .6, Y(10) - .7, want='metal_trash_can', drop='rust', tris=600)
lamp(X(2) + 1, Y(11), 3.4, 40, 0, True); lamp(X(3) + .6, Y(12) - 2, 3.4, 34, 0, True); alarm(X(2) + 2, Y(13) + .13, 2.6, 'n', 25); stash(X(1) + .7, Y(12) - 2, .25); stash(X(3) + 1.6, Y(11) + .4, 1.05)

# --- the vault: behind the hazard door off the outer corridor. The game draws the door and what is worth taking ---
vx, vy = X(12), Y(7); SPOT['vaultdoor'] = (X(12) + 2, Y(6), 0); VAULT = []
lamp(vx - 1, vy, 3.2, 52); area((X(12) + 2, Y(6) - 1.2, 3.1), 14, (1, .75, .4), .8, .3); alarm(X(13) - .13, Y(7) - .6, 2.5, 'w', 22)
sign('VAULT', (X(12) - .95, Y(6) + .15, 2.15), 'n', 1.2);
# walls of deposit boxes, a few of them forced open
def deposit(x0, y0, dx, dy, face, n):
    a = {'e': math.pi / 2, 'n': math.pi, 's': 0, 'w': -math.pi / 2}[face]
    for k in range(n):
        for r in range(6):
            M = Matrix.Translation((x0 + dx * k * .52, y0 + dy * k * .52, .32 + r * .36)) @ Matrix.Rotation(a, 4, 'Z'); out = R.random() < .13
            box('dark', 0, (.51, .3, .35), mx=M, skip='n'); L_ = M @ Matrix.Translation((0, -.16 - (.12 if out else 0), 0)); box('plate' if (k + r) % 3 else 'steel', 0, (.46, .03 + (.24 if out else 0), .3), mx=L_, skip='n'); box('brass', 0, (.09, .03, .03), mx=L_ @ Matrix.Translation((.08, -.03 - (.12 if out else 0), 0)), skip='n'); box('dark', 0, (.05, .02, .05), mx=L_ @ Matrix.Translation((-.12, -.02 - (.12 if out else 0), 0)), skip='n')
deposit(X(11) + .7, Y(8) + .3, 1, 0, 'n', 13); solid(X(11), Y(8), X(13), Y(8) + .55); deposit(X(11) + .3, Y(6) - 1.0, 0, -1, 'e', 9)
# tables with gold on them, and cages
for tx in (X(11) + 2.3, X(12) + 1.6):
    box('steel', (tx, vy - .5, .78), (1.7, .8, .05)); box('dark', (tx, vy - .5, .2), (1.6, .7, .04))
    for sx in (-.78, .78):
        for sy in (-.34, .34): cyl('steel', (tx + sx, vy - .5 + sy, 0), (tx + sx, vy - .5 + sy, .78), .03, 7)
    solid(tx - .85, vy - .9, tx + .85, vy - .1)
def bar(x, y, z, a, s=1.):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(s, 4); b = [(-.1, -.045, 0), (.1, -.045, 0), (.1, .045, 0), (-.1, .045, 0), (-.085, -.032, .05), (.085, -.032, .05), (.085, .032, .05), (-.085, .032, .05)]
    for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): quad('gold', [M @ V(b[q]) for q in f])
for layer in range(3):
    for k in range(3 - layer):
        for q in range(2): bar(X(11) + 1.8 + k * .11 + layer * .055, vy - .62 + q * .22, .805 + layer * .052, math.pi / 2)
for k in range(5): bar(X(13) - .9 + R.uniform(-.5, .3), Y(6) - 3.2 + R.uniform(-.5, .5), .005, R.random() * 6)
pipes((X(11), Y(6) - .5, 3.0), (X(13), Y(6) - .5, 3.0), .8); duct((X(11), Y(8) + 1.4, 2.85), (X(13), Y(8) + 1.4, 2.85))
VAULT += [(X(11) + 2.5, vy - .5, .95), (X(11) + 2.95, vy - .4, .95), (X(12) + 1.2, vy - .5, .95), (X(12) + 1.7, vy - .4, .95), (X(12) + 2.1, vy - .6, .95), (X(12) + 3, Y(8) + 1.2, .4)]
CARDS = [(X(3) + 1.4, Y(11) + .3, .86), (X(2) + .05, Y(11) - 1.15, .86), (X(3) + 1.8, Y(2) - 2.5, 1.04)]

# --- the recycler, by the lab's door: it turns what you carry into coins ---
rx, ry = X(8) + 2.1, Y(10) - .62; SPOT['recycler'] = (rx, ry - .55, 1.05)
box('orange', (rx, ry, .55), (1.5, .8, 1.1)); box('dark', (rx, ry, .05), (1.6, .9, .1)); box('steel', (rx, ry + .12, 1.5), (1.5, .55, .8)); box('haz', (rx, ry - .405, .16), (1.5, .012, .14), s=1); box('dark', (rx, ry - .41, .78), (.92, .03, .34)); 
for k in range(9): box('rubber', (rx - .4 + k * .1, ry - .43, .78), (.085, .01, .32), skip='n')          # flaps you push things through
for k in range(7): cyl('steel', (rx - .45, ry - .47 - k * .045, .585), (rx + .45, ry - .47 - k * .045, .585), .02, 7)
for s in (-1, 1): box('orange', (rx + s * .5, ry - .6, .56), (.05, .38, .12))
box('glow_green', (rx - .38, ry - .16, 1.62), (.5, .012, .26)); area((rx - .38, ry - .25, 1.6), 5, (.15, 1, .5), .4, .2, (-math.pi / 2, 0, 0)); gauge_at = [(rx + .2, 1.66), (rx + .48, 1.66)]
for gx_, gz in gauge_at: cyl('brass', (gx_, ry - .155, gz), (gx_, ry - .2, gz), .1, 14); cyl('cream', (gx_, ry - .2, gz), (gx_, ry - .203, gz), .085, 14); box('orange', (gx_ + .02, ry - .206, gz + .02), (.012, .006, .08), rz=0)
for k in range(5): box(('glow_ledr', 'glow_ledg', 'glow_bulb')[k % 3], (rx + .1 + k * .1, ry - .16, 1.4), (.045, .02, .045))
cyl('dark', (rx + .6, ry + .2, 1.9), (rx + .6, ry + .2, 4.6), .11, 12); sign('RECYCLER', (rx - .25, Y(10) - .15, 2.35), 's', 1.35); solid(rx - .8, ry - .6, rx + .8, ry + .5)

# --- the mode lobby and the shop: room is kept here, the things themselves come after the wall details ---
lx, ly = X(7) + 2, Y(15); SPOT['sandbox'] = (X(6) + .34, ly, 0); SPOT['beast'] = (X(9) - .34, ly, 0); SHOPS = {}
solid(X(4) + 1.6, Y(16) - 1.6, X(6) + 1.8, Y(20) + 3.4); solid(X(4), Y(20), X(9) - 1, Y(20) + 2.6); solid(X(10) - 2.6, Y(16) - 1, X(10), Y(20) + .6); solid(X(6), ly - 2.4, X(6) + .5, ly + 2.4); solid(X(9) - .5, ly - 2.4, X(9), ly + 2.4)
SIGNED.append((V((lx, Y(16), 3.4)), 1.9))

# --- strings of coloured lights somebody hung up when people still worked here ---
def fairy(a, b, sag, n):
    a, b = V(a), V(b); P = [a.lerp(b, t / n) - V((0, 0, sag * 4 * (t / n) * (1 - t / n))) for t in range(n + 1)]
    for p, q in zip(P, P[1:]): cyl('rubber', p, q, .008, 4, False)
    for k, p in enumerate(P[1:-1]):
        if R.random() < .12: continue
        c = k % 4; cyl('rubber', p, p - V((0, 0, .04)), .014, 5); cyl(('glow_ledr', 'glow_ledg', 'glow_bulb', 'glow_blueb')[c], p - V((0, 0, .04)), p - V((0, 0, .1)), .022, 6, r2=.006)
        if k % 3 == 0: point(p - V((0, 0, .25)), 1.6, ((1, .1, .05), (.1, 1, .3), (1, .55, .15), (.15, .35, 1))[c], .06)
for k in range(3): fairy((X(6) + k * 4 - .9, Y(10) - .3, 3.9), (X(6) + k * 4 + 3.1, Y(10) - .3, 3.9), .4, 13)
for k in range(4): fairy((X(5) + .3 if k % 2 else X(8) - .3, Y(9) - .5, 3.8), (X(5) + 4 + .3, Y(9) - .5, 3.8), .3, 10) if k == 0 else fairy((X(1 + k * 3), Y(5) + .4, 3.7), (X(2 + k * 3) + 2, Y(5) + .4, 3.7), .35, 13)
fairy((X(1) + .3, Y(10) - 1, 3.2), (X(4) - .3, Y(12) - 1, 3.2), .5, 26); fairy((X(6) + .3, Y(6) - .3, 3.7), (X(11) - .3, Y(6) - .3, 3.7), .7, 40)

# --- the way out: the lift and its power gauge ---
for y in (Y(10) - 3, Y(12) - 1): lamp(X(11) + 2, y, 4.2, 55, 0, True, .3)
fx, fy = X(10) + .13, Y(11) - 2; SPOT['panel'] = (fx + .16, fy, 1.45); box('dark', (fx + .06, fy, 1.45), (.14, 1.5, 1.1)); box('haz', (fx + .02, fy, 1.45), (.06, 1.75, 1.35), s=1); pipes((X(10) + .3, fy, 2), (X(10) + .3, fy, 4.2)); put('utility_box_02', X(10) + .45, Y(12) - 2, 0, math.pi / 2, tris=700); barrels(X(13) - 1, Y(12) - 2.8, 3); crate(X(13) - .9, Y(10) - 1.4, 0, 0); sign('EXIT LIFT', (X(11) + 2, Y(13) + .15, 3.55), 'n', 2.0); sign('POWER', (X(10) + .15, fy + .85, 2.35), 'e', 1.1); alarm(X(13) - .13, Y(11) - 2, 3, 'w', 60)
SPOT['lift'] = (X(11) + 2, Y(13) - 2, 0); SPOT['liftdoor'] = (X(11) + 2, Y(13), 0); point((X(11) + 2, Y(13) - 2, 2.6), 22, (1, .85, .6), .3)
for x in (X(11) + .16, X(12) - .16): cyl('steel', (x, Y(13) - .3, 1), (x, Y(14) + .3, 1), .03, 6)
area((X(5) - 2, Y(3) - 2, 1.2), 1.2, (1, .3, .2), .3, .3); area((X(12), Y(8) - 2, 1.2), 1.5, (1, .3, .2), .3, .3); area((X(4) + 2, Y(12) - 2, 1.2), 1.2, (1, .3, .2), .3, .3)
SPOT['m0'] = (X(3) + 2, Y(1) - 1.5, 0); SPOT['m1'] = (X(9), Y(4) - 1, 0)


# ---------- the small stuff: everything that makes it look lived in and then abandoned ----------
DECALS = {}
def decal(k, M, w, h=None, n=2):
    """stick a mark on a surface. M: local x across, z up, -y out of the wall"""
    h = h or w; q = DK.index(k); u, v = (q % 4) / 4 + .002, 1 - (q // 4) / 4 - .002; s = .246
    for a in range(n):
        for b in range(n):
            c = [((a + i) / n, (b + j) / n) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]; DECALS.setdefault('dec', []).append(([M @ V(((x - .5) * w, 0, (y - .5) * h)) for x, y in c], [(u + x * s, v - s + y * s) for x, y in c], (1, 1, 1)))
LAY = [0]
def onfloor(k, x, y, w, h=None, a=None, z=.004): LAY[0] = (LAY[0] + 1) % 9; decal(k, Matrix.Translation((x, y, z + LAY[0] * .0009)) @ Matrix.Rotation(R.random() * 6.3 if a is None else a, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'X'), w, h, 1 if w < .5 else 2)
def wire(m, pts, r=.012, n=5): 
    for a, b in zip(pts, pts[1:]): cyl(m, a, b, r, n, False)
def droop(m, a, b, sag, r=.012, k=7): a, b = V(a), V(b); wire(m, [a.lerp(b, t / k) - V((0, 0, sag * 4 * (t / k) * (1 - t / k))) for t in range(k + 1)], r)
def wheel(m, c, ax, r, thick=.018):       # a valve wheel
    c, ax = V(c), V(ax).normalized(); x = ax.orthogonal().normalized(); y = ax.cross(x); P = [c + (x * math.cos(t / 12 * math.tau) + y * math.sin(t / 12 * math.tau)) * r for t in range(13)]; wire(m, P, thick, 5)
    for t in (0, 4, 8): cyl(m, c, P[t], thick * .7, 5, False)
    cyl('steel', c - ax * .12, c + ax * .02, .025, 8)
def gauge(M, r=.09): p = lambda y: M @ V((0, y, 0)); cyl('brass', p(0), p(-.06), r, 14); cyl('white', p(-.06), p(-.063), r * .86, 14); box('redp', 0, (.008, .004, r * .7), mx=M @ Matrix.Translation((.01, -.066, .015)) @ Matrix.Rotation(R.uniform(-1, 1), 4, 'Y'))
def grille(M, w, h): 
    box('dark', 0, (w, .02, h), mx=M)
    for sx in (-1, 1): box('steel', 0, (.04, .05, h + .06), mx=M @ Matrix.Translation((sx * w / 2, 0, 0)))
    for sz in (-1, 1): box('steel', 0, (w + .04, .05, .04), mx=M @ Matrix.Translation((0, 0, sz * h / 2)))
    for k in range(int(h / .07)): box('steel', 0, (w, .035, .012), mx=M @ Matrix.Translation((0, -.012, -h / 2 + .05 + k * .07)) @ Matrix.Rotation(.6, 4, 'X'), skip='ewb')
def rubble(x, y, n, spread=.6, m='pillar', big=.13):
    for _ in range(n): s = R.uniform(.03, big); a = R.random() * 6.3; l = spread * R.random() ** .6; M = Matrix.Translation((x + l * math.cos(a), y + l * math.sin(a), s * .3)) @ Matrix.Rotation(R.random() * 6, 4, 'Z') @ Matrix.Rotation(R.uniform(-.6, .6), 4, 'X'); box(m, 0, (s * R.uniform(.7, 1.6), s, s * R.uniform(.4, .8)), mx=M, skip='b')
def drain(x, y, w=.6):
    box('dark', (x, y, .004), (w, w, .012), skip='b')
    for k in range(7): box('steel', (x - w / 2 + (k + .5) * w / 7, y, .014), (.03, w, .014), skip='b')
def pallet(x, y, z=0, a=0):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z')
    for k in range(6): box('wood', 0, (1.2, .13, .022), mx=M @ Matrix.Translation((0, -.42 + k * .168, .131)))
    for v in (-.42, 0, .42): box('wood', 0, (1.2, .1, .1), mx=M @ Matrix.Translation((0, v, .06)))
    return z + .142
def lockers(x, y, a, n):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z')
    for k in range(n):
        u = (k - (n - 1) / 2) * .42; L = M @ Matrix.Translation((u, 0, 0)); open_ = R.random() < .3; box('dark', 0, (.41, .45, 1.86), mx=L @ Matrix.Translation((0, 0, .98))); D = L @ Matrix.Translation((-.19, -.235, .98)) @ Matrix.Rotation(-R.uniform(.7, 1.9) if open_ else 0, 4, 'Z'); box('blue', 0, (.385, .02, 1.8), mx=D @ Matrix.Translation((.19, 0, 0)))
        for z in (.62, .67, .72, -.6, -.65): box('dark', 0, (.2, .006, .014), mx=D @ Matrix.Translation((.19, -.012, z)))
        box('steel', 0, (.02, .03, .12), mx=D @ Matrix.Translation((.33, -.02, .05)))
    c = [M @ V((u, v, 0)) for u in (-n * .21, n * .21) for v in (-.24, .24)]; solid(min(p.x for p in c), min(p.y for p in c), max(p.x for p in c), max(p.y for p in c))
BUSY = [(V(p), 1.25) for p in SPOT.values()] + SIGNED
def free(p, r):
    if any((p - q).length < r + s for q, s in BUSY): return False
    if any(x0 - r * .7 < p.x < x1 + r * .7 and y0 - r * .7 < p.y < y1 + r * .7 for x0, y0, x1, y1 in BLOCK) and p.z < 2.3: return False
    return not any(lo[0] - r * .5 < p.x < hi[0] + r * .5 and lo[1] - r * .5 < p.y < hi[1] + r * .5 and lo[2] - r * .5 < p.z < hi[2] + r * .5 for lo, hi in BOXES)
for a, d, n, c, H, kind, i, j, side in WALLS:
    if c in 'vX': continue
    yaw = math.atan2(d.y, d.x); at = lambda u, z, out=0.: Matrix.Translation(a + d * u + n * (T + out) + V((0, 0, z))) @ Matrix.Rotation(yaw, 4, 'Z')
    w = SIZE.get(kind, (0, 0))[0]; g0, g1 = 2 - w / 2, 2 + w / 2; spans = [(0, g0), (g1, 4)] if w else [(0, 4)]
    if c in PAINT:
        for u0, u1 in spans: box('dark', 0, (u1 - u0, .02, .045), mx=at((u0 + u1) / 2, PAINT[c], .006), skip='ewn')
    # half pillars where two stretches of wall meet, tied to a beam across corridors
    if not any((V((q.x, q.y, 0)) - V((a.x, a.y, 0))).length < s_ + .3 for q, s_ in SIGNED + [(V(SPOT['board']), 1.1)]):      # not across a sign
        box('pillar', 0, (.34, .2, H), mx=at(0, H / 2, .02), skip='tbn'); box('dark', 0, (.4, .24, .22), mx=at(0, .11, .02), skip='bn'); box('pillar', 0, (.46, .28, .16), mx=at(0, H - .3, .03), skip='n')
        for z in (.5, H - .55):
            for s in (-.11, .11): box('steel', 0, (.035, .02, .035), mx=at(s, z, .125), skip='nb')
    # joints between wall panels
    for u in (1.33, 2.67):
        if not w or not g0 - .1 < u < g1 + .1: box('dark', 0, (.018, .006, H - .3), mx=at(u, H / 2, .001), skip='tbnew')
    if not w: box('dark', 0, (4, .006, .018), mx=at(2, H * .62, .001), skip='tbnew')
    # doors: bolts, a keypad, worn stripes and dirt on the floor
    if w and kind not in ('vent', 'open'):
        h = SIZE[kind][1]
        for z in np.arange(.3, h, .45):
            for u in (g0, g1): box('steel', 0, (.04, .024, .04), mx=at(u, z, .056), skip='nb')
        K = at(g1 + .3, 1.25, .03)
        if free(K.translation, .1): box('dark', 0, (.16, .06, .26), mx=K); box('glow_ledr' if R.random() < .6 else 'glow_ledg', 0, (.1, .01, .03), mx=K @ Matrix.Translation((0, -.032, .09))); [box('steel', 0, (.028, .012, .028), skip='n', mx=K @ Matrix.Translation(((x - 1) * .04, -.034, .03 - y * .04))) for x in range(3) for y in range(3)]
        p = a + d * 2 + n * .55
        for s in (-1, 1): box('haz', a + d * 2 + n * (.36) + d * s * (w / 4) + V((0, 0, .002)), (w / 2, .14, .004) if abs(d.x) > .5 else (.14, w / 2, .004), skip='bnsew')
        onfloor('grime', p.x, p.y, 2.2)
    # one or two things on each bare stretch
    todo = ['conduit', 'grille', 'power', 'gauges', 'papers', 'extra', 'none', 'stencil', 'pipesdown', 'clock']; R.shuffle(todo)
    for u0, u1 in spans:
        if u1 - u0 < .9: continue
        for u in ([1.0, 3.0] if u1 - u0 > 3 else [(u0 + u1) / 2]):
            t = todo.pop(); z = R.uniform(1.45, 1.8); p = at(u, z).translation
            if not free(p, .45): continue
            if t == 'conduit':
                box('steel', 0, (.2, .09, .28), mx=at(u, z, .045)); box('dark', 0, (.12, .02, .12), mx=at(u, z, .095)); cyl('steel', at(u, z + .14, .04).translation, at(u, H - .02, .04).translation, .018, 7, False); [box('dark', 0, (.08, .05, .03), mx=at(u, q, .03)) for q in np.arange(z + .5, H - .2, .8)]; cyl('steel', at(u + .06, z + .14, .04).translation, at(u + .06, H - .02, .04).translation, .012, 6, False)
            elif t == 'grille': grille(at(u, H - .85, .02), .9, .5); decal('drips', at(u, H - 1.55, .003), .9, .9)
            elif t == 'power': box('steel', 0, (.46, .13, .64), mx=at(u, z + .3, .065), skip='n'); box('dark', 0, (.4, .012, .58), mx=at(u, z + .3, .135), skip='n'); box('steel', 0, (.37, .012, .55), mx=at(u, z + .3, .142), skip='n'); box('haz', 0, (.16, .008, .16), mx=at(u - .05, z + .4, .15), skip='n'); box('redp', 0, (.04, .05, .1), mx=at(u + .13, z + .25, .16), skip='n'); cyl('rubber', at(u, z - .05, .04).translation, at(u, .16, .04).translation, .02, 6, False); cyl('rubber', at(u + .07, z + .6, .04).translation, at(u + .07, H, .04).translation, .02, 6, False)
            elif t == 'gauges':
                box('plate', 0, (.7, .04, .42), mx=at(u, z, .02)); [gauge(at(u + (q - 1) * .22, z + .04, .04), .085) for q in range(3)]; wire('brass', [at(u + (q - 1) * .22, z - .05, .05).translation for q in range(3)], .014); cyl('brass', at(u, z - .05, .05).translation, at(u, z - 1, .05).translation, .014, 6, False); wheel('redp', at(u, z - .72, .17).translation, n, .11)
            elif t == 'papers':
                box('wood', 0, (1.0, .03, .72), mx=at(u, z + .05, .015)); box('chalk', 0, (.94, .01, .66), mx=at(u, z + .05, .032)); [decal(R.choice(['paper', 'missing']), at(u - .32 + .3 * (q % 3) + R.uniform(-.03, .03), z + .05 + (.15 if q < 3 else -.15) + R.uniform(-.03, .03), .044 + q * .004) @ Matrix.Rotation(R.uniform(-.2, .2), 4, 'Y'), .36, .36, 1) for q in range(R.randint(3, 6))]
            elif t == 'extra': decal(R.choice(['claws', 'hand', 'blood', 'blooddrip'] if c in 'CBhP' else ['claws', 'scorch', 'missing']), at(u, z, .004), R.uniform(.5, 1.1))
            elif t == 'pipesdown':
                for q in range(3): cyl(('rust', 'steel', 'redp')[q], at(u - .16 + q * .16, .15, .09).translation, at(u - .16 + q * .16, H, .09).translation, .045, 9, False); [cyl('dark', at(u - .16 + q * .16, zz, .09).translation, at(u - .16 + q * .16, zz + .06, .09).translation, .062, 9) for zz in (.6, H * .55, H - .5)]
                wheel('redp', at(u, 1.15, .22).translation, n, .12)
            elif t == 'clock': put('wall_clock', *at(u, z + .35, .0).translation, rot=at(0, 0).to_3x3().to_4x4(), tris=420, block=False, s=1.2)
            elif t == 'stencil': decal('arrow', at(u, z, .003) @ Matrix.Rotation(R.choice((-1, 1)) * math.pi / 2, 4, 'Y'), .7)
    # age: drips from the top, damp and grime at the bottom, cracks
    for _ in range(3):
        u = R.uniform(.4, 3.6); k = R.choice(['drips', 'drips', 'stain', 'damp', 'crack', 'crack2', 'rustst'])
        if w and g0 - .5 < u < g1 + .5: continue
        s = R.uniform(.8, 1.7); z = H - .1 - s / 2 if k == 'drips' else R.uniform(.7, max(.9, H - 1)); decal(k, at(u, z, .002 + R.random() * .002), s)
    for u in (1, 3):
        if not w or w < 2 and False: decal('grime', at(u, .42, .0045), 2.4, .95)

BIG = {}
for j in range(NY):
    for i in range(NX):
        c = cell(i, j)
        if c in '.X': continue
        BIG.setdefault(c, []).append((i, j)); x, y = mid(i, j); H = HGT[c]
        for _ in range(1 if c == 'G' else 3): onfloor(R.choice(['stain', 'grime', 'damp', 'stain', 'crack', 'crack2', 'scorch']), x + R.uniform(-1.5, 1.5), y + R.uniform(-1.5, 1.5), R.uniform(.8, 2.4))
        if c == 'v': rubble(x, y, 4, 1.2, big=.07); continue
        # stains on the ceiling
        decal(R.choice(['damp', 'stain', 'rustst']), Matrix.Translation((x + R.uniform(-1, 1), y + R.uniform(-1, 1), H - .004 - R.random() * .003)) @ Matrix.Rotation(math.pi / 2, 4, 'X'), R.uniform(1.2, 2.6))
        if R.random() < .45 and c != 'G': rubble(x + R.choice((-1.5, 1.5)), y + R.choice((-1.5, 1.5)), 7, .5)
        if R.random() < .5: [onfloor('paper', x + R.uniform(-1.6, 1.6), y + R.uniform(-1.6, 1.6), .34, z=.012) for _ in range(R.randint(1, 4))]
        if R.random() < .16: drain(x + .8, y - .5)
        if c == 'h':
            ew = cell(i - 1, j) == 'h' or cell(i + 1, j) == 'h'
            # ribs overhead, a tray of cables, and wires hanging out of it
            if ew: box('pillar', (X(i), y, H - .08), (.3, 3.8, .2), skip='t')
            else: box('pillar', (x, Y(j), H - .08), (3.8, .3, .2), skip='t')
            f = lambda u, v, z: V((X(i) + u, y + v, z)) if ew else V((x + v, Y(j) - u, z)); s = -1.25
            for q in (-.17, .17): cyl('steel', f(0, s + q, H - .42), f(4, s + q, H - .42), .014, 4, False)
            for q in range(5): cyl('steel', f(q * .8 + .4, s - .17, H - .42), f(q * .8 + .4, s + .17, H - .42), .01, 4, False)
            for q in range(5): droop(('rubber', 'redp', 'rubber', 'blue', 'rubber')[q], f(0, s - .12 + q * .06, H - .39), f(4, s - .12 + q * .06, H - .39), R.uniform(0, .025), .016, 3)
            if R.random() < .5: u = R.uniform(.8, 3); wire('rubber', [f(u, s, H - .4), f(u + .1, s + .1, H - .8), f(u - .03, s + .17, H - 1.15), f(u + .06, s + .2, H - 1.3)], .012)
            if R.random() < .35: onfloor('arrow', x, y, .9, a=(0 if ew else math.pi / 2) - math.pi / 2, z=.006)
        else:
            # beams and loose cables overhead
            if c in 'SPECMG': box('pillar', (X(i), y, H - .12), (.26, 4, .26), skip='tns')
            if c == 'O':
                for q in range(4): box('steel', (X(i) + q, y, H - .012), (.03, 4, .02), skip='t'); box('steel', (x, Y(j) - q, H - .012), (4, .03, .02), skip='t')
            if R.random() < .55: droop('rubber', (X(i) + .3, y + R.uniform(-1.5, 1.5), H - .03), (X(i) + 3.7, y + R.uniform(-1.5, 1.5), H - .03), R.uniform(.25, .7), .014)

# ---------- the mode lobby: a door to the sandbox on one side, a cage you should not open on the other, the shop ahead ----------
lamp(X(6) + 2.2, ly, 4.0, 85, math.pi / 2, True, .3); lamp(X(8) + 1.8, ly, 4.0, 85, math.pi / 2, True, .3)
def portal(x, f, m, light):       # f: which way it looks, 1 east, -1 west
    for s in (-1, 1): box(m, (x + f * .2, ly + s * 1.72, 1.6), (.4, .34, 3.2)); box('dark', (x + f * .22, ly + s * 1.72, .15), (.52, .46, .3)); box('steel', (x + f * .42, ly + s * 1.72, 1.7), (.03, .1, 2.4))
    box(m, (x + f * .2, ly, 3.16), (.42, 3.78, .36)); box('dark', (x + f * .03, ly, 1.5), (.06, 3.1, 3)); box('steel', (x + f * .3, ly, .03), (.6, 3.2, .06)); box('haz', (x + f * .66, ly, .004), (.12, 3.2, .006), s=1, skip='bnsew')
    for s in (-1, 1):
        for z in (.6, 1.4, 2.2, 3.0): box('dark', (x + f * .41, ly + s * 1.72, z), (.05, .2, .08))
    area((x + f * .75, ly, 1.6), 34, light, 2.4, 2.2, (0, -f * math.pi / 2, 0))
portal(X(6) + T, 1, 'blue', (.2, .75, 1)); portal(X(9) - T, -1, 'rust', (1, .08, .04))
sign_('SANDBOX', (X(6) + T + .45, ly, 3.17), 'e', 1.3); sign_('BE THE MONSTER', (X(9) - T - .45, ly, 3.17), 'w', 1.3)
# toy blocks by the sandbox
for u, z, a, c in ((2.3, .3, .1, 'redp'), (2.95, .3, -.15, 'orange'), (2.6, .9, .3, 'blue'), (-2.4, .3, .2, 'green'), (-3.0, .3, -.1, 'white'), (-2.75, .9, .05, 'orange'), (-2.7, 1.5, .4, 'redp')): box(c, (X(6) + .62, ly + u, z), (.6, .6, .6), rz=a); box('dark', (X(6) + .62, ly + u, z), (.62, .3, .3), rz=a) if z < 1 else None
solid(X(6), ly + 1.95, X(6) + 1, ly + 3.4); solid(X(6), ly - 3.4, X(6) + 1, ly - 2)
# bars that something bent on its way out, and what it left behind
for k in range(9):
    y = ly - 1.45 + k * .3625; o_ = math.exp(-((k - 4) / 1.5) ** 2) * (1 if k % 2 else -1) * .3; wire('steel', [(X(9) - .5, y, .06), (X(9) - .5 - abs(o_) * .8, y + o_ * .5, .9), (X(9) - .5 - abs(o_) * 1.5, y + o_, 1.5), (X(9) - .5 - abs(o_) * .6, y + o_ * .4, 2.3), (X(9) - .5, y, 3)], .026, 7) if k not in (3, 4, 5) else wire('steel', [(X(9) - .5, y, .06), (X(9) - .72, y + (k - 4) * .22, .45), (X(9) - 1.05, y + (k - 4) * .3, .62)], .026, 7)
onfloor('blood', X(9) - 1.7, ly + .2, 1.9, z=.007); onfloor('smear', X(9) - 2.9, ly + .5, .9, 2.2, math.pi / 2, z=.007); decal('claws', Matrix.Translation((X(9) - T - .005, ly - 2.75, 1.7)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), 1.2); decal('hand', Matrix.Translation((X(9) - T - .006, ly + 2.7, 1.5)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z'), .45); rubble(X(9) - 1.2, ly - 1, 9, .8)
for k in (-1, 1): onfloor('arrow', lx, ly + k * 2.2, .9, a=math.pi, z=.006)
fairy((X(6) + .3, Y(14) - .5, 3.6), (X(9) - .3, Y(14) - .5, 3.6), .4, 26); fairy((X(6) + .3, Y(16) + .5, 3.75), (X(9) - .3, Y(16) + .5, 3.75), .25, 26)

# ---------- the shop: a bare concrete room with busts on round stands, dressed up for Christmas ----------
gx0, gx1, gy0, gy1 = X(4), X(10), Y(16), Y(20); WARM = (1, .8, .56)
def letters(s, m, p, a, size, deep):
    """raised letters, standing off a wall"""
    cu = bpy.data.curves.new('txt', 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(font(20).path); cu.size = size; cu.extrude = deep; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.resolution_u = 3; o = bpy.data.objects.new('txt', cu); S.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.transform(Matrix.Translation(V(p)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')); me.materials.clear(); me.materials.append(MAT[m])
    if not me.uv_layers: me.uv_layers.new(name='UVMap')
    q = bpy.data.objects.new('txt', me); S.collection.objects.link(q); PROPS.append(q)
def cane(x, y, h, a, r=.13):       # a candy cane as tall as a door
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z'); c = h * .2; L = [V((0, 0, z)) for z in np.linspace(0, h - c, 26)] + [V((c - c * math.cos(t), 0, h - c + c * math.sin(t))) for t in np.linspace(0, 3.5, 20)[1:]]; n = 12; rings = []
    for i, p in enumerate(L):
        t = (L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]).normalized(); u = V((0, 1, 0)); w = t.cross(u).normalized(); rings.append([M @ (p + (u * math.cos(k / n * math.tau) + w * math.sin(k / n * math.tau)) * r) for k in range(n)])
    for i, (A, B_) in enumerate(zip(rings, rings[1:])):
        for k in range(n): quad('redp' if (i + k / n * 6) % 6 < 3 else 'white', [A[(k + 1) % n], B_[(k + 1) % n], B_[k], A[k]], [(0, 0), (1, 0), (1, 1), (0, 1)])
    quad('white', rings[-1][:4]); quad('white', [rings[-1][k] for k in (0, 4, 8, 10)]); solid(x - .2, y - .2, x + .2, y + .2)
def drift(x, y, w, d, h=.09):      # blown-in snow: a low lump with a ragged edge
    n = 44; o_ = [R.random() * 6.3 for _ in range(4)]; rad = lambda t: 1 + .14 * math.sin(2 * t + o_[0]) + .09 * math.sin(3 * t + o_[1]) + .06 * math.sin(5 * t + o_[2]) + .035 * math.sin(11 * t + o_[3])
    P = lambda k, q: V((x + w * q * rad(k / n * math.tau) * math.cos(k / n * math.tau), y + d * q * rad(k / n * math.tau) * math.sin(k / n * math.tau), .001 + h * (1 - q * q) ** 1.5 * (1 + .25 * math.sin(k / n * math.tau * 2 + q * 4 + o_[0]))))
    for k in range(n):
        for q0, q1 in ((.001, .3), (.3, .55), (.55, .75), (.75, .9), (.9, 1)): quad('snow', [P(k, q0), P(k, q1), P(k + 1, q1), P(k + 1, q0)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for _ in range(9): t = R.random() * 6.3; q = rad(t) * R.uniform(1.0, 1.22); s = R.uniform(.03, .09); ell('snow', (x + w * q * math.cos(t), y + d * q * math.sin(t), .004), s, (1.3, 1, .35), 6)
def vine(x, y, z, l):              # a plant that found its way in through the ceiling
    p = V((x, y, z)); L = [p.copy()]
    for k in range(int(l / .14)): p = p + V((R.uniform(-.05, .05), R.uniform(-.05, .05), -.14)); L.append(p.copy())
    wire('leaf', L, .012, 4)
    for p in L:
        for _ in range(3):
            a = R.random() * 6.3; s = R.uniform(.08, .16); u = V((math.cos(a), math.sin(a), -.5)) * s; w = V((-math.sin(a), math.cos(a), 0)) * s * .5
            for f in (1, -1): quad('leaf', [p, p + u * .5 + w * f, p + u, p + u * .5 - w * f], [(0, 0), (1, 0), (1, 1), (0, 1)])
def garland(a, b, sag, n=22, r=.075):
    a, b = V(a), V(b)
    for k in range(n + 1):
        t = k / n; p = a.lerp(b, t) - V((0, 0, sag * 4 * t * (1 - t)))
        for q in range(6): e = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized() * r * 1.7; w = e.cross(V((.2, .5, 1))).normalized() * .035; quad('leaf', [p - w, p + e - w * .3, p + e + w * .3, p + w], [(0, 0), (1, 0), (1, 1), (0, 1)]); quad('leaf', [p + w, p + e + w * .3, p + e - w * .3, p - w], [(0, 0), (1, 0), (1, 1), (0, 1)])
        if k % 3 == 1: ell(('redp', 'gold', 'blue')[k // 3 % 3], p - V((0, 0, .06)), .045, (1, 1, 1), 5)
        elif k % 3 == 2: cyl(('glow_ledr', 'glow_ledg', 'glow_bulb', 'glow_blueb')[k // 3 % 4], p, p + V((0, .05, -.05)), .02, 5)
def present(x, y, z, s, m, m2, a):
    box(m, (x, y, z + s * .4), (s, s, s * .8), rz=a); box(m2, (x, y, z + s * .4), (s * .18, s * 1.02, s * .82), rz=a); box(m2, (x, y, z + s * .4), (s * 1.02, s * .18, s * .82), rz=a); [ell(m2, (x + q * s * .13 * math.cos(a), y + q * s * .13 * math.sin(a), z + s * .88), s * .13, (1.1, .7, .7), 5) for q in (-1, 1)]
def tree(x, y, h):
    cyl('wood', (x, y, 0), (x, y, h * .3), .09, 9); cyl('redp', (x, y, 0), (x, y, .3), .26, 14, r2=.32); T_ = 7
    for t in range(T_):
        z0 = h * (.16 + .115 * t); r = h * .27 * (1 - t / (T_ + .6)); n = 26
        for k in range(n):
            a0, a1 = k / n * math.tau + t, (k + 1) / n * math.tau + t; rr = r * (1.08 if k % 2 else .86); top = V((x, y, z0 + h * .2)); p, q = V((x + rr * math.cos(a0), y + rr * math.sin(a0), z0 - (.05 if k % 2 else -.03))), V((x + r * (.86 if k % 2 else 1.08) * math.cos(a1), y + r * (.86 if k % 2 else 1.08) * math.sin(a1), z0 - (-.03 if k % 2 else .05)))
            quad('leaf', [p, q, top.lerp(q, .12), top.lerp(p, .12)], [(0, 0), (1, 0), (1, 1), (0, 1)]); quad('leaf', [q, p, V((x, y, z0 + .1)) + (p - V((x, y, p.z))) * .3, V((x, y, z0 + .1)) + (q - V((x, y, q.z))) * .3], [(0, 0), (1, 0), (1, 1), (0, 1)])
            if k % 4 == t % 4: ell(('redp', 'gold', 'blue', 'white')[(k // 4 + t) % 4], p, .055, (1, 1, 1), 6)
            elif k % 4 == (t + 2) % 4: cyl(('glow_ledr', 'glow_ledg', 'glow_bulb', 'glow_blueb')[(k // 4 + t) % 4], p, p + V((0, 0, .06)), .024, 5)
    s = V((x, y, h * 1.06)); [quad('glow_warm', [s, s + V((.05 * math.cos(a - .63), 0, .05 * math.sin(a - .63))) * f, s + V((.19 * math.cos(a), .0, .19 * math.sin(a))) * f, s + V((.05 * math.cos(a + .63), 0, .05 * math.sin(a + .63))) * f][::int(f)] if f > 0 else [s, s + V((.05 * math.cos(a + .63), .02, .05 * math.sin(a + .63))), s + V((.19 * math.cos(a), .02, .19 * math.sin(a))), s + V((.05 * math.cos(a - .63), .02, .05 * math.sin(a - .63)))], [(0, 0), (1, 0), (1, 1), (0, 1)]) for a in [math.pi / 2 + k * math.tau / 5 for k in range(5)] for f in (1, -1)]
    for a in range(4): point((x + .9 * math.cos(a * 1.57), y + .9 * math.sin(a * 1.57), h * .5), 5, ((1, .2, .1), (.2, 1, .3), (1, .7, .3), (.3, .5, 1))[a], .1)
    solid(x - .8, y - .8, x + .8, y + .8)

# the way in, seen from the lab and from the lobby
sign_('SHOP', (lx, Y(14) + T + .03, 3.42), 'n', 1.5); area((lx, Y(14) + 1.0, 3.75), 12, WARM, 1.4, .15, (-.9, 0, 0)); garland((lx - 1.7, Y(14) + .3, 3.1), (lx + 1.7, Y(14) + .3, 3.1), .1)
letters('SHOP', 'stone', (lx, Y(16) + T + .1, 3.42), math.pi, 1.15, .07); area((lx, Y(16) + 1.1, 3.95), 34, WARM, 2.4, .2, (-.9, 0, 0))
cane(lx + 2.1, Y(16) + .75, 2.75, math.pi); cane(lx - 2.1, Y(16) + .75, 2.75, 0); garland((lx - 1.6, Y(16) + .3, 2.92), (lx + 1.6, Y(16) + .3, 2.92), .14)
for x, y, w, d in ((lx - 3.4, Y(16) + 1.2, 1.5, .8), (lx + 3.7, Y(16) + 1.0, 1.3, .7), (lx + .6, ly + .4, 1.7, .9), (lx - 1.6, Y(14) - 1.3, 1.5, .7), (lx + 3.2, Y(14) - .9, 1.7, .7), (lx - .3, Y(16) - 1.3, 1.1, .6)): drift(x, y, w, d)
tree(X(6) + 1.3, Y(16) + 1.35, 2.7); [present(X(6) + 1.3 + dx, Y(16) + 1.35 + dy_, 0, s, a, b, t) for dx, dy_, s, a, b, t in ((1.0, .3, .42, 'blue', 'gold', .3), (.75, .95, .34, 'redp', 'white', .8), (.1, 1.05, .46, 'green', 'redp', .1))]

# inside
box('dark', (lx, (gy0 + gy1) / 2, .004), (3.0, 15.2, .008), skip='b'); [box('haz', (lx + s * 1.55, (gy0 + gy1) / 2, .005), (.1, 15.2, .008), s=1, skip='b') for s in (-1, 1)]
for x in (gx0 + 3, gx0 + 8.4, lx, gx1 - 5.2, gx1 - 1.9):
    for y in (gy0 - 3, gy0 - 8, gy0 - 13): box('dark', (x, y, 5.37), (1.12, 1.12, .06), skip='t'); box('glow_panel', (x, y, 5.335), (.94, .94, .02), skip='t'); area((x, y, 5.3), 62, WARM, .9, .9); point((x, y, 4.7), 9, WARM, .2); GLOWS.append((x, y, 5.25, 0))
for k in range(4): fairy((gx0 + .4, gy0 - 1.2 - k * 4.2, 4.7), (gx1 - .4, gy0 - 2.6 - k * 4.1, 4.7), .7, 44)
for x, y in ((gx0 + .5, gy0 - .5), (gx0 + .4, gy0 - 1.1), (gx0 + 1.1, gy0 - .4), (gx1 - .5, gy1 + .5), (gx1 - 1.1, gy1 + .45), (gx0 + 6.1, gy0 - .3), (gx0 + 6.6, gy0 - .35), (gx0 + .4, gy1 + 5.3), (gx0 + .35, gy1 + 4.8)): vine(x, y, 5.38, R.uniform(1.1, 2.9))
# grey gorilla busts: the same head your friends have, cast in plaster
def bust_parts():
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ravine', 'ape_lite.glb')); new = [o for o in bpy.data.objects if o not in old]; D = {}
    for o in new:
        if o.type == 'MESH': me = o.data.copy(); me.transform(o.matrix_world); D[o.name.split('.')[0]] = me
    for o in new: bpy.data.objects.remove(o)
    return D
APE = bust_parts(); print('ape parts', {k: len(v.polygons) for k, v in APE.items()})
def ape(part, m, M, tris=900):
    me = APE[part].copy(); q = bpy.data.objects.new('ape', me); S.collection.objects.link(q)
    if part != 'eyes':
        bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q
        for a in list(me.color_attributes): me.color_attributes.remove(a)
        d_ = q.modifiers.new('r', 'REMESH'); d_.mode = 'VOXEL'; d_.voxel_size = .009; bpy.ops.object.modifier_apply(modifier='r'); d_ = q.modifiers.new('s', 'SMOOTH'); d_.factor = .5; d_.iterations = 5; bpy.ops.object.modifier_apply(modifier='s'); q.data.polygons.foreach_set('use_smooth', np.ones(len(q.data.polygons), '?'))
    me = q.data; n = len(me.polygons)
    if n > tris: d_ = q.modifiers.new('d', 'DECIMATE'); d_.ratio = tris / n; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply(modifier='d')
    me = q.data; me.transform(M); me.materials.clear(); me.materials.append(MAT[m]); me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), 'i')); PROPS.append(q); return q
def stand(x, y, r=.46, h=.86):
    cyl('dark', (x, y, 0), (x, y, .12), r * .95, 20); cyl('stone', (x, y, .12), (x, y, h - .12), r * .62, 18); cyl('dark', (x, y, h - .12), (x, y, h), r, 22); cyl('steel', (x, y, h), (x, y, h + .02), r * .93, 22); cyl('glow_warm', (x, y, h - .075), (x, y, h - .045), r * 1.012, 22, False); [box('haz', (x + r * .64 * math.cos(q), y + r * .64 * math.sin(q), .3), (.02, .12, .2), rz=q) for q in (math.pi / 2, math.pi / 2 + .5, math.pi / 2 - .5)]
FACE = .3
for k in range(12):
    q, row = k % 3, k // 3; x, y = gx0 + 3.0 + q * 2.75, gy0 - 3.0 - row * 2.75; stand(x, y); B0 = Matrix.Translation((x, y, 1.3)) @ Matrix.Rotation(-FACE, 4, 'Z'); ape('head', 'plaster', B0, 1100); ape('torso', 'plaster', B0 @ Matrix.Translation((0, -.05, -.24)) @ Matrix.Diagonal((.92, .8, .62, 1)), 500); ape('eyes', 'dark', B0, 200); SHOPS['hat%d' % k] = (x, y, 1.3)
# the DANGER door that nobody has the key to
qx = gx0 + 3.2; box('dark', (qx, gy1 + T + .02, 1.5), (3.0, .06, 3.0)); [box('steel', (qx, gy1 + T + .06, .2 + k * .3), (2.8, .05, .26)) for k in range(10)]; [box('haz', (qx + s * 1.62, gy1 + T + .1, 1.55), (.3, .24, 3.1), s=1) for s in (-1, 1)]; box('dark', (qx, gy1 + T + .12, 3.3), (3.7, .3, .55)); sign_('DANGER', (qx, gy1 + T + .3, 3.3), 'n', 1.7); box('haz', (qx, gy1 + 1.0, .004), (3.2, .25, .006), s=1, skip='bnsew'); alarm(qx + 2.1, gy1 + T, 3.2, 'n', 14)
# a tank with something small asleep in it
ux, uy = gx1 - 5.4, gy0 - 5.0; cyl('dark', (ux, uy, 0), (ux, uy, .5), .95, 26); cyl('steel', (ux, uy, .5), (ux, uy, .58), .86, 26); cyl('glow_ice', (ux, uy, .58), (ux, uy, .6), .78, 26); cyl('dark', (ux, uy, 2.65), (ux, uy, 2.95), .9, 26); cyl('steel', (ux, uy, 2.95), (ux, uy, 5.4), .14, 12); cyl('glow_ice', (ux, uy, 2.62), (ux, uy, 2.645), .74, 26); [cyl('steel', (ux + .82 * math.cos(t), uy + .82 * math.sin(t), .5), (ux + .82 * math.cos(t), uy + .82 * math.sin(t), 2.7), .025, 6) for t in [k / 6 * math.tau for k in range(6)]]
B0 = Matrix.Translation((ux, uy, 1.86)) @ Matrix.Rotation(-.2, 4, 'X') @ Matrix.Scale(.72, 4); ape('head', 'flesh', B0, 700); ape('torso', 'flesh', B0 @ Matrix.Translation((0, -.1, -.3)), 600)
for s in (-1, 1): wire('flesh', [(ux + s * .13, uy - .05, 1.72), (ux + s * .24, uy + .04, 1.5), (ux + s * .12, uy + .17, 1.38)], .042, 8); wire('flesh', [(ux + s * .07, uy - .1, 1.32), (ux + s * .14, uy + .12, 1.2), (ux + s * .08, uy - .02, .98)], .05, 8); wire('rubber', [(ux + s * .06, uy - .12, 1.75), (ux + s * .3, uy - .2, 2.2), (ux + s * .1, uy - .1, 2.63)], .014, 5)
area((ux, uy, 1.6), 1, (.3, .85, 1), .3, .3); [point((ux + 1.15 * math.cos(t), uy + 1.15 * math.sin(t), 1.5), 9, (.3, .85, 1), .15) for t in (0, 1.57, 3.14, 4.71)]; solid(ux - 1, uy - 1, ux + 1, uy + 1); SHOPS['tank'] = (ux, uy, 1.6)
# the counter at the back: gear on lit rings, and a very large helper behind it
gy = gy1 + 2.3; box('dark', (lx, gy, .48), (11.4, 1.0, .96)); box('plate', (lx, gy, .985), (11.6, 1.1, .05), s=1); box('haz', (lx, gy + .51, .3), (11.4, .015, .2), s=1); solid(lx - 5.8, gy1, lx + 5.8, gy + .6); garland((lx - 5.6, gy + .56, .93), (lx, gy + .56, .93), .16, 30, .06); garland((lx, gy + .56, .93), (lx + 5.6, gy + .56, .93), .16, 30, .06)
GX = [lx + 4.6 - k * 2.3 for k in range(5)]
for k, x in enumerate(GX): cyl('steel', (x, gy, 1.01), (x, gy, 1.09), .34, 22); cyl('glow_warm', (x, gy, 1.03), (x, gy, 1.05), .35, 22, False); SHOPS['gear%d' % k] = (x, gy, 1.36); point((x, gy + .6, 2.2), 7, WARM, .1)
z = 1.12
cyl('orange', (GX[0] - .28, gy, z + .1), (GX[0] + .1, gy, z + .16), .06, 14); cyl('dark', (GX[0] + .1, gy, z + .16), (GX[0] + .26, gy, z + .185), .065, 14, r2=.1); cyl('glow_warm', (GX[0] + .26, gy, z + .185), (GX[0] + .265, gy, z + .186), .09, 14); box('redp', (GX[0] - .06, gy, z + .2), (.07, .03, .03))
ell('green', (GX[1], gy, z + .24), .25, (.9, .6, 1), 8); ell('green', (GX[1], gy + .14, z + .16), .15, (1, .6, .8), 7); box('wood', (GX[1], gy + .12, z + .36), (.36, .1, .03)); [cyl('wood', (GX[1] + s * .13, gy - .13, z + .04), (GX[1] + s * .1, gy - .15, z + .45), .02, 6) for s in (-1, 1)]; box('brass', (GX[1], gy + .235, z + .2), (.05, .02, .05))
for s in (-1, 1): ell('blue', (GX[2] + s * .14, gy + .02, z + .07), .1, (.9, 1.9, .75), 8); ell('white', (GX[2] + s * .14, gy - .08, z + .13), .075, (1, 1.1, .6), 7); ell('redp', (GX[2] + s * .14, gy + .19, z + .1), .025, (1, 1, 1), 5)
for s in (-1, 1): wire('steel', [(GX[3] + s * .16 + .085 * math.cos(t * .8), gy + .085 * math.sin(t * .8), z + t * .0085) for t in range(48)], .012, 5); cyl('redp', (GX[3] + s * .16, gy, z + .41), (GX[3] + s * .16, gy, z + .45), .12, 14)
wire('redp', [(GX[4] - .16, gy, z + .02), (GX[4] - .16, gy, z + .2)] + [(GX[4] + .16 * math.cos(t), gy, z + .2 + .16 * math.sin(t)) for t in [math.pi - k / 9 * math.pi for k in range(10)]] + [(GX[4] + .16, gy, z + .02)], .05, 10); [cyl('white', (GX[4] + s * .16, gy, z - .02), (GX[4] + s * .16, gy, z + .06), .052, 12) for s in (-1, 1)]
def helper(x, y, z, s):            # the big one in the red coat
    M = Matrix.Translation((x, y, z)) @ Matrix.Scale(s, 4); p = lambda *q: M @ V(q); E = lambda m_, c, r, sq, n=10: ell(m_, p(*c), r * s, sq, n); W_ = lambda m_, L, r, n=10: wire(m_, [p(*q) for q in L], r * s, n)
    E('redp', (0, 0, .5), .36, (1.05, .85, 1.25), 14); E('redp', (0, -.02, .82), .31, (1.25, .85, .85), 12); cyl('dark', p(0, 0, .38), p(0, 0, .46), .385 * s, 24); box('gold', p(0, .335, .42), (.13 * s, .04 * s, .1 * s)); [E('white', (0, .3 - abs(q - 2) * .012, .52 + q * .09), .03, (1, 1, 1), 6) for q in range(4)]
    for t in (-1, 1): W_('redp', [(t * .3, 0, .88), (t * .52, .1, .66), (t * .47, .42, .56)], .105); W_('white', [(t * .478, .36, .578), (t * .47, .44, .553)], .13, 12); E('dark', (t * .465, .53, .54), .1, (1, 1.15, .8), 8)
    H_ = M @ Matrix.Translation((0, .07, 1.2)) @ Matrix.Scale(1.25, 4); ape('head', 'flesh', H_, 1500); ape('eyes', 'glow_warm', H_, 300)
    for q in range(38): t = (q % 13) / 12 * math.pi; l = q // 13; E('white', (.17 * math.cos(t) * (1 - l * .22), .13 + .12 * math.sin(t) * (1 - l * .05), 1.09 - l * .075 - .05 * math.sin(t)), .062, (1, .9, 1.25), 6)
    prof = [((0, .06, 1.33), .205), ((0, .05, 1.44), .185), ((.02, .03, 1.55), .14), ((.09, .01, 1.64), .1), ((.19, 0, 1.66), .07), ((.28, 0, 1.6), .045), ((.32, 0, 1.52), .025)]
    for (c0, r0), (c1, r1) in zip(prof, prof[1:]): cyl('redp', p(*c0), p(*c1), r0 * s, 18, False, r2=r1 * s)
    [E('white', (.205 * math.cos(q / 22 * math.tau), .06 + .215 * math.sin(q / 22 * math.tau), 1.335), .045, (1, 1, 1), 6) for q in range(22)]; E('white', (.325, 0, 1.49), .06, (1, 1, 1), 8)
helper(lx, gy1 + .95, .25, 1.75); box('dark', (lx, gy1 + .95, .3), (2.2, 1.2, .6)); area((lx, gy1 + 3.4, 4.6), 60, (1, .88, .7), .8, .8, (-.5, 0, 0))
for s in (-1, 1): letters('GEAR' if s > 0 else 'SHOP', 'glow_blueb', (lx + s * 3.3, gy1 + .3, 2.75), math.pi, .62, .02); box('dark', (lx + s * 3.3, gy1 + .2, 2.75), (2.6, .12, 1.0)); garland((lx + s * 2.0, gy1 + .32, 3.35), (lx + s * 4.6, gy1 + .32, 3.35), .15, 14)
tree(gx1 - 4.6, gy1 + 1.5, 3.4); [present(gx1 - 4.6 + dx, gy1 + 1.5 + dy_, 0, s, a, b, t) for dx, dy_, s, a, b, t in ((1.1, .2, .5, 'redp', 'gold', .3), (.8, 1.0, .4, 'green', 'white', .9), (-.2, 1.2, .55, 'blue', 'white', .1), (-1.0, .9, .36, 'white', 'redp', .5))]
for x, y, w, d in ((lx, gy0 - 1.0, 1.6, .8), (gx0 + .9, gy0 - 9, .7, 1.8), (gx1 - 3.2, gy0 - 1.0, 1.4, .6), (gx0 + 6.6, gy1 + 3.3, 1.4, .5)): drift(x, y, w, d, .07)

# monsters: statues of what you can be
def statue(rig, m, x, y, z, a, s):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'monsters.glb')); new = [o for o in bpy.data.objects if o not in old]; L = []
    for o in new:
        if o.type == 'MESH' and o.find_armature() and o.find_armature().name.startswith(rig):
            me = o.data.copy(); me.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new('st', me); S.collection.objects.link(q); n = len(me.polygons)
            if n > 2600: d_ = q.modifiers.new('d', 'DECIMATE'); d_.ratio = 2600 / n; bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); bpy.context.view_layer.objects.active = q; bpy.ops.object.modifier_apply(modifier='d')
            eye = o.name.startswith('eye'); me = q.data; me.materials.clear(); me.materials.append(MAT['glow_warm' if eye else 'white' if o.name in ('teeth', 'tth', 'claw') and m != 'gold' else m]); L.append(q)
    for o in new: bpy.data.objects.remove(o)
    v = np.array([p.co for q in L for p in q.data.vertices]); lo, hi = v.min(0), v.max(0); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    for q in L: q.data.transform(M); q.data.polygons.foreach_set('material_index', np.zeros(len(q.data.polygons), 'i')); PROPS.append(q)
    print('statue', rig, np.round(hi - lo, 2))
for k, (rig, m) in enumerate((('Longneck', 'flesh'), ('Smiley', 'dark'), ('Longneck', 'redp'), ('Smiley', 'green'), ('Longneck', 'gold'))):
    x, y = gx1 - 1.35, gy0 - 2.6 - k * 2.7; box('dark', (x, y, .22), (1.9, 1.9, .44)); box('haz', (x - .955, y, .22), (.015, 1.7, .16), s=1); box('steel', (x, y, .46), (1.7, 1.7, .05)); statue(rig, m, x + .1, y, .485, -math.pi / 2, .92 if rig == 'Longneck' else 1.1)
    for sx_ in (-.86,):
        for sy_ in (-.86, .86): cyl('brass', (x + sx_, y + sy_, .48), (x + sx_, y + sy_, 1.15), .025, 8); ell('brass', (x + sx_, y + sy_, 1.17), .045, (1, 1, 1), 5)
    droop('redp', (x - .86, y - .86, 1.1), (x - .86, y + .86, 1.1), .16, .02, 8); SHOPS['mon%d' % k] = (x - 1.0, y, 1.3); area((x - .9, y, 4.6), 60, ((1, .85, .7), (.9, .95, 1), (1, .3, .2), (.4, 1, .4), (1, .8, .35))[k], .4, .4, (0, .25, 0))
sign_('MONSTERS', (gx1 - T - .03, gy0 - 6, 3.9), 'w', 2.4)
# a turntable that shows you as others see you
mx_, my_ = gx1 - 5.4, gy0 - 9.6; cyl('dark', (mx_, my_, 0), (mx_, my_, .16), 1.05, 32); cyl('steel', (mx_, my_, .16), (mx_, my_, .22), .92, 32); cyl('glow_warm', (mx_, my_, .1), (mx_, my_, .13), 1.065, 32, False); SHOPS['me'] = (mx_, my_, .22); solid(mx_ - 1, my_ - 1, mx_ + 1, my_ + 1); area((mx_, my_ + .9, 4.4), 60, (1, .95, .88), .8, .8, (-.2, 0, 0))

# a trail of blood from a broken tank to the boilers
for (x, y), a, k in (((X(2) + 1.8, Y(0) - 2.9), .1, 'blood'), ((X(2) + 1.9, Y(1) - 1.6), .15, 'smear'), ((X(2) + 1.9, Y(2) - .6), 0, 'smear'), ((X(2) + 1.9, Y(2) - 2.4), 0, 'smear'), ((X(2) + 2, Y(3) - .2), 0, 'smear'), ((X(2) + 2, Y(3) - 2), 0, 'smear'), ((X(2) + 2, Y(4) - .4), 0, 'smear'), ((X(2) + 2, Y(4) - 2.6), .4, 'blood'), ((X(9) + 1, Y(9) - 2), 1, 'blood'), ((X(7) + 1, Y(3) - 1), 2, 'blood'), ((X(1) + 2, Y(12) - 2.4), 1, 'blood')): onfloor(k, x, y, 1.5 if k == 'blood' else .9, 1.5 if k == 'blood' else 2.1, a, z=.007)

# lab: lockers, a bench of glassware, a bed, a clock
lockers(X(6) + .3, Y(14) + .4, math.pi, 7); lockers(X(5) + .42, Y(12) - 2, math.pi / 2, 5)
put('old_bed_frame', X(8) + 1.6, Y(14) + 1.3, 0, math.pi / 2, 1, tris=1800); put('chemistry_set', X(9) - .5, Y(11) - 1.5, 1.62, math.pi / 2, .9, tris=1500, block=False); put('old_gas_mask', X(9) - .5, Y(11) - 2.25, 1.62, 1.4, 1, tris=900, block=False); put('boombox', cx - .82, dy + .2, .79, .3, 1, tris=900, block=False); put('desk_lamp_arm_01', cx + .8, dy + .24, .79, 2.4, .8, tris=900, block=False); put('metal_stool_02', cx - 1.5, dy - .5, 0, .4, tris=500); put('metal_toolbox', X(5) + 3.1, Y(10) - .45, 1.12, .2, 1, tris=700, block=False)
droop('rubber', (cx - .2, dy + .6, .9), (X(6) + 1.4, Y(10) - .2, .2), .35, .018, 9); drain(X(7), Y(11) - 1.5, .8)
for k in range(4): box('haz', (cx + (-1.6, 1.6, 0, 0)[k], dy + (0, 0, 1.3, -1.3)[k], .004), ((.1, 2.7) if k < 2 else (3.3, .1)) + (.004,), s=1, skip='bnsew')

# storage: pallets, a crane on a rail, chains
for x, y, n, a in ((X(8) + .3, Y(4) - 2.6, 3, .1), (X(10) + 1.2, Y(2) - 1.4, 2, .3), (X(7) + 2.2, Y(3) + 1.2, 4, 0)):
    z = 0
    for k in range(n): z = pallet(x, y, z, a + R.uniform(-.05, .05))
    solid(x - .65, y - .55, x + .65, y + .55); w_ = [put('cement_bag', x + sx, y, z + k * .13, a + R.uniform(-.2, .2), 1, tris=300, block=False) for sx in (-.3, .3) for k in range(2)] if n < 4 else put('plastic_crate_03', x, y, z, a, 1, tris=900, block=False)
box('orange', (X(9) + 2, Y(3) + .4, 5.5), (27, .22, .34)); box('dark', (X(9) + 2, Y(3) + .4, 5.31), (27, .34, .05)); hx, hy = X(10), Y(3) + .4; box('orange', (hx, hy, 5.05), (.7, .5, .45)); box('haz', (hx, hy - .26, 5.05), (.6, .01, .2), s=1)
for k in range(24): q = Matrix.Translation((hx, hy, 4.8 - k * .075)) @ Matrix.Rotation(k % 2 * math.pi / 2, 4, 'Z'); box('steel', 0, (.045, .014, .085), mx=q)
wire('steel', [(hx, hy, 3.02), (hx, hy, 2.9), (hx + .1, hy, 2.8), (hx + .06, hy, 2.68), (hx - .06, hy, 2.68), (hx - .11, hy, 2.78)], .03, 7)
put('wooden_ladder', X(11) + 1.4, Y(2) - .35, 0, 0, 1.05, tris=900, block=False); put('old_tyre', X(12) + 2.6, Y(2) - 2, tris=420); put('old_tyre', X(12) + 2.62, Y(2) - 2.02, .2, 1, tris=420, block=False); put('metal_jerrycan', X(12) + 2, Y(4) - .6, 0, .4, tris=700); put('metal_jerrycan', X(12) + 1.6, Y(4) - .7, 0, 1, tris=700); put('sledgehammer_01', X(9) + 1.2, Y(3) - 1.2, 0, 1, tris=400, block=False)

# boilers: pipes with flanges and wheels joining the tanks, a grating underfoot
for x, y in ((X(1) + 1.2, Y(5) - 1.3), (X(1) + 1.2, Y(5) - 3.7), (X(4) + 2.7, Y(5) - 1.3), (X(1) + 1.2, Y(8) - 2.6)):
    sx = 1 if x < X(3) else -1; cyl('rust', (x + sx * .8, y, 1.1), (x + sx * 1.15, y, 1.1), .1, 10); cyl('dark', (x + sx * .95, y, 1.1), (x + sx * 1.0, y, 1.1), .15, 10); cyl('rust', (x + sx * 1.15, y, 1.2), (x + sx * 1.15, y, .05), .1, 10); wheel('redp', (x + sx * 1.33, y, 1.1), (sx, 0, 0), .15, .02); gauge(Matrix.Translation((x + sx * .84, y, 1.9)) @ Matrix.Rotation(sx * math.pi / 2, 4, 'Z'), .13)
    box('dark', (x + sx * .83, y, .55), (.06, .42, .34)); box('orange', (x + sx * .865, y, .55), (.01, .3, .05))
    for t in range(16): q = t / 16 * math.tau; cyl('steel', (x + .87 * math.cos(q), y + .87 * math.sin(q), .3), (x + .9 * math.cos(q), y + .9 * math.sin(q), .3), .02, 5)
box('plate', (X(3), Y(6) - 1.2 + 1.7, .008), (3.4, 2.2, .016), s=1, skip='b'); box('plate', (X(3), Y(8) - 1.6, .008), (3.4, 2.4, .016), s=1, skip='b'); wire('rust', [(X(1) + 2.1, Y(6) - 1, 3.4), (X(4) + 2, Y(6) - 1, 3.4)], .09, 10); wire('rust', [(X(2), Y(6) - 1, 3.4), (X(2), Y(9) + .2, 3.4)], .07, 9)
for k in range(6):
    for r_ in range(3): box(('redp', 'white', 'brass')[(k + r_) % 3], (mx - .9 + k * .16, my - .41, 1.02 - r_ * .06 + .0), (.05, .03, .03))
put('crowbar_01', mx + .2, my - .1, 1.2, .8, 1, tris=300, block=False); put('metal_jerrycan', X(4) + 1.2, Y(8) - 3.3, 0, 2, tris=700)

# test hall: a watching window, targets, and frames to climb and swing on
gx = X(6) + T; gy = Y(7) - 1.2; box('dark', (gx + .02, gy, 2.35), (.1, 3.2, 1.5)); box('glass', (gx + .065, gy, 2.35), (.03, 2.96, 1.26)); [box('steel', (gx + .09, gy + q, 2.35), (.05, .05, 1.3)) for q in (-.75, 0, .75)]; decal('claws', Matrix.Translation((gx + .086, gy + .4, 2.3)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), .9); decal('hand', Matrix.Translation((gx + .087, gy - 1.1, 2.1)) @ Matrix.Rotation(math.pi / 2, 4, 'Z'), .4)
for q, r_ in enumerate((.7, .5, .3, .12)): cyl(('redp', 'white')[q % 2], (X(11) - T - .005 - q * .004, Y(8) - 1.6, 1.9), (X(11) - T - .01 - q * .004, Y(8) - 1.6, 1.9), r_, 24)
fx0, fy0 = X(9) + .2, Y(8) - 2.4
for k in range(4): x = fx0 + k * 1.5; cyl('orange', (x, fy0, 0), (x, fy0, 2.7), .05, 8, False); cyl('orange', (x, fy0 - 1.1, 0), (x, fy0 - 1.1, 2.7), .05, 8, False); cyl('orange', (x, fy0, 2.7), (x, fy0 - 1.1, 2.7), .045, 8); solid(x - .08, fy0 - .08, x + .08, fy0 + .08); solid(x - .08, fy0 - 1.18, x + .08, fy0 - 1.02)
for v in (0, -1.1): cyl('orange', (fx0, fy0 + v, 2.7), (fx0 + 4.5, fy0 + v, 2.7), .05, 8)
for k in range(11): cyl('steel', (fx0 + k * .45, fy0, 2.7), (fx0 + k * .45, fy0 - 1.1, 2.7), .03, 7, False)
for k in range(6): cyl('white', (X(7) + .6, Y(9) + .8 + k * .0, .01), (X(7) + .6, Y(9) + .8, .013), 1.0 - k * .15, 28) if k in (0,) else None
box('haz', (X(8) + 2, Y(7) - 4.1, .003), (15, .1, .005), s=1, skip='bnsew')

# specimens: hoses on the tanks, broken glass, an operating table with straps
for x, y, b in TANKS:
    for k in range(5): q = k * 1.25 + x; wire('rubber', [(x + .72 * math.cos(q), y + .72 * math.sin(q), .3), (x + .98 * math.cos(q), y + .98 * math.sin(q), .22), (x + 1.15 * math.cos(q + .25), y + 1.15 * math.sin(q + .25), .03), (x + 1.7 * math.cos(q + .4), y + 1.7 * math.sin(q + .4), .02)], .022)
    for k in range(8): q = k / 8 * math.tau; box('steel', (x + .74 * math.cos(q), y + .74 * math.sin(q), .5), (.07, .07, .14), rz=q); box('steel', (x + .74 * math.cos(q), y + .74 * math.sin(q), 2.74), (.07, .07, .14), rz=q)
    box('dark', (x, y - .79, .3), (.36, .1, .26)); box('glow_ledr' if b else 'glow_ledg', (x, y - .845, .33), (.24, .01, .08))
    if b:
        for k in range(22): q = R.random() * 6.3; l = R.uniform(.55, 1.5); M = Matrix.Translation((x + l * math.cos(q), y + l * math.sin(q), .02)) @ Matrix.Rotation(R.random() * 6, 4, 'Z') @ Matrix.Rotation(R.uniform(-.3, .3), 4, 'X'); box('glass', 0, (R.uniform(.05, .24), R.uniform(.04, .16), .008), mx=M)
        for k in range(9): q = k / 9 * math.tau; h = R.uniform(.1, .7); M = Matrix.Translation((x + .56 * math.cos(q), y + .56 * math.sin(q), .55 + h / 2)) @ Matrix.Rotation(q + math.pi / 2, 4, 'Z'); box('glass', 0, (.36, .012, h), mx=M)
        onfloor('damp', x, y - 1, 3)
tx_, ty_ = X(3) + 1.8, Y(2) - 3.2; box('steel', (tx_, ty_, .86), (.72, 2.0, .06)); box('dark', (tx_, ty_, .93), (.66, 1.9, .08)); cyl('steel', (tx_, ty_, 0), (tx_, ty_, .84), .09, 10); box('steel', (tx_, ty_, .03), (.7, 1.0, .06)); solid(tx_ - .4, ty_ - 1, tx_ + .4, ty_ + 1)
for q in (-.6, 0, .55): box('wood', (tx_, ty_ + q, .975), (.7, .08, .012)); box('steel', (tx_ + .1, ty_ + q, .985), (.07, .1, .012))
decal('blood', Matrix.Translation((tx_, ty_ + .3, .9735)) @ Matrix.Rotation(-math.pi / 2, 4, 'X'), .62, .9); put('hanging_industrial_lamp', tx_, ty_, 2.5, 0, 1, tris=900, block=False); area((tx_, ty_, 2.45), 26, (1, .9, .72), .3, .3); wire('rubber', [(tx_, ty_, 2.8), (tx_, ty_, 4.2)], .015); put('chemistry_set', X(3) + .0, Y(2) - .2, .8, .3, .7, tris=1500, block=False)

# office: shelves of files, fallen ceiling tiles, a phone off the hook
put('wooden_bookshelf_worn', X(4) - .45, Y(12) - 1.7 + 2.4, 0, -math.pi / 2, 1, tris=1100); put('classic_laptop', X(3) + 1.5, Y(11) + .4, .8, .2, 1, tris=900, block=False); put('desk_lamp_arm_01', X(3) + 2.2, Y(11) + .4, .8, 2, .8, tris=900, block=False); put('vintage_telephone_wall_clock', X(2) + .1, Y(10) - T - .02, 1.6, 0, 1, tris=800, block=False)
for k in range(5): M = Matrix.Translation((X(2) + R.uniform(-1, 3), Y(12) - R.uniform(0, 3), .03 + k * .004)) @ Matrix.Rotation(R.random() * 6, 4, 'Z') @ Matrix.Rotation(R.uniform(-.08, .08), 4, 'X'); box('white', 0, (.98, .98, .022), mx=M)
box('white', 0, (.98, .98, .02), mx=Matrix.Translation((X(3) + .5, Y(12) - .5, 3.05)) @ Matrix.Rotation(.75, 4, 'X'))
for _ in range(14): onfloor('paper', X(1) + R.uniform(1, 11), Y(10) - R.uniform(1, 11), .34, z=.013)

# lift: a call panel, a floor dial and a barrier
ex, ey = X(11) + 2, Y(13); box('dark', (ex + 1.75, ey + T + .03, 1.3), (.24, .06, .46)); box('glow_ledg', (ex + 1.75, ey + T + .063, 1.4), (.07, .01, .07)); box('glow_ledr', (ex + 1.75, ey + T + .063, 1.22), (.07, .01, .07))
for k in range(9): box('haz', (X(10) + .8 + k * 1.3, Y(12) - 3.55 + .35, .003), (.9, .12, .005), s=1, skip='bnsew') if abs(X(10) + .8 + k * 1.3 - ex) > .0 else None
put('metal_toolbox', X(10) + 1.0, Y(11) - 3.4, 0, .7, 1, tris=700); [droop('rubber', (X(10) + .3, fy + q, .95), (X(10) + 1.6, fy + q * 3, .02), .1, .02) for q in (-.3, 0, .3)]

# ---------- where monsters can walk: one square metre at a time, and which sides are open (1 north, 2 east, 4 south, 8 west) ---------
W, H_ = NX * 4, NY * 4; nav = []
ok = lambda c, r: cell(c // 4, r // 4) not in '.vSXKMG' and not any(x0 - .34 < c + .5 < x1 + .34 and y0 - .34 < -(r + .5) < y1 + .34 for x0, y0, x1, y1 in BLOCK)
G = [[ok(c, r) for c in range(W)] for r in range(H_)]
def way(c, r, dc, dr):
    c2, r2 = c + dc, r + dr
    if not (0 <= c2 < W and 0 <= r2 < H_) or not G[r2][c2]: return False
    a, b = (c // 4, r // 4), (c2 // 4, r2 // 4)
    if a == b or cell(*a) == cell(*b): return True
    if dc: k, m = (min(a[0], b[0]), a[1], 'e'), r % 4
    else: k, m = (a[0], min(a[1], b[1]), 's'), c % 4
    return DOORS.get(k) == 'open' or DOORS.get(k) in ('haz', 'wide', 'door') and m in (1, 2)
for r in range(H_): nav.append(''.join('%x' % (sum(b for b, d in ((1, (0, -1)), (2, (1, 0)), (4, (0, 1)), (8, (-1, 0))) if way(c, r, *d)) if G[r][c] else 0) for c in range(W)))
g = lambda p: [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]      # Blender's axes to the game's
LOOT = list(STASH); spots_ = [(c, r) for r in range(H_) for c in range(W) if G[r][c] and cell(c // 4, r // 4) in 'WCBPOEh' and nav[r][c] not in 'f0' and not any(abs(c + .5 - f[0]) + abs(-(r + .5) - f[1]) < 2.5 for f in STASH)]; R.shuffle(spots_)
for c, r in spots_:
    if len(LOOT) < 30 + len(STASH) and all(math.hypot(c + .5 - p[0], -(r + .5) - p[1]) > (6 if cell(c // 4, r // 4) != 'h' else 11) for p in LOOT): LOOT.append((c + .5, -(r + .5), .3))
print('loot', len(LOOT))
json.dump({'loot': [g(p) for p in LOOT], 'vault': [g(p) for p in VAULT], 'shop': {k: g(v) for k, v in SHOPS.items()}, 'cards': [g(p) for p in CARDS], 'nav': nav, 'rooms': PLAN, 'height': HGT, 'spots': {k: g(v) for k, v in SPOT.items()}, 'glows': [g(q) + [q[3]] for q in GLOWS], 'tanks': [[x, -y, b] for x, y, b in TANKS]}, open(os.path.join(OUT, 'map.json'), 'w'))
print('\n'.join(nav)); 
if 'nav' in sys.argv: sys.exit()

# ---------- turn it all into meshes ----------
def mesh(name, src):
    me = bpy.data.meshes.new(name); P, F, U, C, K = [], [], [], [], []; mats = list(src)
    for k, m in enumerate(mats):
        for pts, uv, t in src[m]:
            if pts[2] == pts[3]: pts, uv = pts[:3], uv[:3]
            F.append(range(len(P), len(P) + len(pts))); P += pts; U += uv; C += [t] * len(pts); K.append(k)
    me.from_pydata(P, [], F); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, 'f').ravel()); me.polygons.foreach_set('material_index', K)
    for m in mats: me.materials.append(MAT[m])
    o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o, C
shell, tint = mesh('shell', SHELL); decs, _ = mesh('decals', DECALS); parts, _ = mesh('parts', FACES); decs.hide_render = True
bm = bmesh.new(); bm.from_mesh(parts.data); ks = {k for k, q in enumerate(parts.data.materials) if q.name in ('snow', 'redp', 'white', 'green', 'blue', 'gold', 'stone', 'orange', 'rubber', 'dark', 'steel', 'plaster')}; bm.faces.ensure_lookup_table(); fs = [f for f in bm.faces if f.material_index in ks]; n0 = len(bm.faces)
bmesh.ops.remove_doubles(bm, verts=list({v for f in fs for v in f.verts}), dist=.0004); fs = [f for f in bm.faces if f.material_index in ks]
for f in fs: f.smooth = True
bmesh.ops.split_edges(bm, edges=list({e for f in fs for e in f.edges if len(e.link_faces) != 2 or e.link_faces[0].material_index != e.link_faces[1].material_index or e.calc_face_angle(0) > .75})); print('smoothed', len(fs), 'faces, lost', n0 - len(bm.faces)); bm.to_mesh(parts.data); bm.free()
bpy.ops.object.select_all(action='DESELECT')
for o in PROPS + [parts]: o.select_set(True)
bpy.context.view_layer.objects.active = parts
for o in PROPS:
    while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    o.data.uv_layers[0].name = 'UVMap'
    for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
bpy.ops.object.join(); parts = bpy.context.view_layer.objects.active; parts.data.calc_loop_triangles(); print('parts', len(parts.data.loop_triangles), 'materials', len(parts.data.materials))
def pick(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
# the light picture's own layout. Welding first keeps each wall in one piece
pick(shell); bm = bmesh.new(); bm.from_mesh(shell.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.001); bm.to_mesh(shell.data); bm.free()
shell.data.uv_layers.new(name='Light'); shell.data.uv_layers.active_index = 1; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
# ---------- bake ----------
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 4; S.cycles.sample_clamp_indirect = 3
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None) or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (0, 0, 0, 1)
N = 640 if QUICK else 1792; li = bpy.data.images.new('light', N, N, float_buffer=True, alpha=False)
for m in shell.data.materials: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = li; t.name = 'LM'; u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = 'Light'; u.name = 'LMU'; m.node_tree.links.new(u.outputs[0], t.inputs[0]); m.node_tree.nodes.active = t
B = S.render.bake; B.use_pass_direct = B.use_pass_indirect = True; B.use_pass_color = False; B.margin = 6
import time; t0 = time.time(); S.cycles.samples = 16 if QUICK else 48
bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES'); print('shell baked', int(time.time() - t0), 's', flush=True)
ca = parts.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); parts.data.color_attributes.active_color = ca
pick(parts); S.cycles.samples = 24 if QUICK else 64; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS'); print('parts baked', int(time.time() - t0), 's', flush=True)
decs.hide_render = False; da = decs.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); decs.data.color_attributes.active_color = da; pick(decs); DM = MAT['dec'].node_tree; al = next(n for n in DM.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha']; src = al.links[0].from_socket; DM.links.remove(al.links[0]); al.default_value = 1
decs.visible_diffuse = decs.visible_shadow = False; S.cycles.samples = 24; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS'); DM.links.new(src, al); print('decals baked', int(time.time() - t0), 's', len(decs.data.polygons), flush=True)
# smooth out the grain, but only between texels on the same piece of wall (edges in the picture are kept)
a = np.empty(N * N * 4, 'f'); li.pixels.foreach_get(a); a = a.reshape(N, N, 4)[::-1, :, :3]; np.save(os.path.join(TMP, 'light.npy'), a)
RANGE = 6.; from scipy.ndimage import median_filter
lum = a.mean(2); med = median_filter(lum, 5); a = a * np.minimum(1, (med * 1.8 + .004) / np.maximum(lum, 1e-6))[..., None]      # single bright specks
TOP = np.log2(1 + 8 * np.clip(a, 0, None)); guide = median_filter(TOP, size=(5, 5, 1))
for step in (1, 2, 1) if QUICK else (1, 2, 4, 2, 1):      # wider and wider, but never across a shadow's edge
    acc = np.zeros_like(TOP); wt = np.zeros(TOP.shape[:2] + (1,))
    for ox in range(-2, 3):
        for oy in range(-2, 3): sh = (ox * step, oy * step); g2 = np.roll(guide, sh, (0, 1)); k = np.exp(-((g2 - guide) ** 2).sum(2, keepdims=True) / .06 - (ox * ox + oy * oy) / 4.5); acc += np.roll(TOP, sh, (0, 1)) * k; wt += k
    TOP = acc / wt; guide = .5 * guide + .5 * TOP
a = (2 ** TOP - 1) / 8; s = np.clip(a / RANGE, 0, 1); s = np.where(s <= .0031308, s * 12.92, 1.055 * np.maximum(s, 1e-9) ** (1 / 2.4) - .055)
s = s + (np.random.default_rng(1).random(s.shape) - .5) / 255
Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype('uint8')).save(os.path.join(OUT, 'light.webp'), quality=94, method=6)
for ca, ob in ((ca, parts), (da, decs)):
    c = np.empty(len(ca.data) * 4, 'f'); ca.data.foreach_get('color', c); c = c.reshape(-1, 4); ed = np.empty(len(ob.data.edges) * 2, 'i'); ob.data.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    if ob is decs: s_ = np.empty(len(c), 'i'); s_ = np.repeat(np.arange(len(c) // 4), 4); g_ = np.zeros((len(c) // 4 + 1, 3)); np.maximum.at(g_, s_, c[:, :3]); c[:, :3] = np.maximum(c[:, :3], g_[s_] * .72)
    if ob is decs:      # a mark the bake left black takes the light of whatever it is stuck on
        from scipy.spatial import cKDTree
        co = lambda o: (lambda a: (o.data.vertices.foreach_get('co', a), a.reshape(-1, 3))[1])(np.empty(len(o.data.vertices) * 3, 'f')); pc_ = np.empty(len(parts.data.vertices) * 4, 'f'); ca.id_data; parts.data.color_attributes.active_color.data.foreach_get('color', pc_); pc_ = pc_.reshape(-1, 4)[:, :3] * RANGE
        dk = np.where(c[:, :3].max(1) < .03)[0]; dist, ni = cKDTree(co(parts)).query(co(decs)[dk], k=12, distance_upper_bound=.8); good = np.isfinite(dist); col = np.where(good[..., None], pc_[np.where(good, ni, 0)], 0).max(1); c[dk, :3] = np.maximum(c[dk, :3], col * .8); print('dark marks', len(dk), 'of', len(c), 'lit', int((col.max(1) > .03).sum()))
    for _ in range(2): a_ = c[:, :3].copy(); b_ = np.zeros_like(a_); np.maximum.at(b_, ed[:, 0], a_[ed[:, 1]]); np.maximum.at(b_, ed[:, 1], a_[ed[:, 0]]); c[:, :3] = np.maximum(a_, np.where(a_.max(1, keepdims=True) < .14 * b_.max(1, keepdims=True), b_ * .55, 0))
    c[:, :3] = np.clip(c[:, :3] / RANGE, 0, 1); c[:, 3] = 1; ca.data.foreach_set('color', c.ravel())
# room colours for the shell
tc = shell.data.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); tc.data.foreach_set('color', np.c_[np.array(tint, 'f') / 1.1, np.ones(len(tint), 'f')].ravel())
for m in shell.data.materials:
    for n in ('LM', 'LMU'): m.node_tree.nodes.remove(m.node_tree.nodes[n])
# ---------- one big sheet for every kit's picture and every plain colour, so the game draws it all in one go ----------
CELL, COLS = 384, 8; mats = list(parts.data.materials); plain = [m.name for m in mats if m.name in MAT and not any(n.type == 'TEX_IMAGE' for n in m.node_tree.nodes) and not m.name.startswith(('glow', 'liquid', 'glass'))]; kits = [m for m in mats if m.name not in MAT]; print('kits', len(kits), 'plain', plain)
rows = math.ceil((len(kits) + 1) / COLS); big = Image.new('RGB', (COLS * CELL, rows * CELL)); bn = Image.new('RGB', (COLS * CELL // 2, rows * CELL // 2), (128, 128, 255)); place = {}
def feed(sock):       # the picture that ends up in this input
    while sock.is_linked:
        n = sock.links[0].from_node
        if n.type == 'TEX_IMAGE': return n.image
        sock = next((s for s in n.inputs if s.is_linked), None)
        if sock is None: return None
for k, m_ in enumerate(kits):
    place[m_.name] = k; b_ = next(n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); x, y = k % COLS, k // COLS
    for sheet_, sock, s in ((big, 'Base Color', CELL), (bn, 'Normal', CELL // 2)):
        im_ = feed(b_.inputs[sock]); 
        if im_: sheet_.paste(Image.open(bpy.path.abspath(im_.filepath)).convert('RGB').resize((s, s), Image.LANCZOS), (x * s, y * s))
        elif sock == 'Base Color': sheet_.paste(tuple(int(255 * v ** (1 / 2.2)) for v in b_.inputs[sock].default_value[:3]), (x * s, y * s, (x + 1) * s, (y + 1) * s))
kp = len(kits); sq = CELL // 8; assert len(plain) <= 64      # 64 plain colours fit in one square of the sheet
for q, n_ in enumerate(plain): c_ = next(n for n in MAT[n_].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value; x, y = kp % COLS * CELL + q % 8 * sq, kp // COLS * CELL + q // 8 * sq; big.paste(tuple(int(255 * min(1, v) ** (1 / 2.2)) for v in c_[:3]), (x, y, x + sq, y + sq)); place[n_] = (q,)
big.save(os.path.join(TMP, 'kit.png')); bn.save(os.path.join(TMP, 'kit_n.png')); MAT['kit'] = mat('kit', pic=os.path.join(TMP, 'kit.png'), nor=os.path.join(TMP, 'kit_n.png'), rough=.6)
me = parts.data; ul = me.uv_layers[0].data; uv = np.empty(len(ul) * 2, 'f'); ul.foreach_get('uv', uv); uv = uv.reshape(-1, 2); mi = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', mi); ls = np.empty(len(me.polygons), 'i'); lt = ls.copy(); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); lm = np.repeat(np.arange(len(ls)), lt)
fm = np.stack([np.bincount(lm, uv[:, q], len(ls)) / lt for q in (0, 1)], 1); keep = [k for k, m_ in enumerate(mats) if m_.name not in place]; new = np.zeros(len(mats), 'i')
for k, m_ in enumerate(mats):
    if m_.name not in place: new[k] = 1 + keep.index(k); continue
    p_ = place[m_.name]; sel = mi[lm] == k; W_, Hh = COLS, rows
    if isinstance(p_, tuple): uv[sel] = ((kp % COLS + (p_[0] % 8 + .5) / 8) / W_, 1 - (kp // COLS + (p_[0] // 8 + .5) / 8) / Hh)
    else: q = np.clip(uv[sel] - np.floor(fm[lm[sel]]), .004, .996); uv[sel] = np.c_[(p_ % COLS + q[:, 0]) / W_, 1 - (p_ // COLS + 1 - q[:, 1]) / Hh]
ul.foreach_set('uv', uv.ravel().astype('f')); me.materials.clear(); me.materials.append(MAT['kit'])
for k in keep: me.materials.append(mats[k])
me.polygons.foreach_set('material_index', new[mi].astype('i')); me.update()
# cut it in quarters: the game skips the ones behind you
QUART = []
for qx in (0, 1):
    for qy in (0, 1, 2):
        o = parts.copy(); o.data = parts.data.copy(); S.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median().x > 28) != bool(qx) or (0 if f.calc_center_median().y > -28 else 1 if f.calc_center_median().y > -56 else 2) != qy], context='FACES'); bm.to_mesh(o.data); bm.free(); o.name = 'parts%d%d' % (qx, qy); QUART.append(o)
for i in bpy.data.images:
    if i.name != 'light' and i.size[0] > 512 and not any(k in i.filepath for k in ('/made/', 'made')): i.scale(512, 512)
    elif 'signs' in i.filepath: pass
for o in list(S.objects):
    if o not in [shell, decs] + QUART: bpy.data.objects.remove(o)
pick(shell); decs.select_set(True); [o.select_set(True) for o in QUART]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'facility.glb'), export_format='GLB', use_selection=True, export_image_format='JPEG', export_image_quality=82, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, export_all_vertex_colors=True, export_yup=True, export_animations=False)
# directions need only a byte each
import struct
def squeeze(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); raw = b[28 + n:]; norm = {q['attributes']['NORMAL'] for me_ in j['meshes'] for q in me_['primitives']}; vn = {j['accessors'][a]['bufferView'] for a in norm}; out = bytearray()
    for k, v in enumerate(j['bufferViews']):
        d = raw[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        if k in vn: a = np.frombuffer(d, '<f4').reshape(-1, 3); d = np.c_[np.round(np.clip(a, -1, 1) * 127), np.zeros(len(a))].astype('i1').tobytes(); v['byteStride'] = 4
        while len(out) % 4: out.append(0)
        v['byteOffset'] = len(out); v['byteLength'] = len(d); out += d
    for a in norm: A = j['accessors'][a]; A['componentType'] = 5120; A['normalized'] = True; A.pop('min', 0); A.pop('max', 0)
    for w in ('extensionsUsed', 'extensionsRequired'): j[w] = sorted(set(j.get(w, [])) | {'KHR_mesh_quantization'})
    while len(out) % 4: out.append(0)
    j['buffers'][0]['byteLength'] = len(out); js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(p, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(out)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out))
squeeze(os.path.join(OUT, 'facility.glb'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import marks; marks.relight(OUT)
print('tris', sum(len(p.vertices) - 2 for o in QUART + [shell, decs] for p in o.data.polygons))
print('done', int(time.time() - t0), 's', os.path.getsize(os.path.join(OUT, 'facility.glb')) // 1024, 'KB')
