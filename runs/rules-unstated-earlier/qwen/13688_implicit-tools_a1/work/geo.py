import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

DATA = {"floor_id": 13688, "units": 3, "outline": [[7.78, 7.47], [7.6, 7.73], [6.72, 9.05], [6.11, 9.97], [6.02, 10.1], [4.14, 12.91], [3.75, 12.64], [3.73, 12.63], [1.99, 15.23], [2.4, 15.51], [0.0, 19.1], [0.35, 19.34], [0.36, 19.33], [6.99, 23.68], [9.44, 25.29], [9.55, 25.12], [9.54, 25.11], [11.5, 22.18], [11.73, 21.84], [14.55, 17.61], [14.76, 17.75], [14.97, 17.89], [17.46, 14.17], [17.04, 13.89], [17.75, 12.82], [22.18, 6.19], [21.83, 5.96], [15.43, 1.76], [13.12, 0.24], [13.12, 0.23], [12.77, 0.0], [11.84, 1.4], [10.41, 3.52], [9.99, 3.24], [8.25, 5.85], [8.67, 6.13]], "plate_area": 264.1, "condition": "given", "cores": [{"type": "elevator", "polygon": [[10.48, 13.98], [9.89, 14.87], [10.82, 15.49], [11.41, 14.6]]}, {"type": "staircase", "polygon": [[9.77, 14.79], [10.43, 13.81], [10.44, 13.81], [10.46, 13.79], [11.08, 14.21], [11.3, 13.87], [12.55, 12.0], [7.51, 8.63], [6.03, 10.84], [9.55, 13.18], [9.54, 13.2], [9.57, 13.21], [8.9, 14.21]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 72}, {"unit_index": 1, "rooms": 1.5, "net_area": 38}, {"unit_index": 2, "rooms": 4.5, "net_area": 92}]}

O = np.array([12.77, 0.0])
eu = np.array([0.0, 19.1]) - O
eu = eu / np.linalg.norm(eu)
ev = np.array([eu[1], -eu[0]])
R = np.array([eu, ev])   # local (u along length, v along width), orthonormal

def to_local(p):
    p = np.asarray(p, dtype=float)
    return (p - O) @ R.T

def to_global(q):
    q = np.asarray(q, dtype=float)
    return q @ R + O

def r2(p):
    return [round(float(x), 2) for x in p]

if __name__ == "__main__":
    out = Polygon(DATA["outline"])
    print("area", out.area, "given", DATA["plate_area"])
    print("eu", eu, "ev", ev, "dot", eu @ ev)
    print("outline local:")
    for p in DATA["outline"]:
        q = to_local(p)
        print("  ", r2(p), "->", [round(float(x), 3) for x in q])
    for c in DATA["cores"]:
        poly = Polygon(c["polygon"])
        print(c["type"], "area", round(poly.area, 3))
        print("   local:", [[round(float(x), 3) for x in to_local(p)] for p in c["polygon"]])
