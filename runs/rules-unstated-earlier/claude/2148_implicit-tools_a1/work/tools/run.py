import sys, json
sys.path.insert(0,'/home/agent/work/tools')
import lib
from lib import *
P=dict(SN=-5.0, MSab=-0.5, NS=10.3)
for a in sys.argv[1:]:
    k,v=a.split('='); P[k]=float(v)
g=dict(P=P); g['__name__']='design'
exec(open('/home/agent/work/tools/design.py').read(), g)
W,L,D=g['W'],g['L'],g['D']
lay={"facade":0.3,
 "walls":[{"path":[list(Ri(p)) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=list(Ri(p)),type=ty,**({} if un is None else {'unit':un})) for p,ty,un in L],
 "doors":[{"at":list(Ri(p)),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(lay,open('/home/agent/work/layout.json','w'))
O,inner,cores,bands,geoms=build(lay)
from collections import defaultdict
area=defaultdict(float); used=set(); bad=[]
spaces=[]
for la in lay['labels']:
    pt=Point(la['at'])
    hit=[i for i,gm in enumerate(geoms) if gm.contains(pt)]
    if not hit: bad.append(('nolabelspace',la)); continue
    i=hit[0]
    if i in used: bad.append(('dup',la))
    used.add(i)
    spaces.append((la,geoms[i]))
    if la['type']!='balcony': area[la.get('unit','pub')]+=geoms[i].area
for i,gm in enumerate(geoms):
    if i not in used and gm.area>0.05: print('unlabeled',round(gm.area,2),[round(x,2) for x in R(gm.representative_point().coords[0])])
for b in bad: print(b)
for la,gm in spaces: print(la.get('unit','P'),la['type'],round(gm.area,2), 'minw~',round(2*gm.area/gm.length,2))
print({k:round(v,1) for k,v in area.items()})
# doors check: door point must be in a wall band, and touch two spaces
for dd in lay['doors']:
    pt=Point(dd['at'])
    inb=[i for i,b in enumerate(bands) if b.contains(pt)]
    near=[ (la['type'],la.get('unit')) for la,gm in spaces if gm.distance(pt)<0.2]
    if not inb or len(near)<2: print('door?',[round(x,2) for x in R(dd['at'])],dd['kind'],near, inb)
# render
cols={'living':(250,200,120),'kitchen':(240,150,90),'dining':(250,220,160),'bedroom':(150,190,240),'bathroom':(130,220,220),'corridor':(220,220,150),'storeroom':(180,180,180),'balcony':(170,230,150)}
from shapely import affinity
def rot(gm): return affinity.rotate(gm,-39.98,origin=(0,0))
layers=[(rot(O),(60,60,60))]
for la,gm in spaces:
    c=cols[la['type']]
    if 'unit' not in la: c=(255,255,255)
    layers.append((rot(gm),c))
for c in cores: layers.append((rot(c),(200,60,60)))
for dd in lay['doors']:
    pt=Point(dd['at']).buffer(dd['width']/2)
    layers.append((rot(pt).intersection(rot(unary_union(bands))) ,(255,0,255)))
b=rot(O).bounds
png('/home/agent/work/plan.png',layers,(b[0]-0.5,b[1]-0.5,b[2]+0.5,b[3]+0.5),scale=30)
# connectivity
import itertools
n=len(spaces)
adj=defaultdict(set)
zb=[unary_union([LineString(w['path']).buffer(0.01) for w in lay['walls'] if w['thickness']==0])]
for i,(la,gm) in enumerate(spaces):
    for j,(lb,gn) in enumerate(spaces):
        if i<j and gm.distance(gn)<0.01: adj[i].add(j); adj[j].add(i)  # open (zero wall)
for dd in lay['doors']:
    pt=Point(dd['at'])
    near=[i for i,(la,gm) in enumerate(spaces) if gm.distance(pt)<0.2]
    for i in near:
        for j in near:
            if i!=j: adj[i].add(j)
pub=[i for i,(la,gm) in enumerate(spaces) if 'unit' not in la]
seen=set(pub); st=list(pub)
while st:
    i=st.pop()
    for j in adj[i]:
        if j not in seen: seen.add(j); st.append(j)
for i,(la,gm) in enumerate(spaces):
    if i not in seen: print('UNREACHABLE',la)
# rooms touching other units / facade
fac=O.boundary.buffer(0.35)
for i,(la,gm) in enumerate(spaces):
    if la['type'] in ('living','bedroom') and not gm.intersects(fac): print('no facade',la)
for i in range(n):
    for j in adj[i]:
        a,b=spaces[i][0],spaces[j][0]
        if a.get('unit')!=b.get('unit') and 'unit' in a and 'unit' in b: print('cross-unit link',a,b)
for c in cores:
    for la,gm in spaces:
        if 'unit' in la and gm.distance(c)<0.02: print('touches core',la)
import numpy as np
for dd in lay['doors']:
    pt=np.array(dd['at'])
    best=None
    for w in lay['walls']:
        pts=np.array(w['path'])
        for a,b in zip(pts[:-1],pts[1:]):
            ls=LineString([a,b])
            if ls.distance(Point(pt))<1e-6+w['thickness']/2 and w['thickness']>0:
                best=(a,b,w['thickness'])
    if best is None: print('door no wall',dd); continue
    a,b,t=best; dv=(b-a)/np.linalg.norm(b-a); nv=np.array([-dv[1],dv[0]])
    res=[]
    for side in (1,-1):
        ids=set()
        for s_ in np.linspace(-dd['width']/2,dd['width']/2,9):
            q=Point(pt+dv*s_+nv*side*(t/2+0.04))
            hit=[i for i,(la,gm) in enumerate(spaces) if gm.contains(q)]
            ids.add(hit[0] if hit else None)
        res.append(ids)
    if any(len(r)!=1 or None in r for r in res): print('door fit problem',[round(x,2) for x in R(dd['at'])],[[spaces[i][0]['type'] if i is not None else None for i in r] for r in res])
