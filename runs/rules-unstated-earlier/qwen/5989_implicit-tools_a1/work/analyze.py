import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
outline = Polygon(D['outline'])
print('area', outline.area, 'perimeter', outline.length)

# dominant edge direction weighted by length
from collections import Counter
angs = []
coords = list(outline.exterior.coords)
for a, b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx, dy)
    if L > 1.0:
        ang = math.degrees(math.atan2(dy, dx)) % 90
        angs.append((round(ang, 1), L))
agg = {}
for a, L in angs:
    key = round(a)
    agg[key] = agg.get(key, 0) + L
print(sorted(agg.items(), key=lambda kv: -kv[1])[:8])

ang = math.radians(39.5)
def rot(p):
    x, y = p
    c, s = math.cos(-ang), math.sin(-ang)
    return (x*c - y*s, x*s + y*c)

simp = outline.simplify(0.12)
print('simplified outline in rotated frame (u along building, v perp):')
for p in simp.exterior.coords:
    u, v = rot(p)
    print(f'  ({u:7.2f}, {v:7.2f})   world ({p[0]:.2f},{p[1]:.2f})')

for i, core in enumerate(D['cores']):
    pg = core['polygon']
    if isinstance(pg, dict):
        ext = pg['exterior']; holes = pg['holes']
        poly = Polygon(ext, holes)
    else:
        poly = Polygon(pg)
    sp = poly.simplify(0.1)
    print(f'core {i} {core["type"]} area={poly.area:.2f}')
    for p in sp.exterior.coords:
        u, v = rot(p)
        print(f'  ({u:7.2f}, {v:7.2f})')
