import json, math
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
import build as B
from geom import OUTLINE, CORES, to_xy, INPUT

def door_gaps():
    gaps = []
    for (p, w, k) in B.D:
        pt = Point(p)
        best = None; bd = 1e9
        for pts, t in B.W:
            if t <= 0: continue
            ls = LineString(pts)
            d = ls.distance(pt)
            if d < bd: bd = d; best = (pts, t, ls)
        if best is None or bd > 0.3:
            print('DOOR NOT ON WALL', p, k, round(bd, 3)); continue
        pts, t, ls = best
        # find segment containing projection
        proj = ls.interpolate(ls.project(pt))
        # direction from nearest segment
        coords = list(ls.coords)
        seg = None; sd = 1e9
        for a, b in zip(coords[:-1], coords[1:]):
            s = LineString([a, b]); dd = s.distance(pt)
            if dd < sd: sd = dd; seg = (a, b)
        a, b = seg
        dx, dy = b[0]-a[0], b[1]-a[1]; ln = math.hypot(dx, dy)
        ux, uy = dx/ln, dy/ln
        c = (proj.x, proj.y)
        p1 = (c[0]-ux*w/2, c[1]-uy*w/2); p2 = (c[0]+ux*w/2, c[1]+uy*w/2)
        gaps.append(LineString([p1, p2]).buffer(t/2+0.02, cap_style=2))
    return unary_union(gaps) if gaps else None

def main():
    free, occupied, walls_u, fb = B.build()
    rs = B.rooms(free)
    nets = {0:0.0,1:0.0,2:0.0}
    unlab = 0
    for c, hit in rs:
        if hit is None: unlab += c.area; print('UNLABELED', round(c.area,2), [round(v,2) for v in c.bounds])
        elif hit[1] is not None: nets[hit[1]] += c.area
    print('nets', {k:round(v,2) for k,v in nets.items()})
    tg = {p['unit_index']:p['net_area'] for p in INPUT['programme']}
    print('deviation %', {k:round(100*(nets[k]-tg[k])/tg[k],1) for k in nets})
    cov = occupied.union(unary_union([c for c,h in rs if h])).intersection(OUTLINE).area
    print('coverage %', round(100*cov/OUTLINE.area,2), 'unlabeled', round(unlab,2))
    # connectivity via doors
    gaps = door_gaps()
    cores_u = unary_union([c for _,c in CORES])
    w2 = walls_u.difference(gaps) if gaps else walls_u
    free2 = OUTLINE.difference(fb).difference(w2).difference(cores_u)
    comps = list(free2.geoms) if free2.geom_type=='MultiPolygon' else [free2]
    print('--- connectivity blobs ---')
    for c in sorted(comps, key=lambda x:-x.area):
        if c.area < 1: continue
        units = set(); types=[]
        for (p,ty,un) in B.L:
            if c.contains(Point(p)):
                units.add(un); types.append(ty)
        print(round(c.area,1), 'units', units, 'nrooms', len(types))
    # door widths / kinds sanity
    print('doors', len(B.D), 'walls', len(B.W), 'labels', len(B.L))

if __name__=='__main__':
    main()
