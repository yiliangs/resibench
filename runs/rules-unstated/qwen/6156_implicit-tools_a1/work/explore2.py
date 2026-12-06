import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from shapely import affinity

d = json.load(open('/home/agent/work/input.json'))
out = Polygon(d['outline'])
th = math.radians(6.9)
c, s = math.cos(th), math.sin(th)

def rot(p):
    x, y = p
    return (x * c + y * s, -x * s + y * c)

def irot(p):
    u, v = p
    return (u * c - v * s, u * s + v * c)

R = Polygon([rot(p) for p in d['outline']])
print('rot bounds', tuple(round(t, 2) for t in R.bounds), 'area', round(R.area, 2))
for core in d['cores']:
    p = Polygon([rot(q) for q in core['polygon']])
    print(core['type'], 'rot bounds', tuple(round(t, 2) for t in p.bounds), 'area', round(p.area, 2))

def intervals(poly, v):
    line = LineString([(-10, v), (40, v)])
    inter = poly.intersection(line)
    res = []
    if inter.is_empty:
        return res
    geoms = inter.geoms if hasattr(inter, 'geoms') else [inter]
    for g in geoms:
        us = [p[0] for p in g.coords]
        res.append((round(min(us), 2), round(max(us), 2)))
    return res

print('--- cross sections along v ---')
for i in range(0, 85):
    v = i * 0.5
    print(v, intervals(R, v))
print('--- cross sections along u ---')
for i in range(0, 30):
    u = i * 0.5
    line = LineString([(u, -10), (u, 50)])
    inter = R.intersection(line)
    res = []
    if not inter.is_empty:
        geoms = inter.geoms if hasattr(inter, 'geoms') else [inter]
        for g in geoms:
            vs = [p[1] for p in g.coords]
            res.append((round(min(vs), 2), round(max(vs), 2)))
    print(u, res)
print('rot vertices:')
for p in R.exterior.coords:
    print(round(p[0], 2), round(p[1], 2))
