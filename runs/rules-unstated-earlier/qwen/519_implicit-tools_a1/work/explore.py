import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'bounds', outline.bounds)
cores = [Polygon(c['polygon']) for c in data['cores']]
for c, p in zip(data['cores'], cores):
    print(c['type'], round(p.area,2), p.bounds)

# dominant edge directions weighted by length
from collections import defaultdict
dirs = defaultdict(float)
pts = data['outline']
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1)%len(pts)]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 180
    dirs[round(ang,1)] += L
for ang, L in sorted(dirs.items(), key=lambda kv:-kv[1])[:12]:
    print(ang, round(L,2))

# ascii map
import numpy as np
minx,miny,maxx,maxy = outline.bounds
W,H = 100, 62
grid = [[' ']*W for _ in range(H)]
for r in range(H):
    for c in range(W):
        x = minx + (c+0.5)*(maxx-minx)/W
        y = maxy - (r+0.5)*(maxy-miny)/H
        p = Point(x,y)
        ch = '.'
        if not outline.contains(p): ch=' '
        else:
            for i,cp in enumerate(cores):
                if cp.contains(p): ch = 'S' if data['cores'][i]['type']=='staircase' else ('E' if data['cores'][i]['type']=='elevator' else '#')
        grid[r][c]=ch
print('\n'.join(''.join(row) for row in grid))
