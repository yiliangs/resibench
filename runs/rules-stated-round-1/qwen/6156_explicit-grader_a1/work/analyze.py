import json, math
from shapely.geometry import Polygon

inp = json.loads(open('input.json').read())
outline = inp['outline']
n = len(outline)
edges = []
for i in range(n):
    a = outline[i]; b = outline[(i+1)%n]
    dx = b[0]-a[0]; dy = b[1]-a[1]
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 180
    edges.append((L, ang, a, b))
total = sum(e[0] for e in edges)
print("perimeter", round(total,2))
# cluster directions mod 90
for L,ang,a,b in sorted(edges, reverse=True)[:25]:
    print(round(L,2), round(ang,2), round(ang%90,2), a, b)

# find main direction: weighted mod-90 histogram
best = None
for cand in [e[1]%90 for e in edges]:
    w = sum(L for L,ang,_,_ in edges if min(abs((ang%90)-cand), 90-abs((ang%90)-cand)) <= 5)
    if best is None or w > best[0]:
        best = (w, cand)
print("main dir mod90:", best, "share", best[0]/total)
theta = best[1]  # cross direction angle from x-axis
# rotate by -theta so cross dir -> x axis, long dir -> y axis
c = math.cos(math.radians(-theta)); s = math.sin(math.radians(-theta))
def rot(p):
    return (round(p[0]*c - p[1]*s,3), round(p[0]*s + p[1]*c,3))
ro = [rot(p) for p in outline]
xs = [p[0] for p in ro]; ys = [p[1] for p in ro]
print("rotated bbox x:", min(xs), max(xs), " y:", min(ys), max(ys))
print("rotated outline:")
for p in ro: print(p)
for core in inp['cores']:
    print(core['type'], [rot(p) for p in core['polygon']])
    print("  area", round(Polygon(core['polygon']).area,2))
