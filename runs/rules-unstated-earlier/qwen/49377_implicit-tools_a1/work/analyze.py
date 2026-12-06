import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

d = json.load(open('/home/agent/work/input.json'))
out = Polygon(d['outline'])
print('area', out.area, 'valid', out.is_valid, 'bounds', out.bounds)

# find dominant edge direction weighted by length
best = {}
coords = list(out.exterior.coords)
for a, b in zip(coords[:-1], coords[1:]):
    v = np.array(b) - np.array(a)
    L = np.hypot(*v)
    ang = math.degrees(math.atan2(v[1], v[0])) % 180
    key = round(ang, 1)
    best[key] = best.get(key, 0) + L
for k in sorted(best, key=lambda k: -best[k])[:8]:
    print('angle', k, 'total len', round(best[k], 2))
