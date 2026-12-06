import json, math
from rot import *
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
FAC=0.3
OL=Polygon([fwd(p) for p in o])          # local outline
INN=OL.buffer(-FAC, join_style=2)
MID=OL.buffer(-FAC/2, join_style=2)
CORES=[Polygon([fwd(p) for p in c['polygon']]) for c in d['cores']]
def edge(p,q):
    # returns function y->x for a near-vertical line
    (x1,y1),(x2,y2)=p,q
    return lambda y: x1+(x2-x1)*(y-y1)/(y2-y1)
cA=[(-7.674,33.887),(-7.705,38.561),(-5.279,33.901),(-5.308,38.369)]
cB=[(10.305,31.178),(10.276,35.829),(12.781,31.191),(12.751,35.681)]
cC=[(28.473,28.46),(28.444,33.112),(30.904,28.471),(30.874,32.962)]
TD=0.25; TI=0.12
OFF=TD/2+0.01
def coreW(c): f=edge(c[0],c[1]); return lambda y: f(y)-OFF
def coreE(c): f=edge(c[2],c[3]); return lambda y: f(y)+OFF
def clipw(path):
    """extend: path endpoints beyond facade get clipped to facade centreline"""
    ls=LineString(path)
    g=ls.intersection(MID)
    if g.geom_type=='LineString': return [list(g.coords)]
    return [list(x.coords) for x in g.geoms if x.length>0.2]
