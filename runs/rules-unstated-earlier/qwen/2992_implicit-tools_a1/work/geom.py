import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]

# frames
aw = math.radians(28.653)
ae = math.radians(25.03)
OW = np.array([3.57, 0.0])
OE = np.array([14.88, 5.63])
def frame(a, O):
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([-math.sin(a), math.cos(a)])
    def to_local(p):
        d = np.array(p) - O
        return np.array([d @ u, d @ v])
    def to_global(p):
        return O + p[0]*u + p[1]*v
    return to_local, to_global
wl, wg = frame(aw, OW)
el, eg = frame(ae, OE)

print('WEST frame locals of outline:')
for p in data['outline']:
    q = wl(p)
    print(p, '-> %.3f %.3f' % (q[0], q[1]))
print()
print('EAST frame locals of outline:')
for p in data['outline']:
    q = el(p)
    print(p, '-> %.3f %.3f' % (q[0], q[1]))
print()
for f in (0.25, 0.3, 0.35, 0.4):
    inner = out.buffer(-f, join_style=2)
    print('facade', f, 'inner area %.2f' % inner.area, 'facade band %.2f' % (out.area-inner.area))
inner = out.buffer(-0.3, join_style=2)
usable = inner.difference(unary_union(cores))
print('usable (no core walls) %.2f' % usable.area)
# split by stair west/east faces extended
stair = cores[3]
print('stair bounds east', [tuple(round(x,3) for x in el(p)) for p in stair.exterior.coords])
# west region: cut with line along stair west face extended
p1 = el([14.85,6.16]); p2 = el([11.24,13.9])
print('stair west face in E', p1, p2)
