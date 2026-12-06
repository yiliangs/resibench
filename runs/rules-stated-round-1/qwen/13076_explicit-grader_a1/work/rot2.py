import json, math
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, translate

data = json.load(open('/home/agent/work/input.json'))
ANG = 21.85
DX, DY = 2.56, -5.69
def R(g):
    return translate(rotate(g, ANG, origin=(0,0)), DX, DY)
o = R(Polygon(data['outline']))
print('bounds', [round(v,3) for v in o.bounds])
print('OUTLINE (rotated shifted):')
for x,y in o.exterior.coords:
    print(f'  [{x:.2f}, {y:.2f}]')
for c in data['cores']:
    g=R(Polygon(c['polygon']))
    print(c['type'], [round(v,3) for v in g.bounds])
    print('  ', [[round(x,2),round(y,2)] for x,y in g.exterior.coords])
