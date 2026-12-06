import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict, deque

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]
fac = lay['facade']
fb = OUT.difference(OUT.buffer(-fac))
wp = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2) for w in lay['walls'] if w['thickness'] > 0]
wu = unary_union(wp)
cu = unary_union(CORES)
free = OUT.difference(fb).difference(wu).difference(cu)
comps = sorted([g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area > 0.02], key=lambda g:-g.area)

def comp_at(p):
    for i,g in enumerate(comps):
        if g.covers(Point(p)): return i
    return None

# labels
ua = defaultdict(float); rooms=[]; unl=0
for l in lay['labels']:
    i = comp_at(l['at'])
    if i is None: print('LABEL LOST', l); continue
    rooms.append((l['type'], l.get('unit'), round(comps[i].area,2)))
    if l.get('unit') is not None and l['type']!='balcony': ua[l['unit']] += comps[i].area
for i,g in enumerate(comps):
    if not any(comp_at(l['at'])==i for l in lay['labels']): unl += g.area
print('WORLD-COORD CHECK')
print('net areas', {k:round(v,2) for k,v in sorted(ua.items())}, 'targets 0:99 1:82 2:81 3:99')
print('coverage %.4f' % (1-unl/OUT.area))
print('max thickness', max(w['thickness'] for w in lay['walls']), 'facade', fac)
# decimals
mx = max(abs(c*100-round(c*100)) for w in lay['walls'] for p in w['path'] for c in p)
mx = max(mx, max(abs(c*100-round(c*100)) for l in lay['labels'] for c in l['at']))
mx = max(mx, max(abs(c*100-round(c*100)) for d in lay['doors'] for c in d['at']))
print('max decimal excess', mx)
# doors + connectivity
edges=[]
for d in lay['doors']:
    p=Point(d['at']); best=None; bd=1e9
    for w in lay['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path']); dist=ls.distance(p)
        if dist < w['thickness']/2+0.03 and dist<bd: best=w; bd=dist
    if best is None: print('DOOR LOST', d); continue
    ls=LineString(best['path']); t=ls.project(p)
    a=np.array(ls.interpolate(max(0,t-0.01)).coords[0]); b=np.array(ls.interpolate(min(ls.length,t+0.01)).coords[0])
    dv=b-a; dv/=np.linalg.norm(dv); n=np.array([-dv[1],dv[0]]); off=best['thickness']/2+0.06
    pa=np.array(d['at'])+n*off; pb=np.array(d['at'])-n*off
    ca=comp_at(pa); cb=comp_at(pb)
    ka='core' if any(c.covers(Point(pa)) for c in CORES) else ca
    kb='core' if any(c.covers(Point(pb)) for c in CORES) else cb
    edges.append((d,ka,kb))
adj=defaultdict(set)
for d,ka,kb in edges:
    if isinstance(ka,int) and isinstance(kb,int): adj[ka].add(kb); adj[kb].add(ka)
for unit in range(4):
    rs=[i for i,g in enumerate(comps) if any(l.get('unit')==unit and comp_at(l['at'])==i for l in lay['labels'])]
    start=None; pub=False
    for d,ka,kb in edges:
        if d['kind']!='entrance': continue
        if isinstance(ka,int) and ka in rs: start,other=ka,kb
        elif isinstance(kb,int) and kb in rs: start,other=kb,ka
        else: continue
        pub = (other=='core') or (isinstance(other,int) and any(l.get('unit') is None and comp_at(l['at'])==other for l in lay['labels']))
        break
    seen={start}; q=deque([start])
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y not in seen and y in rs: seen.add(y); q.append(y)
    print('unit',unit,'rooms',len(rs),'reachable',len(seen),'entrance->public',pub)
# room type counts
cnt=defaultdict(lambda: defaultdict(int))
for t,u,a in rooms:
    if u is not None: cnt[u][t]+=1
for u in range(4):
    c=cnt[u]; swiss=c['living']+c['bedroom']+0.5*c['kitchen']+c.get('dining',0)
    print('unit',u,'swiss rooms',swiss, dict(c))
