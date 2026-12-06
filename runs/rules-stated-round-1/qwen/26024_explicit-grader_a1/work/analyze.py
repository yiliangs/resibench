import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.loads(open('input.json').read())
outline = Polygon(DATA['outline'])
print('plate area', outline.area, 'perimeter', outline.length)

# main directions: cluster edge angles mod 90 weighted by length
edges = []
pts = DATA['outline']
n = len(pts)
for i in range(n):
    a = np.array(pts[i]); b = np.array(pts[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 90
    edges.append((ang, L, a, b))
# cluster within 5 deg
clusters = []
for ang, L, a, b in sorted(edges):
    placed = False
    for c in clusters:
        if abs(ang - c['ang']) <= 5 or abs(ang - c['ang'] - 90) <= 5:
            c['len'] += L; c['angs'].append((ang, L)); placed = True; break
    if not placed:
        clusters.append({'ang': ang, 'len': L, 'angs': [(ang, L)]})
tot = sum(L for _, L, _, _ in edges)
for c in clusters:
    wavg = sum(a*L for a, L in c['angs'])/c['len']
    print(f"cluster ang~{wavg:.2f} len={c['len']:.2f} ({100*c['len']/tot:.1f}%)")

PHI = math.radians(31.115)  # rotate by +PHI so main dir 58.885 -> vertical
def rot(p):
    x, y = p
    return (x*math.cos(PHI)-y*math.sin(PHI), x*math.sin(PHI)+y*math.cos(PHI))
def unrot(p):
    u, v = p
    return (u*math.cos(PHI)+v*math.sin(PHI), -u*math.sin(PHI)+v*math.cos(PHI))

print('\nrotated outline (u,v):')
for p in DATA['outline']:
    u, v = rot(p)
    print(f'  ({u:6.2f}, {v:6.2f})   orig {p}')

print('\ncores rotated:')
for core in DATA['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        ext = [rot(p) for p in poly['exterior']]
        holes = [[rot(p) for p in h] for h in poly['holes']]
        P = Polygon(ext, holes)
        print(core['type'], 'ext:', [(round(u,2), round(v,2)) for u,v in ext])
        for h in holes:
            print('  hole:', [(round(u,2), round(v,2)) for u,v in h])
    else:
        ext = [rot(p) for p in poly]
        P = Polygon(ext)
        print(core['type'], 'ext:', [(round(u,2), round(v,2)) for u,v in ext])
    print('  area', P.area, 'bounds', P.bounds)
