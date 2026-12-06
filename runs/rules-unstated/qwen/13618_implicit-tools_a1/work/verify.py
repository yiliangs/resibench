import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from collections import defaultdict

data = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
O = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]
CU = unary_union(CORES)
FAC = L['facade']
facade_band = O.difference(O.buffer(-FAC))
wb = unary_union([LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
                  if w['thickness'] > 0 else LineString(w['path']) for w in L['walls']])
free = O.difference(facade_band).difference(wb).difference(CU)
spaces = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 0.05]
print('spaces', len(spaces))

# labels clear of walls?
for lb in L['labels']:
    p = Point(lb['at'])
    if wb.contains(p) or facade_band.contains(p) or CU.contains(p):
        print('LABEL IN WALL', lb)
    if not O.contains(p):
        print('LABEL OUTSIDE', lb)

lab = []
for s in spaces:
    hits = [lb for lb in L['labels'] if s.contains(Point(lb['at']))]
    if len(hits) != 1:
        print('SPACE LABEL COUNT', len(hits), round(s.area, 2), [round(x, 2) for x in s.bounds])
    lab.append(hits[0] if hits else None)

net = defaultdict(float); cnt = defaultdict(lambda: defaultdict(int))
for s, lb in zip(spaces, lab):
    if lb is None: continue
    if lb.get('unit') is not None and lb['type'] != 'balcony':
        net[lb['unit']] += s.area
        cnt[lb['unit']][lb['type']] += 1
for u in sorted(net):
    tgt = data['programme'][u]['net_area']; rooms = data['programme'][u]['rooms']
    c = cnt[u]
    expect_bed = int(rooms - 0.5) - 1
    ok = c['living'] == 1 and c['bedroom'] == expect_bed and c['kitchen'] == 1
    print(f"unit{u} net {net[u]:6.1f} tgt {tgt} ({100*(net[u]-tgt)/tgt:+5.1f}%) rooms={dict(c)} countOK={ok}")
unused = sum(s.area for s, lb in zip(spaces, lab) if lb is None)
print('coverage %', round(100 * (1 - unused / O.area), 2))
print('max wall t', max(w['thickness'] for w in L['walls']), 'facade', FAC)
# core intrusion: wall bands must not intersect core interior
for i, c in enumerate(CORES):
    inter = wb.intersection(c).area
    if inter > 0.01: print('WALL IN CORE', i, round(inter, 3))

# connectivity: spaces adjacent via door or zero-thickness wall
def space_of(pt):
    for i, s in enumerate(spaces):
        if s.contains(pt): return i
    return None
adj = defaultdict(set)
for w in L['walls']:
    if w['thickness'] == 0:
        ls = LineString(w['path'])
        for d in (0.06, -0.06):
            pass
        # sample both sides along line
        n = ls.length
        for f in (0.2, 0.5, 0.8):
            p = ls.interpolate(f, normalized=True)
            dx, dy = ls.coords[-1][0]-ls.coords[0][0], ls.coords[-1][1]-ls.coords[0][1]
            ln = math.hypot(dx, dy); nx, ny = -dy/ln*0.08, dx/ln*0.08
            a = space_of(Point(p.x+nx, p.y+ny)); b = space_of(Point(p.x-nx, p.y-ny))
            if a is not None and b is not None: adj[a].add(b); adj[b].add(a)
for dr in L['doors']:
    p = Point(dr['at'])
    if not wb.contains(p):
        print('DOOR OFF WALL', dr); continue
    # find wall direction at door
    best = None
    for w in L['walls']:
        ls = LineString(w['path'])
        if ls.distance(p) < 0.02 and w['thickness'] > 0:
            best = ls; break
    if best is None:
        print('DOOR NO WALL', dr); continue
    q = best.interpolate(best.project(p))
    dx, dy = best.coords[-1][0]-best.coords[0][0], best.coords[-1][1]-best.coords[0][1]
    ln = math.hypot(dx, dy); nx, ny = -dy/ln*0.3, dx/ln*0.3
    a = space_of(Point(q.x+nx, q.y+ny)); b = space_of(Point(q.x-nx, q.y-ny))
    if a is None or b is None:
        print('DOOR SIDE MISSING', dr, a, b)
    else:
        adj[a].add(b); adj[b].add(a)

# per unit: all rooms connected to entrance space
for u in sorted(net):
    idxs = [i for i, lb in enumerate(lab) if lb and lb.get('unit') == u]
    ent = [i for i in idxs if any(dr['kind'] == 'entrance' and space_of(Point(dr['at'])) is not None for dr in [])]
    # entrance spaces: space touching an entrance door on unit side
    entset = set()
    for dr in L['doors']:
        if dr['kind'] != 'entrance': continue
        p = Point(dr['at'])
        for w in L['walls']:
            ls = LineString(w['path'])
            if ls.distance(p) < 0.02 and w['thickness'] > 0:
                q = ls.interpolate(ls.project(p))
                dx, dy = ls.coords[-1][0]-ls.coords[0][0], ls.coords[-1][1]-ls.coords[0][1]
                ln = math.hypot(dx, dy); nx, ny = -dy/ln*0.3, dx/ln*0.3
                for sgn in (1, -1):
                    i = space_of(Point(q.x+sgn*nx, q.y+sgn*ny))
                    if i is not None and lab[i] and lab[i].get('unit') == u: entset.add(i)
                break
    seen = set(entset); stack = list(entset)
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen and lab[y] and lab[y].get('unit') == u:
                seen.add(y); stack.append(y)
    missing = [i for i in idxs if i not in seen and lab[i]['type'] != 'balcony']
    print(f'unit{u} entrance spaces {len(entset)} unreachable rooms:',
          [(lab[i]['type'], round(spaces[i].area, 1)) for i in missing])
# public connectivity to stairs
pub = [i for i, lb in enumerate(lab) if lb and lb.get('unit') is None]
print('public spaces', [(round(spaces[i].area, 1)) for i in pub])
