import json,math,sys
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from geo import *
W=[];Lb=[];D=[]
def w(a,b,t=0.12,clip=True): W.append((a,b,t,clip))
def z(a,b): W.append((a,b,0,True))
def lab(x,y,ty,u=None): Lb.append(((x,y),ty,u))
def door(x,y,wd=0.8,k='room'): D.append(((x,y),wd,k))
FAC=0.3
exec(open('design.py').read())
outL=Polygon([L(p) for p in d['outline']])
M=0.012
cboxes=[]; rings=[]
for c in d['cores']:
    pts=[L(p) for p in c['polygon']]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    b=(min(xs)-M,min(ys)-M,max(xs)+M,max(ys)+M)
    cboxes.append(b)
    if c['type']=='shaft':
        T=0.1; x0,y0,x1,y1=b
        rings += [((x0-T,y0-T/2),(x1+T,y0-T/2),T),((x0-T,y1+T/2),(x1+T,y1+T/2),T),
                  ((x0-T/2,y0-T),(x0-T/2,y1+T),T),((x1+T/2,y0-T),(x1+T/2,y1+T),T)]
def rect_minus(r,b):
    x0,y0,x1,y1=r; bx0,by0,bx1,by1=b
    if bx1<=x0 or bx0>=x1 or by1<=y0 or by0>=y1: return [r]
    out=[]
    if bx0>x0: out.append((x0,y0,bx0,y1))
    if bx1<x1: out.append((bx1,y0,x1,y1))
    if by0>y0: out.append((x0,y0,x1,by0))
    if by1<y1: out.append((x0,by1,x1,y1))
    return out
segs=[]
for a,b,t,clip in W:
    if clip:
        ls=LineString([a,b]).intersection(outL)
        if ls.is_empty: continue
        if ls.geom_type!='LineString': ls=max(ls.geoms,key=lambda g:g.length)
        a,b=ls.coords[0],ls.coords[-1]
    if t==0: segs.append((a,b,0)); continue
    if abs(a[1]-b[1])<1e-6:
        r=(min(a[0],b[0]),a[1]-t/2,max(a[0],b[0]),a[1]+t/2)
    else:
        r=(a[0]-t/2,min(a[1],b[1]),a[0]+t/2,max(a[1],b[1]))
    rs=[r]
    for cb in cboxes:
        rs=[q for rr in rs for q in rect_minus(rr,cb)]
    for x0,y0,x1,y1 in rs:
        if min(x1-x0,y1-y0)<0.015: continue
        if x1-x0>=y1-y0: segs.append(((x0,(y0+y1)/2),(x1,(y0+y1)/2),y1-y0))
        else: segs.append((((x0+x1)/2,y0),((x0+x1)/2,y1),x1-x0))
for a,b,t in rings: segs.append((a,b,t))
def r(p): q=G(p); return [round(q[0],2),round(q[1],2)]
out={"facade":FAC,"walls":[{"path":[r(a),r(b)],"thickness":round(t,2)} for a,b,t in segs],
 "labels":[dict({"at":r(p),"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in Lb],
 "doors":[{"at":r(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
print(len(segs),'walls')
