import json, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from geo import OUT, CORE, to_local

def check(fn='layout.json'):
    d=json.load(open(fn))
    fac=d['facade']
    interior = OUT.buffer(-fac, join_style=2)
    bands=[interior.boundary.buffer(fac/2)]  # not used
    # facade band = outline minus interior
    solid = CORE
    wallbands=[]
    for w in d['walls']:
        ls=LineString(w['path'])
        th=w['thickness']
        if th>0:
            wallbands.append(ls.buffer(th/2, cap_style=1, join_style=1))
    for w in d['walls']:
        if w['thickness']==0:
            wallbands.append(LineString(w['path']).buffer(0.002, cap_style=2))
    wb=unary_union(wallbands) if wallbands else Polygon()
    free = interior.difference(CORE).difference(wb)
    faces=list(polygonize(unary_union([free.boundary])))
    # better: free may be multipolygon; use its polygons
    polys=[]
    g=free
    if g.geom_type=='Polygon': polys=[g]
    elif g.geom_type=='MultiPolygon': polys=list(g.geoms)
    # assign labels
    res=[]
    used=set()
    for lab in d['labels']:
        p=Point(lab['at'])
        hit=None
        for i,poly in enumerate(polys):
            if poly.contains(p):
                hit=i; break
        if hit is None:
            res.append((lab,None,0)); continue
        used.add(hit)
        res.append((lab,polys[hit],polys[hit].area))
    print('=== rooms ===')
    unit_area={}
    for lab,poly,a in res:
        u=lab.get('unit')
        ls=to_local(lab['at'])
        print(f"{lab['type']:10s} u={str(u):4s} at_local=({ls[0]:5.2f},{ls[1]:5.2f}) area={a:6.2f}")
        if u is not None and lab['type']!='balcony':
            unit_area[u]=unit_area.get(u,0)+a
    print('unit net areas:', {k:round(v,2) for k,v in unit_area.items()})
    unused=[polys[i] for i in range(len(polys)) if i not in used]
    ua=sum(p.area for p in unused)
    print('unused area', round(ua,2), 'n=',len(unused))
    for p in unused:
        c=p.centroid; ls=to_local((c.x,c.y))
        print('  unused', round(p.area,2), 'local', (round(ls[0],2),round(ls[1],2)))
    covered = OUT.area - ua
    print('coverage %', round(100*covered/OUT.area,2))
    # wall+facade slab thickness check skipped
    return res

if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else 'layout.json')
