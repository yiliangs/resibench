import json,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from loc import *
def cores_local():
    res=[]
    for k in d['cores']:
        res.append((k['type'],Polygon([L(p) for p in k['polygon']])))
    return res
def build(f, walls):
    inner=out.buffer(-f, join_style=2)
    ws=[]
    for w in walls:
        ls=LineString(w['path'])
        ws.append(ls.buffer(max(w['thickness'],0.002)/2, cap_style=2, join_style=2))
    W=unary_union(ws) if ws else Polygon()
    C=unary_union([c for _,c in cores_local()])
    free=inner.difference(W).difference(C)
    # zero-thickness splits
    zs=[]
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    if zs:
        from shapely.ops import split
        res=[]
        for p in polys:
            g=p
            for z in zs:
                gg=[]
                for q in (g.geoms if hasattr(g,'geoms') else [g]):
                    gg+=list(split(q,z).geoms)
                g=unary_union([]) if not gg else type('x',(),{'geoms':gg})()
            res+=list(g.geoms)
        polys=res
    return polys
def report(f,walls,labels):
    polys=build(f,walls)
    tot={}
    used=set()
    for lb in labels:
        pt=Point(lb['at'])
        hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit: print('LABEL MISS',lb); continue
        i=hit[0]; used.add(i)
        a=polys[i].area
        b=polys[i].bounds
        print(f"{lb['type']:10s} u={lb.get('unit','-')} area={a:6.2f} bbox=({b[0]:.2f},{b[1]:.2f})-({b[2]:.2f},{b[3]:.2f})")
        tot[lb.get('unit','pub')]=tot.get(lb.get('unit','pub'),0)+(a if lb['type']!='balcony' else 0)
    for i,p in enumerate(polys):
        if i not in used and p.area>0.05: print('UNLABELLED',round(p.area,2),[round(v,2) for v in p.bounds])
    print(tot)
