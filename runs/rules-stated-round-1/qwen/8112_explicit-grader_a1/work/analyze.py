import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

outline = [[1.73, 10.64], [1.87, 10.82], [3.65, 13.21], [5.32, 12.21], [9.42, 17.69], [9.98, 18.45], [8.53, 19.79], [10.43, 22.32], [10.58, 22.52], [12.14, 24.6], [12.48, 25.07], [12.9, 24.82], [14.1, 24.1], [14.74, 24.95], [18.83, 30.42], [18.82, 30.42], [17.34, 31.69], [19.13, 34.08], [19.2, 34.18], [20.97, 36.54], [22.62, 35.55], [22.86, 35.87], [31.7, 29.26], [31.71, 29.27], [31.97, 29.08], [29.5, 25.78], [29.25, 25.97], [29.24, 25.97], [29.14, 26.05], [28.79, 26.32], [26.25, 22.92], [24.79, 20.97], [20.83, 15.68], [20.43, 15.13], [16.01, 9.21], [15.02, 7.89], [14.58, 7.3], [12.01, 3.87], [12.73, 3.34], [12.59, 3.16], [12.6, 3.14], [10.45, 0.26], [10.44, 0.26], [10.25, 0.0], [3.64, 4.95], [1.48, 6.56], [1.47, 6.55], [1.22, 6.73], [1.42, 7.0], [0.96, 7.43], [0.0, 8.32]]
poly = Polygon(outline)
print("area", poly.area, "valid", poly.is_valid)

# edge directions weighted by length
import collections
edges = []
pts = outline
tot = 0
for i in range(len(pts)):
    x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
    L = math.hypot(x2-x1, y2-y1)
    ang = math.degrees(math.atan2(y2-y1, x2-x1)) % 90
    edges.append((L, ang, (x1,y1),(x2,y2)))
    tot += L
print("perimeter", tot)
# cluster angles mod 90 within 5 deg
for target in [53.2, 53.13]:
    s = sum(L for L,a,_,_ in edges if min(abs(a-target), 90-abs(a-target))<5)
    print(target, s, s/tot)
for L,a,p,q in sorted(edges, reverse=True)[:20]:
    print(round(L,2), round(a,2), p, q)

theta = math.atan2(5.47, 4.09)
print("theta deg", math.degrees(theta))
rot = affinity.rotate(poly, -math.degrees(theta), origin=(0,0))
print("rot bounds", rot.bounds)
def tr(p):
    c,s = math.cos(theta), math.sin(theta)
    return (round(p[0]*c+p[1]*s,3), round(-p[0]*s+p[1]*c,3))
print("rotated outline:")
for p in outline:
    print(tr(p))
cores = [[[11.09, 11.76], [15.21, 8.68], [13.87, 6.89], [9.75, 9.97]],
         [[25.08, 21.89], [20.93, 24.99], [22.3, 26.82], [26.45, 23.71]]]
for c in cores:
    print("core:", [tr(p) for p in c], Polygon(c).area)
