import json, math
from shapely.geometry import Polygon

data = json.loads(open('input.json').read())
outline = data['outline']
cores = data['cores']

def area(pts):
    s = 0
    for i in range(len(pts)):
        x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
        s += x1*y2 - x2*y1
    return abs(s)/2

print('outline area', area(outline))

# edge angles weighted by length
from collections import defaultdict
edges = []
for i in range(len(outline)):
    x1,y1 = outline[i]; x2,y2 = outline[(i+1)%len(outline)]
    dx,dy = x2-x1, y2-y1
    L = math.hypot(dx,dy)
    a = math.degrees(math.atan2(dy,dx)) % 180
    edges.append((L,a))
    print(f'{i:2d} ({x1},{y1})->({x2},{y2}) len {L:.2f} ang {a:.2f}')

for th in (24.9, 25.0, 25.5):
    tot = sum(L for L,a in edges)
    ok = sum(L for L,a in edges if min(abs(a-th), abs(a-th-90), abs(a-th+90), 180-abs(a-th),180-abs(a-th-90),180-abs(a-th+90)) <= 2 or min((a-th)%90, 90-(a-th)%90) <= 2)
    print(th, ok/tot)

th = math.radians(25.0)
u = (math.cos(th), math.sin(th)); v = (-math.sin(th), math.cos(th))
def loc(p):
    return (round(p[0]*u[0]+p[1]*u[1],3), round(p[0]*v[0]+p[1]*v[1],3))
print('LOCAL outline:')
for p in outline: print(loc(p))
print('LOCAL cores:')
for c in cores:
    print(c['type'], [loc(p) for p in c['polygon']])
