import json, math, collections
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline']); CORES = [Polygon(c['polygon']) for c in D['cores']]
FAC = L['facade']
inner = OUT.buffer(-FAC, join_style=2)
bands = []
for w in L['walls']:
    ls = LineString(w['path'])
    bands.append(ls.buffer(max(w['thickness'], 0.001)/2.0, cap_style=2, join_style=2))
wb = unary_union(bands)
free = inner.difference(wb).difference(unary_union(CORES))
polys = sorted([p for p in (free.geoms if hasattr(free,'geoms') else [free]) if p.area > 0.02], key=lambda p:-p.area)
print('spaces:', len(polys), 'total %.2f' % sum(p.area for p in polys))
labels = []
for lab in L['labels']:
    p = Point(lab['at'])
    hit = [i for i,r in enumerate(polys) if r.contains(p)]
    if len(hit)!=1:
        print('LABEL PROBLEM', lab, hit)
    labels.append((lab, hit[0] if hit else None))
seen = collections.Counter(i for _,i in labels)
for i,r in enumerate(polys):
    if seen[i]==0: print('UNLABELLED space area %.3f at %s' % (r.area, r.centroid.coords[0]))
    if seen[i]>1: print('DUPLICATE LABEL', i)
net = {0:0.0,1:0.0}; rooms={0:[],1:[]}
for lab,i in labels:
    if i is None: continue
    a = polys[i].area
    if 'unit' in lab:
        rooms[lab['unit']].append((lab['type'], round(a,2)))
        if lab['type']!='balcony': net[lab['unit']]+=a
    else:
        print('public %-9s %.2f' % (lab['type'], a))
for u in (0,1):
    tgt = D['programme'][u]['net_area']; rc = D['programme'][u]['rooms']
    n = sum(1 for t,_ in rooms[u] if t in ('living','bedroom')) + 0.5*sum(1 for t,_ in rooms[u] if t=='kitchen')
    print('unit %d net %.2f / %d  (%.2f%%)  rooms %.1f / %.1f' % (u, net[u], tgt, 100*(net[u]-tgt)/tgt, n, rc))
    print('   ', sorted(rooms[u]))
# core enclosure
for i,c in enumerate(CORES):
    ring = c.buffer(0.015).difference(c).difference(wb).difference(OUT.difference(inner))
    if ring.area > 0.002: print('CORE %d (%s) exposed %.4f' % (i, D['cores'][i]['type'], ring.area))
# overlap of walls with cores is fine; check rooms do not intersect cores
for i,r in enumerate(polys):
    for j,c in enumerate(CORES):
        if r.intersection(c).area > 1e-6: print('ROOM %d overlaps CORE %d' % (i,j))
# doors
def near_wall(p):
    best=None
    for w in L['walls']:
        ls=LineString(w['path']); d=ls.distance(Point(p))
        if best is None or d<best[0]: best=(d,w)
    return best
adj=collections.defaultdict(set)
for dr in L['doors']:
    p=np.array(dr['at']); d,w = near_wall(p)
    if d>0.03: print('DOOR off wall %.3f' % d, dr)
    ls=LineString(w['path'])
    # local direction
    cs=list(ls.coords); k=min(range(len(cs)-1), key=lambda k: LineString([cs[k],cs[k+1]]).distance(Point(p)))
    a=np.array(cs[k]); b=np.array(cs[k+1]); dv=(b-a)/np.linalg.norm(b-a); n=np.array([-dv[1],dv[0]])
    th=w['thickness']
    sides=[]
    for sgn in (1,-1):
        hits=[]
        for off in (-dr['width']/2+0.05, 0, dr['width']/2-0.05):
            q=Point(p+dv*off+n*sgn*(th/2+0.05))
            h=[i for i,r in enumerate(polys) if r.contains(q)]
            if not h:
                hc=[j for j,c in enumerate(CORES) if c.buffer(0.06).contains(q)]
                hits.append('CORE%d'%hc[0] if hc else 'VOID')
            else: hits.append(h[0])
        sides.append(set(hits))
    if len(sides[0])!=1 or len(sides[1])!=1:
        print('DOOR inconsistent sides', dr, sides)
    A=list(sides[0])[0]; B=list(sides[1])[0]
    adj[A].add(B); adj[B].add(A)
    print('door %-9s w%.2f  %s <-> %s' % (dr['kind'], dr['width'], A, B))
# reachability from staircase core index 3
seen=set(); st=[ 'CORE3' ]
while st:
    x=st.pop()
    if x in seen: continue
    seen.add(x); st+=list(adj[x]-seen)
for lab,i in labels:
    if i not in seen: print('UNREACHABLE', lab)
# facade contact for habitable rooms
fac = OUT.difference(inner)
for lab,i in labels:
    if i is None: continue
    if lab['type'] in ('living','bedroom','kitchen'):
        c = polys[i].boundary.intersection(fac.buffer(0.02)).length
        print('window %-9s u%s facade contact %.2f m' % (lab['type'], lab.get('unit'), c))
        if c < 1.0: print('  !! insufficient facade')
json.dump({'ok':True}, open('/home/agent/work/_v.json','w'))
