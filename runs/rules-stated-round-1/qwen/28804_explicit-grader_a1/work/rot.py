import math, json
from shapely.geometry import Polygon
from shapely import affinity

outline = [[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
core = [[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]

th = math.radians(20.35)
c, s = math.cos(th), math.sin(th)
def rot(p):
    return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)

po = Polygon([rot(p) for p in outline])
pc = Polygon([rot(p) for p in core])
print("rot outline bounds:", po.bounds, "area", po.area)
print("rot core bounds:", pc.bounds, "area", pc.area)
print("rot outline pts:")
for p in po.exterior.coords:
    print(f"  ({p[0]:7.3f}, {p[1]:7.3f})")
print("rot core pts:")
for p in pc.exterior.coords:
    print(f"  ({p[0]:7.3f}, {p[1]:7.3f})")
