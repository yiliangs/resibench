import json,sys,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
sys.path.insert(0,'/home/agent/work/tools')
from geo import d,corepolys,L
lay=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
O=Polygon(d['outline']); f=lay['facade']
inner=O.buffer(-f,join_style=2)
wallgeoms=[]
for w in lay['walls']:
    t=w['thickness']; p=w['path']
    ls=LineString(p)
    wallgeoms.append(ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2))
WU=unary_union(wallgeoms)
cores=unary_union([p for _,p in corepolys()])
space=inner.difference(WU).difference(cores)
polys=list(space.geoms) if space.geom_type=='MultiPolygon' else [space]
labs=lay['labels']
assign={}
for i,lb in enumerate(labs):
    P=Point(lb['at']); hit=[j for j,g in enumerate(polys) if g.contains(P)]
    if not hit: print('LABEL NOT IN SPACE',lb)
    for j in hit: assign.setdefault(j,[]).append(i)
units={}
for j,g in enumerate(polys):
    if j not in assign:
        if g.area>0.05: print('unlabelled',round(g.area,2),[round(c,2) for c in L(g.representative_point().coords[0])])
        continue
    if len(assign[j])>1: print('MULTI labels',[labs[i] for i in assign[j]])
    lb=labs[assign[j][0]]; u=lb.get('unit')
    units.setdefault(u,[]).append((lb['type'],round(g.area,2)))
tot=0
for u in sorted(units,key=lambda x:(x is None,x)):
    a=sum(x[1] for x in units[u]); 
    tgt=d['programme'][u]['net_area'] if u is not None else None
    print(u,round(a,1),tgt, '' if tgt is None else f"{100*(a/tgt-1):+.1f}%", units[u])
# doors
def spaceat(pt):
    for j,g in enumerate(polys):
        if g.distance(Point(pt))<1e-6 and g.contains(Point(pt)): return j
    return None
for dr in lay['doors']:
    P=Point(dr['at'])
    best=None
    for w in lay['walls']:
        ls=LineString(w['path']); dd=ls.distance(P)
        if best is None or dd<best[0]: best=(dd,w)
    dd,w=best; ls=LineString(w['path'])
    s=ls.project(P); a=ls.interpolate(max(s-0.05,0)); b=ls.interpolate(min(s+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=w['thickness']/2+0.06
    sides=[]
    for sg in (1,-1):
        q=(P.x+sg*nx*off,P.y+sg*ny*off)
        j=None
        for k,g in enumerate(polys):
            if g.contains(Point(q)): j=k
        if j is None:
            sides.append('CORE' if cores.buffer(0.05).contains(Point(q)) else 'NONE')
        elif j in assign:
            lb=labs[assign[j][0]]; sides.append(f"{lb.get('unit')}:{lb['type']}")
        else: sides.append('unlab')
    # door span check: check along wall both sides over width
    ok=True
    for frac in (-0.45,0.45):
        for sg in (1,-1):
            q=(P.x+dx/n*frac*dr['width']+sg*nx*off,P.y+dy/n*frac*dr['width']+sg*ny*off)
            if not any(g.contains(Point(q)) for g in polys) and not cores.buffer(0.05).contains(Point(q)): ok=False
    print('door',dr['kind'],[round(c,2) for c in L(dr['at'])],dd>0.02 and 'OFFWALL' or '',sides,'' if ok else 'SPAN?')
# --- core contact and connectivity
print('--- core contacts')
for t,cp in corepolys():
    for j,g in enumerate(polys):
        if g.distance(cp)<0.005 and j in assign:
            lb=labs[assign[j][0]]
            if lb.get('unit') is not None: print('UNIT TOUCHES CORE',t,lb)
import itertools
adj={j:set() for j in range(len(polys))}
for i,k in itertools.combinations(range(len(polys)),2):
    if polys[i].distance(polys[k])<0.003:
        inter=polys[i].buffer(0.003).intersection(polys[k].buffer(0.003))
        if inter.area>0.003*0.5: adj[i].add(k); adj[k].add(i)
stairdoor=[]
def idx(pt):
    for k,g in enumerate(polys):
        if g.contains(Point(pt)): return k
for dr in lay['doors']:
    P=Point(dr['at'])
    w=min(lay['walls'],key=lambda w:LineString(w['path']).distance(P)); ls=LineString(w['path'])
    s=ls.project(P); a=ls.interpolate(max(s-0.05,0)); b=ls.interpolate(min(s+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n; off=w['thickness']/2+0.06
    i1=idx((P.x+nx*off,P.y+ny*off)); i2=idx((P.x-nx*off,P.y-ny*off))
    if i1 is not None and i2 is not None: adj[i1].add(i2); adj[i2].add(i1)
    elif dr['kind']=='entrance':
        k=i1 if i1 is not None else i2
        if k is not None: stairdoor.append(k)
pub=[j for j in assign if labs[assign[j][0]].get('unit') is None]+stairdoor
seen=set(pub); st=list(pub)
while st:
    j=st.pop()
    for k in adj[j]:
        if k not in seen: seen.add(k); st.append(k)
for j in assign:
    if j not in seen: print('UNREACHABLE',labs[assign[j][0]])
# windows: facade contact length
band=O.difference(inner)
for j in assign:
    lb=labs[assign[j][0]]
    if lb['type'] in ('bedroom','living'):
        ln=polys[j].buffer(0.02).intersection(band).area/0.02
        if ln<1.5: print('LOW FACADE',lb['type'],lb.get('unit'),round(ln,2))
