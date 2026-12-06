import json, sys
import numpy as np
from shapely.geometry import Polygon, LineString, LinearRing, Point
from shapely.ops import unary_union
from shapely import affinity

ANG = 25.0
D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
rot = lambda g: affinity.rotate(g, -ANG, origin=(0, 0))
out = rot(Polygon(D['outline']))
cores = [rot(Polygon(c['polygon'])) for c in D['cores']]
inner = out.buffer(-L['facade'], join_style=2)

def band(path, th):
    g = LinearRing(path) if path[0] == path[-1] and len(path) > 3 else LineString(path)
    return g.buffer(th / 2 + 1e-9, cap_style=2, join_style=2)

walls = [band(rot(LineString(w['path'])).coords if False else [rot(Point(p)).coords[0] for p in w['path']], w['thickness'])
         for w in L['walls'] if w['thickness'] > 0]
solid = unary_union(walls + cores)
free = inner.difference(solid)
comps = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 0.05]
lab = {}
for l in L['labels']:
    p = rot(Point(l['at']))
    for i, c in enumerate(comps):
        if c.contains(p):
            lab[i] = (l['type'], l.get('unit', '-'))
            break
    else:
        lab.setdefault('miss', []).append((l['type'], l.get('unit','-'), round(p.x,2), round(p.y,2)))
print('missed labels:', lab.get('miss'))
for i, c in enumerate(comps):
    print(i, round(c.area, 2), lab.get(i, 'UNLABELLED'), [round(v, 2) for v in c.bounds])

# ascii raster
x0, y0, x1, y1 = out.bounds
cols, rows = 190, 62
grid = [[' '] * cols for _ in range(rows)]
def cell(s, t):
    cx = int((s - x0) / (x1 - x0) * (cols - 1))
    cy = int((y1 - t) / (y1 - y0) * (rows - 1))
    return cx, cy
for i, c in enumerate(comps):
    ch = str(i % 10)
    ty, u = lab.get(i, ('?', '?'))
    m = {'living': 'L', 'bedroom': 'B', 'kitchen': 'K', 'bathroom': 'b', 'corridor': 'c',
         'storeroom': 's', 'dining': 'D', 'balcony': 'o'}
    ch = m.get(ty, '?')
    if u == 0:
        ch = ch.lower() if ch.isupper() else ch
    else:
        ch = ch.upper()
    minx, miny, maxx, maxy = c.bounds
    for yy in range(rows):
        t = y1 - (yy + 0.5) * (y1 - y0) / rows
        for xx in range(cols):
            s = x0 + (xx + 0.5) * (x1 - x0) / cols
            if c.contains(Point(s, t)):
                grid[yy][xx] = ch
for c in cores:
    minx, miny, maxx, maxy = c.bounds
    for yy in range(rows):
        t = y1 - (yy + 0.5) * (y1 - y0) / rows
        for xx in range(cols):
            s = x0 + (xx + 0.5) * (x1 - x0) / cols
            if c.contains(Point(s, t)):
                grid[yy][xx] = '#'
print('\n'.join(''.join(r) for r in grid))
