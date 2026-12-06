import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split

INPUT = {"floor_id": 3511, "units": 2, "outline": [[5.69, 1.26], [5.46, 1.13], [5.25, 1.02], [3.78, 3.72], [2.91, 5.33], [2.52, 5.12], [2.31, 5.0], [2.3, 5.0], [2.2, 4.94], [1.74, 5.77], [1.21, 6.76], [1.09, 6.98], [0.94, 7.25], [1.29, 7.44], [1.65, 7.64], [0.74, 9.32], [0.0, 10.67], [0.29, 10.83], [4.75, 13.25], [7.38, 14.69], [7.46, 14.53], [8.56, 15.13], [9.14, 15.44], [9.04, 15.63], [15.73, 19.27], [15.89, 18.98], [15.87, 18.97], [17.34, 16.29], [18.56, 14.07], [20.86, 9.87], [20.88, 9.82], [20.99, 9.62], [20.83, 9.53], [21.38, 8.53], [21.53, 8.25], [17.89, 6.26], [17.75, 6.19], [17.74, 6.18], [17.67, 6.14], [15.58, 5.01], [14.13, 4.22], [13.93, 4.58], [13.58, 4.39], [9.79, 2.33], [9.48, 2.16], [9.68, 1.8], [8.49, 1.15], [6.37, 0.0]], "plate_area": 221.62, "cores": [{"type": "shaft", "polygon": [[17.87, 14.72], [17.73, 14.64], [17.38, 15.28], [17.52, 15.36]]}, {"type": "staircase", "polygon": [[11.71, 12.11], [12.39, 10.87], [10.06, 9.6], [7.5, 14.26], [9.32, 15.25], [11.2, 11.83], [11.33, 11.9]]}, {"type": "elevator", "polygon": [[12.55, 9.37], [11.36, 8.72], [10.78, 9.8], [11.97, 10.44]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 73}, {"unit_index": 1, "rooms": 4.5, "net_area": 87}]}

outline = Polygon(INPUT["outline"])

# fit rotation angle from long edges (weighted by length^2)
num = 0.0; den = 0.0
pts = INPUT["outline"]
n = len(pts)
for i in range(n):
    x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
    dx, dy = x2-x1, y2-y1
    L = math.hypot(dx, dy)
    if L < 1.0: continue
    a = math.atan2(dy, dx) % (math.pi/2)
    num += L*L*math.sin(2*a); den += L*L*math.cos(2*a)
theta = 0.5*math.atan2(num, den)
print("theta deg:", math.degrees(theta))
c, s = math.cos(theta), math.sin(theta)
R = np.array([[c, s], [-s, c]])  # world -> local (u,v)

def to_local(p):
    q = R @ np.asarray(p, float)
    return [round(float(q[0]), 3), round(float(q[1]), 3)]

def to_world(p):
    q = R.T @ np.asarray(p, float)
    return [float(q[0]), float(q[1])]

loc = [to_local(p) for p in pts]
umin = min(p[0] for p in loc); vmin = min(p[1] for p in loc)
print("outline local (shifted):")
for p, q in zip(pts, loc):
    print(p, "->", [round(q[0]-umin, 3), round(q[1]-vmin, 3)])
print("u range", round(max(p[0] for p in loc)-umin, 3), "v range", round(max(p[1] for p in loc)-vmin, 3))
print("origin world of local (0,0):", to_world([umin, vmin]))
for core in INPUT["cores"]:
    print(core["type"], "area", round(Polygon(core["polygon"]).area, 3))
    print("  local:", [[round(q[0]-umin, 3), round(q[1]-vmin, 3)] for q in (to_local(p) for p in core["polygon"])])
