import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

DATA = {"floor_id": 48775, "units": 2, "outline": [[0.0, 9.65], [2.41, 13.92], [3.64, 16.09], [4.9, 15.38], [5.71, 16.82], [5.74, 16.8], [5.95, 16.68], [10.44, 14.15], [18.6, 9.53], [18.61, 9.53], [18.86, 9.39], [18.47, 8.69], [19.15, 7.62], [17.73, 5.11], [17.61, 4.9], [17.46, 4.63], [16.41, 5.23], [13.69, 0.4], [13.46, 0.0], [7.32, 3.47], [6.32, 4.04], [0.63, 7.25], [0.38, 7.39], [1.26, 8.94]], "plate_area": 177.94, "cores": [{"type": "shaft", "polygon": [[7.33, 4.0], [7.56, 4.4], [8.18, 4.05], [7.95, 3.64]]}, {"type": "staircase", "polygon": [[9.43, 8.81], [9.5, 8.94], [10.16, 10.11], [11.26, 9.49], [9.43, 6.26], [6.6, 7.87], [7.69, 9.79]]}, {"type": "elevator", "polygon": [[9.37, 9.02], [7.76, 9.93], [8.47, 11.18], [10.08, 10.27]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 70}, {"unit_index": 1, "rooms": 2.5, "net_area": 57}]}

ang = math.atan2(-3.21, 5.69)
u = (math.cos(ang), math.sin(ang))
v = (-math.sin(ang), math.cos(ang))
# design frame: S along long axis, T across; shift so main body ~ S>=0,T>=0
DS, DT = 3.30, 6.62

def xy_to_st(p):
    s = p[0]*u[0]+p[1]*u[1]
    t = p[0]*v[0]+p[1]*v[1]
    return (s+DS, t-DT)

def st_to_xy(p):
    s, t = p[0]-DS, p[1]+DT
    return (s*u[0]+t*v[0], s*u[1]+t*v[1])

OUT_ST = [xy_to_st(p) for p in DATA["outline"]]
CORES_ST = [(c["type"], [xy_to_st(p) for p in c["polygon"]]) for c in DATA["cores"]]

if __name__ == "__main__":
    print("outline ST:")
    for p in OUT_ST:
        print(f"  ({p[0]:7.3f},{p[1]:7.3f})")
    for typ, pts in CORES_ST:
        print(typ)
        for p in pts:
            print(f"  ({p[0]:7.3f},{p[1]:7.3f})")
    poly = Polygon(OUT_ST)
    print("plate area", poly.area, "bounds", poly.bounds)
    print("interior after facade 0.3:", poly.buffer(-0.3).area)
