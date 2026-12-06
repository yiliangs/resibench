import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
def poly_of(pg):
    if isinstance(pg, dict): return Polygon(pg['exterior'], pg.get('holes', []))
    return Polygon(pg)
def evaluate(D, L, verbose=True):
    out = Polygon(D['outline'])
    f = L['facade']
    inner = out.buffer(-f, join_style=2)
    walls = []
    for w in L['walls']:
        t = w['thickness']
        if t <= 0: walls.append(LineString(w['path']).buffer(0.002, cap_style=2, join_style=2)); continue
        walls.append(LineString(w['path']).buffer(t/2, cap_style=2, join_style=2))
    W = unary_union(walls)
    cores = unary_union([poly_of(c['polygon']).buffer(0) for c in D['cores']])
    coreext = unary_union([Polygon(c['polygon']['exterior'] if isinstance(c['polygon'],dict) else c['polygon']) for c in D['cores']])
    free = inner.difference(W).difference(coreext)
    parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
    spaces = []
    for p in parts:
        labs = [l for l in L['labels'] if p.contains(Point(l['at']))]
        spaces.append((p, labs))
    unitarea = {}
    res = []
    for p, labs in spaces:
        if len(labs) == 0:
            if p.area > 0.05 and verbose: print('UNLABELLED', round(p.area,2), [round(v,2) for v in p.representative_point().coords[0]])
            continue
        if len(labs) > 1 and verbose: print('MULTI', labs)
        l = labs[0]
        res.append((l, p))
        if 'unit' in l: unitarea[l['unit']] = unitarea.get(l['unit'], 0) + p.area
    for l in L['labels']:
        if not any(p.contains(Point(l['at'])) for p, _ in spaces) and verbose: print('LABEL IN WALL', l)
    covered = unary_union([p for _, p in res] + [W.intersection(out), coreext, out.difference(inner)])
    if verbose:
        print('coverage', round(covered.area / out.area, 4))
        for u in sorted(unitarea): print('unit', u, round(unitarea[u], 1), 'target', D['programme'][u]['net_area'], D['programme'][u]['rooms'])
    return res, W, unitarea
