import json, math
from shapely.geometry import Polygon, shape
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
print('area', outline.area, 'plate', inp['plate_area'])
mrr = outline.minimum_rotated_rectangle
print('mrr', list(mrr.exterior.coords))

# axis from left edge points
import numpy as np
p1 = np.array([0.0, 2.22]); p2 = np.array([24.63, 76.61])
d = p2 - p1; d = d / np.linalg.norm(d)
ang = math.degrees(math.atan2(d[1], d[0]))
print('axis angle', ang, 'dir', d)

def to_local(pt):
    x, y = pt[0] - p1[0], pt[1] - p1[1]
    return (x * d[0] + y * d[1], x * (-d[1]) + y * d[0])  # (u along axis, v left-normal? )

# v = perpendicular: rotate d by -90: (dy, -dx) points to the right side
def to_local2(pt):
    x, y = pt[0] - p1[0], pt[1] - p1[1]
    u = x * d[0] + y * d[1]
    v = x * d[1] - y * d[0]
    return (round(u, 2), round(v, 2))

print('outline local (u along, v right-positive):')
print([to_local2(p) for p in inp['outline']])
for i, c in enumerate(inp['cores']):
    ext = c['polygon']['exterior']
    print('core', i, c['type'], [to_local2(p) for p in ext])
    for h in c['polygon']['holes']:
        print('  hole', [to_local2(p) for p in h])
