import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict

data = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) if isinstance(c['polygon'], list) else Polygon(c['polygon']['exterior'], c['polygon']['holes']) for c in data['cores']]
fac = L['facade']
INNER = OUT.buffer(-fac)
USABLE = INNER.difference(unary_union(CORES))

def wpoly(w):
    return LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)

walls = [wpoly(w) for w in L['walls'] if w['thickness'] > 0]
blocked = unary_union(walls)
free = USABLE.difference(blocked)
polys = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area > 0.05]

# labels
lab = {}; res = []
for lb in L['labels']:
    pt = Point(lb['at'])
    hit = [p for p in polys if p.contains(pt)]
    un = lb.get('unit')
    res.append((lb['type'], un, hit[0].area if hit else 0.0, hit[0] if hit else None))
    if hit: lab[id(hit[0])] = (lb['type'], un)

# wall-clear check for labels
badlab = []
for lb in L['labels']:
    pt = Point(lb['at'])
    if any(w.contains(pt) for w in walls) or not INNER.contains(pt):
        badlab.append(lb)
print('labels in wall/outside:', len(badlab))

net = defaultdict(float); rooms = defaultdict(lambda: defaultdict(int))
for ty, un, a, p in res:
    if un is not None:
        net[un] += a; rooms[un][ty] += 1
prog = {u['unit_index']: u for u in data['programme']}
print('unit areas:')
maxerr = 0
for un in sorted(prog):
    tgt = prog[un]['net_area']; e = 100*(net[un]-tgt)/tgt; maxerr = max(maxerr, abs(e))
    print('  U%2d %6.2f / %3d  %+5.1f%%' % (un, net[un], tgt, e))
print('total %.2f / 632 ; max err %.1f%%' % (sum(net.values()), maxerr))

# room counts
print('room counts:')
for un in sorted(prog):
    r = prog[un]['rooms']; need_bed = int(r-0.5)-1
    c = rooms[un]
    ok = c['living']>=1 and c['kitchen']>=1 and c['bedroom']>=need_bed and c['bathroom']>=1
    print('  U%2d %.1f living%d bed%d kit%d bath%d %s' % (un,r,c['living'],c['bedroom'],c['kitchen'],c['bathroom'],'OK' if ok else 'FAIL'))

# door adjacency
idx = {id(p): i for i,p in enumerate(polys)}
def door_sides(d):
    u,v = d['at']; pt = Point(u,v)
    best=None; bd=1e9
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dd=ls.distance(pt)
        if dd<bd: bd=dd; best=w
    if best is None or bd>0.3: return None
    pts=best['path']; t=best['thickness']
    segs=list(zip(pts[:-1],pts[1:]))
    sd=min(segs,key=lambda s:LineString(s).distance(pt))
    (x1,y1),(x2,y2)=sd; dx,dy=x2-x1,y2-y1; Ll=math.hypot(dx,dy) or 1
    nx,ny=-dy/Ll,dx/Ll; off=t/2+0.12
    a=Point(u+nx*off,v+ny*off); b=Point(u-nx*off,v-ny*off)
    pa=[p for p in polys if p.contains(a)]; pb=[p for p in polys if p.contains(b)]
    return (pa[0] if pa else None, pb[0] if pb else None)

adj=defaultdict(set); ent=defaultdict(list)
for d in L['doors']:
    s=door_sides(d)
    if s and s[0] is not None and s[1] is not None and s[0] is not s[1]:
        i,j=id(s[0]),id(s[1]); adj[i].add(j); adj[j].add(i)
    if d['kind']=='entrance' and s:
        for side in s:
            if side is not None and id(side) in lab:
                ty,un=lab[id(side)]
                if un is not None: ent[un].append(id(side))

# unit internal connectivity via room doors + entrance
print('connectivity:')
for un in sorted(prog):
    nodes=[id(p) for ty,uu,a,p in res if uu==un and p is not None]
    nodeset=set(nodes)
    if not nodes: print('  U%2d NO ROOMS'%un); continue
    # BFS among unit nodes using adj (room doors)
    seen={nodes[0]}; stack=[nodes[0]]
    while stack:
        x=stack.pop()
        for y in adj.get(x,()):
            if y in nodeset and y not in seen: seen.add(y); stack.append(y)
    internal_ok = len(seen)==len(nodeset)
    has_ent = un in ent
    print('  U%2d rooms%d internal_connected=%s entrance=%s' % (un,len(nodeset),internal_ok,has_ent))

# core clear: walls must not intrude into core interior (allow face walls)
intrude=0
for w in walls:
    for c in CORES:
        if w.intersection(c).area > 0.05:
            intrude+=1
print('wall-core intrusions >0.05m2:', intrude)
print('num walls', len(L['walls']), 'labels', len(L['labels']), 'doors', len(L['doors']))
