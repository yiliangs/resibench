import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from rot import to_uv, to_xy
d=json.load(open('in.json'))
FAC=0.35
OU=Polygon([ (u-20.84, v+22.75) for u,v in (to_uv(p) for p in d['outline'])])
CORES=[Polygon([(u-20.84,v+22.75) for u,v in (to_uv(p) for p in c['polygon']['exterior'])]) for c in d['cores']]
inner=OU.buffer(-FAC/2, join_style=2)
DM=0.25; IN=0.12; MID=0.3
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def D(at,w,kind='room'): doors.append((at,w,kind))

def half(m, unit4, unit3):
    # m: function mapping V
    f=lambda V: m(V)
    W([(-1,f(10.925)),(4.3,f(10.925))],DM)
    W([(4.3,f(13.765)),(4.3,f(9.4)),(7.915,f(9.4)),(7.915,f(10.925)),(14.5,f(10.925))],DM)
    W([(4.3,f(13.765)),(14.5,f(13.765))],DM)
    # unit4 (south)
    W([(4.3,f(-1)),(4.3,f(9.4))],IN)
    W([(-1,f(4.9)),(4.3,f(4.9))],IN)
    W([(-1,f(6.6)),(4.3,f(6.6))],IN)
    W([(6.3,f(4.9)),(6.3,f(9.4))],IN)
    W([(4.3,f(4.9)),(9.3,f(4.9))],0)
    W([(9.3,f(4.9)),(14.5,f(4.9))],IN)
    W([(9.3,f(4.9)),(9.3,f(10.925))],IN)
    W([(6.3,f(7.9)),(9.3,f(7.9))],IN)
    W([(9.3,f(8.7)),(14.5,f(8.7))],IN)
    u=unit4
    L((2.2,f(2.5)),'bedroom',u); L((2.2,f(5.75)),'bathroom',u); L((2.2,f(8.8)),'bedroom',u)
    L((5.3,f(7.0)),'corridor',u); L((8.0,f(2.7)),'living',u); L((7.8,f(6.4)),'kitchen',u)
    L((7.0,f(8.6)),'storeroom',u); L((11.2,f(6.8)),'bedroom',u); L((11.2,f(9.8)),'bathroom',u)
    L((6.0,f(11.8)),'corridor',None)
    D((5.3,f(9.4)),1.0,'entrance'); D((4.3,f(8.0)),0.9); D((4.3,f(5.75)),0.8); D((6.3,f(8.65)),0.8)
    D((4.3,f(3.5)),0.9); D((10.5,f(4.9)),0.9); D((11.0,f(8.7)),0.8)
    # unit3 (north of core)
    W([(-1,f(15.4)),(4.3,f(15.4))],IN)
    W([(-1,f(17.0)),(4.3,f(17.0))],IN)
    W([(4.3,f(13.765)),(4.3,f(17.0))],IN)
    W([(4.3,f(17.0)),(4.3,f(25))],0) if False else W([(4.3,f(17.0)),(4.3,f(20.9))],0)
    W([(7.3,f(13.765)),(7.3,f(17.0))],IN)
    W([(4.3,f(17.0)),(7.3,f(17.0))],0)
    W([(7.3,f(17.0)),(14.5,f(17.0))],IN)
    u=unit3
    L((2.2,f(13.0)),'bedroom',u); L((2.2,f(16.2)),'bathroom',u); L((5.8,f(15.4)),'corridor',u)
    L((10.0,f(15.4)),'bedroom',u); L((8.5,f(19.0)),'living',u); L((2.2,f(19.0)),'kitchen',u)
    D((5.8,f(13.765)),1.0,'entrance'); D((4.3,f(14.6)),0.9); D((4.3,f(16.2)),0.8); D((7.3,f(15.4)),0.9)

half(lambda V:V, 0, 2)
mp={10.925:30.865,13.765:28.015}
half(lambda V: mp.get(V, round(41.79-V,3)), 1, 3)
W([(-1,20.9),(14.5,20.9)],MID)

def clipw(path):
    ls=LineString(path)
    # extend ends handled by giving -1/14.5; clip to inner
    g=ls.intersection(inner)
    if g.geom_type=='LineString': return list(g.coords)
    # pick longest
    return list(max(g.geoms,key=lambda x:x.length).coords)

def X(p):
    u,v=p; return list(to_xy((u+20.84, v-22.75)))
out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
wgeom=[]
for p,t in walls:
    c=clipw(p)
    out["walls"].append({"path":[X(q) for q in c],"thickness":t})
    if t>0: wgeom.append(LineString(c).buffer(t/2,cap_style=2,join_style=2))
for at,typ,u in labels:
    l={"at":X(at),"type":typ}
    if u is not None: l["unit"]=u
    out["labels"].append(l)
for at,w,k in doors:
    out["doors"].append({"at":X(at),"width":w,"kind":k})
json.dump(out,open('layout.json','w'))
# estimate areas
wg=[LineString(clipw(p)).buffer(max(t/2,0.002),cap_style=2,join_style=2) for p,t in walls]
free=OU.buffer(-FAC,join_style=2).difference(unary_union(wg+CORES))
comps=list(free.geoms)
tot={}
for at,typ,u in labels:
    pt=Point(at)
    cell=[q for q in comps if q.buffer(0.003).contains(pt)]
    if not cell: print('nolabel cell',at,typ); continue
    a=cell[0].area
    print(u,typ,round(a,2))
    tot[u]=tot.get(u,0)+a
print({k:round(v,1) for k,v in tot.items()})
print('unlabeled', [round(q.area,2) for q in comps if not any(q.buffer(0.003).contains(Point(l[0])) for l in labels)])
