import json,sys,math
sys.path.insert(0,'tools')
from rot import *
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
def load_input():
    return json.load(open('input.json'))
def simulate(lay,inp,plot=None):
    O=Polygon(inp['outline'])
    f=lay['facade']
    band=O.difference(O.buffer(-f,join_style=2))
    ws=[]
    for w in lay['walls']:
        t=w['thickness']
        if t<=0: 
            ws.append(LineString(w['path']).buffer(0.005,cap_style=2,join_style=2)); continue
        p=w['path']
        if p[0]==p[-1] and len(p)>2:
            g=Polygon(p); ws.append(g.buffer(t/2,join_style=2).difference(g.buffer(-t/2,join_style=2)))
        else:
            ws.append(LineString(p).buffer(t/2,cap_style=2,join_style=2))
    W=unary_union(ws)
    cores=unary_union([Polygon(c['polygon']) for c in inp['cores']])
    free=O.difference(band).difference(W).difference(cores)
    faces=list(free.geoms) if hasattr(free,'geoms') else [free]
    res=[]
    used=set()
    for lb in lay['labels']:
        pt=Point(lb['at'])
        hit=[i for i,fc in enumerate(faces) if fc.contains(pt)]
        if not hit: print('LABEL MISS',lb); continue
        i=hit[0]
        if i in used: print('DUP LABEL',lb)
        used.add(i)
        res.append((lb,faces[i]))
    un=[fc for i,fc in enumerate(faces) if i not in used and fc.area>0.05]
    for fc in un: print('UNLABELLED face area %.2f at %s'%(fc.area,[round(v,2) for v in fwd(fc.representative_point().coords[0])]))
    units={}
    for lb,fc in res:
        u=lb.get('unit')
        units.setdefault(u,[]).append((lb['type'],round(fc.area,2)))
    cov=(O.area-sum(fc.area for fc in un))/O.area
    return res,units,cov,band,W,cores,faces
