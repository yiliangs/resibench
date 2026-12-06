import math, json
from shapely.geometry import Polygon, LineString
from shapely import affinity

outline = [[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
poly = Polygon(outline)
print("area", poly.area, "perimeter", poly.length)
print("bounds", poly.bounds)

# edge directions weighted by length mod 90
edges = []
pts = outline + [outline[0]]
for a, b in zip(pts[:-1], pts[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    ang = math.degrees(math.atan2(dy, dx)) % 90
    edges.append((L, ang, a, b))
total = sum(e[0] for e in edges)
for L, ang, a, b in sorted(edges, reverse=True):
    print(f"len {L:6.2f} ang90 {ang:7.2f}  {a} -> {b}")
