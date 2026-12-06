import json,math,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
exec(open('geo.py').read().split('for p in O')[0])
def toW(p): x,y=p; return [round(x*ca-y*sa,2), round(x*sa+y*ca,2)]
def toLf(p): x,y=p; return (x*ca+y*sa, -x*sa+y*ca)
F=0.35
# north outer y by x
def Nm(x):
    o = 6.54 if x<11.88 else 6.72 if x<15.03 else 7.74 if x<18.38 else 6.72 if x<21.53 else 6.54
    return round(o-F/2,2)
def Sm(x):
    o = -3.91 if x<10.56 else -5.48 if x<15.28 else -5.26 if x<18.06 else -5.5
    return round(o+F/2,2)
Wm=round(5.07+F/2,2); Em=round(26.95-F/2,2)
D=0.25; T=0.12
P=json.load(open('params.json')) if False else {}
walls=[];labels=[];doors=[]
def w(pts,t=T): walls.append({"path":pts,"thickness":t})
def lab(x,y,t,u=None):
    d={"at":[x,y],"type":t}
    if u is not None: d["unit"]=u
    labels.append(d)
def door(x,y,wd=0.8,k="room"): doors.append({"at":[x,y],"width":wd,"kind":k})
exec(open('plan.py').read())
# convert
out={"facade":F,"walls":[{"path":[toW(p) for p in w_["path"]],"thickness":w_["thickness"]} for w_ in walls],
     "labels":[dict(l,at=toW(l["at"])) for l in labels],
     "doors":[dict(d,at=toW(d["at"])) for d in doors]}
json.dump(out,open('layout.json','w'))
# ---- check in world coords
outline=Polygon(O); cores=[Polygon(C)]
band=outline.difference(outline.buffer(-F,join_style=2))
wpolys=[LineString(w_["path"]).buffer(w_["thickness"]/2,cap_style=2,join_style=2) for w_ in out["walls"] if w_["thickness"]>0]
lines=[LineString(w_["path"]) for w_ in out["walls"]]
solid=unary_union([band]+wpolys+cores)
free=outline.difference(solid)
# split by zero-thickness lines
zl=[LineString(w_["path"]) for w_ in out["walls"] if w_["thickness"]==0]
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
if zl:
    from shapely.ops import split
    np_=[]
    for pc in pieces:
        cur=[pc]
        for l in zl:
            cur=[q for g in cur for q in split(g,l).geoms]
        np_+=cur
    pieces=np_
area={};assigned=[]
fig,ax=plt.subplots(figsize=(16,10))
def L(g): return [toLf(p) for p in g.exterior.coords]
xs,ys=zip(*L(outline)); ax.plot(xs,ys,'k')
for g in [solid] if solid.geom_type=='Polygon' else solid.geoms:
    xs,ys=zip(*L(g)); ax.fill(xs,ys,color='0.3')
cols={0:'#f4c',1:'#4cf',None:'#ccc'}
tot=0
for pc in pieces:
    ls=[l for l in out["labels"] if pc.contains(Point(l["at"]))]
    xs,ys=zip(*L(pc))
    if not ls:
        if pc.area>0.05: print("UNLABELLED",round(pc.area,2),[round(v,2) for v in toLf(pc.centroid.coords[0])])
        ax.fill(xs,ys,color='red');continue
    if len(ls)>1: print("MULTI",ls)
    l=ls[0];u=l.get("unit");tot+=pc.area
    ax.fill(xs,ys,color=cols[u],alpha=0.5)
    c=toLf(l["at"]); ax.text(c[0],c[1],f'{l["type"]}\n{pc.area:.1f}',ha='center',fontsize=8)
    if l["type"]!="balcony": area[u]=area.get(u,0)+pc.area
    else: area[('b',u)]=area.get(('b',u),0)+pc.area
for d in out["doors"]:
    c=toLf(d["at"]); ax.plot(c[0],c[1],'go' if d["kind"]=="room" else 'r^',ms=8)
print({k:round(v,1) for k,v in area.items()})
cov=solid.area+tot
print("coverage",round(cov/outline.area,3))
ax.set_aspect('equal'); ax.grid(True,alpha=.3)
ax.set_xticks(range(5,28)); ax.set_yticks(range(-6,9))
plt.savefig('plan.png',dpi=70,bbox_inches='tight')
