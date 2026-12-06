import json, sys, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import *
def load(fn):
    return json.load(open(fn))
def sim(lay, verbose=True):
    P=Polygon(O)
    inner=P.buffer(-lay['facade'],join_style=2)
    cores=[Polygon(ST), Polygon(EL)]
    ws=[]; zs=[]
    for w in lay['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: ws.append(ls.buffer(w['thickness']/2,cap_style=3,join_style=2))
        else: zs.append(ls.buffer(0.005,cap_style=3))
    free=inner.difference(unary_union(cores+ws+zs))
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res={}; used=set(); out=[]
    for lb in lay['labels']:
        pt=Point(lb['at']); hit=None
        for i,p in enumerate(polys):
            if p.contains(pt): hit=i
        if hit is None: print('LABEL MISS',lb); continue
        if hit in used: print('DUP LABEL',lb)
        used.add(hit)
        a=polys[hit].area
        out.append((lb.get('unit','-'),lb['type'],round(a,2),hit))
        res[lb.get('unit','-')]=res.get(lb.get('unit','-'),0)+(a if lb['type']!='balcony' else 0)
    for i,p in enumerate(polys):
        if i not in used and p.area>0.01: print('UNLABELED',round(p.area,3),p.representative_point())
    if verbose:
        for o in sorted(out,key=lambda x:str(x[0])): print(o)
    print({k:round(v,1) for k,v in res.items()})
    # doors
    wallgeo={}
    for d in lay['doors']:
        pt=Point(d['at'])
        best=None
        for w in lay['walls']:
            ls=LineString(w['path'])
            dd=ls.distance(pt)
            if dd<=max(w['thickness']/2,0.01) and (best is None or dd<best[0]): best=(dd,w,ls)
        if best is None: print('DOOR NOT IN WALL',d); continue
        ls=best[2]; s=ls.project(pt); p1=ls.interpolate(max(s-0.01,0)); p2=ls.interpolate(min(s+0.01,ls.length))
        dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        off=best[1]['thickness']/2+0.05
        sides=[]
        for sg in (1,-1):
            q=Point(pt.x+sg*nx*off,pt.y+sg*ny*off); h=None
            for i,p in enumerate(polys):
                if p.contains(q): h=i
            lab=[o for o in out if o[3]==h]
            sides.append(lab[0][:2] if lab else None)
        # check door width fits in wall: segment along wall
        print('door',d['kind'],d['at'],sides)
    return polys,out
if __name__=='__main__':
    sim(load(sys.argv[1]))
