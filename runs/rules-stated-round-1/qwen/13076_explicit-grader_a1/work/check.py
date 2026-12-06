from geom import *
from design import W, L, D
import math, itertools
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union

polys, solid = spaces(W)

# assign labels
rooms = []
for p in polys:
    hits = [l for l in L if p.contains(Point(l['at']))]
    if len(hits) != 1:
        print('LABEL PROBLEM', len(hits), p.bounds)
    l = hits[0]
    rooms.append({'poly': p, 'type': l['type'], 'unit': l.get('unit'), 'area': p.area})

for l in L:
    if not any(p.contains(Point(l['at'])) for p in polys):
        print('LABEL IN WALL', l)

def minrect(p):
    try:
        r = p.minimum_rotated_rectangle
    except Exception:
        r = p.envelope
    c = list(r.exterior.coords)
    a = math.dist(c[0], c[1]); b = math.dist(c[1], c[2])
    return min(a,b), max(a,b), r

# door adjacency
def door_rect(d):
    x,y = d['at']; w = d['width']
    # find wall thickness
    t = 0.3
    for wl in W:
        ls = LineString(wl['path'])
        if ls.distance(Point(x,y)) < 0.02:
            t = max(wl['thickness'], 0.05); break
    if d['orient']=='h':
        return box(x-w/2, y-(t/2+0.06), x+w/2, y+(t/2+0.06))
    return box(x-(t/2+0.06), y-w/2, x+(t/2+0.06), y+w/2)

adj = {i:set() for i in range(len(rooms))}
for d in D:
    r = door_rect(d)
    touch = [i for i,rm in enumerate(rooms) if rm['poly'].intersection(r).area > 0.02]
    print('door', d['at'], d['kind'], '->', [(rooms[i]['type'], rooms[i]['unit']) for i in touch])
    for a,b in itertools.combinations(touch,2):
        adj[a].add(b); adj[b].add(a)

print()
tot = {}
for rm in rooms:
    tot[rm['unit']] = tot.get(rm['unit'],0)+rm['area']
print('unit net areas', {k:round(v,2) for k,v in tot.items()})

for u,prog in [(0,95),(1,110)]:
    rs = [r for r in rooms if r['unit']==u]
    n = sum(1 for r in rs if r['type'] in ('bedroom','living')) + 0.5*sum(1 for r in rs if r['type']=='kitchen')
    print('unit',u,'rooms',n,'area',round(tot[u],2),'target',prog,'ok',abs(tot[u]-prog)<=0.1*prog)

print()
for i,rm in enumerate(rooms):
    p = rm['poly']; s,l,rect = minrect(p)
    msg = f"{rm['type']:9s} u{rm['unit']} area={p.area:6.2f} rect={s:.2f}x{l:.2f} ratio={s/l:.3f} fill={p.area/rect.area:.3f}"
    if rm['type'] in ('bedroom','living') and s/l < 0.37: msg += '  **R14 FAIL**'
    if rm['type']=='kitchen' and p.area/rect.area < 0.759: msg += '  **R20 FAIL**'
    if rm['type']=='kitchen' and l/s > 2.0: msg += '  **R28 ratio**'
    if rm['type'] in ('bedroom','living') and p.area < 10: msg += '  **R12 FAIL**'
    # angles
    cs = list(p.exterior.coords)[:-1]
    minang = 360
    n=len(cs)
    for k in range(n):
        a,b,c = cs[(k-1)%n], cs[k], cs[(k+1)%n]
        v1 = (a[0]-b[0], a[1]-b[1]); v2=(c[0]-b[0], c[1]-b[1])
        ang = math.degrees(abs(math.atan2(v1[0]*v2[1]-v1[1]*v2[0], v1[0]*v2[0]+v1[1]*v2[1])))
        # interior angle: determine orientation
        minang = min(minang, ang if ang>0 else 360-ang)
    if rm['type'] in ('bedroom','living','kitchen'):
        msg += f' minang~{minang:.1f}'
    print(msg)

print()
# facade adjacency for bedrooms/living
for i,rm in enumerate(rooms):
    if rm['type'] not in ('bedroom','living'): continue
    p = rm['poly']
    fac = p.boundary.intersection(BAND.buffer(0.02))
    print(rm['type'], rm['unit'], 'facade len', round(fac.length,2), 'need', round(p.area/10/1.4,2))

print()
# demising distances
u0 = unary_union([r['poly'] for r in rooms if r['unit']==0])
u1 = unary_union([r['poly'] for r in rooms if r['unit']==1])
print('u0-u1 dist', round(u0.distance(u1),4))
for c,name in zip(CORES,['elev','shaft','stair']):
    print('u0-',name, round(u0.distance(c),4), ' u1-',name, round(u1.distance(c),4))
print('u0 connected', u0.geom_type, 'u1', u1.geom_type)

# connectivity through doors
for u in (0,1):
    idx = [i for i,r in enumerate(rooms) if r['unit']==u]
    seen={idx[0]}; stack=[idx[0]]
    while stack:
        a=stack.pop()
        for b in adj[a]:
            if b in idx and b not in seen:
                seen.add(b); stack.append(b)
    print('unit',u,'door-connected', len(seen),'of',len(idx))
