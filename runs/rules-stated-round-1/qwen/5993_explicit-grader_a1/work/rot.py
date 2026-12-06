import json, math
from shapely.geometry import Polygon
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
TH = 23.0
def rot(p):
    return affinity.rotate(p, -TH, origin=(0,0))
out = rot(Polygon(D['outline']))
print('rotated bounds', tuple(round(v,2) for v in out.bounds))
print('rotated outline vertices:')
for x,y in out.exterior.coords:
    print('  (%.2f, %.2f)' % (x,y))
def core_poly(c):
    p=c['polygon']
    return Polygon(p['exterior'], p.get('holes',[])) if isinstance(p,dict) else Polygon(p)
for c in D['cores']:
    p = rot(core_poly(c))
    print(c['type'], 'rot bounds', tuple(round(v,2) for v in p.bounds), 'area', round(p.area,2))
    print('   ext', [(round(x,2),round(y,2)) for x,y in p.exterior.coords])
