import json,math
from chk import *
from shapely.geometry import Point,LineString
lay=json.load(open('local.json'))
inner=outl.buffer(-lay['facade'],join_style=2)
ws=[(LineString(w['path']).buffer(max(w['thickness'],0.004)/2,cap_style=2,join_style=2)) for w in lay['walls']]
free=inner.difference(unary_union(ws)).difference(unary_union([c for _,c in cores]))
parts=list(free.geoms)
names={}
for lab in lay['labels']:
    for i,g in enumerate(parts):
        if g.contains(Point(lab['at'])): names[i]=f"{lab['type']}{lab.get('unit','P')}"
def where(p):
    for i,g in enumerate(parts):
        if g.contains(Point(p)): return names.get(i,'?')
    return None
for dd in lay['doors']:
    p=Point(dd['at']); best=None
    for w in lay['walls']:
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            s=LineString([a,b]); dist=s.distance(p)
            if best is None or dist<best[0]: best=(dist,a,b,w['thickness'])
    _,a,b,t=best
    dx,dy=b[0]-a[0],b[1]-a[1]; L_=math.hypot(dx,dy); dx/=L_;dy/=L_; nx,ny=-dy,dx
    x,y=dd['at']; o=t/2+0.05; h=dd['width']/2
    res=[]
    for s in (1,-1):
        sides=set(where((x+s*nx*o+k*dx*h,y+s*ny*o+k*dy*h)) for k in (-1,0,1))
        res.append(sides)
    print(dd['kind'],dd['at'],res, 'OK' if all(len(r)==1 and None not in r for r in res) and res[0]!=res[1] else '<<<')
