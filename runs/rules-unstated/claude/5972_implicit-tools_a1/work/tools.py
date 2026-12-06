import json,math
from geo import d,toL,toG
from shapely.geometry import Polygon,LineString,Point,MultiLineString
from shapely.ops import unary_union
F=0.25
O=Polygon([toL(p) for p in d['outline']])
CORES=[Polygon([toL(p) for p in c['polygon']]) for c in d['cores']]
MID=O.buffer(-F/2,join_style=2)
INNER=O.buffer(-F,join_style=2)
def clipwall(path):
    ls=LineString(path)
    g=ls.intersection(MID)
    out=[]
    if g.is_empty: return out
    geoms=[g] if g.geom_type=='LineString' else list(g.geoms)
    for x in geoms:
        if x.geom_type=='LineString' and x.length>0.05: out.append([list(c) for c in x.coords])
    return out
def wallpoly(path,t):
    if t==0: return None
    return LineString(path).buffer(t/2,cap_style=2,join_style=2)
def rooms(walls,labels):
    solids=[wallpoly(w['path'],w['thickness']) for w in walls if w['thickness']>0]
    zero=[LineString(w['path']) for w in walls if w['thickness']==0]
    free=INNER.difference(unary_union(solids+CORES))
    # split by zero walls
    if zero:
        from shapely.ops import split
        z=unary_union([l.buffer(0.001,cap_style=2) for l in zero])
        free=free.difference(z)
    parts=[free] if free.geom_type=='Polygon' else list(free.geoms)
    res=[]
    for L in labels:
        p=Point(L['at']); hit=[q for q in parts if q.contains(p)]
        res.append(hit[0] if hit else None)
    return res,parts
