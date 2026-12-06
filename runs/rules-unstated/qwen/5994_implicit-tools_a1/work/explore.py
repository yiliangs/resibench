import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
outline = Polygon(D['outline'])
print('area', outline.area, 'bounds', outline.bounds)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

cores = [core_poly(c) for c in D['cores']]
for c, p in zip(D['cores'], cores):
    print(c['type'], 'area %.2f' % p.area, 'bounds', tuple(round(v,2) for v in p.bounds))

def frame(deg, origin):
    a = math.radians(deg)
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([-math.sin(a), math.cos(a)])
    o = np.array(origin)
    def to(p):
        q = np.array(p) - o
        return (round(float(q@u),2), round(float(q@v),2))
    def back(s,t):
        p = o + s*u + t*v
        return (round(float(p[0]),2), round(float(p[1]),2))
    return to, back

for deg, org, name in [(26.5,(17.61,0),'SOUTH'), (21.3,(0.15,38.04),'NORTH')]:
    to, back = frame(deg, org)
    print('===', name, deg)
    print('outline local:', [to(p) for p in D['outline']])
    for c,p in zip(D['cores'], cores):
        ext = p.exterior.coords if hasattr(p,'exterior') else []
        print(c['type'], [to(q) for q in ext])

# perimeter
print('perimeter', outline.length)
# facade band area
inner = outline.buffer(-0.3, join_style=2)
print('inner area', inner.area, 'facade band', outline.area-inner.area)
print('cores total', sum(p.area for p in cores))
