import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])

# find dominant direction from longest edges
coords = data['outline']
edges = []
n = len(coords)
for i in range(n):
    a, b = coords[i], coords[(i+1)%n]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.atan2(b[1]-a[1], b[0]-a[0]) % math.pi
    edges.append((L, ang, a, b))
edges.sort(reverse=True)
for L, ang, a, b in edges[:8]:
    print(f"len {L:.3f} ang {math.degrees(ang):.3f} {a} -> {b}")

# dominant angle: use long edge (2.11,5.29)->(10.63,1.87)
ang = math.atan2(1.87-5.29, 10.63-2.11)
c, s = math.cos(-ang), math.sin(-ang)
def to_local(p):
    x, y = p
    return (x*c - y*s, x*s + y*c)
def to_world(p):
    x, y = p
    return (x*math.cos(ang) - y*math.sin(ang), x*math.sin(ang) + y*math.cos(ang))

lo = [to_local(p) for p in coords]
xs = [p[0] for p in lo]; ys = [p[1] for p in lo]
print("local bbox", min(xs), min(ys), max(xs), max(ys))
x0, y0 = min(xs), min(ys)
def L(p):
    q = to_local(p)
    return (round(q[0]-x0,3), round(q[1]-y0,3))
print("outline local:")
print([L(p) for p in coords])
for core in data['cores']:
    print(core['type'], [L(p) for p in core['polygon']])
