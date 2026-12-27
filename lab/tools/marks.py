"""Light for stains, papers and other marks: python marks.py DIR
The bake leaves some of them black, so each corner takes the light of the wall or floor it is stuck to, read from light.webp."""
import json, os, struct, sys
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
KIND = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

def relight(d):
    path = os.path.join(d, 'facility.glb'); b = bytearray(open(path, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); start = 28 + n
    def view(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(KIND[a['componentType']]); w = WIDE[a['type']]
        return np.ndarray((a['count'], w), t, b, start + v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or t.itemsize * w, t.itemsize))
    im = np.asarray(Image.open(os.path.join(d, 'light.webp')).convert('RGB'), float) / 255; im = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4); N = len(im)
    prims = [p for m in j['meshes'] for p in m['primitives']]; at, light = [], []
    for p in prims:       # sample every wall, floor and ceiling triangle about every 12 cm
        if 'TEXCOORD_1' not in p['attributes']: continue
        P, U, I = view(p['attributes']['POSITION']), view(p['attributes']['TEXCOORD_1']), view(p['indices'])[:, 0].reshape(-1, 3)
        for t in I:
            q, u = P[t], U[t]; k = max(2, int(max(np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[0]), np.linalg.norm(q[2] - q[1])) / .12)); s, r = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k); ok = s + r <= 1.0001; s, r = s[ok][:, None], r[ok][:, None]
            at.append(q[0] + (q[1] - q[0]) * s + (q[2] - q[0]) * r); w = u[0] + (u[1] - u[0]) * s + (u[2] - u[0]) * r; x = np.clip(w * N, 0, N - 1).astype(int); light.append(im[x[:, 1], x[:, 0]])
    tree, light = cKDTree(np.concatenate(at)), np.concatenate(light); fixed = total = 0
    for p in prims:
        if j['materials'][p['material']]['name'] != 'dec': continue
        c = view(p['attributes']['COLOR_0']); top = 1. if c.dtype.kind == 'f' else np.iinfo(c.dtype).max; dist, i = tree.query(view(p['attributes']['POSITION']), k=9); L = light[i].mean(1); have = c[:, :3] / top
        bad = (dist[:, 0] < .2) & (have.max(1) < .5 * L.max(1)); new = have.copy(); new[bad] = L[bad]; c[:, :3] = np.round(new * top) if top > 1 else new; fixed += int(bad.sum()); total += len(c)
    open(path, 'wb').write(b); print('marks relit', fixed, 'of', total)

if __name__ == '__main__': relight(sys.argv[1])
