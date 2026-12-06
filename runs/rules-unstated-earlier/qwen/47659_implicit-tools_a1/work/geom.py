import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

INPUT = {"floor_id": 47659, "units": 2, "outline": [[8.99, 15.81], [12.01, 15.15], [12.31, 15.09], [12.15, 14.38], [14.78, 13.81], [14.87, 14.24], [14.93, 14.53], [18.25, 13.81], [18.2, 13.59], [20.77, 13.03], [20.98, 12.98], [21.28, 12.92], [21.14, 12.28], [24.09, 11.64], [24.38, 11.57], [23.49, 7.49], [23.45, 7.3], [24.22, 7.13], [23.57, 4.13], [22.83, 4.29], [22.77, 4.04], [21.96, 0.29], [21.89, 0.0], [18.1, 0.83], [17.8, 0.89], [18.1, 2.27], [17.75, 2.35], [17.35, 2.44], [17.31, 2.25], [13.97, 2.97], [14.02, 3.17], [11.93, 3.62], [10.52, 3.93], [8.44, 4.38], [8.39, 4.17], [5.07, 4.89], [5.12, 5.1], [4.35, 5.26], [4.11, 4.14], [4.05, 3.85], [0.29, 4.67], [0.0, 4.73], [0.94, 9.03], [0.11, 9.21], [0.24, 9.81], [0.77, 12.23], [1.55, 12.06], [1.6, 12.31], [1.63, 12.41], [2.09, 14.56], [2.42, 16.06], [2.48, 16.35], [5.73, 15.64], [5.87, 16.29], [6.16, 16.23], [8.95, 15.62]], "plate_area": 262.24, "cores": [{"type": "elevator", "polygon": [[12.71, 6.96], [11.17, 7.3], [11.51, 8.87], [13.05, 8.53]]}, {"type": "staircase", "polygon": [[11.34, 10.43], [12.17, 14.22], [14.7, 13.67], [13.86, 9.85], [14.21, 9.77], [14.43, 9.72], [14.15, 8.43], [13.37, 8.6], [13.41, 8.76], [11.57, 9.16], [11.58, 9.19], [11.28, 9.25], [11.24, 9.08], [10.48, 9.24], [10.76, 10.56], [11.0, 10.5]]}], "programme": [{"unit_index": 0, "rooms": 2.5, "net_area": 94}, {"unit_index": 1, "rooms": 2.5, "net_area": 93}]}

SLOPE = -0.2187
NRM = math.hypot(1.0, SLOPE)
U = (1.0 / NRM, SLOPE / NRM)          # along building length
V = (-SLOPE / NRM, 1.0 / NRM)         # across building width

def to_rot(p):
    x, y = p
    return (x * U[0] + y * U[1], x * V[0] + y * V[1])

def from_rot(p):
    a, b = p
    return (a * U[0] + b * V[0], a * U[1] + b * V[1])

def rot_poly(pts):
    return [to_rot(p) for p in pts]

outline = Polygon(INPUT["outline"])
cores = [Polygon(c["polygon"]) for c in INPUT["cores"]]

if __name__ == "__main__":
    print("plate area", outline.area)
    ro = rot_poly(INPUT["outline"])
    print("rotated outline:")
    for p in ro:
        print("  (%.3f, %.3f)" % p)
    for c, name in zip(cores, ["elevator", "staircase"]):
        print(name, "area %.2f" % c.area)
        for p in rot_poly(list(c.exterior.coords)):
            print("  (%.3f, %.3f)" % p)
    inner = outline.buffer(-0.3)
    print("inner (facade 0.3) area %.2f" % inner.area)
    free = inner.difference(unary_union(cores))
    print("free area %.2f" % free.area)
