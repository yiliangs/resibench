from inp import *
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import json,sys
def build(L, local=True):
    f=L['facade']
    if local:
        P=Polygon([toL(p) for p in outline]); C=[Polygon([toL(p) for p in co['polygon']]) for co in cores]
    else:
        P=Polygon(outline); C=[Polygon(co['polygon']) for co in cores]
    inner=P.buffer(-f,join_style=2)
    ws=[]
    for w in L['walls']:
        if w['thickness']>0:
            ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    W=unary_union(ws) if ws else Polygon()
    free=inner.difference(W).difference(unary_union(C))
    regs=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    # zero-thickness walls split
    zs=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
    if zs:
        from shapely.ops import split
        out=[]
        for r in regs:
            pieces=[r]
            for z in zs:
                np_=[]
                for pc in pieces:
                    try: np_+=list(split(pc,z).geoms)
                    except Exception: np_.append(pc)
                pieces=np_
            out+=pieces
        regs=out
    return P,inner,W,C,regs
def report(L,local=True):
    P,inner,W,C,regs=build(L,local)
    lab={}
    for i,r in enumerate(regs):
        ls=[l for l in L['labels'] if r.contains(Point(l['at']))]
        lab[i]=ls
    units={}
    for i,r in enumerate(regs):
        ls=lab[i]
        if len(ls)!=1:
            print('REGION',i,'area %.2f'%r.area,'labels',[(l['type'],l.get('unit')) for l in ls], 'rep',[round(c,2) for c in r.representative_point().coords[0]])
        for l in ls[:1]:
            u=l.get('unit','pub')
            units.setdefault(u,[]).append((l['type'],round(r.area,2)))
    for l in L['labels']:
        if not any(r.contains(Point(l['at'])) for r in regs): print('LABEL NOT IN REGION',l)
    for u,v in sorted(units.items(),key=lambda x:str(x[0])):
        print(u, round(sum(a for _,a in v),2), v)
    return regs
