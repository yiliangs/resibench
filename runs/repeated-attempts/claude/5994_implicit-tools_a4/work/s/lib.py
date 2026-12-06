import sys,math,json; sys.path.insert(0,'s')
from data import D
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
FA,FB=26.5,21.4
def tow(f,x,y):
    a=math.radians(FA if f=='A' else FB)
    return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
def tol(f,X,Y):
    a=-math.radians(FA if f=='A' else FB)
    return (X*math.cos(a)-Y*math.sin(a), X*math.sin(a)+Y*math.cos(a))
def kinkB(bx):  # frame B y on kink line y_A=12.6
    s,c=math.sin(math.radians(FA-FB)),math.cos(math.radians(FA-FB))
    return (12.6+bx*s)/c
class L:
    def __init__(s,facade=0.3):
        s.facade=facade; s.walls=[]; s.labels=[]; s.doors=[]
    def P(s,p):
        if len(p)==3: return tow(*p)
        return tow('A',*p)
    def wall(s,pts,t):
        s.walls.append(([s.P(p) for p in pts],t))
    def label(s,p,typ,unit=None):
        s.labels.append((s.P(p),typ,unit))
    def door(s,p,w,kind='room'):
        s.doors.append((s.P(p),w,kind))
    def json(s):
        r=lambda v: round(v,2)
        o={"facade":s.facade,
           "walls":[{"path":[[r(x),r(y)] for x,y in pts],"thickness":t} for pts,t in s.walls],
           "labels":[dict({"at":[r(p[0]),r(p[1])],"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in s.labels],
           "doors":[{"at":[r(p[0]),r(p[1])],"width":w,"kind":k} for p,w,k in s.doors]}
        return o
def corepolys():
    out=[]
    for c in D['cores']:
        p=c['polygon']
        if isinstance(p,dict): out.append((c['type'],Polygon(p['exterior'],p['holes'])))
        else: out.append((c['type'],Polygon(p)))
    return out
def emulate(o):
    ol=Polygon(D['outline'])
    inner=ol.buffer(-o['facade'],join_style=2)
    ws=[]
    for w in o['walls']:
        if w['thickness']>0:
            ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
        else:
            ws.append(LineString(w['path']).buffer(0.002,cap_style=2,join_style=2))
    cores=[Polygon(p.exterior) for t,p in corepolys()]
    free=inner.difference(unary_union(ws+cores))
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res=[]
    used=set()
    for lb in o['labels']:
        pt=Point(lb['at'])
        hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit: res.append((lb,None)); continue
        i=hit[0]
        if i in used: print('DUP LABEL', lb)
        used.add(i); res.append((lb,polys[i]))
    unl=[p for i,p in enumerate(polys) if i not in used and p.area>0.05]
    return res,unl,ws,cores,inner
