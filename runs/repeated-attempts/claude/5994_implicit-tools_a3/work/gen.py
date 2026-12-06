import json
from shapely.geometry import Polygon, LineString
from frames import rot
from data import D
OUT=Polygon(D['outline']); CLIP=OUT.buffer(-0.05,join_style=2)
F=0.45; P=0.3; T=0.12; B=0.25
WALLS=[];LABELS=[];DOORS=[]
def tf(fr,p):
    if fr=='G': return p
    return rot(p,26.5 if fr=='S' else 21.3)
def wall(fr,pts,t,clip=False):
    g=[tf(fr,p) for p in pts]
    if clip:
        ls=LineString(g).intersection(CLIP)
        parts=list(ls.geoms) if hasattr(ls,'geoms') else [ls]
        for q in parts:
            if q.length>0.01: WALLS.append({'path':[[round(a,2),round(b,2)] for a,b in q.coords],'thickness':t})
    else:
        WALLS.append({'path':[[round(a,2),round(b,2)] for a,b in g],'thickness':t})
def lab(fr,p,typ,unit=None):
    g=tf(fr,p); d={'at':[round(g[0],2),round(g[1],2)],'type':typ}
    if unit is not None: d['unit']=unit
    LABELS.append(d)
def door(fr,p,w,kind='room'):
    g=tf(fr,p); DOORS.append({'at':[round(g[0],2),round(g[1],2)],'width':w,'kind':kind})
exec(open('plan.py').read())
json.dump({'facade':F,'walls':WALLS,'labels':LABELS,'doors':DOORS},open('layout.json','w'))
print(len(WALLS),len(LABELS),len(DOORS))
