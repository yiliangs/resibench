import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
print('area', outline.area, 'bounds', outline.bounds)
cores = [Polygon(c['polygon']) for c in data['cores']]
for c, core in zip(data['cores'], cores):
    print(c['type'], round(core.area,2), core.bounds)

# long axis direction from east edge (18.34,5.08)->(23.44,17.95)
dx, dy = 23.44-18.34, 17.95-5.08
L = math.hypot(dx,dy)
ux, uy = dx/L, dy/L
theta = math.degrees(math.atan2(dy,dx))
print('theta', theta, 'u', ux, uy)

def rot(p):
    x,y = p
    return (x*ux + y*uy, -x*uy + y*ux)

def inv(p):
    s,t = p
    return (s*ux - t*uy, s*uy + t*ux)

ro = [rot(p) for p in data['outline']]
print('rotated outline:')
for p in ro: print('  (%.2f, %.2f)' % p)
for c, core in zip(data['cores'], cores):
    print(c['type'], 'rotated:')
    for p in [rot(q) for q in c['polygon']]:
        print('  (%.2f, %.2f)' % p)
