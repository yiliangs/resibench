import json, copy, zlib, struct
import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
import build as B
from geom import OUT, CORES

P = json.load(open('params.json'))
layout, W, L, D = B.build(copy.deepcopy(P))
info, adj, dr = B.analyse(layout, W, L, D, verbose=False)
FAC = layout['facade']
interior = OUT.buffer(-FAC)
COL = {0: (244, 199, 195), 1: (201, 228, 202), 2: (198, 216, 240), 3: (243, 226, 179), None: (221, 221, 221)}
S = 22
minx, miny, maxx, maxy = OUT.bounds
Wd = int((maxx - minx) * S) + 20
Ht = int((maxy - miny) * S) + 20
img = np.full((Ht, Wd, 3), 255, np.uint8)
def to_px(x, y):
    return (x - minx) * S + 10, Ht - ((y - miny) * S + 10)

def fill(poly, color):
    if poly.is_empty:
        return
    gx0, gy0, gx1, gy1 = poly.bounds
    px0, py1 = to_px(gx0, gy0); px1, py0 = to_px(gx1, gy1)
    r0 = max(0, int(py0)); r1 = min(Ht - 1, int(py1))
    prep_p = prep(poly)
    for r in range(r0, r1 + 1):
        y = miny + (Ht - r - 10) / S
        ln = LineString([(gx0 - 1, y), (gx1 + 1, y)])
        inter = poly.intersection(ln)
        if inter.is_empty:
            continue
        segs = inter.geoms if inter.geom_type == 'MultiLineString' else [inter]
        for sg in segs:
            if sg.geom_type != 'LineString':
                continue
            xs = [to_px(x, y)[0] for x, _ in sg.coords]
            a, b = int(min(xs)), int(max(xs))
            img[r, max(0, a):min(Wd, b + 1)] = color

fill(OUT, (238, 238, 238))
for it in info:
    lb = it['label']
    if lb:
        fill(it['face'], COL[lb[1]])
for pts_, th in W:
    if th > 0:
        fill(LineString([B.xy(*p) for p in pts_]).buffer(th / 2, cap_style=3, join_style=2), (34, 34, 34))
for c in CORES:
    fill(c, (150, 150, 150))
    for h in c.interiors:
        from shapely.geometry import Polygon
        fill(Polygon(h), (255, 255, 255))
for (s, t), wd, k in D:
    x, y = to_px(*B.xy(s, t))
    col = (200, 0, 0) if k == 'entrance' else (0, 102, 204)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 9:
                rr, cc = int(y) + dy, int(x) + dx
                if 0 <= rr < Ht and 0 <= cc < Wd:
                    img[rr, cc] = col

def png(path, a):
    h, w, _ = a.shape
    raw = b''.join(b'\x00' + a[r].tobytes() for r in range(h))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    open(path, 'wb').write(sig + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
png('layout.png', img)
print('wrote layout.png', Wd, Ht)
