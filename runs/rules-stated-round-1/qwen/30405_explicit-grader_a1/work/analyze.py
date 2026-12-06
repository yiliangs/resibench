import json, math
from shapely.geometry import Polygon, LineString
import numpy as np

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# edge directions and lengths
pts = data['outline']
n = len(pts)
from collections import defaultdict
dirs = defaultdict(float)
total = 0
for i in range(n):
    x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
    L = math.hypot(x2-x1, y2-y1)
    ang = math.degrees(math.atan2(y2-y1, x2-x1)) % 90
    total += L
    if L > 0.3:
        dirs[round(ang,1)] += L
print('total length', total)
for a,L in sorted(dirs.items(), key=lambda kv:-kv[1])[:15]:
    print(f'{a:6.1f}  {L:7.2f}  {100*L/total:5.1f}%')
