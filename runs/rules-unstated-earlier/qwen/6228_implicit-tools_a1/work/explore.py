import json, math
from shapely.geometry import Polygon, LineString, Point
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# frame: e1 along band bottom->top, e2 across to right edge
O = np.array([28.56, 0.99])
e1 = np.array([0.0, 47.02]) - O
e1 = e1 / np.linalg.norm(e1)
e2 = np.array([e1[1], -e1[0]])
print('e1', e1, 'e2', e2)

def to_frame(p):
    d = np.array(p) - O
    return [float(d @ e1), float(d @ e2)]

def to_world(q):
    p = O + q[0]*e1 + q[1]*e2
    return [float(p[0]), float(p[1])]

of = [to_frame(p) for p in data['outline']]
a = [p[0] for p in of]; b = [p[1] for p in of]
print('outline frame a range', min(a), max(a), 'b range', min(b), max(b))

for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = poly['exterior']
    else:
        ext = poly
    fp = [to_frame(p) for p in ext]
    aa = [p[0] for p in fp]; bb = [p[1] for p in fp]
    print(c['type'], 'a', round(min(aa),2), round(max(aa),2), 'b', round(min(bb),2), round(max(bb),2), 'area', round(Polygon(ext).area,2))
    print('  frame verts:', [[round(x,2),round(y,2)] for x,y in fp])

# left and right edge profiles: for sample a values, find b extent of interior
for a0 in [0.5,1,2,3,4,5,6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,36,38,40,42,44,46,48,50,52,54,55]:
    line = LineString([to_world([a0,-2]), to_world([a0,18])])
    inter = outline.intersection(line)
    if inter.is_empty:
        print(a0, 'empty'); continue
    pts = []
    if inter.geom_type=='LineString':
        pts=[to_frame(p) for p in inter.coords]
    else:
        for g in inter.geoms:
            pts += [to_frame(p) for p in g.coords]
    bb=[p[1] for p in pts]
    print(a0, 'b', round(min(bb),2), round(max(bb),2))
