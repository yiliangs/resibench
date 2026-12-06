import json,math,sys,zlib,struct
import numpy as np
import shapely
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize
from geo import D,toL,toW,O
def load(fn): return json.load(open(fn))
def simulate(L):
    f=L['facade']
    inner=O.buffer(-f,join_style=2)
    cores=[Polygon(co['polygon']['exterior'] if isinstance(co['polygon'],dict) else co['polygon']) for co in D['cores']]
    wb=[]; zl=[]
    for w in L['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: wb.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
        else: zl.append(ls)
    free=inner.difference(unary_union(wb+cores))
    # split by zero lines
    if zl:
        cut=unary_union([z.buffer(0.002,cap_style=2) for z in zl])
        free=free.difference(cut)
    parts=list(free.geoms) if hasattr(free,'geoms') else [free]
    parts=[p for p in parts if p.area>0.01]
    return parts,wb,cores,inner
def report(L,parts):
    res=[]; used=set(); probs=[]
    for lb in L['labels']:
        pt=Point(lb['at']); hit=[i for i,p in enumerate(parts) if p.contains(pt)]
        if not hit: probs.append(('label not in space',lb)); continue
        i=hit[0]
        if i in used: probs.append(('dup label space',lb))
        used.add(i); res.append((lb,parts[i]))
    for i,p in enumerate(parts):
        if i not in used: probs.append(('unlabelled space',round(p.area,2),[round(a,2) for a in toL(p.representative_point().coords[0])]))
    return res,probs
