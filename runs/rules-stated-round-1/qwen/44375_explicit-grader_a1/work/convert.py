import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity
from geom import outline, cores, Loutline, Lcores, PHI, to_local, to_world

FACADE = 0.3

def wall_poly(w):
    pts = w['path']
    t = w['thickness']
    if t == 0:
        return None
    ls = LineString(pts)
    closed = pts[0] == pts[-1]
    if closed:
        # ring: buffer the line
        return ls.buffer(t/2.0, cap_style=2, join_style=2)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def build(walls, labels, doors, facade=FACADE, verbose=True):
    band = Loutline.difference(Loutline.buffer(-facade))
    wpolys = [wall_poly(w) for w in walls if w['thickness'] > 0]
    wu = unary_union([p for p in wpolys if p is not None]) if wpolys else Polygon()
    cu = unary_union(Lcores)
    solid = unary_union([band, wu, cu])
    free = Loutline.difference(solid)
    # zero-thickness walls separate spaces without consuming area
    for w0 in walls:
        if w0['thickness'] == 0:
            free = free.difference(LineString(w0['path']).buffer(0.004))
    parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    parts = [p for p in parts if p.area > 1e-6]
    # assign labels
    assigned = {}
    for i, p in enumerate(parts):
        lab = None
        for l in labels:
            if p.contains(Point(l['at'])):
                lab = l
                break
        assigned[i] = lab
    # door connectivity: for each door find wall, normal, sample both sides
    def region_at(pt):
        for i, p in enumerate(parts):
            if p.contains(Point(pt)) or p.distance(Point(pt)) < 1e-6:
                return i
        return None
    connections = []
    for d in doors:
        at = Point(d['at'])
        # find wall containing point
        best = None
        for w in walls:
            if w['thickness'] == 0:
                ls = LineString(w['path'])
                if ls.distance(at) < 0.02:
                    best = w; break
            else:
                wp = wall_poly(w)
                if wp is not None and wp.distance(at) < w['thickness']/2 + 0.02:
                    # prefer the wall whose centerline is closest
                    ls = LineString(w['path'])
                    if best is None or ls.distance(at) < LineString(best['path']).distance(at):
                        best = w
        if best is None:
            connections.append((d, None, None, None, None))
            continue
        ls = LineString(best['path'])
        # tangent at nearest point
        proj = ls.interpolate(ls.project(at))
        eps = 0.05
        p1 = ls.interpolate(max(0, ls.project(at)-eps))
        p2 = ls.interpolate(min(ls.length, ls.project(at)+eps))
        tx, ty = p2.x-p1.x, p2.y-p1.y
        n = math.hypot(tx, ty)
        if n == 0:
            connections.append((d, None, None, None, None)); continue
        nx, ny = -ty/n, tx/n
        off = best['thickness']/2 + 0.06
        a = region_at((at.x+nx*off, at.y+ny*off))
        b = region_at((at.x-nx*off, at.y-ny*off))
        connections.append((d, a, b, assigned.get(a), assigned.get(b)))
    if verbose:
        print('=== spaces ===')
        unit_area = {}
        for i, p in enumerate(parts):
            lab = assigned[i]
            if lab is None:
                print(f'  [{i}] UNUSED area={p.area:.2f} bounds={tuple(round(v,2) for v in p.bounds)}')
            else:
                u = lab.get('unit', '-')
                print(f'  [{i}] {lab["type"]:10s} unit={u} area={p.area:.2f} at={lab["at"]}')
                if u != '-' and lab['type'] != 'balcony':
                    unit_area[u] = unit_area.get(u, 0) + p.area
        print('=== net per unit ===')
        prog = {p['unit_index']: p for p in json.load(open('input.json'))['programme']}
        for u in sorted(unit_area):
            tgt = prog[u]['net_area']
            print(f'  unit {u}: net={unit_area[u]:.2f} target={tgt} dev={100*(unit_area[u]/tgt-1):+.1f}%')
        print('=== doors ===')
        for d, a, b, la, lb in connections:
            def nm(l):
                if l is None: return '?'
                return f'{l["type"]}(u{l.get("unit","-")})'
            print(f'  {d["kind"]:8s} at={d["at"]} w={d["width"]} : {nm(la)} <-> {nm(lb)}')
        unused = sum(p.area for i,p in enumerate(parts) if assigned[i] is None)
        print(f'unused free floor: {unused:.2f} m2 ({100*unused/Loutline.area:.1f}% of plate)')
    return parts, assigned, connections
