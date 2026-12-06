import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np

inp = json.load(open('input.json'))
outline = Polygon(inp['outline'])
print('plate area', outline.area, 'given', inp['plate_area'])
print('bounds', outline.bounds)
per = outline.length
print('perimeter', per)

def poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

cores = [poly(c) for c in inp['cores']]
for i,c in enumerate(cores):
    print('core', i, inp['cores'][i]['type'], 'area', c.area, 'bounds', c.bounds)
print('core total', sum(c.area for c in cores))

# edge angles mod 90 weighted by length
edges = []
pts = inp['outline']
n = len(pts)
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 90
    edges.append((L, ang, a, b))
edges.sort(reverse=True)
tot = sum(e[0] for e in edges)
# cluster within 5 deg mod 90
best = None
for L, ang, a, b in edges:
    s = sum(e[0] for e in edges if min(abs(e[1]-ang), 90-abs(e[1]-ang)) <= 5)
    if best is None or s > best[0]:
        best = (s, ang)
print('best cluster weight', best[0], 'frac', best[0]/tot, 'angle', best[1])
# weighted mean of cluster
cl = [e for e in edges if min(abs(e[1]-best[1]), 90-abs(e[1]-best[1])) <= 5]
angs = np.array([e[1] for e in cl]); ws = np.array([e[0] for e in cl])
# unwrap around best
angs = np.where(angs - best[1] > 45, angs-90, angs)
angs = np.where(angs - best[1] < -45, angs+90, angs)
theta = float(np.average(angs, weights=ws))
print('main direction theta', theta)
print('top edges:')
for L, ang, a, b in edges[:25]:
    print(round(L,2), round(ang,2), a.tolist(), b.tolist())

# rotate by -theta
t = math.radians(theta)
R = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
def rot(p):
    q = R @ np.array(p)
    return [round(float(q[0]),3), round(float(q[1]),3)]
ro = [rot(p) for p in inp['outline']]
rp = Polygon(ro)
print('rotated bounds', rp.bounds)
json.dump({'outline_rot': ro, 'theta': theta,
           'cores_rot': [{'type': c['type'], 'exterior': [rot(p) for p in c['polygon']['exterior']],
                          'holes': [[rot(p) for p in h] for h in c['polygon'].get('holes', [])]} for c in inp['cores']]},
          open('rot.json','w'), indent=1)

# SVG plot of rotated outline
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(14,14))
ax.plot(*rp.exterior.xy, 'k-')
for c in cores:
    cr = Polygon([rot(p) for p in c.exterior.coords])
    ax.plot(*cr.exterior.xy, 'r-')
    for h in c.interiors:
        ax.plot(*h.xy, 'r--')
ax.set_aspect('equal'); ax.grid(True, which='both', alpha=0.3)
ax.set_xticks(np.arange(-5, 50, 1)); ax.set_yticks(np.arange(-5, 50, 1))
plt.savefig('rot.png', dpi=110, bbox_inches='tight')
print('saved rot.png')
