import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from geom import INPUT, to_uv

lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(INPUT['outline'])
fac = lay['facade']
inner = outline.buffer(-fac)
bands = []
for w in lay['walls']:
    if w['thickness'] > 0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
cores = []
for c in INPUT['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        cores.append(Polygon(p['exterior'], p.get('holes', [])))
    else:
        cores.append(Polygon(p))
seps=[LineString(w['path']).buffer(0.002,cap_style=2,join_style=2) for w in lay['walls'] if w['thickness']==0]
occ = unary_union(bands + cores + seps)
free = inner.difference(occ)
comps = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
print('n comps', len(comps))

def cid(pt):
    for j, c in enumerate(comps):
        if c.covers(Point(pt)):
            return j
    return None

lab_info = []
for l in lay['labels']:
    j = cid(l['at'])
    lab_info.append((l, j))
    if j is None:
        print('LABEL BAD', l)

# door association: which wall band contains door point, and which comps on each side
for d in lay['doors']:
    p = Point(d['at'])
    onwall = [i for i, b in enumerate(bands) if b.covers(p)]
    # find comps near door (within 0.3)
    near = [(j, round(c.area, 2)) for j, c in enumerate(comps) if c.distance(p) < 0.35]
    print('door', d['at'], d['kind'], 'walls', onwall, 'near comps', near)

print('--- labels ---')
for l, j in lab_info:
    a = round(comps[j].area, 2) if j is not None else None
    print(l.get('unit'), l['type'], l['at'], 'comp', j, 'area', a)
