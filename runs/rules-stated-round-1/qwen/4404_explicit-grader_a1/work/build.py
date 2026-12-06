import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

TH = 3.45
OX, OY = 0.73, 0.0
C, S = math.cos(math.radians(TH)), math.sin(math.radians(TH))

def to_xy(p):
    u, v = p
    return (round(OX + u*C - v*S, 2), round(OY + u*S + v*C, 2))

def to_uv(p):
    x, y = p[0]-OX, p[1]-OY
    return (x*C + y*S, -x*S + y*C)

data = json.load(open('input.json'))
OUTLINE = Polygon(data['outline'])
CORES = []
for c in data['cores']:
    pg = c['polygon']
    p = Polygon(pg) if isinstance(pg, list) else Polygon(pg['exterior'], pg['holes'])
    CORES.append((c['type'], p))

FACADE = 0.25

def wall_poly(path_uv, t):
    pts = [to_xy(p) for p in path_uv]
    ls = LineString(pts)
    if t <= 0:
        return ls.buffer(0.0001, cap_style=2)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def build(walls, labels, doors):
    # walls: list of (path_uv, t); labels: (uv, type, unit); doors: (uv, width, kind, dir_uv)
    wpolys = [wall_poly(p, t) for p, t in walls]
    wunion = unary_union(wpolys)
    coreunion = unary_union([p for _, p in CORES])
    usable = OUTLINE.buffer(-FACADE)
    free = usable.difference(coreunion).difference(wunion)
    # split into components
    comps = []
    if free.geom_type == 'Polygon':
        comps = [free]
    else:
        comps = list(free.geoms)
    comps = [c for c in comps if c.area > 0.02]
    # assign labels
    spaces = []
    for lab in labels:
        pt = Point(to_xy(lab[0]))
        found = None
        for c in comps:
            if c.contains(pt):
                found = c
                break
        spaces.append({'label': lab, 'poly': found, 'area': found.area if found else 0})
    return spaces, comps, wunion

def report(spaces):
    units = {}
    for s in spaces:
        lab = s['label']
        u = lab[2]
        units.setdefault(u, []).append(s)
    for u in sorted(units, key=lambda x: (x is None, x)):
        ss = units[u]
        net = sum(s['area'] for s in ss if s['label'][1] != 'balcony')
        print('unit', u, 'net %.2f' % net)
        for s in ss:
            print('   ', s['label'][1], '%.2f' % s['area'], s['label'][0])
