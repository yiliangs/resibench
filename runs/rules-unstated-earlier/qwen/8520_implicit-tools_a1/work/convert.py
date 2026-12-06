import json, sys
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]

def wall_poly(w):
    t = w['thickness']
    if t == 0:
        return None
    ls = LineString(w['path'])
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def door_rect(d, walls):
    # find wall whose centreline contains point; orient along it
    p = Point(d['at'])
    best = None
    for w in walls:
        if w['thickness'] == 0:
            continue
        ls = LineString(w['path'])
        if ls.distance(p) < w['thickness']/2 + 0.02:
            best = w; break
    if best is None:
        return None
    ls = LineString(best['path'])
    # local direction: project point, find segment
    coords = list(ls.coords)
    seg_dir = (1,0)
    for i in range(len(coords)-1):
        a = coords[i]; b = coords[i+1]
        seg = LineString([a,b])
        if seg.distance(p) < best['thickness']/2 + 0.02:
            dx = b[0]-a[0]; dy = b[1]-a[1]
            L = (dx*dx+dy*dy)**0.5
            seg_dir = (dx/L, dy/L); break
    w = d['width']; t = best['thickness']
    cx, cy = d['at']
    dx, dy = seg_dir
    # rectangle along wall
    hw = w/2; ht = t/2 + 0.01
    pts = [(cx+dx*hw-dy*ht, cy+dy*hw+dx*ht),
           (cx+dx*hw+dy*ht, cy+dy*hw-dx*ht),
           (cx-dx*hw+dy*ht, cy-dy*hw-dx*ht),
           (cx-dx*hw-dy*ht, cy-dy*hw+dx*ht)]
    return Polygon(pts)

def build(spec, cut_doors=True):
    facade = spec['facade']
    interior = OUTLINE.buffer(-facade, join_style=2)
    walls = spec['walls']
    wp = [wall_poly(w) for w in walls]
    wp = [p for p in wp if p is not None]
    wall_union = unary_union(wp) if wp else Polygon()
    core_union = unary_union(CORES)
    obstacles = unary_union([wall_union, core_union])
    if cut_doors and spec.get('doors'):
        cuts = [door_rect(d, walls) for d in spec['doors']]
        cuts = [c for c in cuts if c is not None]
        if cuts:
            obstacles = obstacles.difference(unary_union(cuts))
    free = interior.difference(obstacles)
    polys = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 0.05]
    return polys, interior, wall_union

def label_polys(spec):
    polys, interior, wu = build(spec, cut_doors=False)
    res = []
    for lab in spec['labels']:
        pt = Point(lab['at'])
        hit = None
        for poly in polys:
            if poly.contains(pt):
                hit = poly; break
        res.append((lab, hit))
    return res, polys

def report(spec):
    res, polys = label_polys(spec)
    nets = {}
    counts = {}
    print('--- rooms ---')
    for lab, poly in res:
        if poly is None:
            print('UNLABELED POINT', lab); continue
        u = lab.get('unit')
        a = poly.area
        print(f"unit {u} {lab['type']:10s} {a:6.2f}  at {lab['at']}")
        if u is not None:
            nets[u] = nets.get(u,0)+a
            counts.setdefault(u,{}).setdefault(lab['type'],0)
            counts[u][lab['type']] += 1
    print('--- unit nets ---')
    for p in DATA['programme']:
        u = p['unit_index']; tgt = p['net_area']
        got = nets.get(u,0)
        print(f"unit {u}: net {got:6.2f} target {tgt}  dev {100*(got-tgt)/tgt:+5.1f}%  rooms {counts.get(u,{})}")
    # unused
    labeled = unary_union([poly for _,poly in res if poly is not None])
    unused = polys
    ua = sum(p.area for p in polys if not labeled.contains(p.representative_point()))
    print('unused area ~', round(ua,2))
    return nets

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    report(spec)
