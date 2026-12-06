from lay import *
from shapely.geometry import Point, LineString
def g(p): return [round(v,2) for v in toG(p)]
G={"facade":0.3,
 "walls":[{"path":[g(p) for p in w["path"]],"thickness":w["thickness"]} for w in walls],
 "labels":[dict(l,at=g(l["at"])) for l in labels],
 "doors":[dict(d,at=g(d["at"])) for d in doors]}
json.dump(G,open('layout.json','w'))
print("GLOBAL")
regs=report(G,local=False)
P,inner,Wl,C,_=build(G,local=False)
from shapely.ops import unary_union
cu=unary_union(C)
def regof(pt):
    for i,r in enumerate(regs):
        if r.contains(Point(pt)): return i
    return None
lab={}
for i,r in enumerate(regs):
    for l in G['labels']:
        if r.contains(Point(l['at'])): lab[i]=(l['type'],l.get('unit'))
for i,r in enumerate(regs):
    if i in lab and r.distance(cu)<0.05 and lab[i][1] is not None: print("UNIT TOUCHES CORE",lab[i])
# doors
import math
for d in G['doors']:
    x,y=d['at']; best=None
    for w in G['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dd=ls.distance(Point(x,y))
        if best is None or dd<best[0]: best=(dd,w)
    dd,w=best; ls=LineString(w['path'])
    s=ls.project(Point(x,y)); p1=ls.interpolate(max(s-0.01,0)); p2=ls.interpolate(min(s+0.01,ls.length))
    tx,ty=p2.x-p1.x,p2.y-p1.y; n=math.hypot(tx,ty); tx/=n; ty/=n; nx,ny=-ty,tx
    sides=[]
    for sg in (1,-1):
        rs=set()
        for a in (-d['width']/2+0.02,0,d['width']/2-0.02):
            o=w['thickness']/2+0.05
            pt=(x+tx*a+sg*nx*o, y+ty*a+sg*ny*o); rs.add(lab.get(regof(pt),'NONE/'+str(regof(pt))))
        sides.append(rs)
    print(d['kind'],round(dd,3),sides)
