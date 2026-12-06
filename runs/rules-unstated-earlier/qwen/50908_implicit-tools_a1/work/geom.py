import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

OUTLINE = [[3.14,3.72],[2.21,3.5],[0.99,8.79],[0.13,12.51],[0.07,12.49],[0.0,12.8],[1.86,13.24],[2.74,13.44],[0.58,22.77],[0.5,22.75],[0.43,23.06],[13.45,26.07],[13.75,26.14],[16.05,16.19],[15.76,16.12],[15.55,16.07],[14.82,15.9],[15.13,14.54],[15.17,14.4],[13.75,14.07],[13.84,13.69],[13.9,13.42],[14.21,12.09],[16.28,3.15],[16.34,2.86],[3.99,0.0],[3.93,0.29],[3.98,0.3],[3.86,0.84],[3.2,3.68],[3.15,3.67]]
STAIR = [[9.61,11.95],[9.01,14.56],[13.11,15.51],[13.71,12.9]]
LIFT  = [[14.67,15.87],[14.99,14.51],[13.72,14.22],[13.4,15.57]]

theta = math.atan2(2.86, 12.35)
c, s = math.cos(theta), math.sin(theta)
def rot(p):   # world -> local (u,v)
    x, y = p
    return (x*c + y*s, -x*s + y*c)
def inv(p):   # local -> world
    u, v = p
    return (u*c - v*s, u*s + v*c)

if __name__ == "__main__":
    poly = Polygon(OUTLINE)
    print("area", poly.area, "valid", poly.is_valid)
    print("outline local:")
    for p in OUTLINE:
        u,v = rot(p)
        print(f"  ({u:.3f}, {v:.3f})   world {p}")
    print("stair local:", [tuple(round(t,3) for t in rot(p)) for p in STAIR])
    print("lift local:", [tuple(round(t,3) for t in rot(p)) for p in LIFT])
    print("stair area", Polygon(STAIR).area, "lift area", Polygon(LIFT).area)
