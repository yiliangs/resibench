import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
import numpy as np

INPUT = json.loads(r'''
{"floor_id": 5993, "units": 6, "outline": [[10.29, 13.57], [10.26, 13.64], [7.92, 18.7], [7.87, 18.82], [7.3, 18.56], [6.11, 21.78], [5.18, 24.32], [5.14, 24.43], [3.53, 28.84], [2.36, 32.02], [2.22, 32.39], [0.0, 38.45], [5.1, 40.29], [5.37, 39.57], [7.16, 40.21], [15.9, 43.33], [15.9, 43.34], [15.93, 43.34], [16.06, 43.39], [16.07, 43.36], [17.48, 43.5], [20.7, 43.82], [20.96, 43.89], [20.97, 43.85], [20.99, 43.85], [21.0, 43.77], [21.01, 43.7], [21.02, 43.66], [23.04, 35.36], [23.13, 35.4], [23.19, 35.22], [23.23, 35.13], [23.18, 35.11], [23.53, 34.13], [23.92, 33.04], [26.05, 27.13], [26.18, 26.76], [26.85, 27.03], [27.61, 27.35], [27.68, 27.18], [27.72, 27.09], [27.67, 27.07], [30.07, 21.92], [30.08, 21.93], [30.18, 21.69], [30.45, 21.11], [31.11, 19.68], [31.28, 19.32], [31.39, 19.09], [31.66, 19.21], [32.04, 19.39], [33.46, 20.05], [33.56, 19.83], [33.54, 19.82], [36.05, 14.44], [36.84, 12.73], [36.85, 12.71], [32.9, 10.87], [31.54, 10.24], [32.42, 8.36], [32.41, 8.36], [32.43, 8.33], [25.83, 5.25], [21.81, 3.38], [22.16, 2.62], [22.16, 2.61], [17.77, 0.57], [16.55, 0.0], [16.18, 0.81], [13.82, 5.93], [13.78, 6.0], [12.61, 8.54], [10.35, 13.44]], "plate_area": 849.5, "cores": [{"type": "elevator", "polygon": [[14.77, 31.39], [16.39, 31.98], [16.93, 30.48], [15.31, 29.9]]}, {"type": "elevator", "polygon": [[22.16, 17.26], [23.75, 18.0], [24.42, 16.57], [22.83, 15.83]]}, {"type": "staircase", "polygon": {"exterior": [[31.22, 19.01], [26.33, 16.73], [26.39, 16.61], [26.38, 16.61], [26.96, 15.35], [25.57, 14.7], [24.77, 16.42], [24.65, 16.68], [23.99, 18.11], [23.98, 18.12], [23.99, 18.13], [23.73, 18.68], [30.02, 21.61]], "holes": [[[29.34, 19.61], [29.27, 19.77], [25.96, 18.23], [26.03, 18.07]]]}}, {"type": "staircase", "polygon": {"exterior": [[17.87, 33.2], [23.01, 35.05], [23.97, 32.37], [17.4, 30.0], [15.91, 34.15], [17.34, 34.66], [17.77, 33.47]], "holes": [[[22.08, 33.22], [22.02, 33.39], [18.35, 31.97], [18.41, 31.81]]]}}], "programme": [{"unit_index": 0, "rooms": 2.5, "net_area": 71}, {"unit_index": 1, "rooms": 5.5, "net_area": 134}, {"unit_index": 2, "rooms": 3.5, "net_area": 98}, {"unit_index": 3, "rooms": 3.5, "net_area": 96}, {"unit_index": 4, "rooms": 4.5, "net_area": 126}, {"unit_index": 5, "rooms": 2.5, "net_area": 72}]}
''')

OUTLINE = Polygon(INPUT["outline"])
def core_poly(c):
    p = c["polygon"]
    if isinstance(p, dict):
        return Polygon(p["exterior"])
    return Polygon(p)
CORES = [core_poly(c) for c in INPUT["cores"]]
CORE_U = unary_union(CORES)

# Frames
O1 = np.array([16.55, 0.0])
v1 = np.array([-6.2, 13.44]); v1 /= np.linalg.norm(v1)   # north along lower wing
w1 = np.array([v1[1], -v1[0]])                            # east across lower wing
O2 = np.array([0.0, 38.45])
v2 = np.array([-7.3, 19.89]); v2 /= np.linalg.norm(v2)   # north along upper wing
w2 = np.array([v2[1], -v2[0]])                            # east across upper wing
# t2 measured SOUTH from O2
def L(s, t):  # lower frame -> XY
    return O1 + s*w1 + t*v1
def U(s, t2): # upper frame -> XY, t2 southward
    return O2 + s*w2 - t2*v2
def toL(p):
    d = np.array(p)-O1
    return np.array([d@w1, d@v1])
def toU(p):
    d = np.array(p)-O2
    return np.array([d@w2, -d@v2])

if __name__ == "__main__":
    print("plate area", OUTLINE.area, "perimeter", OUTLINE.length)
    print("v1", v1, "w1", w1, "v2", v2, "w2", w2)
    print("cores areas", [round(c.area,2) for c in CORES], "union", round(CORE_U.area,2))
    print("\nOutline in LOWER frame (s,t):")
    for p in INPUT["outline"]:
        s,t = toL(p)
        print(f"  XY({p[0]:6.2f},{p[1]:6.2f})  L(s={s:6.2f}, t={t:6.2f})")
    print("\nOutline in UPPER frame (s,t2):")
    for p in INPUT["outline"]:
        s,t = toU(p)
        print(f"  XY({p[0]:6.2f},{p[1]:6.2f})  U(s={s:6.2f}, t2={t:6.2f})")
    print("\nCores in frames:")
    for i,c in enumerate(INPUT["cores"]):
        poly = c["polygon"]
        ext = poly["exterior"] if isinstance(poly,dict) else poly
        print(" core", i, c["type"])
        for p in ext:
            ls,lt = toL(p); us,ut = toU(p)
            print(f"   XY({p[0]:6.2f},{p[1]:6.2f}) L({ls:6.2f},{lt:6.2f}) U({us:6.2f},{ut:6.2f})")
