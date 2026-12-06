import json, math
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

d = json.load(open('/home/agent/work/input.json'))
ANG = 46.5
c, s = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
def rot(p):
    x, y = p
    return (x*c + y*s, -x*s + y*c)
def irot(p):
    u, v = p
    return (u*c - v*s, u*s + v*c)

pts = [rot(p) for p in d['outline']]
poly = Polygon(pts)
print('rot bounds', poly.bounds)

def corepoly(cp):
    if isinstance(cp, dict):
        return Polygon([rot(p) for p in cp['exterior']], [[rot(p) for p in h] for h in cp['holes']])
    return Polygon([rot(p) for p in cp])

for i, core in enumerate(d['cores']):
    cp = corepoly(core['polygon'])
    print(core['type'], 'bounds', tuple(round(x,2) for x in cp.bounds), 'area', round(cp.area,2))
    print('  ext', [(round(x,2),round(y,2)) for x,y in cp.exterior.coords])

# strip profile: for u bins, v extent of poly
umin, vmin, umax, vmax = poly.bounds
print('u range', umin, umax, 'v range', vmin, vmax)
import numpy as np
for u in np.arange(math.ceil(umin), umax, 1.0):
    line = LineString([(u, vmin-1), (u, vmax+1)])
    inter = poly.intersection(line)
    if inter.is_empty:
        print(f'u={u:.1f}: empty'); continue
    segs = []
    if inter.geom_type == 'MultiLineString':
        segs = [(round(g.coords[0][1],2), round(g.coords[-1][1],2)) for g in inter.geoms]
    else:
        segs = [(round(inter.coords[0][1],2), round(inter.coords[-1][1],2))]
    print(f'u={u:.1f}: {segs}')
