import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

outline = [[5.26, 12.59], [7.75, 14.52], [7.5, 14.84], [7.36, 15.03], [7.35, 15.03], [7.12, 15.33], [9.77, 17.39], [10.01, 17.09], [10.39, 16.59], [12.88, 18.51], [12.99, 18.37], [17.18, 21.62], [17.17, 21.63], [17.46, 21.85], [19.01, 19.86], [18.82, 19.71], [21.0, 16.9], [21.16, 16.7], [25.07, 11.66], [24.88, 11.51], [24.47, 12.04], [17.69, 6.77], [17.56, 6.94], [17.45, 6.85], [17.43, 6.87], [15.76, 5.58], [15.29, 5.21], [15.43, 5.04], [11.7, 2.15], [10.74, 3.39], [6.71, 0.26], [6.73, 0.23], [6.42, 0.0], [0.0, 8.27], [0.0, 8.28], [2.75, 10.42], [5.37, 12.45]]
core = [[7.66, 15.26], [9.7, 16.85], [10.74, 15.51], [10.73, 15.5], [11.56, 14.44], [9.53, 12.86], [8.76, 13.85], [8.58, 14.08]]

# rotation: u along (0.79, 0.6132), v along (0.6132, -0.79)
ang = math.atan2(-8.27, 6.42)  # v direction angle
c, s = math.cos(-ang), math.sin(-ang)
# We want v axis along (6.42,-8.27). Rotate by -ang so that direction maps to +x? Let's define:
# u = x*cos(a) + y*sin(a) with a = angle of u dir = atan2(0.6132,0.79)
a = math.atan2(8.27, 6.42)  # u dir = (6.42,8.27)/len? no...
# simpler: e_u perpendicular to (6.42,-8.27): e_u=(8.27,6.42)/L ; e_v=(6.42,-8.27)/L
L = math.hypot(6.42, 8.27)
eu = (8.27/L, 6.42/L)
ev = (6.42/L, -8.27/L)

def to_uv(p):
    return (p[0]*eu[0]+p[1]*eu[1], p[0]*ev[0]+p[1]*ev[1])
def to_xy(p):
    return (p[0]*eu[0]+p[1]*ev[0], p[0]*eu[1]+p[1]*ev[1])

if __name__ == "__main__":
    print("e_u", eu, "e_v", ev)
    print("outline uv:")
    for p in outline:
        u,v = to_uv(p)
        print(f"  ({u:7.3f}, {v:7.3f})   xy {p}")
    print("core uv:")
    for p in core:
        u,v = to_uv(p)
        print(f"  ({u:7.3f}, {v:7.3f})")
    po = Polygon(outline); pc = Polygon(core)
    print("plate area", po.area, "core area", pc.area)
