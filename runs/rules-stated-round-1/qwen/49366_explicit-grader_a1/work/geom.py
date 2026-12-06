import math, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

OUTLINE = [[3.73,15.89],[4.1,16.14],[0.0,22.14],[9.68,28.76],[14.51,21.7],[13.61,21.08],[16.74,16.5],[18.52,17.71],[18.5,17.73],[18.79,17.93],[19.87,16.35],[21.46,14.03],[21.48,14.05],[21.61,13.86],[21.69,13.75],[21.23,13.44],[25.59,7.07],[15.26,0.0],[9.44,8.5],[9.02,8.21],[6.89,11.32],[3.95,15.62],[3.93,15.6]]
STAIR_EXT = [[16.82,16.11],[18.72,17.41],[21.17,13.83],[20.05,13.07],[17.02,11.0],[14.58,14.58],[16.81,16.11]]
STAIR_HOLE = [[18.28,15.61],[16.8,14.6],[16.79,14.62],[16.68,14.54],[17.74,12.98],[17.85,13.06],[17.85,13.07],[19.33,14.08],[19.33,14.07],[19.45,14.15],[18.4,15.7],[18.28,15.62]]
ELEV = [[19.25,14.19],[17.77,13.18],[16.87,14.49],[18.35,15.51]]

TH = math.radians(34.37)
C, S = math.cos(TH), math.sin(TH)

def to_st(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_xy(p):
    s, t = p
    return (s*C - t*S, s*S + t*C)

if __name__ == "__main__":
    print("outline in (s,t):")
    for p in OUTLINE:
        s,t = to_st(p)
        print(f"  ({s:7.3f}, {t:7.3f})   xy={p}")
    print("stair ext:")
    for p in STAIR_EXT:
        s,t = to_st(p); print(f"  ({s:7.3f}, {t:7.3f})")
    print("stair hole:")
    for p in STAIR_HOLE:
        s,t = to_st(p); print(f"  ({s:7.3f}, {t:7.3f})")
    print("elev:")
    for p in ELEV:
        s,t = to_st(p); print(f"  ({s:7.3f}, {t:7.3f})")
    poly = Polygon(OUTLINE)
    print("area", poly.area, "length", poly.length)
    # edge angles
    from collections import defaultdict
    for i in range(len(OUTLINE)):
        a = OUTLINE[i]; b = OUTLINE[(i+1)%len(OUTLINE)]
        dx, dy = b[0]-a[0], b[1]-a[1]
        L = math.hypot(dx,dy)
        ang = math.degrees(math.atan2(dy,dx)) % 90
        print(f"edge {i}: len {L:6.2f} ang90 {ang:6.2f}")
