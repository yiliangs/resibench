import json, math
import numpy as np
from shapely.geometry import Polygon

DATA = json.load(open('input.json'))
pts = DATA['outline']
edges = []
for i in range(len(pts)):
    a = np.array(pts[i]); b = np.array(pts[(i+1) % len(pts)])
    d = b - a; L = np.hypot(*d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    edges.append((L, ang, a, b))
sel = [e for e in edges if e[0] > 2 and abs((e[1] - 169.7 + 90) % 180 - 90) < 4]
w = sum(e[0] for e in sel)
mean = sum(e[0]*e[1] for e in sel)/w
print('weighted mean long-edge angle', mean, 'weight frac', w/sum(e[0] for e in edges))
ang = math.radians(mean - 180)
c, s = math.cos(ang), math.sin(ang)
R = np.array([[c, s], [-s, c]])
def tf(p):
    q = R @ np.array(p); return (float(q[0]), float(q[1]))
ot = [tf(p) for p in pts]
P = Polygon(ot)
print('bbox', [round(v,3) for v in P.bounds])
print('--- outline rotated (u,v) ---')
for p in ot: print(round(p[0],3), round(p[1],3))
print('--- cores ---')
cores=[]
for core in DATA['cores']:
    poly = core['polygon']
    ext = poly['exterior'] if isinstance(poly, dict) else poly
    Q = Polygon([tf(p) for p in ext])
    cores.append({'type': core['type'], 'poly': [tf(p) for p in ext], 'bounds': Q.bounds, 'area': Q.area})
    print(core['type'], round(Q.area,3), [round(v,3) for v in Q.bounds])
json.dump({'angle_deg': mean-180, 'outline_rot': ot, 'cores_rot': cores}, open('rot.json','w'), indent=1)
