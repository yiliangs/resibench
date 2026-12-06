import json, math
from shapely.geometry import Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity
import frame as F

data = json.load(open('/home/agent/work/input.json'))
ANG = F.ANG
outline_f = F.tr(F.rot(Polygon(data['outline'])))
cores_f = []
for c in data['cores']:
    p = c['polygon']
    P = Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p)
    cores_f.append((c['type'], F.tr(F.rot(P))))
core_union = unary_union([p for _, p in cores_f])

def wall_band(path, t):
    if t <= 0:
        return None
    from shapely.geometry import LineString
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

def build(walls, labels, doors, facade):
    interior = outline_f.buffer(-facade, join_style=2)
    bands = [wall_band(w['path'], w['thickness']) for w in walls if w['thickness'] > 0]
    wu = unary_union([b for b in bands if b]) if bands else Polygon()
    free = interior.difference(wu).difference(core_union)
    from shapely.geometry import LineString
    for w in walls:
        if w['thickness'] == 0:
            free = free.difference(LineString(w['path']).buffer(0.002, cap_style=2))
    polys = list(polygonize(free)) if free.geom_type == 'MultiPolygon' else [free]
    # polygonize needs lines; instead use connected components of free
    if free.geom_type == 'Polygon':
        spaces = [free]
    else:
        spaces = list(free.geoms)
    # assign labels
    report = []
    unit_area = {}
    for sp in spaces:
        lab = None
        for L in labels:
            if sp.contains(Point(L['at'])):
                lab = L; break
        if lab is None:
            report.append(('UNLABELED', round(sp.area, 2), list(sp.centroid.coords)[0]))
            continue
        t = lab['type']; u = lab.get('unit')
        report.append((t, u, round(sp.area, 2)))
        if u is not None and t != 'balcony':
            unit_area[u] = unit_area.get(u, 0) + sp.area
    # core overlap check
    ov = 0
    ov_detail = []
    for w, b in zip([w for w in walls if w['thickness'] > 0], bands):
        if b:
            a = b.intersection(core_union).area
            ov += a
            if a > 1e-6:
                ov_detail.append((w['path'], round(a, 4)))
    return spaces, report, unit_area, ov, interior, wu, ov_detail

def to_orig_pt(x, y):
    return F.to_orig(x, y)

def emit(walls, labels, doors, facade):
    out = {'facade': facade, 'walls': [], 'labels': [], 'doors': []}
    for w in walls:
        out['walls'].append({'path': [[round(a, 2), round(b, 2)] for a, b in (to_orig_pt(x, y) for x, y in w['path'])],
                             'thickness': w['thickness']})
    for L in labels:
        x, y = to_orig_pt(*L['at'])
        d = {'at': [round(x, 2), round(y, 2)], 'type': L['type']}
        if 'unit' in L: d['unit'] = L['unit']
        out['labels'].append(d)
    for D in doors:
        x, y = to_orig_pt(*D['at'])
        out['doors'].append({'at': [round(x, 2), round(y, 2)], 'width': D['width'], 'kind': D['kind']})
    return out
