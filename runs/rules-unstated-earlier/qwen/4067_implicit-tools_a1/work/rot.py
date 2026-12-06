import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
d = np.array([-0.4576, 0.8897]); d/=np.linalg.norm(d)
w = np.array([d[1], -d[0]])  # perpendicular
def to_uv(p):
    p = np.array(p)
    return (float(p@w), float(p@d))
def to_xy(uv):
    u,v = uv
    p = u*w + v*d
    return [round(float(p[0]),2), round(float(p[1]),2)]

out = Polygon(data['outline'])
print('outline uv:')
for p in data['outline']:
    u,v = to_uv(p)
    print(f'  ({u:.2f}, {v:.2f})   xy={p}')
for c in data['cores']:
    print(c['type'])
    for p in c['polygon']:
        u,v = to_uv(p)
        print(f'  ({u:.2f}, {v:.2f})  xy={p}')
uvpoly = Polygon([to_uv(p) for p in data['outline']])
print('uv bounds', uvpoly.bounds)
