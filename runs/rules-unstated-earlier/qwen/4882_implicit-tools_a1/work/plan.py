import json
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from check import OUTLINE, CORES, wall_band

f = 0.3
inner = OUTLINE.buffer(-f, join_style=2)
used = inner
for c in CORES:
    used = used.difference(c)

# party walls draft
S1b = [(3.1,9.01),(7.31,8.75),(12.68,8.42)]
S1t = [(7.52,12.29),(12.9,11.96)]
S1w = [(7.31,8.75),(7.52,12.29)]
S2b = [(4.3,28.81),(8.47,28.55),(13.86,28.22)]
S2t = [(5.9,32.26),(8.68,32.09),(14.07,31.76)]
S2w = [(8.47,28.55),(8.68,32.09)]
V1w = [(5.9,8.82),(5.9,12.29)]
V1n = [(5.9,12.29),(7.52,12.29)]
V2w = [(5.9,28.71),(5.9,32.26)]
Y12 = 20.3
mid = [(0.0,Y12),(17.0,Y12)]

walls = [S1b,S1t,S1w,S2b,S2t,S2w,V1w,V1n,V2w,mid]
for w in walls:
    used = used.difference(LineString(w).buffer(0.1, cap_style=2, join_style=2))

from shapely.geometry import MultiPolygon
geoms = list(used.geoms) if isinstance(used, MultiPolygon) else [used]
for g in sorted(geoms, key=lambda p: -p.area):
    if g.area > 0.05:
        print(round(g.area,2), tuple(round(v,2) for v in g.bounds), tuple(round(v,2) for v in g.representative_point().coords[0]))
print('total usable', round(sum(g.area for g in geoms),2))
print('inner area', round(inner.area,2), 'cores', round(sum(c.area for c in CORES),2))
