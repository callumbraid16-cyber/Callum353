"""Turns the real map of a place into geometry (numpy arrays). PLACE picks which one: easterhouse or airport. Used by build.py.
Map data: (c) OpenStreetMap contributors + Microsoft ML Buildings, by way of Overture Maps (ODbL). Heights: Terrain Tiles on AWS."""
import json, math, glob, os, zlib
import numpy as np, shapely, mapbox_earcut as ec
from shapely import STRtree
from shapely.geometry import shape, Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, substring
from shapely.affinity import affine_transform
from PIL import Image

PLACE = os.environ.get('PLACE', 'easterhouse'); AIR = PLACE == 'airport'
LON, LAT = (-4.4335, 55.8660) if AIR else (-4.1195, 55.8678)          # the middle of the map: Terminal 1, or The Bridge
KX = 111320 * math.cos(math.radians(LAT)); KY = 111320 * 1.0003
X0, Y0, NX, NY, CH = (-1500, -900, 10, 9, 300) if AIR else (-1500, -1200, 11, 8, 300)   # metres; the map is NX by NY tiles of CH metres
X1, Y1 = X0 + NX * CH, Y0 + NY * CH; G = 15      # G: size of one ground square
D = os.environ.get('MAPDATA', 'data'); DEM = os.environ.get('MAPDEM', 'dem')
CORE = box(X0, Y0, X1, Y1)

def load(t):
    r = []
    for l in open(f'{D}/{t}.jsonl'):
        x = json.loads(l); g = affine_transform(shapely.force_2d(shape(x['geometry'])), [KX, 0, 0, KY, -LON * KX, -LAT * KY])
        if g.intersects(CORE.buffer(80)): r.append((g if g.is_valid else g.buffer(0), x['properties']))
    return r
name = lambda p: (p.get('names') or {}).get('primary')
rnd = lambda *k: (zlib.crc32(repr(k).encode()) % 100003) / 100003

# ---------- ground height
n = 2 ** 14
fs = [tuple(map(int, os.path.basename(f)[3:-4].split('_'))) for f in glob.glob(f'{DEM}/14_*.png')]
tx0, ty0 = min(f[0] for f in fs), min(f[1] for f in fs); tx1, ty1 = max(f[0] for f in fs), max(f[1] for f in fs)
dem = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256))
for a, b in fs:
    q = np.asarray(Image.open(f'{DEM}/14_{a}_{b}.png').convert('RGB'), float)
    dem[(b - ty0) * 256:(b - ty0 + 1) * 256, (a - tx0) * 256:(a - tx0 + 1) * 256] = q[..., 0] * 256 + q[..., 1] + q[..., 2] / 256 - 32768
def blur(a, s):
    r = int(s * 3); k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, r, 'edge'), k, 'valid'), ax, a)
    return a
dem = blur(dem, 3)
def raw(x, y):
    lo = np.asarray(x) / KX + LON; la = np.radians(np.asarray(y) / KY + LAT)
    px = ((lo + 180) / 360 * n - tx0) * 256 - .5; py = ((1 - np.arcsinh(np.tan(la)) / np.pi) / 2 * n - ty0) * 256 - .5
    px = np.clip(px, 0, dem.shape[1] - 2); py = np.clip(py, 0, dem.shape[0] - 2); i, j = px.astype(int), py.astype(int); u, v = px - i, py - j
    return (dem[j, i] * (1 - u) + dem[j, i + 1] * u) * (1 - v) + (dem[j + 1, i] * (1 - u) + dem[j + 1, i + 1] * u) * v
gx = np.arange(X0 - 60, X1 + 61, G); gy = np.arange(Y0 - 60, Y1 + 61, G)
grid = raw(*np.meshgrid(gx, gy)); BASE = float(round(float(raw(0, 0)))); grid -= BASE
def H(x, y):
    """Exact height on the triangle grid (each square is split along its / diagonal)."""
    fx = (np.asarray(x, float) - gx[0]) / G; fy = (np.asarray(y, float) - gy[0]) / G
    i = np.clip(fx.astype(int), 0, len(gx) - 2); j = np.clip(fy.astype(int), 0, len(gy) - 2); u, v = fx - i, fy - j
    a, b, c, d = grid[j, i], grid[j, i + 1], grid[j + 1, i], grid[j + 1, i + 1]
    return np.where(u >= v, a + (b - a) * u + (d - b) * v, a + (d - c) * u + (c - a) * v)

lu = load('land_use'); la = load('land'); wa = load('water'); inf = load('infrastructure'); blds = load('building')
airside = Polygon()
if AIR:
    import airport as ap
    airside, T1 = ap.ground(inf, blds, grid, gx, gy, blur)

# ---------- roads
WID = dict(motorway=11.5, trunk=8, primary=8, secondary=7.5, tertiary=7, residential=5.8, unclassified=6, service=4.2, unknown=4,
           living_street=5, pedestrian=4, track=2.6, footway=1.9, path=1.5, cycleway=2.6, steps=2, bridleway=2)
FOOT = {'footway', 'path', 'cycleway', 'steps', 'pedestrian', 'bridleway', 'track'}
def width(p): return {'link': 5.5, 'parking_aisle': 5.5, 'driveway': 3, 'alley': 3}.get(p.get('subclass'), WID.get(p.get('class'), 4))
def rule(p, keys, a):
    for k in keys:
        for r in p.get(k) or []:
            b = r.get('between') or [0, 1]
            if b[0] <= a <= b[1]: yield r
roads = []; decks = []; rails = []
for g, p in load('segment'):
    if g.geom_type != 'LineString': continue
    cut = {0, 1}
    for k in ('level_rules', 'road_flags', 'rail_flags'):
        for r in p.get(k) or []: cut |= set(r.get('between') or [])
    cut = sorted(cut)
    for a, b in zip(cut, cut[1:]):
        if b - a < 1e-6: continue
        s = substring(g, a, b, normalized=True); m = (a + b) / 2
        if s.geom_type != 'LineString' or s.length < .3: continue
        lv = max([r.get('value') or 0 for r in rule(p, ['level_rules'], m)] or [0], key=abs)
        fl = {v for r in rule(p, ['road_flags', 'rail_flags'], m) for v in r.get('values') or []}
        rail = p['subtype'] == 'rail'
        it = dict(g=s, c=p.get('class'), w=3 if rail else width(p), n=name(p), sub=p.get('subclass'), rail=rail)
        if lv > 0 or 'is_bridge' in fl: decks.append(it)
        elif (lv < 0 or 'is_tunnel' in fl) and (it['c'] in FOOT or rail): continue
        else: (rails if rail else roads).append(it)
if AIR: roads = [r for r in roads if r['g'].intersection(airside).length < .5 * r['g'].length]     # service roads on the apron are only painted lines
# bridges: dig the lower road down until there is room to drive under
low = [r for r in roads + rails if r['c'] not in FOOT]; lt = STRtree([r['g'] for r in low]); orig = grid.copy()
mx, my = np.meshgrid(gx, gy); pts = shapely.points(mx.ravel(), my.ravel())
for d in decks:
    d['z'] = [float(H(*d['g'].coords[0])), float(H(*d['g'].coords[-1]))]
    d['hit'] = [(d['g'].intersection(low[k]['g']).centroid, low[k]) for k in lt.query(d['g'], 'crosses')]
for d in decks:
    for x, r in d['hit']:
        t = d['g'].project(x) / d['g'].length; need = d['z'][0] * (1 - t) + d['z'][1] * t - (6.6 if d['c'] not in FOOT else 5)
        ln = unary_union([r['g']] + [q['g'] for q in low if q is not r and q['c'] == r['c'] and q['g'].distance(x) < 120]).intersection(x.buffer(170))
        if ln.is_empty: continue
        lim = need + np.maximum(0, shapely.distance(x, pts) - 25) * .045 + np.maximum(0, shapely.distance(ln, pts) - r['w'] / 2 - 4) * .55
        grid[:] = np.minimum(grid, lim.reshape(grid.shape))
print('bridges', len(decks), 'dug', round(float((orig - grid).max()), 1), 'm at most', flush=True)

# ---------- ground split into flat layers that never overlap (so nothing flickers)
core = lambda g: g.intersection(CORE)
buf = lambda rs, ex=0: [r['g'].buffer(r['w'] / 2 + ex, quad_segs=3) for r in rs]
veh = [r for r in roads if r['c'] not in FOOT]; ft = [r for r in roads if r['c'] in FOOT]
road = core(unary_union(buf(veh))).buffer(2.2, quad_segs=3).buffer(-2.2, quad_segs=3).simplify(.08)
def polys(src, cls):
    g = [a for a, p in src if p.get('class') in cls and 'Polygon' in a.geom_type]
    return core(unary_union(g)) if g else Polygon()
stream = [a.buffer(4.5 if p['class'] == 'canal' else 1.1) for a, p in wa if 'Line' in a.geom_type and not p.get('is_intermittent')]
water = core(unary_union([a for a, p in wa if 'Polygon' in a.geom_type] + stream))
side = [r for r in veh if r['c'] in ('residential', 'unclassified', 'tertiary', 'secondary', 'primary') and r['sub'] != 'link']
builtup = polys(lu, {'residential', 'retail', 'commercial', 'industrial', 'school'}).buffer(25)
walk = unary_union([core(unary_union(buf(side, 2))).intersection(builtup), core(unary_union(buf(ft)))]).buffer(.6).buffer(-.6).simplify(.08)
park = polys(inf, {'parking', 'parking_space'}); paved = polys(lu, {'retail', 'commercial', 'industrial', 'pedestrian', 'schoolyard'})
wood = polys(la, {'wood', 'forest', 'scrub'}); railbed = core(unary_union([r['g'].buffer(2.6) for r in rails])) if rails else Polygon()
layer = {}; tints = {}; used = None
for nm, g, mat, tint, lift in ([('runway', ap.runway, 'asphalt', (1.05, 1.05, 1.05), 0), ('apron', ap.apron, 'slab', (1.25, 1.24, 1.2), 0), ('taxi', ap.taxi, 'asphalt', (1.35, 1.34, 1.3), 0)] if AIR else []) + [
    ('road', road, 'asphalt', (1, 1, 1), 0), ('rail', railbed, 'forest', (1, .95, .95), .02), ('walk', walk, 'paving', (1.05, 1.04, 1.02), .11),
    ('water', water, 'water', (1, 1, 1), -.35), ('park', park, 'asphalt', (1.25, 1.25, 1.25), .1), ('play', polys(lu, {'playground'}), 'asphalt', (1.35, .85, .7), .1),
    ('pitch', polys(lu, {'pitch', 'track'}), 'grass', (.95, 1.18, .9), .1), ('wood', wood, 'forest', (.8, .85, .75), .1), ('paved', paved, 'paving', (.85, .85, .86), .1),
    ('farm', polys(lu, {'farmland', 'meadow'}), 'grass', (1.0, 1.06, .72), .1), ('rough', polys(lu, {'brownfield', 'construction'}), 'forest', (1.0, 1.08, .8), .1), ('grass', CORE, 'grass', (.84, 1.0, .74), .1)]:
    g = shapely.make_valid(g); g = g if used is None else g.difference(used)
    used = g if used is None else shapely.union(used, g); layer[nm] = g; tints[nm] = (mat, tint, lift)
print('hectares', {k: round(v.area / 1e4, 1) for k, v in layer.items()}, flush=True)

class Mesh:
    def __init__(s): s.p = []; s.u = []; s.c = []; s.t = []; s.n = 0
    def add(s, p, u, c, t):
        s.p.append(np.asarray(p, 'f4')); s.u.append(np.asarray(u, 'f4')); s.c.append(np.broadcast_to(np.asarray(c, 'f4'), (len(p), 3)))
        s.t.append(np.asarray(t, 'i4').reshape(-1, 3) + s.n); s.n += len(p)
    def quad(s, a, b, c, d, uv, col): s.add([a, b, c, d], uv, col, [0, 1, 2, 0, 2, 3])
    def done(s): return tuple(np.concatenate(v) for v in (s.p, s.u, s.c, s.t))
chunks = {}
def M(x, y, mat):
    i = min(NX - 1, max(0, int((x - X0) // CH))); j = min(NY - 1, max(0, int((y - Y0) // CH)))
    return chunks.setdefault((i, j), {}).setdefault(mat, Mesh())
def tri(P):
    rs = [np.asarray(P.exterior.coords)[:-1]] + [np.asarray(r.coords)[:-1] for r in P.interiors]; v = np.concatenate(rs)
    t = ec.triangulate_float64(v, np.cumsum([len(r) for r in rs]).astype('u4')).reshape(-1, 3).astype(int)
    if len(t):
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        t[cr < 0] = t[cr < 0][:, ::-1]; t = t[np.abs(cr) > 1e-5]
    return v, t
def parts(g, kind='Polygon'):
    if g is None or g.is_empty: return []
    if g.geom_type == kind: return [g]
    return [q for s in getattr(g, 'geoms', []) for q in parts(s, kind)]
SC = dict(slab=7.5, asphalt=4, paving=2.4, grass=5, forest=5, water=12)
cells = []
for y in np.arange(Y0, Y1, G):
    for x in np.arange(X0, X1, G): cells += [((x, y), (x + G, y), (x + G, y + G)), ((x, y), (x + G, y + G), (x, y + G))]
cp = shapely.polygons(np.array(cells)); ctree = STRtree(cp)
shade = lambda x, y: 1 + .10 * np.sin(x * .021 + np.sin(y * .013) * 2) * np.sin(y * .017 + np.sin(x * .011) * 2)
for nm, g in layer.items():
    mat, tint, lift = tints[nm]
    for P in parts(g):
        if P.area < .02: continue
        shapely.prepare(P); ids = ctree.query(P, 'intersects'); full = shapely.contains_properly(P, cp[ids]); piece = cp[ids].copy()
        piece[~full] = shapely.intersection(cp[ids][~full], P)
        for q in piece:
            for s in parts(q):
                if s.area < .004: continue
                v, t = tri(s)
                if not len(t): continue
                cx, cy = v[t[0]].mean(0); o = np.array([X0 + (cx - X0) // CH * CH, Y0 + (cy - Y0) // CH * CH])
                col = np.array(tint)[None] * (shade(v[:, 0], v[:, 1])[:, None] if mat in ('grass', 'forest') else np.ones((len(v), 1)))
                M(cx, cy, mat).add(np.c_[v, H(v[:, 0], v[:, 1]) + lift], (v - o) / SC[mat], col, t)
shapely.prepare(road)   # kerbs
for l in shapely.get_parts(shapely.boundary(road)):
    for q in shapely.intersection(cp[ctree.query(l, 'intersects')], l):
        for s in parts(q, 'LineString'):
            v = np.asarray(s.coords)
            for a, b in zip(v, v[1:]):
                L = math.dist(a, b); m = (a + b) / 2
                if L < .02 or not (X0 + .1 < m[0] < X1 - .1 and Y0 + .1 < m[1] < Y1 - .1): continue
                left = np.array([-(b - a)[1], (b - a)[0]]) / L * .05
                if shapely.contains_xy(road, *(m + left)): a, b = b, a       # the road is always on the right
                za, zb = float(H(*a)), float(H(*b))
                M(m[0], m[1], 'paving').quad((*a, za - .02), (*b, zb - .02), (*b, zb + .115), (*a, za + .115), [(0, 0), (L / 2.4, 0), (L / 2.4, .06), (0, .06)], (1.2, 1.2, 1.2))
print('ground done', flush=True)

# ---------- strips that follow a line: paint, bridge decks, rails
def strip(line, w, z, mat, col, off=0, uvs=4, step=6):
    if off: line = line.offset_curve(off)
    if line.is_empty or line.geom_type != 'LineString' or line.length < .2: return
    ds = sorted(set(np.linspace(0, line.length, max(1, int(line.length / step)) + 1)) | {line.project(Point(c)) for c in line.coords})
    ds = np.array([d for i, d in enumerate(ds) if i == 0 or d - ds[i - 1] > .05])
    if len(ds) < 2: return
    p = np.array([line.interpolate(d).coords[0] for d in ds]); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
    nn = np.c_[-t[:, 1], t[:, 0]] * w / 2; zz = z(ds) if callable(z) else H(p[:, 0], p[:, 1]) + z
    for i in range(len(p) - 1):
        a, b, c, d = p[i] - nn[i], p[i] + nn[i], p[i + 1] + nn[i + 1], p[i + 1] - nn[i + 1]; m = (p[i] + p[i + 1]) / 2
        if CORE.contains(Point(m)):
            M(*m, mat).quad((*a, zz[i]), (*d, zz[i + 1]), (*c, zz[i + 1]), (*b, zz[i]), [(0, ds[i] / uvs), (0, ds[i + 1] / uvs), (w / uvs, ds[i + 1] / uvs), (w / uvs, ds[i] / uvs)], col)
    return p, zz, t
for r in veh:
    g = r['g']; c = r['c']
    if r['sub'] in ('link', 'parking_aisle') or g.length < 14: continue
    if c in ('tertiary', 'secondary', 'primary', 'trunk', 'motorway', 'unclassified'):
        for o in ([-1.9, 1.9] if c == 'motorway' else [0]):
            for d in np.arange(4, g.length - 6, 8): strip(substring(g, d, d + 2), .12, .02, 'paint', (1, 1, 1), o, step=9)
    if c == 'motorway':
        for o in (-5.4, 5.4): strip(g, .18, .02, 'paint', (1, 1, 1), o, step=12)
for i, r in enumerate(veh):
    if r['c'] not in ('tertiary', 'secondary', 'primary') or r['sub'] or r['g'].length < 25 or rnd(r['n']) > .6 or not builtup.intersects(r['g']): continue
    others = unary_union([q['g'].buffer(q['w'] / 2 + 2.5) for k, q in enumerate(veh) if k != i and q['g'].distance(r['g']) < 6] or [Polygon()])
    for sg in (1, -1):
        for o in (.3, .52):
            l = r['g'].offset_curve(sg * (r['w'] / 2 - o))
            for q in parts(l.difference(others), 'LineString'): strip(q, .09, .02, 'paint', (1.0, .68, .08), step=12)
for r in rails:
    for o in (-.72, .72): strip(r['g'], .09, .16, 'metal', (.55, .5, .47), o, step=15)
for d in decks:
    L = d['g'].length; z0, z1 = d['z']; foot = d['c'] in FOOT; hw = d['w'] / 2 + (0 if foot else 1.7)
    ez = lambda s, k=.03: z0 + (z1 - z0) * np.clip(s / L, 0, 1) + k
    r = strip(d['g'], 2 * hw, ez, 'paving' if foot or d['rail'] else 'asphalt', (1, 1, 1))
    if not r: continue
    strip(d['g'], -2 * hw, lambda s: ez(s, -.85), 'concrete', (.6, .6, .6))   # underside
    rest = [x['g'].buffer(x['w'] / 2 + 1.2, cap_style='flat') for x in decks if x is not d and x['c'] not in FOOT and x['g'].distance(d['g']) < 14] if not foot else []
    p, zz, t = r; nn = np.c_[-t[:, 1], t[:, 0]] * hw
    for sg in (1, -1):
        q = p + nn * sg
        for i in range(len(q) - 1):
            m = (q[i] + q[i + 1]) / 2
            if not CORE.contains(Point(m)) or any(shapely.contains_xy(g, *m) for g in rest): continue     # no wall down the middle of a double bridge
            a, b = (q[i], zz[i]), (q[i + 1], zz[i + 1]); l = math.dist(a[0], b[0]) / 3
            for s, e in ((a, b), (b, a)): M(*m, 'concrete').quad((*s[0], s[1] - .9), (*e[0], e[1] - .9), (*e[0], e[1] + 1.05), (*s[0], s[1] + 1.05), [(0, 0), (l, 0), (l, .6), (0, .6)], (1.05, 1.05, 1.05))
    if not foot and L > 12:
        for i in (0, -1):    # solid ends that hold the bridge up
            a, b = p[i] - nn[i], p[i] + nn[i]; lo = min(float(H(*a)), float(H(*b))) - 7
            if CORE.contains(Point(p[i])):
                for s, e in ((a, b), (b, a)): M(*p[i], 'concrete').quad((*s, lo), (*e, lo), (*e, zz[i] - .02), (*s, zz[i] - .02), [(0, 0), (4, 0), (4, 3), (0, 3)], (.9, .9, .9))
if AIR: ap.paint(strip, veh)
print('roads done', flush=True)

# ---------- buildings
CW, FLOOR = 3.2, 2.8     # one square of the wall picture is this many metres
def cell(r, c, u0, u1, v0, v1):
    e = .012; f = lambda u: (c + e + (1 - 2 * e) * u) / 4; h = lambda v: 1 - (r + 1 - e - (1 - 2 * e) * v) / 6
    return [(f(u0), h(v0)), (f(u1), h(v0)), (f(u1), h(v1)), (f(u0), h(v1))]
bp = []
for g, p in blds:
    for q in parts(g):
        q = q.simplify(.2)
        if q.area > 7 and CORE.contains(q.centroid): bp.append((orient(q), p))
bt = STRtree([b[0] for b in bp]); named = [r for r in veh if r['c'] != 'motorway']; rt = STRtree([r['g'] for r in named])
resid = polys(lu, {'residential'}); shapely.prepare(resid); shapely.prepare(paved); stats = {}; labels = []
def gable(P, ax, zb, slope, mat, col, ov=.28):
    """Pitched roof over any footprint: each point's height depends on how far it is from the ridge."""
    nn = np.array([-ax[1], ax[0]]); s = np.asarray(P.exterior.coords) @ nn; mid = (s.max() + s.min()) / 2; hw = (s.max() - s.min()) / 2
    c = np.array(P.centroid.coords[0]); K = M(*c, mat); T = M(*c, 'concrete'); c = c + nn * (mid - c @ nn); far = ax * 200
    f = lambda q: zb + (hw - np.abs((q - c) @ nn)) * slope
    R = P.buffer(ov, join_style='mitre')
    for sg in (1, -1):
        for q in parts(R.intersection(Polygon([c - far, c + far, c + far + nn * sg * 200, c - far + nn * sg * 200]))):
            v, t = tri(q)
            if not len(t): continue
            uv = np.c_[(v - c) @ ax / 3, -np.abs((v - c) @ nn) * math.hypot(1, slope) / 3]
            K.add(np.c_[v, f(v) + .04], uv, col, t); K.add(np.c_[v, f(v) - .1], uv, np.array(col) * .4, t[:, ::-1])
    v = np.asarray(orient(R).exterior.coords)
    for a, b in zip(v, v[1:]):    # white board round the edge
        da, db = (a - c) @ nn, (b - c) @ nn; cut = [a, a + (b - a) * da / (da - db), b] if da * db < 0 else [a, b]
        for s, e in zip(cut, cut[1:]): T.quad((*s, f(s) - .14), (*e, f(e) - .14), (*e, f(e) + .05), (*s, f(s) + .05), [(0, 0), (1, 0), (1, .1), (0, .1)], (1.5, 1.5, 1.48))
    return f, hw, mid
for bi, (P, p) in enumerate(bp):
    if AIR and ap.special(P, p, M, H, cell, tri, labels, name(p)): continue
    a = P.area; cx, cy = P.centroid.coords[0]; cl, su, h = p.get('class'), p.get('subtype'), p.get('height'); fl = p.get('num_floors')
    inres = shapely.contains_xy(resid, cx, cy); inpav = shapely.contains_xy(paved, cx, cy)
    v = np.asarray(P.exterior.coords)[:-1]; z = H(v[:, 0], v[:, 1]); zf = float(z.max()) + .13; zl = float(z.min()) - .4
    ed = [(v[i], v[(i + 1) % len(v)]) for i in range(len(v))]; ln = np.array([math.dist(*e) for e in ed])
    out = [np.array([(e - s)[1], -(e - s)[0]]) / max(l, 1e-6) for (s, e), l in zip(ed, ln)]
    party = [ln[i] > 2.5 and any(k != bi for k in bt.query(Point((ed[i][0] + ed[i][1]) / 2 + out[i] * .35), 'within')) for i in range(len(ed))]
    nr = named[rt.nearest(P)]; rp = nr['g'].interpolate(nr['g'].project(P.centroid)); to = np.array([rp.x - cx, rp.y - cy]); to /= np.linalg.norm(to) + 1e-9
    S = rnd(int(cx // 140), int(cy // 140), nr['n']); J = rnd(bi)      # S: same for neighbours, J: this building alone
    if a < 34 and cl not in ('house', 'semidetached_house'): kind = 'shed'
    elif cl in ('garage', 'garages'): kind = 'garage'
    elif cl == 'church' or su == 'religious': kind = 'church'
    elif cl in ('house', 'semidetached_house') or (a < 230 and su in (None, 'residential') and cl in (None, 'residential') and not inpav): kind = 'house'
    elif cl == 'apartments' or (su in (None, 'residential') and inres and a < 1300): kind = 'flats'
    elif su in ('education', 'civic', 'medical') or cl in ('school', 'college', 'library', 'office', 'civic'): kind = 'public'
    elif a < 45: kind = 'shed'
    else: kind = 'unit'
    stats[kind] = stats.get(kind, 0) + 1
    row = {'church': 5, 'shed': 3, 'unit': 4, 'house': 0 if S < .34 else 1 if S < .55 else 2 if S < .85 else 3, 'flats': 1 if S < .3 else 0 if S < .55 else 2 if S < .8 else 3, 'public': [0, 1, 3][int(S * 3)]}.get(kind, 0)
    F = dict(house=fl or (1 if (h or 5) < 3.6 and a > 60 else 2), flats=fl or (4 if (h or 0) > 11.5 else 3 if (h or 8) > 6 else 2), church=max(2, round((h or 7) / 2.8)), shed=1, garage=1,
             public=fl or max(1, min(4, round((h or 6) / 3))), unit=max(1, min(6, round((h or 6) / 2.8))))[kind]
    if AIR and name(p) == 'Holiday Inn': F, row, kind = 9, 3, 'public'
    fh = 2.3 if kind in ('shed', 'garage') else FLOOR; top = zf + F * fh; tj = .94 + .12 * J; tint = np.array([tj, tj * (.98 + .04 * S), tj * .98])
    if any(party): e = ed[max((i for i in range(len(ed)) if party[i]), key=lambda i: ln[i])]; d = e[1] - e[0]; ax = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    else: q = np.asarray(P.minimum_rotated_rectangle.exterior.coords); d = max((q[1] - q[0], q[2] - q[1]), key=np.linalg.norm); ax = d / np.linalg.norm(d)
    nn = np.array([-ax[1], ax[0]]); pitched = kind in ('house', 'flats', 'church') and a < 1500
    if pitched:
        s = v @ nn; span = (s.max() - s.min()) / 2; slope = min(1.1, 6 / span) if kind == 'church' else min(.7, 3.6 / span) if kind == 'house' else min(.6, 4.2 / span)
        f, hw, mid = gable(P, ax, top, slope, 'tiles' if S * 7 % 1 < .55 and kind != 'church' else 'slate', np.array([1, 1, 1]) * (.9 + .2 * J))
    else:
        rim = top + (.35 if kind in ('unit', 'public') else 0); f = lambda q, rim=rim: rim
        V, t = tri(P); M(cx, cy, 'concrete').add(np.c_[V, np.full(len(V), top)], V / 3, (.62, .63, .65), t)
    W = M(cx, cy, 'walls'); front = max(range(len(ed)), key=lambda i: -9 if party[i] else (out[i] @ to) * min(ln[i], 9))
    for i, (s, e) in enumerate(ed):
        L = ln[i]
        if L < .05: continue
        d = (e - s) / L; facing = out[i] @ to; nb = max(1, round(L / CW)); bw = L / nb; frac = min(1, bw / CW); end = pitched and abs(out[i] @ ax) > .8
        for b in range(nb): W.quad((*(s + d * bw * b), zl), (*(s + d * bw * (b + 1)), zl), (*(s + d * bw * (b + 1)), zf), (*(s + d * bw * b), zf), cell(row, 0, 0, frac, 0, min(1, (zf - zl) / FLOOR)), tint * .66)
        dr = nb // 2 if nb < 4 else int(J * (nb - 1))
        for k in range(F):
            za, zb = zf + k * fh, zf + (k + 1) * fh
            for b in range(nb):
                A, B = s + d * bw * b, s + d * bw * (b + 1); r, c = row, 0
                if party[i] or L < 1.7: pass
                elif kind == 'shed': r = 4 if J < .4 else 3
                elif kind == 'garage': r, c = (4, 3) if i == front else (0, 0)
                elif kind == 'church': c = 1 if (b % 2 and k == F // 2 - 1) or (i == front and nb < 3 and k == 0) else 0
                elif kind in ('house', 'flats'):
                    if end: c = (3 if J * 9 % 1 < .35 else 0) if kind == 'house' else (3 if nb > 1 and b == nb // 2 else 0)
                    else: c = 1 if (b + int(J * 2)) % (2 if bw < 2.4 else 3) or nb < 3 else 3
                    if k == 0 and ((i == front and b == dr) or (facing < -.8 and b == 0 and kind == 'house' and not end)): c = 2
                elif kind == 'public':
                    c = 2 if k == 0 and i == front and b == nb // 2 else 1
                    if S > .5 and i == front and c == 1: r, c = 5, 3
                elif k == 0 and facing > .45 and inpav: c = 2
                elif k == 0 and b % 4 == 1: c = 3
                elif k == F - 1 and b % 2 == 0: c = 1
                lo = tint * (.74 if k == 0 else 1)      # a little darker near the ground
                W.add([(*A, za), (*B, za), (*B, zb), (*A, zb)], cell(r, c, 0, frac if c == 0 else 1, 0, 1), [lo, lo, tint, tint], [0, 1, 2, 0, 2, 3])
        cuts = [0, L]                                    # wall above the top floor: gable end or low parapet
        if pitched:
            da, db = s @ nn - mid, e @ nn - mid
            if da * db < 0: cuts = [0, L * da / (da - db), L]
        for x0, x1 in zip(cuts, cuts[1:]):
            m = max(1, math.ceil((x1 - x0) / CW - .05)); uv = cell(row, 0, 0, min(1, (x1 - x0) / m / CW), 0, 1)
            at = lambda t, u: (uv[0][0] + (uv[1][0] - uv[0][0]) * u, uv[0][1] + (uv[2][1] - uv[0][1]) * t)
            for b in range(m):
                A, B = s + d * (x0 + (x1 - x0) * b / m), s + d * (x0 + (x1 - x0) * (b + 1) / m); ha, hb = float(f(A)) - top, float(f(B)) - top
                if max(ha, hb) < .06: continue
                for y in range(int(max(ha, hb) // FLOOR) + 1):
                    y0, y1 = y * FLOOR, (y + 1) * FLOOR; l0, l1, u0, u1 = min(ha, y0), min(hb, y0), min(ha, y1), min(hb, y1)
                    W.quad((*A, top + l0), (*B, top + l1), (*B, top + u1), (*A, top + u0), [at((l0 - y0) / FLOOR, 0), at((l1 - y0) / FLOOR, 1), at((u1 - y0) / FLOOR, 1), at((u0 - y0) / FLOOR, 0)], tint)
        if not pitched and rim > top: W.quad((*e, top), (*s, top), (*s, rim), (*e, rim), cell(5, 2, 0, 1, 0, .1), tint)
    if pitched and kind != 'church' and J * 13 % 1 < (.5 if kind == 'house' else .8):    # chimney
        q = np.array([cx, cy]) + ax * span * (.55 if J < .5 else -.55); q = q - nn * (q @ nn - mid)
        if P.contains(Point(q)):
            zt = float(f(q)); cs = [q + ax * x * .38 + nn * y * .53 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for u in range(4): W.quad((*cs[u], zt - .7), (*cs[(u + 1) % 4], zt - .7), (*cs[(u + 1) % 4], zt + .95), (*cs[u], zt + .95), cell(row, 0, 0, .3, 0, .6), tint * .95)
            W.quad(*[(*c, zt + .95) for c in cs], cell(5, 2, 0, .2, 0, .2), (.5, .5, .5))
    if kind == 'unit' and AIR and name(p) == 'Holiday Inn': pass
    if name(p): labels.append([name(p), round(cx, 1), round(cy, 1), round(top + (3 if pitched else 1), 1)])
print('buildings', len(bp), stats, flush=True)

# ---------- fences, hedges, walls
KIND = dict(fence=(1.5, 'metal', (.32, .36, .34)), wall=(1.2, 'concrete', (.95, .88, .8)), hedge=(1.5, 'forest', (.55, .85, .42)), garden_wall=(.75, 'concrete', (1.25, .98, .84)), garden_hedge=(1.1, 'forest', (.6, .95, .45)))
def barrier(l, c):
    hgt, mat, col = KIND[c]; vv = np.asarray(l.segmentize(6).coords)
    for a, b in zip(vv, vv[1:]):
        m = (a + b) / 2; L = math.dist(a, b)
        if not CORE.contains(Point(m)) or L < .1: continue
        za, zb = float(H(*a)), float(H(*b)); K = M(*m, mat); t = np.array([-(b - a)[1], (b - a)[0]]) / L * (.12 if 'wall' in c else .4)
        both = ((a, b, za, zb, -t), (b, a, zb, za, t))
        if c == 'fence':
            for s, e, zs, ze, _ in both:
                for lo, hi in ((.35, .41), (1.32, 1.38)): K.quad((*s, zs + lo), (*e, ze + lo), (*e, ze + hi), (*s, zs + hi), [(0, 0)] * 4, col)
                for x in np.arange(0, L, .4):
                    q = s + (e - s) * x / L; zq = zs + (ze - zs) * x / L; w = (e - s) / L * .025
                    K.quad((*(q - w), zq), (*(q + w), zq), (*(q + w), zq + hgt), (*(q - w), zq + hgt), [(0, 0)] * 4, col)
            continue
        for s, e, zs, ze, o in both: K.quad((*(s + o), zs - .2), (*(e + o), ze - .2), (*(e + o), ze + hgt), (*(s + o), zs + hgt), [(0, 0), (L / 3, 0), (L / 3, .5), (0, .5)], [np.array(col) * .7] * 2 + [col] * 2)
        K.quad((*(a - t), za + hgt), (*(b - t), zb + hgt), (*(b + t), zb + hgt), (*(a + t), za + hgt), [(0, 0), (L / 3, 0), (L / 3, .1), (0, .1)], col)
        for q, zq, sg in ((a, za, -1), (b, zb, 1)): K.quad((*(q - t * sg * -1), zq - .2), (*(q + t * sg * -1), zq - .2), (*(q + t * sg * -1), zq + hgt), (*(q - t * sg * -1), zq + hgt), [(0, 0), (.1, 0), (.1, .5), (0, .5)], col)
for g, p in inf:
    if p.get('class') in ('fence', 'wall', 'hedge'):
        for l in parts(g, 'LineString'): barrier(l, p['class'])
# front gardens: not on the map, so these are a guess. A low wall or hedge between pavement and houses, with gaps for paths
homes = STRtree([b[0] for b in bp if 45 < b[0].area < 900]); stop = unary_union([road, layer['walk'], layer['park'], layer['paved'], layer['water']] + [b[0] for b in bp]).buffer(.15); shapely.prepare(stop); gardens = 0
for r in side:
    if r['c'] not in ('residential', 'unclassified', 'tertiary') or r['g'].length < 14: continue
    for sg in (1, -1):
        l = r['g'].offset_curve(sg * (r['w'] / 2 + 2.6))
        if l.geom_type != 'LineString': continue
        k = max(1, round(l.length / 8.5)); u = l.length / k
        for i in range(k):
            q = substring(l, i * u + .65, (i + 1) * u - .65); m = l.interpolate((i + .5) * u); v = rnd(r['n'], int(m.x // 45), int(m.y // 45))
            if q.length < 2 or v > .82 or not shapely.contains_xy(resid, m.x, m.y) or not len(homes.query(m, 'dwithin', 13)) or shapely.intersects(stop, q): continue
            barrier(q, 'garden_wall' if v < .42 else 'garden_hedge'); gardens += 1
print('garden fronts', gardens, flush=True)

# ---------- things that repeat: trees, lamps, bus stops, cars (the page places copies of a few models)
R = lambda *a: [round(float(x), 2) for x in a]
bld = unary_union([b[0] for b in bp]); solid = unary_union([road, bld, layer['water']]); shapely.prepare(solid); shapely.prepare(bld)
trees = []; rg = np.random.default_rng(7)
for g, p in la:
    if p.get('class') == 'tree' and CORE.contains(g) and not shapely.contains_xy(solid, g.x, g.y): trees.append(R(g.x, g.y, H(g.x, g.y), int(rnd(g.x, g.y) * 3), .75 + .6 * rnd(g.y)))
mapped = len(trees); scrub = polys(la, {'scrub'}); shapely.prepare(scrub)
for P in parts(layer['wood']):
    x0, y0, x1, y1 = P.bounds; q = rg.random((int((x1 - x0) * (y1 - y0) / 75), 2)) * [x1 - x0, y1 - y0] + [x0, y0]
    if not len(q): continue
    for x, y in q[shapely.contains_xy(P.buffer(-1.5), q[:, 0], q[:, 1])]: trees.append(R(x, y, H(x, y), int(rg.random() * 3), (.3 if shapely.contains_xy(scrub, x, y) else .7) + .5 * rg.random()))
vt = STRtree([r['g'] for r in veh])
def facing(g): q = veh[vt.nearest(g)]['g']; q = q.interpolate(q.project(g)); return math.atan2(q.y - g.y, q.x - g.x)
lamps = []; stops = []; signals = []; pylons = []; lines = []
for g, p in inf:
    c = p.get('class')
    if g.geom_type != 'Point' or not CORE.contains(g): continue
    if c == 'street_lamp': lamps.append(R(g.x, g.y, H(g.x, g.y) + .1, facing(g)))
    elif c == 'bus_stop': stops.append(R(g.x, g.y, H(g.x, g.y) + .1, facing(g)) + [name(p) or 'Bus stop'])
    elif c == 'power_tower': pylons.append(R(g.x, g.y, H(g.x, g.y), 0))
    elif c == 'traffic_signals':
        r = veh[vt.nearest(g)]; t = r['g'].project(g); q = r['g'].interpolate(min(r['g'].length, t + 1)); w = r['g'].interpolate(max(0, t - 1)); an = math.atan2(q.y - w.y, q.x - w.x)
        x, y = g.x - math.sin(an) * (r['w'] / 2 + .7), g.y + math.cos(an) * (r['w'] / 2 + .7); signals.append(R(x, y, H(x, y) + .1, an))
if pylons:
    pt = STRtree([Point(p[0], p[1]) for p in pylons])
    for g, p in inf:
        if p.get('class') != 'power_line': continue
        for l in parts(g, 'LineString'):
            c = [int(k) for q in l.coords for k in pt.query(Point(q), 'dwithin', 3)]
            for a, b in zip(c, c[1:]):
                if a != b: lines.append([a, b]); pylons[a][3] = pylons[b][3] = round(math.atan2(pylons[b][1] - pylons[a][1], pylons[b][0] - pylons[a][0]), 2)
cars = []
def park_along(g, off, gap, chance, turn, lift, block):
    l = g.offset_curve(off)
    if l.geom_type != 'LineString': return
    for d in np.arange(7 if turn != math.pi / 2 else 2, l.length - 7, gap):
        if rg.random() > chance: continue
        q = l.interpolate(d); w = l.interpolate(d + .4)
        if CORE.contains(q) and not shapely.contains_xy(block, q.x, q.y): cars.append(R(q.x, q.y, H(q.x, q.y) + lift, math.atan2(w.y - q.y, w.x - q.x) + turn, int(rg.random() * 8)))
for r in veh:
    if r['c'] == 'residential': park_along(r['g'], 1.95, 7, .16, math.pi, .02, bld); park_along(r['g'], -1.95, 7, .1, 0, .02, bld)
    if r['sub'] == 'parking_aisle':
        for o in (5.2, -5.2): park_along(r['g'], o, 2.6, .5, math.pi / 2, .1, solid)
streets = [[r['n'], [R(*c) for c in r['g'].simplify(2).coords]] for r in veh if r['n'] and r['g'].intersects(CORE)]
drive = [[round(r['w'], 1), r['c'], [R(c[0], c[1], H(*c) + .02) for c in r['g'].segmentize(12).coords]] for r in veh if r['c'] in ('primary', 'secondary', 'tertiary', 'trunk', 'motorway', 'unclassified') and r['g'].length > 60 and CORE.contains(r['g'])]
_e = [(x, Y0) for x in np.arange(X0, X1, G)] + [(X1, y) for y in np.arange(Y0, Y1, G)] + [(x, Y1) for x in np.arange(X1, X0, -G)] + [(X0, y) for y in np.arange(Y1, Y0, -G)]
edge = [R(x, y, H(x, y) + .1) for x, y in _e]     # rim of the map, so the page can carry the land on to the horizon
if AIR: spawn = ap.spawn
else:
    _r = max((r for r in side if r['n'] and r['c'] == 'residential' and r['g'].length > 90 and shapely.contains_xy(resid, *r['g'].interpolate(.4, normalized=True).coords[0])), key=lambda r: len(homes.query(r['g'].interpolate(.4, normalized=True), 'dwithin', 45)) - r['g'].interpolate(.4, normalized=True).distance(Point(0, 0)) / 60)
    _a, _b = (np.array(_r['g'].interpolate(t, normalized=True).coords[0]) for t in (.4, .43)); spawn = R(*_a, math.atan2(-(_b - _a)[0], (_b - _a)[1])); print('start on', _r['n'], spawn)
data = dict(origin=[LON, LAT, BASE], bounds=[X0, Y0, X1, Y1], chunk=CH, trees=trees, lamps=lamps, stops=stops, signals=signals, pylons=pylons, lines=lines, cars=cars, streets=streets, labels=labels, drive=drive, edge=edge, spawn=spawn, place=PLACE)
if AIR: data.update(planes=ap.planes, runway=ap.line, home='Glasgow Airport')
else: data['home'] = 'Easterhouse'
print('trees', mapped, 'mapped +', len(trees) - mapped, 'in woods; lamps', len(lamps), 'stops', len(stops), 'signals', len(signals), 'cars', len(cars), 'pylons', len(pylons), 'named', len(labels), flush=True)
