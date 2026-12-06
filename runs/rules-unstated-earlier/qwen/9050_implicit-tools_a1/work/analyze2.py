import json, math
from shapely.geometry import Polygon
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
ANG = 43.75  # rotate by +ANG so long edges become horizontal

def loc(geom):
    g = affinity.rotate(geom, ANG, origin=(0,0))
    return g

outline = loc(Polygon(D['outline']))
minx, miny, maxx, maxy = outline.bounds
print('local bounds', [round(v,3) for v in outline.bounds])
g = affinity.translate(outline, -minx, -miny)
print('OUTLINE local:')
print([[round(x,2), round(y,2)] for x,y in g.exterior.coords])
for c in D['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    poly = affinity.translate(loc(poly), -minx, -miny)
    print(c['type'], 'area', round(poly.area,2))
    print(' ext', [[round(x,2), round(y,2)] for x,y in poly.exterior.coords])
    for h in poly.interiors:
        print(' hole', [[round(x,2), round(y,2)] for x,y in h.coords])
