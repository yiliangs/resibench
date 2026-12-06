import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
print('area', outline.area, 'bounds', outline.bounds)

# edge angles weighted by length
from collections import Counter
c = Counter()
coords = list(outline.exterior.coords)
for a,b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 90.0
    c[round(ang,1)] += L
for ang, L in sorted(c.items(), key=lambda kv:-kv[1])[:12]:
    print(ang, round(L,2))
