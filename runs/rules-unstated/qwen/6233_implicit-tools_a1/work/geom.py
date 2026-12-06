import json, math
from shapely.geometry import Polygon, MultiPolygon, box, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

outline = poly(INP['outline'])
cores = [poly(c['polygon']) for c in INP['cores']]

# main axis: bottom edge from (4.93,0) to (31.5,5.51)
import numpy as np
ang = math.atan2(5.51-0.0, 31.5-4.93)
print('angle deg', math.degrees(ang))
# rotate by -ang about origin so bottom edge is horizontal
def rot(g):
    return affinity.rotate(g, -math.degrees(ang), origin=(0,0))

o = rot(outline)
print('outline bounds', o.bounds)
print('outline verts (rotated):')
for x,y in o.exterior.coords:
    print(f'  {x:.2f} {y:.2f}')
for i,c in enumerate(INP['cores']):
    cc = rot(cores[i])
    print('core', i, c['type'], 'bounds', [round(v,2) for v in cc.bounds], 'area', round(cc.area,2))
    if isinstance(c['polygon'], dict):
        print('  ext:', [(round(x,2),round(y,2)) for x,y in cc.exterior.coords])
        for h in cc.interiors:
            print('  hole:', [(round(x,2),round(y,2)) for x,y in h.coords])
    else:
        print('  verts:', [(round(x,2),round(y,2)) for x,y in cc.exterior.coords])
