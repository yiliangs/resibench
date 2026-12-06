import json, math
from shapely.geometry import Polygon, LineString
import numpy as np

d = json.load(open('/home/agent/work/input.json'))
ANG = 46.5
c, s = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
def rot(p):
    x, y = p
    return (x*c + y*s, -x*s + y*c)

pts = [rot(p) for p in d['outline']]
poly = Polygon(pts)
umin, vmin, umax, vmax = poly.bounds
for v in np.arange(math.ceil(vmin), vmax, 1.0):
    line = LineString([(umin-1, v), (umax+1, v)])
    inter = poly.intersection(line)
    if inter.is_empty:
        print(f'v={v:.1f}: empty'); continue
    segs = []
    if inter.geom_type == 'MultiLineString':
        segs = [(round(g.coords[0][0],2), round(g.coords[-1][0],2)) for g in inter.geoms]
    else:
        segs = [(round(inter.coords[0][0],2), round(inter.coords[-1][0],2))]
    print(f'v={v:.1f}: {segs}')
