import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

inp = json.load(open('input.json'))
pts = inp['outline']
edges = []
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang))
cl = [(L, a) for L, a in edges if 63 <= a <= 65]
theta = sum(L*a for L, a in cl)/sum(L for L, a in cl)
print('theta', theta, 'cluster length', sum(L for L,a in cl))

def rot(p):
    x, y = p
    t = math.radians(-theta)
    return (x*math.cos(t)-y*math.sin(t), x*math.sin(t)+y*math.cos(t))

# translate: find min x of rotated outline
rp = [rot(p) for p in pts]
minx = min(p[0] for p in rp); miny = min(p[1] for p in rp)
print('minx,miny', minx, miny)
def tr(p):
    x, y = rot(p)
    return (round(x-minx, 3), round(y-miny, 3))

print('outline (u,v):')
print([tr(p) for p in pts])
for c in inp['cores']:
    print(c['type'], [tr(p) for p in c['polygon']])

json.dump({'theta': theta, 'minx': minx, 'miny': miny}, open('frame.json','w'))
