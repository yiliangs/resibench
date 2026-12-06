import json, math, zlib, struct, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import shapely, numpy as np
sys.path.insert(0, '/home/agent/work/scripts')
d = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/local.json'))
TH = math.atan2(6.95, 43.22); c, s = math.cos(TH), math.sin(TH)
def G(p): return [round(p[0]*c + p[1]*s, 2), round(-p[0]*s + p[1]*c, 2)]
FAC = 0.5
out = {'facade': FAC,
       'walls': [{'path': [G(p) for p in path], 'thickness': round(t, 2)} for path, t in L['walls']],
       'labels': [dict({'at': G(p), 'type': ty}, **({'unit': u} if u is not None else {})) for p, ty, u in L['labels']],
       'doors': [{'at': G(p), 'width': w, 'kind': k} for p, w, k in L['doors']]}
json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ---- check in global coords
O = Polygon(d['outline'])
inner = O.buffer(-FAC, join_style=2)
cores = [Polygon(k['polygon']) for k in d['cores']]
wb = []
for w in out['walls']:
    ls = LineString(w['path'])
    wb.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2) if w['thickness'] > 0 else ls.buffer(0.005, cap_style=2))
free = inner.difference(unary_union(wb + cores))
parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
tot = {}
lab_of = {}
for i, pg in enumerate(parts):
    ls = [l for l in out['labels'] if pg.contains(Point(l['at']))]
    if len(ls) != 1:
        if pg.area > 0.05 or ls: print('region', i, 'area %.2f' % pg.area, 'labels', ls, pg.representative_point())
        continue
    l = ls[0]; lab_of[i] = l
    u = l.get('unit', 'pub')
    tot.setdefault(u, []).append((l['type'], round(pg.area, 2)))
for u in sorted(tot, key=str):
    print(u, round(sum(a for _, a in tot[u]), 1), tot[u])
for l in out['labels']:
    if not any(pg.contains(Point(l['at'])) for pg in parts): print('label not in any region', l)
# doors: point in some wall band
for dd in out['doors']:
    pt = Point(dd['at'])
    if not any(b.buffer(0.01).contains(pt) for b in wb): print('door not in wall', dd)
    # which regions does it connect
    near = [lab_of.get(i, {}).get('type', '?') + str(lab_of.get(i, {}).get('unit', '')) for i, pg in enumerate(parts) if pg.distance(pt) < 0.35 and pg.area > 0.05]
    print('door', dd['kind'], dd['at'], near)

# ---- render PNG (local frame view)
res = 0.05
minx, miny, maxx, maxy = O.bounds
W_, H_ = int((maxx-minx)/res)+1, int((maxy-miny)/res)+1
xs = minx + (np.arange(W_)+0.5)*res; ys = maxy - (np.arange(H_)+0.5)*res
X, Y = np.meshgrid(xs, ys)
img = np.full((H_, W_, 3), 255, np.uint8)
img[shapely.contains_xy(O, X, Y)] = (60, 60, 60)
pal = {0: (255, 200, 200), 1: (200, 255, 200), 2: (200, 200, 255), 3: (255, 240, 180), 'pub': (230, 230, 230)}
for i, pg in enumerate(parts):
    m = shapely.contains_xy(pg, X, Y)
    l = lab_of.get(i)
    col = pal[l.get('unit', 'pub')] if l else (255, 0, 255)
    if l and l['type'] in ('bathroom', 'storeroom'): col = tuple(int(v*0.8) for v in col)
    if l and l['type'] == 'corridor': col = tuple(int(v*0.9) for v in col)
    img[m] = col
for k in cores:
    img[shapely.contains_xy(k, X, Y)] = (0, 0, 0)
for dd in out['doors']:
    m = (X-dd['at'][0])**2 + (Y-dd['at'][1])**2 < (dd['width']/2)**2
    img[m & ~shapely.contains_xy(unary_union(parts), X, Y)] = (255, 120, 0)
def png(a, fn):
    h, w, _ = a.shape
    raw = b''.join(b'\x00' + a[r].tobytes() for r in range(h))
    def ch(t, data): return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    open(fn, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))
png(img, '/home/agent/work/plan.png')
