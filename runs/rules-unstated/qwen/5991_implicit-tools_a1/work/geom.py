import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

def wall_band(w):
    t = w['thickness']
    ls = LineString(w['path'])
    if t <= 0:
        return ls.buffer(0.001, cap_style=2)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def facade_band(f):
    return OUTLINE.difference(OUTLINE.buffer(-f, join_style=2))

def compute(layout):
    f = layout['facade']
    bands = [wall_band(w) for w in layout['walls']]
    solid = unary_union(bands + CORES + [facade_band(f)])
    free = OUTLINE.difference(solid)
    comps = []
    if free.geom_type == 'Polygon':
        comps = [free]
    else:
        comps = [g for g in free.geoms if g.area > 0.01]
    return comps, solid

def label_comps(layout, comps):
    res = []
    for lab in layout['labels']:
        pt = Point(lab['at'])
        hit = [i for i, c in enumerate(comps) if c.contains(pt)]
        res.append((lab, hit))
    return res

if __name__ == '__main__':
    print('plate area', OUTLINE.area)
    print('core areas', [round(c.area,2) for c in CORES], 'sum', round(sum(c.area for c in CORES),2))
    print('perimeter', OUTLINE.length)
    print('bounds', OUTLINE.bounds)
