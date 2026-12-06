import json, math
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# long axis direction from (12.34,0) to (32.77,29.13)
O = (12.34, 0.0)
dx, dy = 32.77-12.34, 29.13-0.0
L = math.hypot(dx, dy)
d = (dx/L, dy/L)
n = (-d[1], d[0])
print('d', d, 'n', n, 'L', L)

def to_local(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*d[0]+y*d[1], x*n[0]+y*n[1])

def to_global(p):
    u, v = p
    return (O[0]+u*d[0]+v*n[0], O[1]+u*d[1]+v*n[1])

loc = [to_local(p) for p in data['outline']]
us = [p[0] for p in loc]; vs = [p[1] for p in loc]
print('u range', min(us), max(us), 'v range', min(vs), max(vs))
print('outline local vertices:')
for p in loc:
    print('  %.2f %.2f' % p)

for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = [to_local(p) for p in poly['exterior']]
        print(c['type'], 'ext', [('%.2f'%a,'%.2f'%b) for a,b in ext])
        for h in poly['holes']:
            print('  hole', [('%.2f'%a,'%.2f'%b) for a,b in [to_local(p) for p in h]])
        g = Polygon(poly['exterior'], poly['holes'])
    else:
        ext = [to_local(p) for p in poly]
        print(c['type'], 'ext', [('%.2f'%a,'%.2f'%b) for a,b in ext])
        g = Polygon(poly)
    print('  core area', g.area)
