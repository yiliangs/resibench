import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import d
o=json.load(open('layout.json'))
out=Polygon(d['outline']); inner=out.buffer(-o['facade'],join_style=2)
cores=[]
for co in d['cores']:
    P=co['polygon']; P=Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P)
    cores.append(P)
CU=unary_union(cores)
wb=[]
for w in o['walls']:
    t=w['thickness']
    if t==0: wb.append(LineString(w['path']).buffer(0.002,cap_style=2,join_style=2))
    else: wb.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(wb)
free=inner.difference(WU).difference(CU)
parts=list(free.geoms)
print('pieces',len(parts))
used=set(); areas={}
for l in o['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(parts) if g.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i); a=parts[i].area
    areas.setdefault(l.get('unit'),[]).append((l['type'],round(a,1)))
for k,v in areas.items(): print(k,round(sum(a for _,a in v),1),v)
for i,g in enumerate(parts):
    if i not in used: print('unlabeled',round(g.area,3),g.representative_point())
# core overlaps
for w,b in zip(o['walls'],wb):
    ov=b.intersection(CU).area
    if ov>0.003: print('wall overlaps core',ov,w['path'][:2])
for dd in o['doors']:
    p=Point(dd['at']); dist=min(LineString(w['path']).distance(p) for w in o['walls'])
    if dist>0.03: print('door off wall',dd,dist)
import numpy as np
lab={}
for l in o['labels']:
    p=Point(l['at'])
    for i,g in enumerate(parts):
        if g.contains(p): lab[i]=(l['type'],l.get('unit'))
def space(pt):
    for i,g in enumerate(parts):
        if g.distance(Point(pt))<0.01 and i in lab: return i
    if CU.distance(Point(pt))<0.01: return 'core'
    return None
edges=[]
for dd in o['doors']:
    p=np.array(dd['at']); best=None
    for w in o['walls']:
        ls=LineString(w['path']); 
        if ls.distance(Point(p))<0.03 and w['thickness']>0: best=(w,ls)
    w,ls=best; s=ls.project(Point(p)); a=np.array(ls.interpolate(max(s-0.05,0)).coords[0]); b=np.array(ls.interpolate(s+0.05).coords[0])
    tdir=(b-a)/np.linalg.norm(b-a); n=np.array([-tdir[1],tdir[0]]); h=w['thickness']/2+0.1
    s1=space(p+n*h); s2=space(p-n*h)
    # check door span fully inside both spaces' wall face
    ok=all(space(p+n*h+tdir*k*dd['width']/2) ==s1 and space(p-n*h+tdir*k*dd['width']/2)==s2 for k in (-1,1))
    print(dd['kind'],lab.get(s1,s1),lab.get(s2,s2),'' if ok else 'SPAN!')
    edges.append((s1,s2))
import collections
adj=collections.defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
for i,g in enumerate(parts):
    if parts[i].area>0.003: pass
# open (0-wall) connections
for w in o['walls']:
    if w['thickness']==0:
        ls=LineString(w['path']); m=np.array(ls.interpolate(0.5,normalized=True).coords[0])
        c=np.array(w['path']); tdir=(c[1]-c[0])/np.linalg.norm(c[1]-c[0]); n=np.array([-tdir[1],tdir[0]])
        a,b=space(m+n*0.1),space(m-n*0.1); adj[a].add(b); adj[b].add(a)
seen={'core'}; st=['core']
corr=[i for i in lab if lab[i]==('corridor',None)]
for c in corr: adj['core'].add(c); adj[c].add('core')
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
print('unreachable',[lab[i] for i in lab if i not in seen])
