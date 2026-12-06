import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('input.json'))
ang = math.radians(34.85)
R = np.array([[math.cos(ang), math.sin(ang)], [-math.sin(ang), math.cos(ang)]])
def loc(p): return tuple(R @ np.array(p))
def locpoly(pts): return Polygon([loc(p) for p in pts])

outline = locpoly(data['outline'])
cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon([loc(q) for q in p['exterior']], [[loc(q) for q in h] for h in p['holes']])
    else:
        poly = locpoly(p)
    cores.append(poly)
    print(c['type'], round(poly.area,2), poly.bounds)

stair = cores[2]; elev = cores[3]
print('outline bounds', outline.bounds, 'area', outline.area)
free = outline.difference(unary_union(cores))
print('free area', free.area)

# region B: west of stair
B = free.intersection(box(11.0, -8.5, 18.64, 6.12))
A = free.intersection(box(11.0, 6.12, 26.0, 16.5))
C = free.intersection(box(18.64, -8.5, 36.0, -0.4)).union(free.intersection(box(23.36, -0.4, 36.0, 4.35)))
print('A', A.area, 'B', B.area, 'C', C.area)
# facade band approx
fac = outline.difference(outline.buffer(-0.3))
print('facade band', fac.area)
print('B minus facade', B.difference(fac).area)
print('C minus facade', C.difference(fac).area)
print('A minus facade', A.difference(fac).area)
