import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
outline = Polygon(D['outline'])
print('area', outline.area, 'valid', outline.is_valid)

# dominant edge angle weighted by length
coords = D['outline']
from collections import defaultdict
hist = defaultdict(float)
for i in range(len(coords)):
    x1,y1 = coords[i]; x2,y2 = coords[(i+1)%len(coords)]
    L = math.hypot(x2-x1,y2-y1)
    a = math.degrees(math.atan2(y2-y1,x2-x1)) % 90.0
    hist[round(a,1)] += L
for a,L in sorted(hist.items(), key=lambda kv:-kv[1])[:8]:
    print('angle', a, 'len', round(L,2))
