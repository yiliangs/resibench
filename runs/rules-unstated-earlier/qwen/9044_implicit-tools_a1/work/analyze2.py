import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
TH = 45.9

def rot(p):
    return affinity.rotate(p, -TH, origin=(0,0))

def core_poly(c):
    pg = c['polygon']
    if isinstance(pg, dict):
        return Polygon(pg['exterior'], pg['holes'])
    return Polygon(pg)

outline = rot(Polygon(DATA['outline']))
cores = [rot(core_poly(c)) for c in DATA['cores']]
print('rot bounds', outline.bounds)
xs = [p[0] for p in outline.exterior.coords]
ys = [p[1] for p in outline.exterior.coords]
print('u range', min(xs), max(xs), 'v range', min(ys), max(ys))
# print vertices sorted
for i,(x,y) in enumerate(outline.exterior.coords):
    print(i, round(x,2), round(y,2))
print('cores:')
for c in cores:
    print(c.bounds, c.area)

# ascii map
minx, miny, maxx, maxy = outline.bounds
step = 0.5
W = int((maxx-minx)/step)+1
H = int((maxy-miny)/step)+1
grid = [[' ']*W for _ in range(H)]
for j in range(H):
    for i in range(W):
        p = Point(minx+(i+0.5)*step, miny+(j+0.5)*step)
        ch = '.' if outline.contains(p) else ' '
        for k,c in enumerate(cores):
            if c.contains(p): ch = 'SEse'[k]
        grid[j][i] = ch
for j in range(H-1,-1,-1):
    print(f'{miny+j*step:6.1f} ' + ''.join(grid[j]))
print('       ' + ''.join(str(int((minx+i*step)//10)%10) if i%2==0 else ' ' for i in range(W)))
