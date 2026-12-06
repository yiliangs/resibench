import math,json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
O=[[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
C=[[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]
A=math.radians(-20.36)
def to_local(p):
    t=-A; return (p[0]*math.cos(t)-p[1]*math.sin(t), p[0]*math.sin(t)+p[1]*math.cos(t))
def to_glob(p):
    t=A; return [round(p[0]*math.cos(t)-p[1]*math.sin(t),2), round(p[0]*math.sin(t)+p[1]*math.cos(t),2)]
def build(L, glob=False):
    outline=Polygon(O); core=Polygon(C)
    f=L['facade']
    inner=outline.buffer(-f, join_style=2)
    solids=[core]
    for w in L['walls']:
        if w['thickness']>0:
            solids.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
    free=inner.difference(unary_union(solids))
    lines=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
    if lines:
        from shapely.ops import split
        parts=[free]
        for ln in lines:
            new=[]
            for p in parts:
                for g in getattr(p,'geoms',[p]):
                    new.extend(split(g,ln).geoms)
            parts=new
    else:
        parts=list(getattr(free,'geoms',[free]))
    res=[]
    for lab in L['labels']:
        pt=Point(lab['at'])
        hit=[p for p in parts if p.contains(pt)]
        res.append((lab, hit[0] if hit else None))
    return parts,res
