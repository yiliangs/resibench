import json
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
B = np.array([0.0, 6.64])
u = np.array([22.96, 33.26]); u /= np.linalg.norm(u)
v = np.array([10.12, -6.64]); v /= np.linalg.norm(v)
M = np.column_stack([u, v])
det = abs(np.linalg.det(M))

def to_local(poly):
    return Polygon([np.linalg.solve(M, np.array(p)-B) for p in poly.exterior.coords])

O = to_local(Polygon(data['outline']))
cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict): p = p['exterior']
    cores.append(to_local(Polygon(p)))
stair1, stair2 = cores[1], cores[5]

def zone(s0, s1, t0, t1):
    return O.intersection(box(s0, t0, s1, t1))

# candidate zones
z0 = zone(0, 6.0, 0, 14).union(zone(6.0, 8.45, 5.77, 14))
z1 = zone(8.45, 17.5, 0, 14)
z2 = zone(17.5, 28.4, 0, 14)
z3 = zone(28.4, 41, 6.73, 14).union(zone(30.88, 41, 0, 14))
for name, z, target in [('u0', z0, 70), ('u1', z1, 88), ('u2', z2, 110), ('u3', z3, 107)]:
    print(name, 'gross(local)', round(z.area*det, 1), 'target', target)
print('total gross', round((z0.area+z1.area+z2.area+z3.area)*det, 1))
print('stairs', stair1.area*det, stair2.area*det)
# facade perimeter estimate
print('perimeter', O.length)
