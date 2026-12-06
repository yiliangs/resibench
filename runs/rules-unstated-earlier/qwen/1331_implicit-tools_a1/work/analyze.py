import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/prompt.md')) if False else None
inp = {"floor_id": 1331, "units": 2, "outline": [[0.0, 8.54], [0.22, 8.76], [6.41, 14.69], [6.59, 14.87], [6.85, 15.12], [7.24, 14.71], [7.25, 14.72], [7.63, 15.08], [9.64, 17.01], [15.17, 22.32], [15.14, 22.35], [15.38, 22.58], [16.13, 21.81], [16.8, 22.45], [18.71, 20.48], [18.04, 19.82], [18.25, 19.6], [23.71, 13.93], [23.68, 13.89], [20.7, 11.0], [20.56, 10.86], [20.37, 10.68], [21.02, 10.02], [18.34, 7.42], [17.68, 8.1], [17.57, 8.0], [17.55, 8.02], [15.88, 6.39], [15.21, 5.74], [15.19, 5.72], [15.82, 5.07], [13.16, 2.49], [12.0, 3.69], [8.16, 0.0], [7.94, 0.22], [7.96, 0.24], [4.76, 3.57], [2.58, 5.85], [1.96, 5.24], [0.16, 7.12], [0.78, 7.72]], "plate_area": 262.92,
 "cores": [{"type": "staircase", "polygon": [[13.02, 12.23], [11.12, 10.38], [11.01, 10.49], [11.02, 10.49], [7.32, 14.36], [9.21, 16.17]]},
 {"type": "shaft", "polygon": [[14.74, 10.8], [14.86, 10.67], [14.71, 10.53], [14.59, 10.66]]},
 {"type": "shaft", "polygon": [[6.55, 10.81], [6.72, 10.98], [6.86, 10.83], [6.69, 10.67]]},
 {"type": "shaft", "polygon": [[13.24, 15.7], [13.1, 15.85], [13.37, 16.12], [13.52, 15.97]]},
 {"type": "shaft", "polygon": [[14.47, 11.08], [14.63, 10.91], [14.48, 10.77], [14.32, 10.94]]}]}

out = np.array(inp['outline'])
# estimate angle from long edges
edges = []
n = len(out)
for i in range(n):
    a, b = out[i], out[(i+1)%n]
    d = b-a
    L = np.hypot(*d)
    if L > 1.5:
        ang = math.degrees(math.atan2(d[1], d[0])) % 90.0
        edges.append((L, ang, a.tolist(), b.tolist()))
for e in sorted(edges, reverse=True):
    print(round(e[0],2), round(e[1],2), e[2], e[3])
w = sum(e[0] for e in edges)
theta = math.radians(sum(e[0]*e[1] for e in edges)/w)
print('theta deg', math.degrees(theta))

def rot(pts, th):
    c, s = math.cos(th), math.sin(th)
    return [(round(c*x+s*y,3), round(-s*x+c*y,3)) for x,y in pts]

ro = rot(out, theta)
print('rotated outline:')
for p in ro: print(p)
poly = Polygon(ro)
print('bounds', poly.bounds, 'area', poly.area)
for c in inp['cores']:
    print(c['type'], rot(c['polygon'], theta), Polygon(rot(c['polygon'], theta)).area)
