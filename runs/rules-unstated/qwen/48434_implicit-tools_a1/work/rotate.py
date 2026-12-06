import json, math
from shapely.geometry import Polygon
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
P = Polygon(inp['outline'])
# long facade direction from (7.9,37.66)->(14.74,31.2)
ang = math.degrees(math.atan2(31.2-37.66, 14.74-7.9))
print('angle', ang)
R = affinity.rotate(P, -ang, origin=(0,0))
print('rotated bounds', R.bounds)
S = R.simplify(0.3)
print('rotated simplified outline:')
for x,y in S.exterior.coords: print(round(x,2), round(y,2))
print()
for c in inp['cores']:
    poly = c['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    Q = affinity.rotate(Polygon(poly), -ang, origin=(0,0))
    print(c['type'], 'bounds', [round(v,2) for v in Q.bounds], 'area', round(Q.area,2))
    print('  ', [(round(x,2),round(y,2)) for x,y in Q.exterior.coords])
