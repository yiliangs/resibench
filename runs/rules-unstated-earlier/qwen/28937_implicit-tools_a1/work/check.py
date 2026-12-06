import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import STRtree

DATA = json.load(open('/home/agent/work/input.json'))
outline = DATA['outline']
plate = Polygon(outline)
FAC = 0.3

def wall_poly(w):
    pts = w['path']
    t = w['thickness']
    if t == 0:
        return None
    ls = LineString(pts)
    closed = pts[0] == pts[-1]
    if closed:
        return Polygon(pts).buffer(t/2).difference(Polygon(pts).buffer(-t/2)) if False else ls.buffer(t/2, cap_style=1, join_style=2)
    return ls.buffer(t/2, cap_style=2, join_style=2)

def build(layout):
    facade_band = plate.difference(plate.buffer(-FAC, join_style=2))
    walls = [wall_poly(w) for w in layout['walls'] if w['thickness'] > 0]
    walls_u = unary_union([w for w in walls if w is not None])
    zero_lines = unary_union([LineString(w['path']).buffer(0.0005, cap_style=2) for w in layout['walls'] if w['thickness'] == 0]) if any(w['thickness']==0 for w in layout['walls']) else None
    cores = []
    for c in DATA['cores']:
        p = c['polygon']
        if isinstance(p, dict):
            cores.append(Polygon(p['exterior'], p.get('holes', [])))
        else:
            cores.append(Polygon(p))
    cores_u = unary_union(cores)
    occ = [facade_band, walls_u, cores_u]
    if zero_lines is not None:
        occ.append(zero_lines)
    occupied = unary_union(occ)
    free = plate.difference(occupied)
    return facade_band, walls_u, cores, cores_u, free

def spaces(free):
    if free.geom_type == 'Polygon':
        return [free]
    return list(free.geoms)

def main(path):
    layout = json.load(open(path))
    facade_band, walls_u, cores, cores_u, free = build(layout)
    comps = spaces(free)
    print('plate area', round(plate.area,2), 'free area', round(free.area,2), 'n spaces', len(comps))
    labels = layout['labels']
    assigned = {}
    unit_areas = {}
    for lab in labels:
        pt = Point(lab['at'])
        if walls_u.contains(pt) or facade_band.contains(pt) or cores_u.contains(pt):
            print('LABEL IN WALL/CORE:', lab)
            continue
        hit = None
        for i,c in enumerate(comps):
            if c.contains(pt):
                hit = i; break
        if hit is None:
            print('LABEL MISSED:', lab); continue
        if hit in assigned:
            print('DUPLICATE LABEL in same space:', lab, assigned[hit])
        assigned[hit] = lab
        u = lab.get('unit')
        key = u if u is not None else 'public'
        unit_areas.setdefault(key, 0)
        unit_areas[key] += comps[hit].area
        touches_facade = comps[hit].distance(facade_band) < 0.05
        print(f"  {lab['type']:10s} unit={str(u):5s} area={comps[hit].area:6.2f} facade={touches_facade} at={lab['at']}")
    for i,c in enumerate(comps):
        if i not in assigned and c.area > 0.15:
            print('UNLABELED space area', round(c.area,2), 'bounds', [round(v,2) for v in c.bounds])
    print('unit totals:', {k: round(v,2) for k,v in unit_areas.items()})
    for prog in DATA['programme']:
        u = prog['unit_index']
        got = unit_areas.get(u, 0)
        print(f"unit {u}: target {prog['net_area']} got {got:.2f} diff {100*(got-prog['net_area'])/prog['net_area']:+.1f}%")
    # room count check
    for prog in DATA['programme']:
        u = prog['unit_index']
        rooms = [l['type'] for l in labels if l.get('unit')==u]
        n = rooms.count('bedroom') + rooms.count('living') + 0.5*rooms.count('kitchen')
        print(f"unit {u}: rooms convention {n} target {prog['rooms']}")
    # door checks
    for d in layout['doors']:
        pt = Point(d['at'])
        on_wall = walls_u.distance(pt) < 1e-6
        # find which wall centerline
        best = None
        for w in layout['walls']:
            ls = LineString(w['path'])
            dist = ls.distance(pt)
            if dist < 0.02:
                best = w; break
        if best is None:
            print('DOOR NOT ON WALL:', d); continue
        # opening rectangle along wall
        ls = LineString(best['path'])
        s = ls.project(pt)
        half = d['width']/2
        p1 = ls.interpolate(max(0, s-half)); p2 = ls.interpolate(min(ls.length, s+half))
        if ls.length - s < half - 1e-6 or s < half - 1e-6:
            print('DOOR OVERFLOWS WALL END:', d)
        # sides: sample perpendicular
        import math
        # direction at s
        eps=0.01
        pa = ls.interpolate(max(0,s-eps)); pb = ls.interpolate(min(ls.length,s+eps))
        dx,dy = pb.x-pa.x, pb.y-pa.y
        L = math.hypot(dx,dy); nx,ny = -dy/L, dx/L
        off = best['thickness']/2 + 0.06
        sideA = Point(pt.x+nx*off, pt.y+ny*off); sideB = Point(pt.x-nx*off, pt.y-ny*off)
        def comp_of(p):
            for i,c in enumerate(comps):
                if c.contains(p): return i
            return None
        ca, cb = comp_of(sideA), comp_of(sideB)
        la = assigned.get(ca); lb = assigned.get(cb)
        ta = (la['type'], la.get('unit')) if la else None
        tb = (lb['type'], lb.get('unit')) if lb else None
        print(f"door {d['kind']:8s} at={d['at']} w={d['width']} connects {ta} <-> {tb}")
    # core adjacency: unit spaces must not touch cores
    for i,c in enumerate(comps):
        if i in assigned and assigned[i].get('unit') is not None:
            for j,core in enumerate(cores):
                if c.distance(core) < 0.005:
                    print('UNIT SPACE TOUCHES CORE:', assigned[i], 'core', j)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json')
