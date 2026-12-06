import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity
from geom import INPUT, outline, to_frame, to_world

def check(layout, verbose=True):
    fac = layout['facade']
    inner = outline.buffer(-fac, join_style=2)
    cores = unary_union([Polygon(c['polygon']) for c in INPUT['cores']])
    # wall bands
    bands = []
    for w in layout['walls']:
        ls = LineString(w['path'])
        bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    wallunion = unary_union(bands)
    # door openings: remove a width x thickness rect from wall union at door point
    doorcuts = []
    for dr in layout['doors']:
        p = Point(dr['at'])
        # find nearest wall to get orientation
        best = None; bd = 1e9
        for w in layout['walls']:
            ls = LineString(w['path'])
            dd = ls.distance(p)
            if dd < bd:
                bd = dd; best = w
        if best is None: continue
        ls = LineString(best['path'])
        # local direction
        proj = ls.project(p)
        eps = 0.05
        p0 = ls.interpolate(max(0, proj-eps)); p1 = ls.interpolate(min(ls.length, proj+eps))
        dx, dy = p1.x-p0.x, p1.y-p0.y
        L = math.hypot(dx, dy) or 1
        ux, uy = dx/L, dy/L
        # opening rect along wall
        hw = dr['width']/2; ht = best['thickness']/2 + 0.02
        cx, cy = p.x, p.y
        rect = Polygon([(cx-ux*hw-uy*ht, cy-uy*hw+ux*ht),
                        (cx+ux*hw-uy*ht, cy+uy*hw+ux*ht),
                        (cx+ux*hw+uy*ht, cy+uy*hw-ux*ht),
                        (cx-ux*hw+uy*ht, cy-uy*hw-ux*ht)])
        doorcuts.append(rect)
    wallsolid = wallunion
    occupied = unary_union([wallsolid, cores])
    free = inner.difference(occupied)
    rooms = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 0.02]
    # assign labels
    labels = layout['labels']
    labpolys = []
    for lb in labels:
        pt = Point(lb['at'])
        hit = None
        for r in rooms:
            if r.contains(pt):
                hit = r; break
        labpolys.append((lb, hit))
    # map room -> label (a room may contain multiple labels -> split? report)
    from collections import defaultdict
    room_labels = defaultdict(list)
    unmatched = []
    for lb, r in labpolys:
        if r is None:
            unmatched.append(lb)
        else:
            room_labels[id(r)].append((lb, r))
    unit_net = defaultdict(float)
    coverage_labeled = 0.0
    unlabeled = []
    room_by_id = {id(r): r for r in rooms}
    for r in rooms:
        ls = room_labels.get(id(r), [])
        if not ls:
            unlabeled.append(r)
            continue
        # if multiple labels in one room, area counted once per distinct unit/type? count whole room to first label unit
        types = set(l['type'] for l,_ in ls)
        units = set(l.get('unit') for l,_ in ls)
        coverage_labeled += r.area
        if len(units) == 1 and None not in units:
            u = list(units)[0]
            if 'balcony' not in types:
                unit_net[u] += r.area
        elif len(units) > 1:
            # ambiguous: split equally (flag)
            for u in units:
                if u is not None and 'balcony' not in types:
                    unit_net[u] += r.area/len(units)
    walls_area = wallsolid.intersection(outline).area
    cores_area = cores.intersection(outline).area
    facade_area = outline.area - inner.area
    covered = coverage_labeled + walls_area + cores_area + facade_area
    cov_pct = covered/outline.area*100
    unused = outline.area - covered
    if verbose:
        print(f'facade {fac}  plate {outline.area:.1f}')
        print(f'coverage {cov_pct:.2f}%  unused {unused:.2f} m2')
        print(f'unlabeled rooms: {len(unlabeled)} area {sum(r.area for r in unlabeled):.2f}')
        for r in sorted(unlabeled, key=lambda r:-r.area)[:12]:
            c = to_frame(r.centroid.coords[0])
            print(f'   unused {r.area:6.2f} at frame ({c[0]:.1f},{c[1]:.1f})')
        print('unmatched labels:', [(l['type'],l.get('unit'),l['at']) for l in unmatched])
        print('--- unit net areas ---')
        tot = 0
        for u in INPUT['programme']:
            i = u['unit_index']; tgt = u['net_area']; got = unit_net.get(i,0)
            tot += got
            print(f'unit {i:2d} rooms {u["rooms"]}  target {tgt:5.1f}  got {got:6.2f}  {got/tgt*100:5.1f}%')
        print(f'TOTAL net {tot:.1f} / 632')
        # multi-label rooms
        for rid, ls in room_labels.items():
            if len(ls) > 1:
                us = set(l.get('unit') for l,_ in ls)
                ts = set(l['type'] for l,_ in ls)
                if len(us) > 1 or len(ts) > 1:
                    print('MULTI-LABEL room area', room_by_id[rid].area, ts, us)
    return cov_pct, unit_net, unused

if __name__ == '__main__':
    check(json.load(open('/home/agent/work/layout.json')))
