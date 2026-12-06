import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0]) if False else None
inp = {"floor_id": 2994, "units": 2, "outline": [[1.75, 8.63], [1.73, 8.67], [1.52, 9.05], [2.78, 9.75], [4.85, 10.88], [5.35, 11.16], [5.58, 11.28], [9.92, 13.68], [11.92, 14.61], [12.24, 14.76], [13.31, 15.26], [16.61, 16.8], [16.9, 16.93], [20.71, 18.71], [24.69, 20.56], [24.83, 20.62], [25.13, 20.76], [26.77, 21.52], [29.7, 22.89], [29.88, 22.5], [31.67, 23.34], [33.77, 18.84], [35.29, 15.57], [33.49, 14.73], [33.67, 14.35], [29.23, 12.28], [17.58, 6.86], [16.07, 6.15], [13.98, 5.18], [13.97, 5.18], [7.03, 1.36], [5.54, 0.53], [5.32, 0.93], [3.58, 0.0], [1.86, 3.69], [0.0, 7.69]], "plate_area": 329.15, "cores": [{"type": "shaft", "polygon": [[13.67, 5.51], [12.89, 7.18], [12.94, 7.21], [13.72, 5.55], [13.7, 5.54], [13.7, 5.53]]}, {"type": "staircase", "polygon": [[12.69, 14.48], [16.29, 6.74], [13.95, 5.66], [10.35, 13.4]]}, {"type": "shaft", "polygon": [[17.61, 16.78], [17.67, 16.81], [18.39, 15.27], [18.32, 15.25]]}, {"type": "shaft", "polygon": [[26.14, 20.74], [26.33, 20.33], [25.89, 20.12], [25.69, 20.54]]}, {"type": "shaft", "polygon": [[6.09, 10.53], [5.85, 10.93], [6.22, 11.13], [6.41, 10.72]]}, {"type": "shaft", "polygon": [[15.7, 8.76], [16.58, 6.88], [16.52, 6.85], [15.65, 8.74]]}, {"type": "shaft", "polygon": [[15.95, 13.8], [15.91, 13.88], [18.26, 14.97], [18.3, 14.89]]}, {"type": "shaft", "polygon": [[10.24, 12.83], [10.16, 12.79], [9.97, 13.2], [10.12, 13.28], [10.31, 12.86]]}, {"type": "shaft", "polygon": [[18.91, 15.37], [18.98, 15.21], [18.45, 14.96], [18.38, 15.13]]}]}

# dominant direction from staircase long edge
import numpy as np
v = np.array([16.29-12.69, 6.74-14.48])  # (3.6, -7.74)
u = np.array([-v[1], v[0]]); u = u/np.linalg.norm(u)
n = np.array([-u[1], u[0]])
ang = math.degrees(math.atan2(u[1], u[0]))
print("u dir", u, "angle", ang)

def to_local(p):
    p = np.array(p)
    return [float(p@u), float(p@n)]
def to_global(p):
    q = p[0]*u + p[1]*n
    return [float(q[0]), float(q[1])]

out = Polygon(inp["outline"])
print("plate area", out.area)
ol = [to_local(p) for p in inp["outline"]]
print("outline local:")
for p in ol: print("  (%.2f, %.2f)" % (p[0], p[1]))
us = [p[0] for p in ol]; vs = [p[1] for p in ol]
print("u range %.2f..%.2f  v range %.2f..%.2f" % (min(us), max(us), min(vs), max(vs)))
for c in inp["cores"]:
    cl = [to_local(p) for p in c["polygon"]]
    print(c["type"], ["(%.2f,%.2f)"%(p[0],p[1]) for p in cl], "area %.2f"%Polygon(c["polygon"]).area)
