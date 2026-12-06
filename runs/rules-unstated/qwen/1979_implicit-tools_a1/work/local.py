import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
TH = 32.4
def to_local(p):
    x, y = p
    c, s = math.cos(math.radians(-TH)), math.sin(math.radians(-TH))
    return (x*c - y*s, x*s + y*c)
def to_world(p):
    x, y = p
    c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
    return (x*c - y*s, x*s + y*c)

ol = Polygon([to_local(p) for p in data['outline']])
print('local outline bounds', ol.bounds)
print('local outline coords:')
for p in ol.exterior.coords:
    print(round(p[0],3), round(p[1],3))
print()
for i, c in enumerate(data['cores']):
    poly = Polygon([to_local(p) for p in c['polygon']])
    print(i, c['type'], 'area', round(poly.area,2), 'bounds', tuple(round(v,3) for v in poly.bounds))
    print('   ', [(round(p[0],3), round(p[1],3)) for p in poly.exterior.coords])
