import json, math
from shapely.geometry import Polygon

data = json.load(open('input.json'))
outline = data['outline']
# find dominant direction from long edges
edges = []
n = len(outline)
for i in range(n):
    x1,y1 = outline[i]; x2,y2 = outline[(i+1)%n]
    L = math.hypot(x2-x1, y2-y1)
    ang = math.degrees(math.atan2(y2-y1, x2-x1)) % 90
    edges.append((L, ang))
edges.sort(reverse=True)
tot = sum(L for L,_ in edges)
print("total perimeter", tot)
for L,a in edges[:12]:
    print(round(L,2), round(a,2))
# weighted dominant angle mod 90
import collections
# take longest edge angle
theta = math.radians(edges[0][1])
# use angle near -12 deg => mod 90 = 77.8; rotate by -theta aligns that edge to x-axis? edge angle 77.8 means steep.
# choose direction of the long shallow edges: find edge with angle near 78 (i.e., -12)
cands = [(L,a) for L,a in edges if 70 < a < 85]
print("shallow cands sum", sum(L for L,_ in cands))
ang = sum(L*a for L,a in cands)/sum(L for L,_ in cands)
theta = math.radians(ang-90)  # negative ~ -12.2
c,s = math.cos(-theta), math.sin(-theta)
def rot(p):
    x,y=p
    return (x*c - y*s, x*s + y*c)
ro = [rot(p) for p in outline]
xs=[p[0] for p in ro]; ys=[p[1] for p in ro]
print("theta deg", math.degrees(theta))
print("bbox", min(xs), min(ys), max(xs), max(ys))
print("rotated outline:")
for p in ro: print(round(p[0],2), round(p[1],2))
for core in data['cores']:
    print(core['type'], [ (round(a,2),round(b,2)) for a,b in (rot(p) for p in core['polygon'])])
    print("area", Polygon(core['polygon']).area)
