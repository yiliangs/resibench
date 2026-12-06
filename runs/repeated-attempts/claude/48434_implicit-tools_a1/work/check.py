import json,sys
from base import L as L_
from shapely.geometry import LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union
from base import d
def check(js, prog=d['programme']):
    out=Polygon(d['outline'])
    inner=out.buffer(-js['facade'],join_style=2)
    cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
    wl=[]
    for wa in js['walls']:
        if wa['thickness']>0:
            wl.append(LineString(wa['path']).buffer(wa['thickness']/2,cap_style=2,join_style=2))
        else:
            wl.append(LineString(wa['path']).buffer(0.001,cap_style=2,join_style=2))
    walls=unary_union(wl)
    free=inner.difference(walls).difference(cores)
    polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    res={}
    used=set()
    for L in js['labels']:
        p=Point(L['at'])
        hit=[i for i,q in enumerate(polys) if q.contains(p)]
        if not hit: print('LABEL MISS',L); continue
        i=hit[0]
        if i in used: print('DUP LABEL',L)
        used.add(i)
        res[i]=L
    # areas: zero walls -> area is just poly area (0.002 loss)
    ua={}
    for i,L in res.items():
        a=polys[i].area
        u=L.get('unit')
        print(f"{L['type']:10s} u={u} area={a:6.2f} bounds={[round(v,2) for v in polys[i].bounds]}")
        if L['type']!='balcony' and u is not None: ua[u]=ua.get(u,0)+a
    for i,q in enumerate(polys):
        if i not in used and q.area>0.05: rp=q.representative_point(); print("UNLABELLED",round(q.area,2), [round(v,2) for v in L_((rp.x,rp.y))])
    for p in prog:
        u=p['unit_index']; print('unit',u,'target',p['net_area'],'got',round(ua.get(u,0),1), f"{100*(ua.get(u,0)/p['net_area']-1):+.1f}%")
    # doors
    for D in js['doors']:
        p=Point(D['at'])
        near=[res[i] for i in res if polys[i].distance(p)<0.25]
        desc=[(n['type'],n.get('unit')) for n in near]
        print('door',D['kind'],D['width'],desc)
    # core contact check: unit spaces touching cores
    for i,L in res.items():
        if L.get('unit') is not None and polys[i].distance(cores)<0.01: print('CORE TOUCH',L)
    return polys,res
