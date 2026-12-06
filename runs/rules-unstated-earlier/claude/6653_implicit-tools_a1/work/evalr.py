import json,sys
from inp import outline,cores,toL
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
O=Polygon(outline); f=d['facade']
inner=O.buffer(-f,join_style=2)
band=O.difference(inner)
segs=[];geoms=[]
for wl in d['walls']:
    ls=LineString(wl['path']); t=wl['thickness']
    g=ls.buffer(t/2,cap_style=2,join_style=2) if t>0 else ls.buffer(0.001,cap_style=2,join_style=2)
    geoms.append(g); segs.append((ls,t))
cg=[]
for c in cores:
    P=c['polygon']
    cg.append(Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P))
# treat whole stair exterior as blocked for simplicity
cg2=[Polygon(c['polygon']['exterior']) if isinstance(c['polygon'],dict) else Polygon(c['polygon']) for c in cores]
free=inner.difference(unary_union(geoms+cg2))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
lab={}
for i,l in enumerate(d['labels']):
    p=Point(l['at']); hit=[k for k,pp in enumerate(parts) if pp.contains(p)]
    if not hit: print('LABEL MISS',l,toL(l['at']))
    else:
        if hit[0] in lab: print('DOUBLE LABEL',l)
        lab[hit[0]]=l
units={}
for k,pp in enumerate(parts):
    if k not in lab:
        if pp.area>0.05: print('unlabelled area',round(pp.area,2),[toL(c) for c in pp.representative_point().coords])
        continue
    l=lab[k]; u=l.get('unit','pub')
    c=pp.representative_point()
    mrr=pp.minimum_rotated_rectangle; 
    xs=[toL(p) for p in mrr.exterior.coords]
    import math
    e=[math.dist(xs[i],xs[i+1]) for i in range(2)]
    print(u,l['type'],round(pp.area,2),'dims %.2f x %.2f'%tuple(sorted(e)))
    if l['type']!='balcony': units[u]=units.get(u,0)+pp.area
print({k:round(v,2) for k,v in units.items()})
# doors
for dr in d['doors']:
    p=Point(dr['at'])
    best=None
    for ls,t in segs:
        dd=ls.distance(p)
        if dd<=max(t/2,0.01)+1e-6 and (best is None or dd<best[0]): best=(dd,ls,t)
    if not best: print('DOOR not in wall',dr,toL(dr['at'])); continue
    _,ls,t=best
    s=ls.project(p); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=(dx*dx+dy*dy)**.5; nx,ny=-dy/n,dx/n
    off=t/2+0.05
    sides=[]
    for sg in (1,-1):
        q=Point(p.x+sg*nx*off,p.y+sg*ny*off)
        hit=[lab.get(k,{'type':'UNLAB'}) for k,pp in enumerate(parts) if pp.contains(q)]
        sides.append((hit[0]['type'],hit[0].get('unit','pub')) if hit else None)
    # check the opening lies within wall extent
    print('door',dr['kind'],dr['width'],sides, 'ok' if s-dr['width']/2>=-0.01 and s+dr['width']/2<=ls.length+0.01 else 'EXTENDS')
