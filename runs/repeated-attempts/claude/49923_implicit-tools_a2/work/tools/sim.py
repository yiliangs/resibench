import json, math, sys, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import shapely
d = json.load(open('/tmp/in.json'))
L = json.load(open(sys.argv[1]))
outline = Polygon(d['outline'])
fac = L['facade']
inner = outline.buffer(-fac, join_style=2)
cores = []
for c in d['cores']:
    p = c['polygon']
    cores.append(Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p))
coreU = unary_union([Polygon(c.exterior) for c in cores])
wg = []
for w in L['walls']:
    t = w['thickness']
    ls = LineString(w['path'])
    wg.append(ls.buffer(max(t/2, 0.003), cap_style=2, join_style=2))
wallU = unary_union(wg)
free = inner.difference(wallU).difference(coreU)
spaces = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
res = {}
unlab = []
lab_of = {}
for i, sp in enumerate(spaces):
    ls_ = [l for l in L['labels'] if sp.contains(Point(l['at']))]
    if not ls_:
        if sp.area > 0.05: unlab.append((round(sp.area, 2), [round(c, 2) for c in sp.centroid.coords[0]]))
        continue
    if len(ls_) > 1: print('MULTI LABEL', ls_, round(sp.area, 2))
    l = ls_[0]; lab_of[i] = l
    res.setdefault(l.get('unit', 'pub'), []).append((l['type'], round(sp.area, 2)))
for l in L['labels']:
    if not any(sp.contains(Point(l['at'])) for sp in spaces): print('LABEL IN WALL', l)
tot = 0
for k in sorted(res, key=str):
    a = sum(x[1] for x in res[k]); tot += a
    print(k, round(a, 1), res[k])
print('total', round(tot, 1), 'unlabeled', unlab)
# doors: check they sit in a wall and connect two spaces
for dd in L['doors']:
    p = Point(dd['at'])
    if not wallU.buffer(0.01).contains(p): print('DOOR NOT IN WALL', dd)
    # find wall direction
    best = None
    for w in L['walls']:
        ls = LineString(w['path'])
        if ls.distance(p) < 0.02: best = w; break
    if best is None: continue
    ls = LineString(best['path']); s = ls.project(p)
    a = ls.interpolate(max(s-0.01, 0)); b = ls.interpolate(min(s+0.01, ls.length))
    dx, dy = b.x-a.x, b.y-a.y; n = math.hypot(dx, dy); nx, ny = -dy/n, dx/n
    off = best['thickness']/2 + 0.08
    sides = []
    for sg in (1, -1):
        q = Point(p.x+sg*nx*off, p.y+sg*ny*off)
        k = [lab_of.get(i, {'type': 'UNLAB'}) for i, sp in enumerate(spaces) if sp.contains(q)]
        sides.append((k[0]['type'], k[0].get('unit', 'pub')) if k else None)
    # width check along wall
    for sg in (1, -1):
        for dist in (dd['width']/2,):
            q = ls.interpolate(s + sg*dist)
    print('door', dd['kind'], dd['width'], sides)
# raster
sc = 25; minx, miny, maxx, maxy = outline.bounds
Wd, Ht = int((maxx-minx)*sc)+4, int((maxy-miny)*sc)+4
xs = minx + (np.arange(Wd)+0.5)/sc; ys = maxy - (np.arange(Ht)+0.5)/sc
X, Y = np.meshgrid(xs, ys)
img = np.full((Ht, Wd, 3), 255, np.uint8)
def fill(g, col):
    m = shapely.contains_xy(g, X, Y); img[m] = col
pal = {0:(240,180,180),1:(180,240,180),2:(180,180,240),3:(240,240,160),4:(160,240,240),5:(240,160,240),'pub':(200,200,200)}
fill(outline, (60,60,60))
for i, sp in enumerate(spaces):
    l = lab_of.get(i)
    col = (255,0,0) if l is None else pal[l.get('unit','pub')]
    if l and l['type'] in ('bathroom',): col = tuple(int(c*0.8) for c in col)
    if l and l['type'] in ('kitchen',): col = tuple(int(c*0.9) for c in col)
    if l and l['type'] in ('corridor',) and 'unit' in l: col = tuple(int(c*0.7) for c in col)
    fill(sp, col)
for c in cores: fill(c, (0,0,0))
for dd in L['doors']:
    fill(Point(dd['at']).buffer(dd['width']/2), (255,120,0))
for l in L['labels']:
    fill(Point(l['at']).buffer(0.12), (0,0,0))
raw = b''.join(b'\x00' + img[r].tobytes() for r in range(Ht))
def chunk(t, dat): return struct.pack('>I', len(dat)) + t + dat + struct.pack('>I', zlib.crc32(t+dat) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', Wd, Ht, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')
open(sys.argv[2] if len(sys.argv) > 2 else '/tmp/plan.png', 'wb').write(png)
