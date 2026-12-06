from inp import *
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import json
FAC=0.43
O=Polygon(OUT)
MID=O.buffer(-FAC/2,join_style=2)
INNER=O.buffer(-FAC,join_style=2)
AA=math.atan2(0.84,2.46); AB=math.atan2(7.32,13.71)
def G(p,fr): a=AA if fr=='A' else AB; return rot(p,a)
def L(p,fr): a=AA if fr=='A' else AB; return rot(p,-a)
cores=[Polygon(c['polygon']) for c in CORES]
walls=[];labels=[];doors=[]
# core rings
st=[0,3,5,6,1,4]  # staircase cluster indices: staircase, shafts adjacent
TC=0.25
clus=unary_union([cores[i].buffer(TC/2,join_style=2) for i in [6,3,5]])
def ring(poly,t):
    r=poly.exterior.simplify(0.01)
    pts=[[round(x,2),round(y,2)] for x,y in r.coords]
    walls.append({"path":pts,"thickness":t})
r=clus.exterior.simplify(0.01)
from shapely.geometry import box
vb=Polygon([G(p,'A') for p in [(16.2,3.08),(19.6,3.08),(19.6,7.9),(16.2,7.9)]])
pr=r.difference(vb)
from shapely.ops import linemerge
pr=linemerge(pr) if pr.geom_type=='MultiLineString' else pr
for g in getattr(pr,'geoms',[pr]):
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in g.coords],"thickness":TC})
targets=[MID.exterior, clus.exterior]
for i in [0,1,2,4,7,8]:
    b=cores[i].buffer(0.05,join_style=2); ring(b,0.1); targets.append(b.exterior)
TL=unary_union(targets)
def extend(p,q):
    # extend from q in direction q-p until hitting TL (first hit beyond q)
    dx,dy=q[0]-p[0],q[1]-p[1]; n=math.hypot(dx,dy); dx/=n;dy/=n
    ray=LineString([q,(q[0]+dx*30,q[1]+dy*30)])
    x=ray.intersection(TL)
    pts=[g for g in getattr(x,'geoms',[x]) if not g.is_empty]
    cand=[]
    for g in pts:
        for c in g.coords: cand.append(c)
    cand=[c for c in cand if math.hypot(c[0]-q[0],c[1]-q[1])>1e-6]
    c=min(cand,key=lambda c:math.hypot(c[0]-q[0],c[1]-q[1]))
    return c
def W(fr,pts,t=0.1,s=False,e=False):
    g=[G(p,fr) for p in pts]
    if s: g[0]=extend(g[1],g[0]) if False else extend(g[1],g[0])
    if e: g[-1]=extend(g[-2],g[-1])
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in g],"thickness":t})
def Wx(fr,y,x0,x1,t=0.1,s=False,e=False): W(fr,[(x0,y),(x1,y)],t,s,e)
def Wy(fr,x,y0,y1,t=0.1,s=False,e=False): W(fr,[(x,y0),(x,y1)],t,s,e)
def lab(fr,p,typ,u=None):
    g=G(p,fr); d={"at":[round(g[0],2),round(g[1],2)],"type":typ}
    if u is not None: d["unit"]=u
    labels.append(d)
def door(fr,p,w=0.8,kind="room"):
    g=G(p,fr); doors.append({"at":[round(g[0],2),round(g[1],2)],"width":w,"kind":kind})
exec(open('plan.py').read())
out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
