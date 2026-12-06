import json, math
import numpy as np
from shapely.geometry import Polygon

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])

# stair direction from core 3 edge (5.97,6.38)->(6.59,8.87)
d = np.array([0.62, 2.49]); d /= np.linalg.norm(d)
n = np.array([d[1], -d[0]])  # right normal
p0 = np.array([5.97, 6.38])

def L(pt):
    v = np.array(pt) - p0
    return (round(float(v @ d), 3), round(float(v @ n), 3))

def G(u, v):
    p = p0 + u * d + v * n
    return (float(p[0]), float(p[1]))

print('d', d, 'n', n, 'angle', math.degrees(math.atan2(d[1], d[0])))
print('outline local:')
pts = [L(p) for p in inp['outline']]
for p in pts: print(p)
print('cores:')
for i, c in enumerate(inp['cores']):
    print('core', i, c['type'], 'area', Polygon(c['polygon']['exterior'], c['polygon']['holes']).area)
    print('  ext', [L(p) for p in c['polygon']['exterior']])
    for h in c['polygon']['holes']:
        print('  hole', [L(p) for p in h])
print('perimeter', outline.length)
print('inner area (facade .3)', outline.buffer(-0.3).area)
print('bbox u', min(p[0] for p in pts), max(p[0] for p in pts))
