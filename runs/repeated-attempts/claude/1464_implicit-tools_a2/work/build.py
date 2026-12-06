import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
import shapely
from frame import d, tol, tog
F=0.3
outline=Polygon(d['outline'])
O_loc=Polygon([tol(p) for p in d['outline']])
centre=O_loc.buffer(-F/2, join_style=2)

def to_fac(p, dirv):
    """from local point p go in direction dirv until facade centreline"""
    far=(p[0]+dirv[0]*30, p[1]+dirv[1]*30)
    inter=LineString([p,far]).intersection(centre.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(inter.geoms)
    best=min(pts,key=lambda q: Point(p).distance(q))
    return (best.x,best.y)

walls=[]; labels=[]; doors=[]
def W_(pts,t): walls.append((pts,t))
def L_(p,typ,unit=None): labels.append((p,typ,unit))
def D_(p,w,kind='room'): doors.append((p,w,kind))

def unit(idx,u0,sgn,W,kind,end=False,H3=-4.6,ts=0.2,xs=4.7):
    X=lambda x,v:(u0+sgn*x,v)
    up=(0,1); dn=(0,-1); out=(sgn,0)
    def hw(v,x0,x1,t):  # horizontal wall; x1=None -> to facade/party
        a=X(x0,v)
        b=X(x1,v) if x1 is not None else (to_fac(a,out) if end else X(W,v))
        W_([a,b],t)
    def vw(x,v0,v1,t):  # v1 None -> facade in direction sign
        a=X(x,v0)
        if isinstance(v1,str): b=to_fac(a, up if v1=='top' else dn)
        else: b=X(x,v1)
        W_([a,b],t)
    xb=4.55
    H1,H2=-0.8,-2.2
    hw(H1,0,None,0.12)
    vw(xb,H1,'top',0.12)
    hw(H2,0,None,0.12)
    vw(6.0,H1,H2,0.1)
    vw(1.9,H2,H3,0.1)
    hw(H3,0,xs,0.2)
    if kind==3.5:
        vw(xs,H2,'bot',ts)
        hw(H3,xs,None,0)
        L_(X(2.2,1.0),'bedroom',idx); L_(X(6.8,1.0),'bedroom',idx)
        L_(X(2.3,-4.0+4.0-7.0),'balcony',idx)
        L_(X(6.8,-7.0),'living',idx)
        D_(X(5.3,H1),0.8); D_(X(xs,-7.0),0.9)
    else:
        vw(xs,H2,-5.35,ts)
        vw(3.6,H3,'bot',0.2)
        hw(H3,xs,None,0)
        L_(X(2.2,1.0),'bedroom',idx); L_(X(6.8,1.0),'balcony',idx)
        L_(X(1.8,-7.0),'balcony',idx)
        L_(X(6.5,-7.0),'living',idx)
        D_(X(xb,1.0),0.8); D_(X(3.6,-7.0),0.9)
    L_(X(3.0,-1.5),'corridor',idx)
    L_(X(7.5,-1.5),'storeroom',idx)
    L_(X(3.3,-3.4),'bathroom',idx)
    L_(X(0.95,-3.4),'bathroom',idx)
    L_(X(6.9,-3.0),'kitchen',idx)
    D_(X(0,-1.5),1.0,'entrance')
    D_(X(3.0,H1),0.8)
    D_(X(6.0,-1.5),0.7)
    D_(X(5.375,H2),0.8)
    D_(X(3.3,H2),0.8)
    D_(X(0.95,H2),0.7)

def vfull(u,t):
    a=to_fac((u,-4),(0,1)); b=to_fac((u,-4),(0,-1)); W_([b,a],t)

# stair / party walls
vfull(14.51,0.42); vfull(17.19,0.22); vfull(26.355,0.35); vfull(35.45,0.24)
vfull(38.06,0.22); vfull(47.15,0.34); vfull(56.315,0.23); vfull(59.0,0.48)
# end shafts
W_([(6.62,-3.48),to_fac((6.62,-3.48),(-1,0))],0.32)
W_([(66.95,-3.72),to_fac((66.95,-3.72),(1,0))],0.26)

unit(0,14.51,-1,None,2.5,end=True)
unit(1,17.19,1,26.355-17.19,3.5,ts=0.26,xs=21.9-17.19,H3=-4.7)
unit(2,35.45,-1,35.45-26.355,3.5,ts=0.27,xs=35.45-30.795,H3=-4.85)
unit(3,38.06,1,47.15-38.06,3.5,H3=-5.05,ts=0.29,xs=42.735-38.06)
unit(4,56.315,-1,56.315-47.15,2.5,ts=0.25,xs=56.315-51.625)
unit(5,59.0,1,None,3.5,end=True,H3=-5.4)

r2=lambda p:[round(p[0],2),round(p[1],2)]
out={"facade":F,
 "walls":[{"path":[r2(tog(p)) for p in pts],"thickness":t} for pts,t in walls],
 "labels":[dict({"at":r2(tog(p)),"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in labels],
 "doors":[{"at":r2(tog(p)),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
print(len(walls),len(labels),len(doors))
