import zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from geom import *
import build as B

D = B.D
comps, assigned, walls_xy, labels_xy, doors_xy, net, unlabeled = D.analyse(verbose=False)
lab_of = {i: labels_xy[j] for j, i in assigned.items()}

S = 24
PAD = 10
W = int(12.2 * S) + 2 * PAD
H = int(37.8 * S) + 2 * PAD
img = np.full((H, W, 3), 255, np.uint8)

def px(p):
    return (PAD + p[0] * S, H - PAD - p[1] * S)

def fill(poly, color):
    rings = [np.array([px(c) for c in poly.exterior.coords])]
    rings += [np.array([px(c) for c in h.coords]) for h in poly.interiors]
    pts = np.vstack(rings)
    ymin = max(int(np.floor(pts[:, 1].min())), 0)
    ymax = min(int(np.ceil(pts[:, 1].max())), H - 1)
    for y in range(ymin, ymax + 1):
        yc = y + 0.5
        xs = []
        for r in rings:
            for a, b in zip(r[:-1], r[1:]):
                if (a[1] <= yc < b[1]) or (b[1] <= yc < a[1]):
                    t = (yc - a[1]) / (b[1] - a[1])
                    xs.append(a[0] + t * (b[0] - a[0]))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x0 = max(int(round(xs[i])), 0); x1 = min(int(round(xs[i + 1])), W)
            if x1 > x0:
                img[y, x0:x1] = color

def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

col = {'living': '#ffe0a0', 'bedroom': '#bcd8ff', 'kitchen': '#ffc8c8', 'bathroom': '#b8e8d8',
       'corridor': '#dcdcdc', 'storeroom': '#dcc8f0'}

fill(OUT_L, hexc('#f0f0f0'))
for i, c in enumerate(comps):
    l = lab_of.get(i)
    cp = Polygon([to_local([x, y]) for x, y in c.exterior.coords])
    fill(cp, hexc(col.get(l[1], '#ff00ff')) if l else hexc('#ff00ff'))
for cp in CORES_L:
    fill(cp, hexc('#606060'))
for path, t in walls_xy:
    lp = [to_local(p) for p in path]
    if t > 0:
        b = LineString(lp).buffer(t / 2, cap_style=2, join_style=2)
        fill(b, hexc('#202020'))
    else:
        b = LineString(lp).buffer(0.02, cap_style=2)
        fill(b, hexc('#909090'))
# facade band
fb = OUT_L.difference(OUT_L.buffer(-D.facade, join_style=2))
for g in getattr(fb, 'geoms', [fb]):
    fill(g, hexc('#404040'))
for p, w, k in doors_xy:
    lp = to_local(p)
    best = None
    for path, t in walls_xy:
        lpp = [to_local(q) for q in path]
        for a, b in zip(lpp[:-1], lpp[1:]):
            dd = LineString([a, b]).distance(Point(lp))
            if best is None or dd < best[0]:
                best = (dd, a, b)
    a, b = best[1], best[2]
    dv = (b - a) / np.linalg.norm(b - a)
    nv = np.array([-dv[1], dv[0]])
    q = [lp - dv * w / 2 - nv * 0.09, lp + dv * w / 2 - nv * 0.09,
         lp + dv * w / 2 + nv * 0.09, lp - dv * w / 2 + nv * 0.09]
    fill(Polygon(q), hexc('#dd0000' if k == 'entrance' else '#00aa00'))

def write_png(fn):
    raw = b''.join(b'\x00' + img[y].tobytes() for y in range(H))
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    open(fn, 'wb').write(png)

write_png('/home/agent/work/plan.png')
print('ok', W, H)
