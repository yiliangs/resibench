import math
from shapely.geometry import Point, LineString, Polygon, MultiPolygon
from shapely.ops import unary_union
import build as b
from geom import outline_uv, cores_uv, DATA, to_xy

FAC = b.FAC

def bands(cut_doors=False):
    bs = []
    for p, t in b.walls:
        if t <= 0:
            continue
        band = LineString(p).buffer(t/2, cap_style=2, join_style=2)
        bs.append(band)
    solid = unary_union(bs)
    if cut_doors:
        cuts = []
        for (at, w, kind, d) in b.doors:
            dx, dy = d
            n = (-dy, dx)
            # opening rectangle along wall direction d, length w, thick 0.6
            ax, ay = at
            hx, hy = dx*w/2, dy*w/2
            nx, ny = n[0]*0.4, n[1]*0.4
            rect = Polygon([(ax-hx-nx, ay-hy-ny), (ax+hx-nx, ay+hy-ny),
                            (ax+hx+nx, ay+hy+ny), (ax-hx+nx, ay-hy+ny)])
            cuts.append(rect)
        solid = solid.difference(unary_union(cuts))
    free = outline_uv.buffer(-FAC, join_style=2).difference(solid)
    polys = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
    return [p for p in polys if p.area > 0.05], solid

def find(polys, pt):
    P = Point(pt)
    for p in polys:
        if p.covers(P):
            return p
    return None

def main():
    polys, solid = bands(False)
    # map labels -> poly
    lab = []
    for at, typ, unit in b.labels:
        p = find(polys, at)
        lab.append((p, typ, unit, at))
        if p is None:
            print('LABEL MISS', typ, unit, at)
    # unique poly -> (typ,unit) (first label)
    pinfo = {}
    for p, typ, unit, at in lab:
        if p is not None and id(p) not in pinfo:
            pinfo[id(p)] = (typ, unit, p)
    # connectivity via doors
    cpolys, csolid = bands(True)
    # nodes: connected components after door cuts; map each room poly to component
    comp_of = {}
    for i, cp in enumerate(cpolys):
        for pid, (typ, unit, p) in pinfo.items():
            if cp.covers(p.representative_point()):
                comp_of[pid] = i
    # cores components: sample core interior
    core_comp = {}
    for t, g in cores_uv:
        rp = g.representative_point()
        for i, cp in enumerate(cpolys):
            if cp.covers(rp):
                core_comp[id(g)] = i
    # check each unit entrance connects unit rooms to corridor comp
    corridor_comps = set(comp_of[pid] for pid, (t, u, p) in pinfo.items() if t == 'corridor' and u is None)
    print('corridor comps', corridor_comps)
    # unit rooms comps
    unit_comps = {}
    for pid, (t, u, p) in pinfo.items():
        if u is not None and t != 'balcony':
            unit_comps.setdefault(u, set()).add(comp_of.get(pid))
    for u in sorted(unit_comps):
        cs = unit_comps[u]
        ok = len(cs) == 1 and None not in cs
        print('unit', u, 'room comps', cs, 'internal-connect', ok)
    # entrance doors: connect unit comp to corridor comp
    for (at, w, kind, d) in b.doors:
        if kind != 'entrance':
            continue
        dx, dy = d; n = (-dy, dx)
        p1 = find(polys, (at[0]+n[0]*0.3, at[1]+n[1]*0.3))
        p2 = find(polys, (at[0]-n[0]*0.3, at[1]-n[1]*0.3))
        i1 = comp_of.get(id(p1)) if p1 is not None else None
        i2 = comp_of.get(id(p2)) if p2 is not None else None
        print('entrance', at, 'comps', i1, i2, 'to-corridor', (i1 in corridor_comps or i2 in corridor_comps))
    # stair connectivity: each stair core comp should equal a corridor comp (door open)
    for t, g in cores_uv:
        if t == 'staircase':
            cc = core_comp.get(id(g))
            print('stair', [round(v, 1) for v in g.bounds], 'comp', cc, 'reachable', cc in corridor_comps)
    # facade contact for habitable rooms
    facade_band = outline_uv.difference(outline_uv.buffer(-FAC, join_style=2))
    for pid, (t, u, p) in pinfo.items():
        if t in ('living', 'bedroom', 'kitchen'):
            touches = p.distance(facade_band) < 0.02
            if not touches:
                print('NO FACADE', t, u, [round(v, 2) for v in p.bounds])
    # min room areas
    for pid, (t, u, p) in pinfo.items():
        if t == 'bedroom' and p.area < 9.5:
            print('SMALL BEDROOM', u, round(p.area, 2))
        if t == 'living' and p.area < 12:
            print('SMALL LIVING', u, round(p.area, 2))
        if t == 'bathroom' and p.area < 3.0:
            print('SMALL BATH', u, round(p.area, 2))
    # corridor width: erode by 0.6 (half 1.2) should remain connected/nonempty along main
    cor = [p for pid, (t, u, p) in pinfo.items() if t == 'corridor' and u is None]
    if cor:
        er = cor[0].buffer(-0.6, join_style=2)
        print('corridor area', round(cor[0].area, 2), 'eroded(1.2m) area', round(er.area, 2),
              'eroded pieces', len(er.geoms) if isinstance(er, MultiPolygon) else (1 if not er.is_empty else 0))
    # door on wall check: each door center within solid wall band (pre-cut)
    for (at, w, kind, d) in b.doors:
        if not solid.covers(Point(at)):
            print('DOOR NOT ON WALL', at, kind)
    print('total doors', len(b.doors), 'walls', len(b.walls), 'labels', len(b.labels))

if __name__ == '__main__':
    main()
