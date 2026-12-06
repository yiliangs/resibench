import json, math
from shapely.geometry import Polygon
from shapely import affinity

DATA = {"floor_id": 346, "units": 2, "outline": [[7.26, 0.58], [6.77, 0.27], [6.84, 0.16], [6.58, 0.0], [5.51, 1.7], [5.49, 1.69], [5.47, 1.74], [5.46, 1.73], [5.46, 1.75], [5.35, 1.91], [5.35, 1.92], [3.45, 5.02], [3.38, 5.13], [3.3, 5.26], [0.09, 10.5], [0.08, 10.49], [0.0, 10.62], [0.66, 11.04], [0.72, 10.95], [3.31, 12.57], [3.26, 12.66], [3.12, 12.89], [5.35, 14.29], [6.94, 15.28], [7.45, 15.6], [7.76, 15.8], [9.73, 17.02], [11.58, 18.19], [11.72, 17.97], [11.73, 17.95], [11.75, 17.92], [11.8, 17.84], [14.41, 19.47], [14.36, 19.55], [14.78, 19.82], [14.74, 19.88], [14.92, 19.99], [14.98, 20.03], [16.77, 17.18], [18.38, 14.61], [18.54, 14.72], [18.58, 14.65], [18.6, 14.66], [18.98, 14.04], [19.38, 13.4], [19.37, 13.4], [19.38, 13.39], [19.19, 13.27], [21.58, 9.45], [21.54, 9.42], [21.33, 9.29], [21.29, 9.35], [20.76, 9.02], [20.71, 9.11], [18.22, 7.55], [18.31, 7.4], [18.06, 7.24], [17.69, 7.83], [17.64, 7.9], [16.36, 7.09], [13.45, 5.27], [13.25, 5.15], [12.98, 4.98], [9.65, 2.89], [10.05, 2.25], [10.09, 2.2], [9.83, 2.04], [9.71, 2.23], [8.81, 1.67], [7.21, 0.66]], "plate_area": 214.41, "cores": [{"type": "staircase", "polygon": {"exterior": [[9.06, 10.55], [6.49, 14.63], [8.53, 15.91], [11.08, 11.82]], "holes": [[[8.22, 14.09], [9.33, 12.31], [9.42, 12.36], [8.3, 14.14]]]}}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 82}, {"unit_index": 1, "rooms": 2.5, "net_area": 70}]}

poly = Polygon(DATA["outline"])
print("area", poly.area, "valid", poly.is_valid)

# dominant directions mod 90
import collections
edges = []
pts = DATA["outline"]
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 90.0
    edges.append((L, ang, a, b))
total = sum(e[0] for e in edges)
# cluster angles
edges_sorted = sorted(edges, key=lambda e: -e[0])
for L, ang, a, b in edges_sorted[:12]:
    print(f"len {L:6.2f} ang {ang:7.2f}  {a} -> {b}")

# weighted mean of longest cluster near 31 deg
sel = [e for e in edges if abs(e[1]-31) < 5 or abs(e[1]-31-90) < 5]
theta = sum(e[0]*e[1] for e in sel)/sum(e[0] for e in sel)
print("theta", theta, "share", sum(e[0] for e in sel)/total)

def to_local(p, theta):
    t = math.radians(theta)
    x, y = p
    return (x*math.cos(t)+y*math.sin(t), -x*math.sin(t)+y*math.cos(t))

loc = [to_local(p, theta) for p in pts]
xs = [p[0] for p in loc]; ys = [p[1] for p in loc]
print("local bbox", min(xs), min(ys), max(xs), max(ys))
lp = Polygon(loc)
print("local area", lp.area)
# print local outline rounded
print("local outline:", [[round(x,2), round(y,2)] for x,y in loc])
core = DATA["cores"][0]["polygon"]["exterior"]
lc = [to_local(p, theta) for p in core]
print("local core:", [[round(x,2), round(y,2)] for x,y in lc])
hole = DATA["cores"][0]["polygon"]["holes"][0]
print("local hole:", [[round(x,2), round(y,2)] for x,y in to_local(p, theta)] if False else [[round(v,2) for v in to_local(p, theta)] for p in hole])
