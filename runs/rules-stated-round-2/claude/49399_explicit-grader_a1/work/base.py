import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
d=json.load(open('in.json'))
A=math.radians(36.04); c,s=math.cos(A),math.sin(A)
OX,OY=7.85,-7.09
def toL(p):
    x,y=p; return (x*c+y*s-OX, -x*s+y*c-OY)
def toW(p):
    X,Y=p; x=X+OX; y=Y+OY; return (round(x*c-y*s,2), round(x*s+y*c,2))
OUT=Polygon([toL(p) for p in d['outline']])
CORES=[Polygon([toL(p) for p in co['polygon']]) for co in d['cores']]
def build(F, walls):
    inner=OUT.buffer(-F, join_style=2)
    W=[]
    for w in walls:
        t=w['thickness']
        if t>0: W.append(LineString(w['path']).buffer(t/2, cap_style=2, join_style=2))
        else: W.append(LineString(w['path']).buffer(0.005, cap_style=2, join_style=2))
    WU=unary_union(W)
    free=inner.difference(WU).difference(unary_union(CORES))
    polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    return polys
