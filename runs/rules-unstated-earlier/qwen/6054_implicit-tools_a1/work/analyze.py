import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point
from shapely.ops import split, unary_union
from shapely import affinity

DATA = {"floor_id": 6054, "units": 4, "outline": [[3.08, 26.49], [8.12, 32.6], [8.14, 32.63], [13.76, 28.0], [13.86, 27.91], [13.91, 27.87], [14.08, 27.73], [15.27, 26.75], [15.49, 26.56], [16.81, 25.48], [19.11, 23.58], [21.35, 21.74], [27.09, 17.0], [27.17, 16.93], [27.26, 16.86], [27.28, 16.85], [27.48, 16.69], [27.49, 16.7], [29.18, 15.3], [35.49, 10.1], [35.57, 10.04], [35.73, 9.9], [35.78, 9.87], [35.59, 9.64], [35.55, 9.67], [31.28, 4.5], [27.83, 0.31], [27.58, 0.01], [27.57, 0.0], [27.33, 0.2], [27.34, 0.21], [20.07, 6.21], [19.0, 7.09], [16.21, 9.39], [13.21, 11.86], [8.38, 15.84], [5.26, 18.42], [3.48, 19.88], [0.24, 22.56], [0.0, 22.76], [0.24, 23.05]], "plate_area": 457.7,
 "cores": [{"type": "staircase", "polygon": [[13.89, 27.5], [15.93, 25.82], [13.62, 23.03], [13.61, 23.04], [13.49, 22.89], [13.5, 22.88], [12.74, 21.95], [10.7, 23.63]]}, {"type": "staircase", "polygon": [[29.56, 14.61], [27.24, 11.79], [27.23, 11.81], [27.11, 11.66], [27.12, 11.65], [26.41, 10.79], [24.46, 12.4], [27.61, 16.22]]}, {"type": "elevator", "polygon": [[9.64, 22.22], [10.67, 23.48], [11.8, 22.55], [10.77, 21.29]]}, {"type": "elevator", "polygon": [[25.47, 11.28], [24.41, 10.0], [23.31, 10.91], [24.37, 12.19]]}],
 "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 82}, {"unit_index": 1, "rooms": 3.5, "net_area": 83}, {"unit_index": 2, "rooms": 4.5, "net_area": 98}, {"unit_index": 3, "rooms": 4.5, "net_area": 98}]}

outline = Polygon(DATA["outline"])
D = np.array([0.0, 22.76]); C = np.array([27.57, 0.0]); A = np.array([8.13, 32.615])
u = (C - D) / np.linalg.norm(C - D)
v = np.array([-u[1], u[0]])
print("u =", u, "v =", v, "L =", np.linalg.norm(C-D), "W(A) =", (A-D)@v)

def to_local(p):
    d = np.asarray(p) - D
    return [float(d @ u), float(d @ v)]

def to_global(p):
    g = D + p[0]*u + p[1]*v
    return [round(float(g[0]), 2), round(float(g[1]), 2)]

for c in DATA["cores"]:
    loc = [to_local(p) for p in c["polygon"]]
    xs = [p[0] for p in loc]; ys = [p[1] for p in loc]
    print(c["type"], "x:[%.3f, %.3f] y:[%.3f, %.3f]" % (min(xs), max(xs), min(ys), max(ys)))
    print("   local pts:", [[round(a,3), round(b,3)] for a,b in loc])

# outline corners in local
loc_out = [to_local(p) for p in DATA["outline"]]
xs=[p[0] for p in loc_out]; ys=[p[1] for p in loc_out]
print("outline local x:[%.3f,%.3f] y:[%.3f,%.3f]" % (min(xs),max(xs),min(ys),max(ys)))
print("area", outline.area)
