import json,sys; sys.path.insert(0,'tools')
from frame import *
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import shapely
d=json.load(open('input.json'))
OUT=Polygon([to_local(p) for p in d['outline']])
CORES=[(c['type'],Polygon([to_local(p) for p in c['polygon']])) for c in d['cores']]
def wall_geom(w):
    t=w['thickness']; t=max(t,0.004)
    ls=LineString(w['path'])
    return ls.buffer(t/2,cap_style=2,join_style=2)
def spaces(L):
    fac=L['facade']
    inner=OUT.buffer(-fac,join_style=2)
    ws=unary_union([wall_geom(w) for w in L['walls']])
    cs=unary_union([c for _,c in CORES])
    free=inner.difference(ws).difference(cs)
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    return polys, ws, cs, inner
def assign(L):
    polys,ws,cs,inner=spaces(L)
    res=[]
    used=set()
    for lab in L['labels']:
        p=Point(lab['at']); hit=None
        for i,pg in enumerate(polys):
            if pg.contains(p): hit=i
        res.append((lab,hit,polys[hit] if hit is not None else None))
        if hit is not None:
            if hit in used: print('DUP LABEL', lab)
            used.add(hit)
        else: print('LABEL IN WALL',lab)
    unl=[pg for i,pg in enumerate(polys) if i not in used]
    return res,unl,polys
if __name__=='__main__':
    L=json.load(open(sys.argv[1]))
    res,unl,polys=assign(L)
    tot={}
    for lab,hit,pg in res:
        if pg is None: continue
        u=lab.get('unit','pub'); tot.setdefault(u,[]).append((lab['type'],round(pg.area,1)))
    for u in sorted(tot,key=str):
        print(u, round(sum(a for _,a in tot[u]),1), tot[u])
    print('unlabelled', [round(p.area,2) for p in unl if p.area>0.05])
