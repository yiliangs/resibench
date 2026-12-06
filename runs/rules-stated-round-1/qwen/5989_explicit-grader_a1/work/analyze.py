import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

INP = json.load(open('/home/agent/work/input.json'))
outline = Polygon(INP['outline'])
print('area', outline.area, 'plate', INP['plate_area'])
print('bounds', outline.bounds)

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

cores = [(c['type'], poly(c['polygon'])) for c in INP['cores']]
for t, p in cores:
    print(t, round(p.area,2), p.bounds)

# edge directions
pts = INP['outline']
n = len(pts)
edges = []
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%n])
    d = b-a
    L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 180
    edges.append((L, ang, tuple(a), tuple(b)))
total = sum(e[0] for e in edges)
print('total perimeter', total)
print('long edges:')
for L, ang, a, b in sorted(edges, reverse=True)[:40]:
    print(f'  L={L:7.3f} ang={ang:7.2f} {a} -> {b}')

# cluster directions modulo 90 within 5 deg
mods = sorted([(L, ang % 90) for L, ang, a, b in edges], key=lambda t: t[1])
clusters = []
for L, m in mods:
    placed = False
    for c in clusters:
        if min(abs(m-c['mean']), 90-abs(m-c['mean'])) <= 5:
            c['items'].append((L,m)); c['len'] += L
            c['mean'] = sum(l*mm for l,mm in c['items'])/c['len']
            placed = True
            break
    if not placed:
        clusters.append({'items':[(L,m)], 'len':L, 'mean':m})
print('direction clusters (mod 90):')
for c in sorted(clusters, key=lambda c:-c['len']):
    print(f"  mean={c['mean']:7.2f} len={c['len']:7.2f} share={c['len']/total*100:5.1f}%")
