import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']) for c in inp['cores']]
fac = lay['facade']

for w in lay['walls']:
    for p in w['path']:
        assert all(round(v,2)==v for v in p), p
for l in lay['labels']:
    assert all(round(v,2)==v for v in l['at'])
for d in lay['doors']:
    assert all(round(v,2)==v for v in d['at'])

usable = outline.buffer(-fac, join_style=2)
for c in cores: usable = usable.difference(c)
for w in lay['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        usable = usable.difference(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    else:
        usable = usable.difference(ls.buffer(0.002, cap_style=2))
cells = list(usable.geoms) if usable.geom_type=='MultiPolygon' else [usable]

def cell_at(p):
    pt = Point(p)
    for i,c in enumerate(cells):
        if c.covers(pt): return i
    return None

assigned = {}
areas = {}
ok = True
for l in lay['labels']:
    i = cell_at(l['at'])
    if i is None:
        print('LABEL IN WALL/OUTSIDE:', l); ok=False; continue
    if i in assigned:
        print('DUPLICATE LABEL:', l, assigned[i]); ok=False
    assigned[i] = l
    u = l.get('unit')
    if u is not None and l['type']!='balcony':
        areas[u] = areas.get(u,0)+cells[i].area
print('net areas:', {u: round(a,2) for u,a in sorted(areas.items())})
for u,prog in enumerate(inp['programme']):
    dev = areas.get(u,0)-prog['net_area']
    print(f'unit {u}: {areas.get(u,0):.2f} vs {prog["net_area"]} ({dev:+.2f}, {dev/prog["net_area"]*100:+.1f}%)')
unused = [(i,round(c.area,2)) for i,c in enumerate(cells) if i not in assigned and c.area>0.05]
print('unused cells:', unused)

# room counts
from collections import Counter
cnt = {}
for l in lay['labels']:
    u = l.get('unit')
    if u is None: continue
    cnt.setdefault(u, Counter())[l['type']] += 1
for u,c in cnt.items():
    rooms = c['living']+c['bedroom']+0.5*c['kitchen']
    print('unit',u,'rooms=',rooms, dict(c))

# door connectivity: find wall under door, sample across it
for d in lay['doors']:
    p = d['at']; best=None
    for w in lay['walls']:
        ls = LineString(w['path'])
        if ls.distance(Point(p)) <= w['thickness']/2+0.03:
            # local direction
            coords = list(ls.coords)
            for a,b in zip(coords,coords[1:]):
                seg = LineString([a,b])
                if seg.distance(Point(p)) <= w['thickness']/2+0.03:
                    dx,dy = b[0]-a[0], b[1]-a[1]
                    L=(dx*dx+dy*dy)**0.5
                    nn=(-dy/L, dx/L)
                    best=(nn, w['thickness'])
                    break
        if best: break
    if best is None:
        print('DOOR NOT ON WALL:', d); ok=False; continue
    nn,th = best
    off = th/2+0.08
    a = cell_at((p[0]+nn[0]*off, p[1]+nn[1]*off))
    b = cell_at((p[0]-nn[0]*off, p[1]-nn[1]*off))
    la = assigned.get(a); lb = assigned.get(b)
    ta = (la['type'], la.get('unit')) if la else None
    tb = (lb['type'], lb.get('unit')) if lb else None
    print('door', p, d['kind'], ta, tb)

# entrance doors must join unit space to public corridor
for d in lay['doors']:
    if d['kind']=='entrance':
        pass
print('labels:', len(lay['labels']), 'cells:', len(cells), 'walls:', len(lay['walls']), 'doors:', len(lay['doors']))
print('OK' if ok else 'PROBLEMS')
