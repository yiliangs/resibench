import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
L=json.load(open('layout.json'))
OUT=Polygon(D['outline']); F=L['facade']
band=OUT.difference(OUT.buffer(-F,join_style=2))
cores=[]
for co in D['cores']:
    p=co['polygon']; cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
solids=[band]+cores
zero=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solids.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.0005,cap_style=2))
S=unary_union(solids+zero)
free=OUT.difference(S)
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
from collections import defaultdict
used=set(); tot=defaultdict(float)
for lb in L['labels']:
    pt=Point(lb['at'])
    hit=[i for i,p in enumerate(parts) if p.contains(pt)]
    if not hit: print('LABEL IN WALL',lb); continue
    i=hit[0]
    if i in used: print('DUP label space',lb)
    used.add(i); a=parts[i].area
    key=lb.get('unit','pub')
    if lb['type']!='balcony': tot[key]+=a
    print(f"{str(key):4} {lb['type']:10} {a:6.1f}")
print('units',{k:round(v,1) for k,v in tot.items()})
for i,p in enumerate(parts):
    if i not in used and p.area>0.05: print('unlabelled',round(p.area,2),p.representative_point())
# doors: check they lie in a wall and which spaces they connect
walls=[(LineString(w['path']),w['thickness']) for w in L['walls']]
for d in L['doors']:
    pt=Point(d['at']); dist=[ls.distance(pt) for ls,t in walls]; j=min(range(len(dist)),key=dist.__getitem__)
    ls,t=walls[j]
    # normal
    pr=ls.project(pt); a=ls.interpolate(max(pr-0.05,0)); b=ls.interpolate(min(pr+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    sides=[]
    for sgn in (1,-1):
        q=Point(pt.x+sgn*nx*(t/2+0.05),pt.y+sgn*ny*(t/2+0.05))
        h=[i for i,p in enumerate(parts) if p.contains(q)]
        nm='?'
        if h:
            for lb in L['labels']:
                if parts[h[0]].contains(Point(lb['at'])): nm=f"{lb['type']}/{lb.get('unit','pub')}"
        sides.append(nm)
    # width fit along the wall
    print('door',d['kind'],d['width'],'dist',round(dist[j],3),sides)
