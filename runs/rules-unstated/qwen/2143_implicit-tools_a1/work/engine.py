import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

TH = math.radians(39.47487826538919)
C, S = math.cos(TH), math.sin(TH)
R = np.array([[C, S], [-S, C]])
data = json.load(open('/home/agent/work/input.json'))

def tolocal(coords):
    return (np.asarray(coords, dtype=float) @ R.T).tolist()

OUT = Polygon(tolocal(data['outline']))          # local frame
CORES = [Polygon(tolocal(c['polygon'])) for c in data['cores']]
OUT_W = Polygon(data['outline'])

def w(p):
    a = np.asarray(p, dtype=float) @ R
    return [round(float(a[0]), 2), round(float(a[1]), 2)]

def H(v, u0, u1, t):
    return {'path': [[u0, v], [u1, v]], 'thickness': t}
def V(u, v0, v1, t):
    return {'path': [[u, v0], [u, v1]], 'thickness': t}

def build(walls_local, labels_local, doors_local, facade=0.3):
    walls = [{'path': [w(p) for p in wl['path']], 'thickness': wl['thickness']} for wl in walls_local]
    labels = [{'at': w(l['at']), 'type': l['type'], **({'unit': l['unit']} if 'unit' in l else {})} for l in labels_local]
    doors = [{'at': w(d['at']), 'width': d['width'], 'kind': d['kind']} for d in doors_local]
    return {'facade': facade, 'walls': walls, 'labels': labels, 'doors': doors}

def room_polys(walls_local, doors_local, facade=0.3, with_doors=False):
    fb = OUT.difference(OUT.buffer(-facade))
    wpolys = [LineString(x['path']).buffer(x['thickness']/2.0, cap_style=2, join_style=2)
              for x in walls_local if x['thickness'] > 0]
    wu = unary_union(wpolys) if wpolys else Polygon()
    cu = unary_union(CORES)
    dop = []
    if not with_doors:
        doors_local = []
    for d in doors_local:
        p = Point(d['at']); best = None; bd = 1e9
        for wl in walls_local:
            if wl['thickness'] <= 0: continue
            ls = LineString(wl['path'])
            dist = ls.distance(p)
            if dist < wl['thickness']/2 + 0.03 and dist < bd:
                best = wl; bd = dist
        if best is not None:
            ls = LineString(best['path'])
            t = ls.project(p)
            a = ls.interpolate(max(0, t - d['width']/2))
            b = ls.interpolate(min(ls.length, t + d['width']/2))
            dop.append(LineString([a, b]).buffer(best['thickness']/2 + 0.002, cap_style=2))
    du = unary_union(dop) if dop else Polygon()
    free = OUT.difference(fb).difference(wu).difference(cu).union(du).intersection(OUT)
    comps = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 0.02]
    return comps, fb, wu, cu

def evaluate(walls_local, labels_local, doors_local, facade=0.3, verbose=True):
    comps, fb, wu, cu = room_polys(walls_local, doors_local, facade)
    unit_areas = {}
    room_list = []
    unlabeled = []
    for g in comps:
        lab = None
        for l in labels_local:
            if g.covers(Point(l['at'])):
                lab = l; break
        if lab is None:
            unlabeled.append(g); continue
        if lab.get('unit') is not None and lab['type'] != 'balcony':
            unit_areas[lab['unit']] = unit_areas.get(lab['unit'], 0.0) + g.area
        room_list.append((lab['type'], lab.get('unit'), round(g.area, 2)))
    unl_area = sum(g.area for g in unlabeled)
    coverage = 1.0 - unl_area / OUT.area
    if verbose:
        print('facade', facade, 'plate', round(OUT.area, 2))
        print('unit net areas:', {k: round(v, 2) for k, v in sorted(unit_areas.items())})
        print('targets 0:99 1:82 2:81 3:99 | sum', round(sum(unit_areas.values()), 2))
        print('coverage %.4f' % coverage, 'unlabeled %.2f' % unl_area)
        for r in sorted(room_list, key=lambda x: (x[1] is None, x[1], x[0])):
            print('   ', r)
        if unlabeled:
            print('unlabeled:', [(round(g.area, 2), [round(c, 2) for c in g.representative_point().coords[0]]) for g in unlabeled][:25])
    return unit_areas, coverage, room_list, unlabeled
