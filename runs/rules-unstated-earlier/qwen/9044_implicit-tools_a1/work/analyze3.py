import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
TH = 45.9
OX, OY = 24.21, -29.33

def to_local(p):
    q = affinity.rotate(p, -TH, origin=(0,0))
    return affinity.translate(q, -OX, -OY)

def core_poly(c):
    pg = c['polygon']
    if isinstance(pg, dict):
        return Polygon(pg['exterior'], pg['holes'])
    return Polygon(pg)

outline = to_local(Polygon(DATA['outline']))
cores = [to_local(core_poly(c)) for c in DATA['cores']]
print('outline bounds', outline.bounds, 'area', outline.area)
for i,c in enumerate(cores):
    print('core',i, DATA['cores'][i]['type'], 'bounds', tuple(round(v,3) for v in c.bounds), 'area', round(c.area,3))
    print('   ext', [(round(x,2),round(y,2)) for x,y in c.exterior.coords])
    for h in c.interiors:
        print('   hole', [(round(x,2),round(y,2)) for x,y in h.coords], 'area', round(Polygon(h).area,3))

# gap between elevator and stair hole
st = cores[3]; el = cores[2]
hole = Polygon(st.interiors[0])
print('stair2 hole area', hole.area, 'elev area', el.area, 'gap', hole.difference(el).area)
print('gap parts', [round(g.area,3) for g in hole.difference(el).geoms] if hasattr(hole.difference(el),'geoms') else '')
st = cores[1]; el = cores[0]
hole = Polygon(st.interiors[0])
print('stair1 hole area', hole.area, 'elev area', el.area, 'gap', hole.difference(el).area)

# facade band
fac = outline.difference(outline.buffer(-0.3))
print('facade area', fac.area, 'perimeter', outline.length)
inner = outline.buffer(-0.3)
print('inner area', inner.area)
coreunion = unary_union(cores)
print('core union area', coreunion.area)
print('usable', inner.difference(coreunion).area)

# cross sections
for Y in [0.5,2,3.2,4,6,7.2,8,10,12,13,14,15,16,17,18,19,20,21,23,25,27,28,29,31,32,34,35.5,36,37.5,38,39.5,41,42,43.5,45,48,49,51,52.9,54,56]:
    line = LineString([[-5,Y],[25,Y]])
    inter = outline.intersection(line)
    segs = []
    if inter.geom_type=='LineString': segs=[inter]
    elif hasattr(inter,'geoms'): segs=list(inter.geoms)
    s = ', '.join(f'[{min(p[0] for p in g.coords):.2f},{max(p[0] for p in g.coords):.2f}]' for g in segs)
    print(f'Y={Y:5.1f}  {s}')
