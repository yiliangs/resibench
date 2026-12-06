import json, math
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('plate area', out.area, 'given', D['plate_area'])

# main direction: fit from long edges
p1 = np.array([0.0, 6.37]); p2 = np.array([29.23, 61.33])
d = p2 - p1; d /= np.linalg.norm(d)
th = math.atan2(d[1], d[0])
print('theta deg', math.degrees(th), 'dir', d)
u = d; v = np.array([d[1], -d[0]])  # v points to lower-right side
R = np.array([u, v])  # rows: new coords = R @ (x,y)

def rot(p):
    q = R @ np.array(p)
    return (round(q[0], 3), round(q[1], 3))

def inv(p):
    q = R.T @ np.array(p)
    return [round(q[0], 2), round(q[1], 2)]

print('outline rotated bounds:')
ru = [rot(p) for p in D['outline']]
xs = [p[0] for p in ru]; ys = [p[1] for p in ru]
print('u range', min(xs), max(xs), 'v range', min(ys), max(ys))

# histogram of v values of outline vertices to find long edges
from collections import Counter
print('v values:', sorted(set(round(y,1) for y in ys)))

for c in D['cores']:
    poly = c['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    g = Polygon(poly)
    rr = [rot(p) for p in poly]
    us = [p[0] for p in rr]; vs = [p[1] for p in rr]
    print(c['type'], 'area %.2f' % g.area, 'u %.2f..%.2f v %.2f..%.2f' % (min(us), max(us), min(vs), max(vs)))

# interior area after facade 0.3
inter = out.buffer(-0.3, join_style=2)
print('interior after facade 0.3:', inter.area)
cores = unary_union([Polygon(c['polygon'] if not isinstance(c['polygon'], dict) else c['polygon']['exterior']) for c in D['cores']])
print('cores total area', cores.area)
print('interior minus cores', inter.difference(cores).area)
print('perimeter', out.length)
