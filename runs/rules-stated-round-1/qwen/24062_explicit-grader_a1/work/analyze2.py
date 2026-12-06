import json, math
import numpy as np
from shapely.geometry import Polygon

DATA = json.load(open('/home/agent/work/input.json'))
pts = DATA['outline']
edges = []
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % len(pts)])
    d = b - a
    L = float(np.linalg.norm(d))
    ang = math.degrees(math.atan2(d[1], d[0])) % 90.0
    edges.append((L, ang))
# weighted circular mean modulo 90 of long edges
num = den = 0.0
for L, ang in edges:
    if L > 2:
        num += L * math.cos(math.radians(4*ang)); den += L * math.sin(math.radians(4*ang))
theta = math.degrees(math.atan2(den, num)) / 4 % 90
print('theta', theta)
th = math.radians(theta)
R = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])
uv = np.array([R @ np.array(p) for p in pts])
mn = uv.min(axis=0)
uv = uv - mn
print('bbox', uv.min(axis=0), uv.max(axis=0))
for i, q in enumerate(uv):
    print(i, pts[i], [round(v, 3) for v in q])
print('cores')
for c in DATA['cores']:
    ext = c['polygon'] if not isinstance(c['polygon'], dict) else c['polygon']['exterior']
    cp = Polygon(ext)
    print(c['type'], round(cp.area, 3), [[round(v, 3) for v in (R @ np.array(p) - mn)] for p in ext])
np.save('/home/agent/work/frame.npy', np.array([th, mn[0], mn[1]]))
