import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
p0 = np.array([9.11,43.15]); p1 = np.array([45.94,9.61])
d = (p1-p0)/np.linalg.norm(p1-p0); n = np.array([-d[1], d[0]])

def to_uv(p):
    v = np.array(p)-p0
    return (float(v@d), float(v@n))
def from_uv(u,v):
    q = p0 + u*d + v*n
    return (float(q[0]), float(q[1]))

outline = Polygon(data['outline'])
FAC = 0.3
interior = outline.buffer(-FAC, join_style=2)
cores = []
for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        cores.append(Polygon(poly['exterior'], poly['holes']))
    else:
        cores.append(Polygon(poly))
# fill stair holes with elevator (they are solid anyway): use exterior only for blocking
core_solids = []
for c in data['cores']:
    poly = c['polygon']
    ext = poly['exterior'] if isinstance(poly, dict) else poly
    core_solids.append(Polygon(ext))
core_union = unary_union(core_solids)

print('plate', outline.area)
print('interior (after facade)', interior.area)
print('core solids area', core_union.area)
print('interior minus cores', interior.difference(core_union).area)

# Zone estimates for scheme C
# corridor v -6.65..-5.35, u 11.12..39.45
def zone(u0,u1,v0,v1):
    b = box(u0,v0,u1,v1)
    # transform box to xy
    pts = [from_uv(u,v) for u,v in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]]
    return Polygon(pts)

avail = interior.difference(core_union)
zones = {
 'west_end': zone(-4, 11.10, -14, 1),
 'east_end': zone(39.45, 54, -14, 1),
 'mid_north': zone(15.63, 34.88, -5.35, 1),
 'mid_south': zone(11.10, 39.45, -14, -6.65),
 'corridor': zone(11.10, 39.45, -6.65, -5.35),
 'west_tab': zone(-4, 0.15, -9, -3.4),
 'east_tab': zone(49.7, 54, -9, -3.4),
}
for k,z in zones.items():
    print(k, round(z.intersection(avail).area,1))
