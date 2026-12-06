import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
print('plate area', outline.area, data['plate_area'])
cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    cores.append((c['type'], poly))
    print(c['type'], 'area', round(poly.area,2), 'bounds', [round(v,2) for v in poly.bounds])

ang = math.degrees(math.atan(0.073))
print('rotation angle', ang)
def rot(g):
    return affinity.rotate(g, ang, origin=(0,0))
o = rot(outline)
print('rotated outline bounds', [round(v,2) for v in o.bounds])
print('rotated outline pts:')
print([[round(x,2),round(y,2)] for x,y in o.exterior.coords])
for t,p in cores:
    rp = rot(p)
    print(t, 'rot bounds', [round(v,2) for v in rp.bounds])
    print('  pts', [[round(x,2),round(y,2)] for x,y in rp.exterior.coords])
# facade band
facade = outline.difference(outline.buffer(-0.3))
print('facade band area', round(facade.area,2))
core_union = unary_union([p for _,p in cores])
print('core total', round(core_union.area,2))
print('interior available', round(outline.area - facade.area - core_union.area,2))
