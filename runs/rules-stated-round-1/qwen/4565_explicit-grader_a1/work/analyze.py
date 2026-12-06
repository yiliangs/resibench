import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# long edge direction
import numpy as np
pts = data['outline']
edges = []
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1) % len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    edges.append((L, ang))
edges.sort(reverse=True)
tot = sum(L for L, _ in edges)
for L, ang in edges[:8]:
    print(f'len {L:.2f} ang {ang:.2f} share {L/tot:.3f}')

theta = 14.7  # rotate by +theta to make long axis horizontal
def rot(p):
    t = math.radians(theta)
    return (p[0]*math.cos(t) - p[1]*math.sin(t), p[0]*math.sin(t) + p[1]*math.cos(t))

ro = [rot(p) for p in pts]
print('rotated outline bounds', Polygon(ro).bounds)
for c in data['cores']:
    rc = [rot(p) for p in c['polygon']]
    pc = Polygon(rc)
    print(c['type'], 'bounds', [round(v,2) for v in pc.bounds], 'area', round(pc.area,2))
    print('  verts', [[round(x,2),round(y,2)] for x,y in rc])
print('outline verts rotated:')
print([[round(x,2),round(y,2)] for x,y in ro])
