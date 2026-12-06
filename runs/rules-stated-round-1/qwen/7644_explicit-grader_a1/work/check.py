import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split, polygonize
from shapely import strtree
from render import Canvas

data = json.load(open('input.json'))
lay = json.load(open('layout.json'))
plate = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
fac = lay['facade']
inner = plate.buffer(-fac)

wallbands = []
zerolines = []
for w in lay['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        wallbands.append(ls.buffer(w['thickness']/2, cap_style=1, join_style=1))
    else:
        zerolines.append(ls)
wallsolid = unary_union(wallbands) if wallbands else Polygon()
coresolid = unary_union(cores)

free = inner.difference(wallsolid).difference(coresolid)
# split by zero-thickness lines
parts = [free] if isinstance(free, Polygon) else list(free.geoms)
for zl in zerolines:
    nxt = []
    for p in parts:
        if p.intersects(zl):
            try:
                s = split(p, zl)
                nxt.extend([g for g in s.geoms if g.area > 1e-6])
            except Exception:
                nxt.append(p)
        else:
            nxt.append(p)
    parts = nxt
parts = [p for p in parts if p.area > 0.02]

labels = lay['labels']
spaces = []
for p in parts:
    lab = None
    for l in labels:
        if p.contains(Point(l['at'])):
            lab = l; break
    spaces.append({'poly': p, 'label': lab, 'area': p.area})

unlabeled = [s for s in spaces if s['label'] is None]
print(f'spaces: {len(parts)}, unlabeled: {len(unlabeled)}, unlabeled area: {sum(s["area"] for s in unlabeled):.2f}')
for s in sorted(unlabeled, key=lambda s: -s['area'])[:12]:
    c = s['poly'].centroid
    print(f'  unused {s["area"]:6.2f} at ({c.x:.2f},{c.y:.2f})')

# coverage
covered = unary_union([s['poly'] for s in spaces if s['label']] + [wallsolid, coresolid, plate.difference(inner)])
print(f'coverage: {covered.intersection(plate).area/plate.area*100:.2f}%')

prog = {p['unit_index']: p for p in data['programme']}
units = {}
for s in spaces:
    l = s['label']
    if not l or 'unit' not in l: continue
    units.setdefault(l['unit'], []).append(s)
print('\nper-unit:')
for u in sorted(units):
    ss = units[u]
    net = sum(s['area'] for s in ss if s['label']['type'] != 'balcony')
    tgt = prog[u]['net_area']
    cnt = sum(1 for s in ss if s['label']['type'] in ('bedroom', 'living')) + 0.5*sum(1 for s in ss if s['label']['type'] == 'kitchen')
    flag = 'OK' if abs(net-tgt) <= 0.1*tgt else '*** AREA ***'
    cntflag = 'OK' if cnt == prog[u]['rooms'] else '*** COUNT ***'
    print(f'unit {u}: net {net:6.2f} (target {tgt}, {net/tgt*100-100:+.1f}%) {flag}  rooms {cnt} {cntflag}')
    for s in ss:
        print(f'   {s["label"]["type"]:10s} {s["area"]:6.2f}')

# door placement check
print('\ndoors:')
for d in lay['doors']:
    pt = Point(d['at'])
    onwall = any(b.contains(pt) or b.boundary.distance(pt) < 0.02 for b in wallbands)
    oncore = any(c.boundary.distance(pt) < 0.15 for c in cores)
    # which spaces does it touch
    near = [s['label']['type'] + (f"#{s['label']['unit']}" if 'unit' in s['label'] else '') for s in spaces if s['label'] and s['poly'].distance(pt) < d['width']/2+0.15]
    print(f'  {d["kind"]:8s} at ({d["at"][0]:6.2f},{d["at"][1]:6.2f}) w={d["width"]} onwall={onwall} near={near}')

# render
S = 22
minx, miny, maxx, maxy = plate.bounds
W = int((maxx-minx+2)*S); H = int((maxy-miny+2)*S)
cv = Canvas(W, H)
def tx(p): return ((p[0]-minx+1)*S, H-(p[1]-miny+1)*S)
COL = {'living': (255,230,150), 'kitchen': (200,230,150), 'bedroom': (180,210,255),
       'bathroom': (200,170,230), 'corridor': (240,240,240), 'storeroom': (220,200,170),
       'balcony': (180,240,220)}
cv.fill_poly([tx(p) for p in plate.exterior.coords], (245,245,220))
for s in spaces:
    l = s['label']
    if not l:
        cv.fill_poly([tx(p) for p in s['poly'].exterior.coords], (255,120,120))
        continue
    c = COL.get(l['type'], (255,255,255))
    if 'unit' in l:
        f = 0.82 + 0.03*l['unit']
        c = tuple(int(v*f) for v in c)
    cv.fill_poly([tx(p) for p in s['poly'].exterior.coords], c)
for c in cores:
    cv.fill_poly([tx(p) for p in c.exterior.coords], (120,120,120))
for w in lay['walls']:
    t = w['thickness']
    pts = w['path']
    for a, b in zip(pts, pts[1:]):
        cv.line(tx(a), tx(b), (0,0,0) if t > 0 else (150,150,150), max(1, int(t*S)))
for a, b in zip(plate.exterior.coords, list(plate.exterior.coords)[1:]):
    cv.line(tx(a), tx(b), (0,0,0), int(fac*S))
for d in lay['doors']:
    x, y = tx(d['at'])
    col = (200,0,0) if d['kind'] == 'entrance' else (0,120,200)
    cv.line((x-4, y-4), (x+4, y+4), col, 3)
    cv.line((x-4, y+4), (x+4, y-4), col, 3)
for s in spaces:
    l = s['label']
    if l:
        c = s['poly'].centroid
        x, y = tx((c.x, c.y))
        tag = l['type'][:2].upper() + (str(l['unit']) if 'unit' in l else '')
        cv.text(int(x)-6, int(y)-3, tag, (0,0,0))
cv.save('layout.png')
print('\nrendered layout.png')
