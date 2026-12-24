"""Glasgow Airport: runway, taxiways, aprons, stands, terminal, car park, tower and the inside of the departures hall.
Outlines, gate numbers, runway width and taxiways are from the map. Heights, fronts and the inside are a best guess from photos."""
import math, json, re
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, nearest_points, substring
from shapely.affinity import rotate, translate
W = None                                   # filled in by ground(): the world module's helpers arrive as arguments
nm = lambda p: (p.get('names') or {}).get('primary')
O = np.array([43.0, -209.7]); U = np.array([164.7, 47.9]); U = U / np.linalg.norm(U); V = np.array([-U[1], U[0]])   # O: a corner of the front; U runs along the front, V goes inside
loc = lambda u, v: O + U * u + V * v
uv = lambda q: ((np.asarray(q) - O) @ U, (np.asarray(q) - O) @ V)
HALL = (8, 150, 0, 66)                     # the part of Terminal 1 you can walk into, in metres along U and V
DOORS = (30, 79, 128)
spawn = [*[round(float(x), 2) for x in loc(79, -9)], round(math.atan2(U[1], U[0]), 3)]
planes = []; line = None; tower = (170.0, 391.0)

def ground(inf, blds, grid, gx, gy, blur):
    """Sorts out runway, taxiway and apron shapes and flattens the land under them, as on a real airfield."""
    global runway, taxi, apron, line, T1, gates, taxilines, runlines
    cls = lambda c: [(g, p) for g, p in inf if p.get('class') == c]
    runlines = [g for g, p in cls('runway') if g.geom_type == 'LineString']; stop = [g for g, p in cls('stopway')]
    pts = [np.array(c) for g in runlines for c in g.coords]; a = min(pts, key=lambda c: c[0]); b = max(pts, key=lambda c: c[0]); line = [round(float(x), 1) for x in (*a, *b)]
    taxilines = [g for g, p in cls('taxiway') if g.geom_type == 'LineString']; T1 = unary_union([g for g, p in blds if nm(p) in ('Terminal 1', 'Terminal 2')])
    runway = unary_union([g.buffer(22.5, cap_style='flat') for g in runlines + stop]); apron = unary_union([g for g, p in cls('apron')] + [T1.buffer(6, join_style='mitre')]); taxi = unary_union([g.buffer(11.5) for g in taxilines]).buffer(12).buffer(-12)
    hold = box(-420, -290, 330, 330)       # taxi lanes between the piers are paved from edge to edge
    taxi = unary_union([taxi, unary_union([apron, taxi]).intersection(hold).buffer(30).buffer(-30)])
    front = Polygon([loc(-60, -400), loc(260, -400), loc(260, -.3), loc(-60, -.3)]); taxi = taxi.difference(front); apron = apron.difference(front)
    side = unary_union([runway, taxi, apron]); mx, my = np.meshgrid(gx, gy); P = shapely.points(mx.ravel(), my.ravel())
    k = np.clip(1 - shapely.distance(side, P) / 90, 0, 1).reshape(grid.shape); k = k * k * (3 - 2 * k); grid[:] = grid * (1 - k) + blur(grid, 14) * k
    k = np.clip(1.6 - shapely.distance(T1, P) / 90, 0, 1).reshape(grid.shape); lvl = float(grid[k > .99].mean()); grid[:] = grid * (1 - k) + lvl * k
    gates = [(g, nm(p) or dict(p.get('source_tags') or []).get('ref') or '') for g, p in cls('airport_gate')]
    return side, T1

def paint(strip, veh):
    Y, Wh = (1.0, .74, .06), (1, 1, 1)
    for g in taxilines: strip(g, .3, .025, 'paint', Y, step=12)
    a, b = np.array(line[:2]), np.array(line[2:]); L = np.linalg.norm(b - a); R = LineString([a, b])
    for o in (-21.6, 21.6): strip(R, .9, .03, 'paint', Wh, o, step=30)
    for d in np.arange(90, L - 110, 50): strip(substring(R, d, d + 30), .9, .03, 'paint', Wh, step=30)
    for d0 in (10, L - 40):
        for k in range(6):
            for s in (-1, 1): strip(substring(R, d0, d0 + 30), 1.8, .03, 'paint', Wh, s * (3 + k * 3.2), step=30)
    for d0 in (300, L - 350):
        for s in (-1, 1): strip(substring(R, d0, d0 + 50), 8, .03, 'paint', Wh, s * 9, step=25)
    edge = apron.boundary                   # white edge line round each apron
    for l in shapely.get_parts(edge):
        if l.length > 200: strip(l.simplify(.5), .2, .03, 'paint', Wh, step=20)

JET = dict(length=37.6, span=35.8)
def outline(x, y, a):
    f = unary_union([LineString([(-18.8, 0), (18.8, 0)]).buffer(2.4), Polygon([(4, 0), (-3, 17.9), (-5, 17.9), (-4, 0), (-5, -17.9), (-3, -17.9)]), box(-18.8, -6, -14, 6)])
    return translate(rotate(f, a, origin=(0, 0), use_radians=True), x, y)
def park(M, H, plain):
    """One plane per stand where there is room, nose to the pier, with a jet bridge to its door."""
    taken = []; free = apron.buffer(10).difference(T1.buffer(4)); order = sorted(gates, key=lambda g: (len(g[1]), g[1]))
    for g, ref in order:
        q = np.array(nearest_points(T1.boundary, g)[0].coords[0]); d = min((l for l in _edges(T1)), key=lambda l: LineString(l[:2]).distance(Point(q))); n = d[2]
        for off in (8.5, 12):
            c = q + n * (off + JET['length'] / 2); a = math.atan2(-n[1], -n[0]); o = outline(*c, a)
            if free.contains(o) and all(o.distance(t) > 4.5 for t in taken): break
        else: continue
        taken.append(o); z = float(H(*c)); planes.append([round(float(c[0]), 2), round(float(c[1]), 2), round(z, 2), round(a, 3), len(planes) % 6])
        nose = q + n * off; left = np.array([-(-n)[1], (-n)[0]]); door = nose + n * 5.6 + left * 2.1; wall = q + left * 9 + n * .2; mid = door + left * 3.2
        for s, e, w, h in ((wall, mid, 2.4, 2.7), (mid + left * 1.2, door, 3.0, 3.0)): tunnel(plain, s, e, z + 3.2, w, h)
        plain.box((.45, .47, .5), (1.2, 1.2, 3.2), (*mid, z + 1.6)); plain.box((.12, .12, .13), (3.4, 1, 1), (*mid, z + .5), math.atan2(left[1], left[0]))
    print('planes parked', len(planes), 'of', len(gates), 'gates', flush=True)
def _edges(g):
    out = []
    for p in shapely.get_parts(g):
        v = np.asarray(shapely.geometry.polygon.orient(p).exterior.coords)
        for a, b in zip(v, v[1:]):
            L = math.dist(a, b)
            if L > 6: d = (b - a) / L; out.append((a, b, np.array([d[1], -d[0]])))
    return out

class Plain:
    """Simple coloured solids, straight into a mesh: used for things without a photo texture."""
    def __init__(s, mesh): s.m = mesh
    def quad(s, a, b, c, d, col): s.m.quad(a, b, c, d, [(0, 0)] * 4, col)
    def box(s, col, size, at, rot=0):
        c, t = math.cos(rot), math.sin(rot); X, Y, Z = size[0] / 2, size[1] / 2, size[2] / 2; P = lambda x, y, z: (at[0] + x * X * c - y * Y * t, at[1] + x * X * t + y * Y * c, at[2] + z * Z)
        for q in (((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1))): s.quad(*[P(*k) for k in q], col)
    def ring(s, col, at, r0, z0, r1, z1, n=16, sq=0):
        for i in range(n):
            a, b = i / n * math.tau, (i + 1) / n * math.tau; p = lambda r, t, z: (at[0] + r * math.cos(t), at[1] + r * math.sin(t), z); s.quad(p(r0, a, z0), p(r0, b, z0), p(r1, b, z1), p(r1, a, z1), col)
def tunnel(pl, a, b, z, w, h):
    d = b - a; L = np.linalg.norm(d)
    if L < .5: return
    m = (a + b) / 2; t = math.atan2(d[1], d[0]); pl.box((.86, .87, .88), (L, w, h), (*m, z + h / 2), t); pl.box((.1, .14, .18), (L * .96, w + .04, .8), (*m, z + 1.7), t)

def special(P, p, M, H, cell, tri, labels, name):
    """Buildings the ordinary house builder cannot do. True means: handled here."""
    cx, cy = P.centroid.coords[0]; near = lambda x, y, r=8: math.hypot(cx - x, cy - y) < r; v = np.asarray(P.exterior.coords)[:-1]; W = M(cx, cy, 'walls'); K = M(cx, cy, 'concrete'); pl = Plain(M(cx, cy, 'plain')); edges = list(zip(v, np.roll(v, -1, 0))); z = float(H(cx, cy)) + .1; white = np.array([1, 1, 1.])
    def slab(z, mat, col, up=True):
        q, t = tri(P); K_ = M(cx, cy, mat); K_.add(np.c_[q, np.full(len(q), z)], q / 3, col, t if up else t[:, ::-1])
    if name in ('Terminal 1', 'Terminal 2'):
        fl = 3; z0 = z + .02; hall = name == 'Terminal 1'
        for s, e in edges:
            L = math.dist(s, e)
            if L < .05: continue
            d = (e - s) / L; nb = max(1, round(L / 3.2)); bw = L / nb; o = np.array([d[1], -d[0]]); air = o @ V > .2
            for k in range(fl):
                for b in range(nb):
                    A, B = s + d * bw * b, s + d * bw * (b + 1); uu, vv = uv((A + B) / 2)
                    if hall and k < 2 and abs(vv) < 1.6 and HALL[0] < uu < HALL[1]: continue
                    r, c = ((4, 3) if b % 5 == 2 and nb > 3 else (4, 0)) if k == 0 and (air or not hall) else (5, 3) if L > 2 else (4, 0)
                    W.quad((*A, z0 + k * 2.8 - (.4 if k == 0 else 0)), (*B, z0 + k * 2.8 - (.4 if k == 0 else 0)), (*B, z0 + (k + 1) * 2.8), (*A, z0 + (k + 1) * 2.8), cell(r, c, 0, 1, 0, 1), white * (1.02 if r == 4 else 1))
            for sgn, (a, b) in ((0, (s, e)), (1, (e, s))): pl.quad((*a, z0 + 8.4), (*b, z0 + 8.4), (*b, z0 + 9.4), (*a, z0 + 9.4), (.9, .91, .92))
        slab(z0 + 8.6, 'concrete', (.95, .95, .95))
        labels.append([name, round(cx, 1), round(cy, 1), round(z0 + 14, 1)])
        if hall:   # Basil Spence's 1966 barrel vaults, still on the roof
            for i in range(10):
                u0, wv = 44 + i * 9.6, 9.6
                for k in range(10):
                    a, b = math.pi * k / 10, math.pi * (k + 1) / 10; q = lambda t, v_: (*loc(u0 + wv / 2 + math.cos(t) * wv / 2, v_), z0 + 9.2 + math.sin(t) * 2.3)
                    pl.quad(q(a, 28), q(a, 64), q(b, 64), q(b, 28), (.62, .66, .64))
                    for v_, fl_ in ((28, 0), (64, 1)): e = [(*loc(u0 + wv / 2 + math.cos(a) * wv / 2, v_), z0 + 8.6), q(a, v_), q(b, v_), (*loc(u0 + wv / 2 + math.cos(b) * wv / 2, v_), z0 + 8.6)]; pl.quad(*(e if fl_ == 0 else e[::-1]), (.5, .52, .52))
            for i in range(30): uu, vv = 12 + (i * 37 % 135), 8 + (i * 13 % 16); pl.box((.7, .71, .72), (3 + i % 3, 2.2, 1.6), (*loc(uu, vv), z0 + 9.4), math.atan2(U[1], U[0]))
            facade(Plain(M(cx, cy, 'glasswall')), pl, z0); park(M, H, pl); control_tower(Plain(M(*tower, 'plain')), H)
            global floor_z; floor_z = z0
        return True
    if p.get('class') == 'parking' and P.area > 4000:       # open car park decks
        for k in range(6):
            zf = z + .1 + k * 2.9; slab(zf, 'concrete', (.8, .8, .8)); slab(zf - .3, 'concrete', (.45, .45, .45), False)
            for s, e in edges:
                for a, b in ((s, e), (e, s)): L = math.dist(a, b) / 3; K.quad((*a, zf - .3), (*b, zf - .3), (*b, zf + 1.1), (*a, zf + 1.1), [(0, 0), (L, 0), (L, .5), (0, .5)], (1.25, 1.25, 1.22))
        x0, y0, x1, y1 = P.bounds
        for x in np.arange(x0 + 3, x1, 11):
            for y in np.arange(y0 + 3, y1, 11):
                if P.buffer(-1.5).contains(Point(x, y)): pl.box((.55, .55, .54), (.5, .5, 14.4), (x, y, z + 7.2))
        labels.append(['Car Park 2', round(cx, 1), round(cy, 1), z + 20]); return True
    link = near(108, -224); canopy = p.get('class') == 'roof'
    if link or canopy:      # a footbridge over the road, or a roof on posts
        a, b = (5.4, 8.6) if link else (4.6, 5.0)
        slab(z + b, 'concrete', (1.1, 1.1, 1.1)); slab(z + a, 'concrete', (.7, .7, .7), False)
        for s, e in edges:
            L = math.dist(s, e)
            if link: m = max(1, round(L / 3.2)); [W.quad((*(s + (e - s) * i / m), z + a), (*(s + (e - s) * (i + 1) / m), z + a), (*(s + (e - s) * (i + 1) / m), z + b), (*(s + (e - s) * i / m), z + b), cell(5, 3, 0, 1, 0, 1), white) for i in range(m)]
            else: K.quad((*s, z + a), (*e, z + a), (*e, z + b), (*s, z + b), [(0, 0), (1, 0), (1, .1), (0, .1)], (1.4, 1.4, 1.4))
        q = P.exterior.length
        for t in np.arange(4, q, 16):
            c = np.array(P.exterior.interpolate(t).coords[0]); c = c + (np.array([cx, cy]) - c) * .02; pl.box((.7, .7, .72), (.35, .35, a), (*c, z + a / 2))
        return True
    return False

def facade(gl, pl, z):
    """The glass front you walk in through: three wide doorways left open."""
    u0, u1 = HALL[:2]; rot = math.atan2(U[1], U[0]); cuts = np.arange(u0, u1 + .1, 2.84)
    for a, b in zip(cuts, cuts[1:]):
        m = (a + b) / 2; door = any(abs(m - d) < 2.2 for d in DOORS); lo = 2.7 if door else 0
        for s, e in ((loc(a, 0), loc(b, 0)), (loc(b, 0), loc(a, 0))): gl.quad((*s, z + lo), (*e, z + lo), (*e, z + 5.6), (*s, z + 5.6), (1, 1, 1))
        pl.box((.85, .86, .88), (.09, .16, 5.6 if not door or abs(a - min(DOORS, key=lambda d: abs(d - a))) > 1.5 else 2.9), (*loc(a, 0), z + (2.8 if not door or abs(a - min(DOORS, key=lambda d: abs(d - a))) > 1.5 else 4.15)), rot)
    for h in (2.7, 5.55): pl.box((.85, .86, .88), (u1 - u0, .14, .1), (*loc((u0 + u1) / 2, 0), z + h), rot)
    pl.box((.9, .91, .92), (u1 - u0, 5.5, .25), (*loc((u0 + u1) / 2, -2.9), z + 4.4), rot)      # canopy over the pavement
    for u in np.arange(u0 + 3, u1, 14): pl.box((.75, .76, .78), (.3, .3, 4.3), (*loc(u, -5), z + 2.1), rot)

def control_tower(pl, H):
    x, y = tower; z = float(H(x, y)); c = (x, y)
    pl.ring((.86, .85, .82), c, 4.6, z - .5, 3.6, z + 24, 20); pl.ring((.7, .7, .7), c, 3.6, z + 24, 6.4, z + 27, 20); pl.ring((.92, .92, .92), c, 6.4, z + 27, 6.4, z + 28, 20); pl.ring((.06, .1, .13), c, 6.2, z + 28, 7.0, z + 31, 20)
    pl.ring((.92, .92, .92), c, 7.3, z + 31, 7.3, z + 31.6, 20); pl.ring((.8, .8, .8), c, 7.3, z + 31.6, .01, z + 32.6, 20); pl.box((.8, .2, .15), (.15, .15, 6), (x, y, z + 35.5))

# ---------- inside the terminal (build.py bakes the light)
class Room:
    def __init__(s, z): s.v = []; s.f = []; s.c = []; s.e = []; s.z = z; s.rot = math.atan2(U[1], U[0]); s.text = []
    def P(s, u, v, z): q = loc(u, v); return (float(q[0]), float(q[1]), s.z + z)
    def face(s, pts, col, glow=0): n = len(s.v); s.v += [s.P(*p) for p in pts]; s.f.append(tuple(range(n, n + len(pts)))); s.c.append(col); s.e.append(glow)
    def sheet(s, a, du, dv, col, step=1.6, glow=0):
        a, du, dv = map(np.array, (a, du, dv)); n, m = max(1, round(np.linalg.norm(du) / step)), max(1, round(np.linalg.norm(dv) / step))
        for i in range(n):
            for j in range(m):
                q = a + du * i / n + dv * j / m; mid = q + du / n / 2 + dv / m / 2; k = col(mid) if callable(col) else col
                if k is not None: s.face([q, q + du / n, q + du / n + dv / m, q + dv / m], k, glow)
    def box(s, col, size, at, step=3, glow=0):
        X, Y, Z = size; x, y, z = at[0] - X / 2, at[1] - Y / 2, at[2]
        for a, du, dv in (((x, y, z), (X, 0, 0), (0, 0, Z)), ((x + X, y, z), (0, Y, 0), (0, 0, Z)), ((x + X, y + Y, z), (-X, 0, 0), (0, 0, Z)), ((x, y + Y, z), (0, -Y, 0), (0, 0, Z)), ((x, y, z + Z), (X, 0, 0), (0, Y, 0))): s.sheet(a, du, dv, col, step, glow)
        if z > .05: s.sheet((x, y + Y, z), (X, 0, 0), (0, -Y, 0), col, step, glow)
    def cyl(s, col, u, v, z, r, h, n=14, glow=0, r2=None):
        r2 = r if r2 is None else r2; R = lambda t, r_, z_: (u + r_ * math.cos(t), v + r_ * math.sin(t), z_)
        for i in range(n):
            a, b = i / n * math.tau, (i + 1) / n * math.tau; k = max(1, round(h / 1.6))
            for j in range(k): p, q = j / k, (j + 1) / k; s.face([R(a, r + (r2 - r) * p, z + h * p), R(b, r + (r2 - r) * p, z + h * p), R(b, r + (r2 - r) * q, z + h * q), R(a, r + (r2 - r) * q, z + h * q)], col, glow)
        s.face([R(i / n * math.tau, r2, z + h) for i in range(n)], col, glow)
    def sign(s, t, u, v, z, size, col=(1, .8, .05), face=-1, glow=1.2): s.text.append((t, s.P(u, v, z), s.rot + (0 if face < 0 else math.pi), size, col, glow))
def interior():
    rm = Room(floor_z); u0, u1, v0, v1 = HALL; h = 5.45; SEC = 32
    ell = lambda u, v, cu, cv, a, b: ((u - cu) / a) ** 2 + ((v - cv) / b) ** 2 < 1
    def floor(p):
        u, v = p[0], p[1]
        if v > SEC and ell(u, v, 122, 50, 21, 12): return (.52, .68, .86)      # cafe
        if v > SEC and ell(u, v, 32, 50, 19, 12): return (.86, .66, .74)       # shop
        k = .74 + .02 * ((int(u // 1.6) + int(v // 1.6)) % 2); return (k, k * .985, k * .95)
    rm.sheet((u0, v0 - .2, .02), (u1 - u0, 0, 0), (0, v1 - v0 + 3.8, 0), floor)
    def ceil(p):
        u, v = p[0], p[1]
        if v > SEC and (ell(u, v, 122, 50, 21, 12) or ell(u, v, 32, 50, 19, 12)): return None
        return (.86, .86, .85)
    rm.sheet((u0, v1 + 3, h), (u1 - u0, 0, 0), (0, v0 - v1 - 3, 0), ceil)
    for cu, a, tone in ((122, 21, (.06, .33, .36)), (32, 19, (.12, .12, .14))):      # curved holes in the ceiling, as in the photo of the new lounge
        n = 72; R = lambda t, k, z: (cu + a * k * math.cos(t), 50 + 12 * k * math.sin(t), z)
        for i in range(n):
            t, q = i / n * math.tau, (i + 1) / n * math.tau
            rm.face([R(q, 1.05, h - .55), R(t, 1.05, h - .55), R(t, .97, h - .55), R(q, .97, h - .55)], (.95, .95, .95)); rm.face([R(t, 1.05, h - .55), R(q, 1.05, h - .55), R(q, 1.09, h), R(t, 1.09, h)], (.95, .95, .95)); rm.face([R(q, .97, h - .55), R(t, .97, h - .55), R(t, .97, h - .06), R(q, .97, h - .06)], tone)
            rm.face([R(q, .97, h - .06), R(t, .97, h - .06), R(t, .5, h - .06), R(q, .5, h - .06)], tone); rm.face([R(q, .5, h - .06), R(t, .5, h - .06), (cu, 50, h - .06)], tone)
        for i in range(14): t = i / 14 * math.tau; rm.cyl((1, .95, .85), cu + a * .72 * math.cos(t), 50 + 8.6 * math.sin(t), h - 1.0, .22, .18, 10, 14)
    for u in np.arange(u0 + 4, u1 - 2, 6.2):        # light panels
        for v in np.arange(3, v1, 5.6):
            if v > SEC - 2 and (ell(u, v, 122, 50, 23.5, 14) or ell(u, v, 32, 50, 21.5, 14)): continue
            rm.box((1, 1, 1), (2.4, .5, .04), (u, v, h - .05), 3, 7)
    wall = (.88, .88, .87)
    for u, s in ((u0, 1), (u1, -1)): a = (u, v1 + 3, 0) if s > 0 else (u, v0, 0); rm.sheet(a, (0, -(v1 + 3 - v0) * s, 0), (0, 0, h), wall)
    gap = (62, 98)                                   # way through to security
    for a, b in ((u0, gap[0]), (gap[1], u1)): rm.sheet((a, SEC, 0), (b - a, 0, 0), (0, 0, h), (.16, .22, .34)); rm.sheet((b, SEC + .3, 0), (a - b, 0, 0), (0, 0, h), wall); 
    for g in gap: rm.box(wall, (.3, .5, h), (g, SEC + .15, 0))
    rm.box((.1, .12, .16), (gap[1] - gap[0], .3, 1.5), (80, SEC, h - 1.5)); rm.sign('Security   All gates', 80, SEC - .17, h - .95, .62)
    for u in np.arange(u0 + 1.5, u1, 3.1):           # window frames towards the planes
        rm.box((.8, .81, .83), (.1, .16, h), (u, v1 + 3, 0))
    rm.box((.8, .81, .83), (u1 - u0, .2, .5), ((u0 + u1) / 2, v1 + 3, 0))
    # check-in desks along the back wall
    k = 0
    for u in np.arange(u0 + 5, u1 - 4, 3.0):
        if gap[0] - 5 < u < gap[1] + 5: continue
        k += 1; rm.box((.92, .92, .92), (1.5, .7, 1.1), (u - .55, SEC - 4.4, 0), 1); rm.box((.12, .22, .42), (1.52, .04, .85), (u - .55, SEC - 4.77, .12), 1); rm.box((.13, .13, .14), (1.0, 2.6, .42), (u + .85, SEC - 3.6, 0), 1); rm.box((.45, .46, .48), (.06, 2.6, .55), (u + 1.4, SEC - 3.6, 0), 2)
        rm.box((.05, .16, .4), (2.4, .1, .62), (u, SEC - 3.2, 2.55), 2, .5); rm.sign(str(k), u, SEC - 3.27, 2.72, .42, (1, 1, 1))
    rm.box((.1, .12, .16), (26, .12, .8), (34, SEC - 6.5, 3.75)); rm.sign('Check-in  1-%d' % (k // 2), 34, SEC - 6.58, 3.95, .5)
    rm.box((.1, .12, .16), (26, .12, .8), (124, SEC - 6.5, 3.75)); rm.sign('Check-in  %d-%d' % (k // 2 + 1, k), 124, SEC - 6.58, 3.95, .5)
    for c in (34, 124):                              # queue ropes
        for r in range(4):
            for u in np.arange(c - 12, c + 12.1, 2.4): rm.cyl((.1, .1, .11), u, 16 + r * 2.1, 0, .035, .95, 6); rm.cyl((.1, .1, .11), u, 16 + r * 2.1, 0, .16, .03, 8)
            rm.box((.08, .16, .5), (24 - 2.4, .02, .06), (c + (1.2 if r % 2 else -1.2), 16 + r * 2.1, .86), 3)
    # flight board
    rm.box((.03, .035, .045), (15, .25, 3.0), (80, 20, 2.1), 2); rm.sign('Departures', 76.6, 19.85, 4.55, .5)
    for i, (t, d, g, st) in enumerate([('06:15', 'London Heathrow', '24', 'Go to gate'), ('06:40', 'Dublin', '5', 'Boarding'), ('07:05', 'Amsterdam', '26', 'Wait in lounge'), ('07:20', 'Stornoway', '1', 'Wait in lounge'), ('07:45', 'Bristol', '17', 'Wait in lounge'), ('08:10', 'Alicante', '29', 'Wait in lounge'), ('08:30', 'Belfast City', '4', 'Wait in lounge')]):
        for x, s_ in ((73.2, t), (75.6, d), (81.7, g), (83.4, st)): rm.text.append((s_, rm.P(x, 19.85, 4.12 - i * .29), rm.rot, .24, (1, .82, .2), 1.2, 'LEFT'))
    # security lanes
    for u in np.arange(65, 97, 5.2):
        rm.box((.32, .34, .37), (1.1, 7, .8), (u, SEC + 6.5, 0), 1.5); rm.box((.72, .74, .77), (1.5, 2.2, 1.55), (u, SEC + 6.5, 0), 1); rm.box((.03, .03, .03), (1.0, 2.24, .5), (u, SEC + 6.5, .85), 2)
        for x in (1.9, 2.95): rm.box((.8, .82, .85), (.12, .6, 2.2), (u + x, SEC + 6.5, 0), 1.2)
        rm.box((.8, .82, .85), (1.17, .6, .2), (u + 2.42, SEC + 6.5, 2.2), 1.2)
    # columns, two of them with copper and plants as in the photo
    for v in (10, 40, 60):
        for u in np.arange(u0 + 11, u1 - 5, 15.6):
            if v > SEC and 62 < u < 100 and v < 50: continue
            cop = v > SEC; rm.cyl((.9, .9, .9), u, v, 0, .42, h, 14)
            if cop:
                rm.cyl((.72, .36, .2), u, v, 0, .5, 2.5, 14); 
                for q in range(16): t = q * 2.4; rm.cyl((.12 + .05 * (q % 3), .36 + .06 * (q % 4), .12), u + .5 * math.cos(t), v + .5 * math.sin(t), 2.5 + .12 * (q % 5), .22, .3, 6, 0, .05)
    # shop and cafe
    rm.box((.04, .04, .045), (15, .3, 1.0), (32, 44, 3.6), 2); rm.sign('BORN IN SCOTLAND', 32, 43.83, 3.85, .72, (1, 1, 1))
    for i in range(18):
        u, v = 20 + (i % 6) * 4.8, 46 + (i // 6) * 3.6; rm.box((.95, .95, .95), (1.7, 1.0, .8), (u, v, 0), 1); rm.box((.95, .95, .95), (1.2, .6, .35), (u, v, .8), 1)
        for q in range(8): rm.box([(.62, .1, .12), (.12, .2, .42), (.8, .62, .2), (.16, .36, .22)][(i + q) % 4], (.16, .16, .28), (u - .7 + q * .2, v - .38 + (q % 2) * .1, .8), 1)
    rm.box((.12, .2, .5), (10, 1.2, 1.1), (122, 58, 0), 1.2); rm.box((.06, .33, .36), (10, .2, .9), (122, 58, 3.4), 2); rm.sign('Cafe', 122, 57.88, 3.65, .6, (1, 1, 1))
    for i in range(16):
        t = i * 2.399; q = 4 + 12 * math.sqrt(i / 16); u, v = 122 + q * 1.25 * math.cos(t), 49 + q * .52 * math.sin(t); rm.cyl((.1, .1, .1), u, v, 0, .04, .72, 6); rm.cyl((.78, .6, .4), u, v, .72, .42, .04, 14)
        for s in (0, 1, 2): c = s * 2.09 + i; chair(rm, u + .8 * math.cos(c), v + .8 * math.sin(c), (.85, .55, .12))
    # rows of seats by the windows
    for v in (57, 59.6, 62.2, 64.8):
        for u in np.arange(54, 98, .62):
            if int((u - 54) / .62) % 9 == 8: continue
            rm.box((.13, .14, .16), (.54, .5, .07), (u, v, .42), 1); rm.box((.13, .14, .16), (.54, .07, .5), (u, v - .26, .47), 1)
        rm.box((.55, .56, .58), (44, .08, .06), (76, v, .34), 6)
    for g_, u in (('Gates 1-12', 126), ('Gates 14-26', 76), ('Gates 27-33', 26)): rm.box((.1, .12, .16), (6.4, .15, .7), (u, 66.5, 3.5), 2); rm.sign(g_, u, 66.4, 3.68, .42)
    rg = np.random.default_rng(11)
    for c, k in ((34, 13), (124, 13), (80, 9)):
        for _ in range(k): person(rm, c + rg.uniform(-11, 11), 13.2 + rg.uniform(0, 1) * 1.6 if c == 80 else 17 + rg.integers(0, 3) * 2.1 + rg.uniform(-.2, .2), rg.uniform(0, 6.28), rg)
    for _ in range(16): person(rm, rg.uniform(18, 145), rg.uniform(3, 11), rg.uniform(0, 6.28), rg)
    for _ in range(22): person(rm, rg.uniform(55, 142), rg.uniform(47, 55), rg.uniform(0, 6.28), rg)
    return rm
def chair(rm, u, v, c): rm.box(c, (.42, .42, .05), (u, v, .44), 1); rm.box(c, (.42, .05, .42), (u, v + .2, .5), 1); [rm.box((.1, .1, .1), (.03, .03, .44), (u + a, v + b, 0), 1) for a in (-.18, .18) for b in (-.18, .18)]
def person(rm, u, v, a, rg):
    skin = [(.78, .56, .44), (.62, .42, .3), (.36, .22, .15), (.85, .66, .55)][rg.integers(4)]; top = [(.12, .18, .32), (.5, .12, .12), (.2, .2, .21), (.62, .58, .5), (.14, .3, .24), (.75, .75, .74)][rg.integers(6)]; leg = [(.1, .12, .2), (.09, .09, .09), (.3, .27, .22)][rg.integers(3)]; k = rg.uniform(.92, 1.06); c, s = math.cos(a), math.sin(a)
    q = lambda x, y: (u + x * c - y * s, v + x * s + y * c)
    for y in (-.1, .1): rm.cyl(leg, *q(rg.uniform(-.06, .06), y), 0, .075, .84 * k, 7, 0, .1); rm.cyl(top, *q(.02, y * 2.35), .78 * k, .045, .62 * k, 6, 0, .062)
    rm.cyl(top, *q(0, 0), .82 * k, .17, .5 * k, 10, 0, .2); rm.cyl(top, *q(0, 0), 1.32 * k, .2, .13 * k, 10, 0, .08); rm.cyl(skin, *q(.01, 0), 1.44 * k, .055, .1 * k, 7)
    rm.cyl(skin, *q(.02, 0), 1.5 * k, .075, .1 * k, 9, 0, .1); rm.cyl([(.08, .06, .05), (.3, .19, .1), (.5, .4, .24)][rg.integers(3)], *q(.0, 0), 1.6 * k, .106, .09 * k, 9, 0, .06)
    if rg.random() < .6: x, y = q(-.1, .42); rm.box([(.08, .08, .09), (.1, .2, .4), (.5, .1, .12)][rg.integers(3)], (.38, .25, .6), (x, y, .06), 1); rm.box((.4, .4, .4), (.2, .02, .4), (x, y, .66), 1)
