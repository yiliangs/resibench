import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
exec(open('check.py').read().split('used=set()')[0])
lab={}
for l in o['labels']:
    for i,f in enumerate(faces):
        if f.contains(Point(l['at'])): lab[i]=f"{l['type']}{l.get('unit','P')}"
for dr in o['doors']:
    p=Point(dr['at'])
    best=min(o['walls'],key=lambda w:LineString(w['path']).distance(p))
    ls=LineString(best['path']); dist=ls.distance(p)
    # direction
    s=ls.project(p); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=(dx*dx+dy*dy)**.5; nx,ny=-dy/n,dx/n
    off=best['thickness']/2+0.08
    sides=[]
    for sg in (1,-1):
        for e in (-dr['width']/2+0.05,0,dr['width']/2-0.05):
            q=Point(p.x+sg*off*nx+e*dx/n,p.y+sg*off*ny+e*dy/n)
            h=[lab.get(i,'?') for i,f in enumerate(faces) if f.contains(q)]
            sides.append(h[0] if h else 'X')
    print(dr['kind'],round(dist,3),sides)
