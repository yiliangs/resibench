import json, math
from inp import D
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
th=math.atan2(-10.67,58.49); c,s=math.cos(th),math.sin(th)
def toG(p): u,v=p; return (u*c - v*s, u*s + v*c)
def toL(p): x,y=p; return (x*c+y*s, -x*s+y*c)
OUT=Polygon(D['outline']); OUTL=Polygon([toL(p) for p in D['outline']])
F=0.25
INNER=OUTL.buffer(-0.12, join_style=2)
MIR=55.66
walls=[]; labels=[]; doors=[]
def W(p,q,t=0.12,clip=False,m=None):
    if m is not None: p=(m-p[0],p[1]); q=(m-q[0],q[1])
    L=LineString([p,q])
    if clip:
        L=L.intersection(INNER)
        if L.geom_type!='LineString': L=max(L.geoms,key=lambda g:g.length)
    walls.append((list(L.coords),t))
def Lb(p,typ,unit=None,m=None):
    if m is not None: p=(m-p[0],p[1])
    labels.append((p,typ,unit))
def Dr(p,w=0.8,kind='room',m=None):
    if m is not None: p=(m-p[0],p[1])
    doors.append((p,w,kind))
S,N=9.0,25.0
