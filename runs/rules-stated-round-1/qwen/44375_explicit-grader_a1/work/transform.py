import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, transform as shtransform
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))

def topoly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

outline = Polygon(inp['outline'])
cores = [topoly(c['polygon']) for c in inp['cores']]

# fit main angle from long edges (mod 90)
coords = list(outline.exterior.coords)
vecs = []
for a, b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    if L > 1.0:
        ang = math.atan2(dy, dx)
        # fold to [-45,45)
        a90 = (math.degrees(ang) + 45) % 90 - 45
        vecs.append((L, a90))
tot = sum(L for L, a in vecs)
mean = sum(L*a for L, a in vecs)/tot
print('main angle deg', round(mean, 4), 'weight', round(tot,2))
spread = math.sqrt(sum(L*(a-mean)**2 for L,a in vecs)/tot)
print('spread', round(spread,3))
PHI = -mean  # rotation to apply to world to get local
print('PHI', PHI)

def to_local(g):
    return affinity.rotate(g, PHI, origin=(0,0))
def to_world(g):
    return affinity.rotate(g, -PHI, origin=(0,0))

Loutline = to_local(outline)
Lcores = [to_local(c) for c in cores]
print('local outline bounds', tuple(round(v,3) for v in Loutline.bounds))
for c in Lcores:
    print('local core bounds', tuple(round(v,3) for v in c.bounds))

json.dump({'PHI': PHI}, open('/home/agent/work/transform.json','w'))

# ascii map of local free space
free = Loutline.difference(unary_union(Lcores))
minx, miny, maxx, maxy = Loutline.bounds
W = 72
H = 110
sx = (maxx-minx)/W
sy = (maxy-miny)/H
rows = []
for j in range(H-1, -1, -1):
    y = miny + (j+0.5)*sy
    row = ''
    for i in range(W):
        x = minx + (i+0.5)*sx
        p = Point(x, y)
        if any(c.contains(p) for c in Lcores):
            row += '#'
        elif Loutline.contains(p):
            row += '.'
        else:
            row += ' '
    rows.append(f'{y:5.1f} ' + row)
print('\n'.join(rows))
print('x from', round(minx,2), 'to', round(maxx,2), 'step', round(sx,3))
