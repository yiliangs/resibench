import json, math
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity
from geom import U, V, to_local, to_global, OL, ol_poly, core_polys, PLATE

def load():
    return json.load(open('/home/agent/work/layout.json'))

def bands(out):
    FAC = out['facade']
    facade = ol_poly.difference(ol_poly.buffer(-FAC))
    wb = []
    for w in out['walls']:
        pts = [to_local(p) for p in w['path']]
        if w['thickness'] <= 0:
            continue
        ls = LineString(pts)
        wb.append(ls.buffer(w['thickness']/2.0, cap_style=2, join_style=2))
    walls_u = unary_union(wb) if wb else Polygon()
    cores_u = unary_union([p for t,p in core_polys])
    return facade, walls_u, cores_u

def components(out):
    facade, walls_u, cores_u = bands(out)
    zero = []
    for w in out['walls']:
        if w['thickness'] <= 0:
            pts=[to_local(p) for p in w['path']]
            zero.append(LineString(pts).buffer(0.004, cap_style=2))
    free = ol_poly.difference(unary_union([facade, walls_u, cores_u]+zero))
    polys = list(free.geoms) if hasattr(free,'geoms') else [free]
    polys = [p for p in polys if p.area > 1e-6]
    return polys, facade, walls_u, cores_u

def report():
    out = load()
    polys, facade, walls_u, cores_u = components(out)
    # assign labels
    assigned = {}
    for lab in out['labels']:
        p = Point(to_local(lab['at']))
        hit = None
        for i,poly in enumerate(polys):
            if poly.covers(p):
                hit = i; break
        key = (lab['type'], lab.get('unit'))
        assigned.setdefault(key, []).append((i, polys[hit].area if hit is not None else None))
    print('=== label areas ===')
    unit_net = {}
    for key, lst in assigned.items():
        for i,a in lst:
            print(key, 'comp',i, 'area', round(a,2) if a else 'MISS')
            if key[1] is not None and key[0]!='balcony' and a:
                unit_net[key[1]] = unit_net.get(key[1],0)+a
    print('=== unit nets ===', {k:round(v,2) for k,v in unit_net.items()})
    # coverage
    covered = unary_union([facade, walls_u, cores_u] + polys)
    print('coverage frac', round(covered.area/ol_poly.area,4))
    # unlabelled components
    labcomps = set(i for lst in assigned.values() for i,a in lst if i is not None)
    print('=== unlabelled comps (area>0.3) ===')
    for i,p in enumerate(polys):
        if i not in labcomps and p.area>0.3:
            c = p.centroid
            print(i, round(p.area,2), 'centroid', round(c.x,2), round(c.y,2))
    print('num comps', len(polys))

if __name__=='__main__':
    report()
