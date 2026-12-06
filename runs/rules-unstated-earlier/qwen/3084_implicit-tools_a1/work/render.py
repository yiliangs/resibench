import json, math, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from frame import *
import build as B

obj = json.load(open('/home/agent/work/layout.json'))
res = B.evaluate(obj, verbose=False)

SC = 42
minx, miny, maxx, maxy = OUT.bounds
Wp = int((maxx-minx)*SC)+20
Hp = int((maxy-miny)*SC)+20
xs = minx + (np.arange(Wp)+0.5)/SC - 10/SC
ys = maxy - (np.arange(Hp)+0.5)/SC + 10/SC
X, Y = np.meshgrid(xs, ys)
Xf, Yf = X.ravel(), Y.ravel()

img = np.full((Hp*Wp, 3), 255, dtype=np.uint8)

def paint(mask, col):
    img[mask] = col

inside = shapely.contains_xy(OUT, Xf, Yf)
paint(inside, (238, 238, 238))
inner = OUT.buffer(-obj['facade'])
paint(inside & ~shapely.contains_xy(inner, Xf, Yf), (90, 90, 90))

PAL = {0: (255, 214, 214), 1: (214, 235, 255), 2: (219, 255, 214),
       3: (255, 240, 200), 4: (235, 219, 255), 5: (255, 224, 190)}
for l, p in res:
    if l is None:
        paint(shapely.contains_xy(p, Xf, Yf), (200, 200, 200))
    else:
        u = l.get('unit')
        col = PAL.get(u, (250, 250, 210))
        if l['type'] in ('bathroom', 'storeroom', 'corridor'):
            col = tuple(min(255, int(c*0.82)+20) for c in col)
        paint(shapely.contains_xy(p, Xf, Yf), col)

for t, p in CORES:
    paint(shapely.contains_xy(p, Xf, Yf), (120, 120, 130))

for w in obj['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        g = ls.buffer(w['thickness']/2.0, cap_style=2)
        paint(shapely.contains_xy(g, Xf, Yf), (30, 30, 30))
    else:
        g = ls.buffer(0.022)
        paint(shapely.contains_xy(g, Xf, Yf), (150, 150, 150))

for d in obj['doors']:
    q = Point(d['at'])
    best = None
    for w in obj['walls']:
        ls = LineString(w['path'])
        dd = ls.distance(q)
        if dd < 0.06 and (best is None or dd < best[0]):
            best = (dd, w, ls)
    if best is None:
        continue
    _, w, ls = best
    coords = list(ls.coords)
    bb = None
    for i in range(len(coords)-1):
        seg = LineString([coords[i], coords[i+1]])
        dd = seg.distance(q)
        if bb is None or dd < bb[0]:
            bb = (dd, coords[i], coords[i+1])
    (ax, ay), (bx, by) = bb[1], bb[2]
    L = math.hypot(bx-ax, by-ay)
    ux, uy = (bx-ax)/L, (by-ay)/L
    hw = d['width']/2.0
    p1 = (q.x-ux*hw, q.y-uy*hw)
    p2 = (q.x+ux*hw, q.y+uy*hw)
    t = max(w['thickness'], 0.06)
    g = LineString([p1, p2]).buffer(t/2.0+0.01, cap_style=2)
    col = (255, 0, 0) if d['kind'] == 'entrance' else (0, 140, 255)
    paint(shapely.contains_xy(g, Xf, Yf), col)

img = img.reshape(Hp, Wp, 3)
raw = b''.join(b'\x00'+row.tobytes() for row in img)

def chunk(tag, data):
    c = struct.pack('>I', len(data))+tag+data
    return c+struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff)

png = b'\x89PNG\r\n\x1a\n'
png += chunk(b'IHDR', struct.pack('>IIBBBBB', Wp, Hp, 8, 2, 0, 0, 0))
png += chunk(b'IDAT', zlib.compress(raw, 9))
png += chunk(b'IEND', b'')
open('/home/agent/work/plan.png', 'wb').write(png)
print('wrote plan.png', Wp, Hp)
