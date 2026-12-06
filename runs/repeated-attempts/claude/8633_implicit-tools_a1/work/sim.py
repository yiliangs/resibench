import json,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
from geo import d
def simulate(lay,verbose=True):
    out=Polygon(d['outline'])
    fac=lay['facade']
    inner=out.buffer(-fac,join_style=2)
    cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
    ws=[]; lines=[]
    for w in lay['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: ws.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
        else: ws.append(ls.buffer(0.002,cap_style=2,join_style=2))
    free=inner.difference(unary_union(ws)).difference(cores)
    geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res=[]
    used=set()
    for lab in lay['labels']:
        p=Point(lab['at'])
        hit=[i for i,g in enumerate(geoms) if g.contains(p)]
        if not hit: print('LABEL NOT IN SPACE',lab); continue
        if hit[0] in used: print('DUP LABEL',lab)
        used.add(hit[0]); res.append((lab,geoms[hit[0]]))
    unl=[g.area for i,g in enumerate(geoms) if i not in used]
    units={}
    for lab,g in res:
        u=lab.get('unit','pub'); units.setdefault(u,[]).append((lab['type'],round(g.area,2)))
    for u in sorted(units,key=str):
        rooms=units[u]; net=sum(a for t,a in rooms if t!='balcony')
        print(u,round(net,1),rooms)
    print('unlabeled', sorted([round(a,2) for a in unl if a>0.05],reverse=True))
    return res,geoms
