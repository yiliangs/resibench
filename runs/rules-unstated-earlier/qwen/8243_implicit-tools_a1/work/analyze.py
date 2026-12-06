import json, math
from shapely.geometry import Polygon, Point

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# long-axis direction from NE edge endpoints
import numpy as np
p1 = np.array([8.18, 27.42]); p2 = np.array([25.17, 6.7])
d = (p1 - p2); d = d / np.linalg.norm(d)   # points NW along long axis
w = np.array([d[1], -d[0]])                # perpendicular, points NE
print('d', d, 'w', w)
O = np.array([16.99, 0.0])

def loc(p):
    v = np.array(p) - O
    return (float(v @ w), float(v @ d))

print('--- outline local ---')
for p in data['outline']:
    x, y = loc(p)
    print(f'{p} -> ({x:.3f}, {y:.3f})')
for c in data['cores']:
    print('--- core', c['type'], '---')
    for p in c['polygon']:
        x, y = loc(p)
        print(f'{p} -> ({x:.3f}, {y:.3f})')
